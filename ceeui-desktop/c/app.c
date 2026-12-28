/* SPDX-License-Identifier: MIT
 *
 * What an app asks macOS for about itself, which lib/std has no call for. They give 1 when it was done, or 0: on other
 * systems, and where the system lacks what it needs. Call them on the window's thread. They keep nothing.
 *
 * ceeui_app_to_front: makes the app the one in use, and `window`, an NSWindow, its window in front. The system does it a
 * little later. With 0 it does nothing, so that a run without a window never starts AppKit.
 *
 * ceeui_letters_repeat: lets a held letter repeat, where macOS would offer accents for it. Call it before the first window
 * is opened. It is only what holds when the user has set nothing for the app or for all.
 *
 * ceeui_full_screen: whether `window`, an NSWindow, fills the screen: 1 or 0. ceeui_set_full_screen makes it so with
 * `on` other than 0, or ends it. The system does it a little later, and gives no answer when it does not.
 */
#if defined(__APPLE__)
#define _DARWIN_C_SOURCE
#endif

#include <stdint.h>

#if defined(__APPLE__)
#include <TargetConditionals.h>
#endif

int32_t ceeui_app_to_front(uint64_t window);
int32_t ceeui_letters_repeat(void);
int32_t ceeui_full_screen(uint64_t window);
int32_t ceeui_set_full_screen(uint64_t window, int32_t on);

#if defined(__APPLE__) && TARGET_OS_OSX
#include <dlfcn.h>
#include <stddef.h>

typedef void *object;
typedef void *selector;

/* What the functions below need of the Objective-C runtime. */
struct calls {
    object (*named)(const char *);
    selector (*known)(const char *);
    void *send;
};

/* Finds them, once the framework at `path` is there. The window's code loads AppKit the same way, so that no framework is
   linked. */
static int find(struct calls *c, const char *path) {
    if (dlopen(path, RTLD_LAZY) == NULL) return 0;
    c->named = (object (*)(const char *))dlsym(RTLD_DEFAULT, "objc_getClass");
    c->known = (selector (*)(const char *))dlsym(RTLD_DEFAULT, "sel_registerName");
    c->send = dlsym(RTLD_DEFAULT, "objc_msgSend");
    return c->named != NULL && c->known != NULL && c->send != NULL;
}

static object plain(const struct calls *c, object to, const char *what) {
    return ((object (*)(object, selector))c->send)(to, c->known(what));
}

int32_t ceeui_app_to_front(uint64_t handle) {
    object window = (object)(uintptr_t)handle;
    struct calls c;
    if (window == NULL || !find(&c, "/System/Library/Frameworks/AppKit.framework/AppKit")) return 0;
    object pools = c.named("NSAutoreleasePool"), apps = c.named("NSApplication");
    if (pools == NULL || apps == NULL) return 0;
    object pool = plain(&c, pools, "new");
    object app = plain(&c, apps, "sharedApplication");
    if (app != NULL) {
        ((void (*)(object, selector, signed char))c.send)(app, c.known("activateIgnoringOtherApps:"), 1);
        ((void (*)(object, selector, object))c.send)(window, c.known("makeKeyAndOrderFront:"), NULL);
    }
    (void)plain(&c, pool, "drain");
    return app != NULL ? 1 : 0;
}

int32_t ceeui_letters_repeat(void) {
    struct calls c;
    if (!find(&c, "/System/Library/Frameworks/Foundation.framework/Foundation")) return 0;
    object pools = c.named("NSAutoreleasePool"), texts = c.named("NSString"), numbers = c.named("NSNumber");
    object tables = c.named("NSDictionary"), defaults = c.named("NSUserDefaults");
    if (pools == NULL || texts == NULL || numbers == NULL || tables == NULL || defaults == NULL) return 0;
    object pool = plain(&c, pools, "new");
    object key = ((object (*)(object, selector, const char *))c.send)(texts, c.known("stringWithUTF8String:"),
                                                                      "ApplePressAndHoldEnabled");
    object no = ((object (*)(object, selector, signed char))c.send)(numbers, c.known("numberWithBool:"), 0);
    object table = ((object (*)(object, selector, object, object))c.send)(
        tables, c.known("dictionaryWithObject:forKey:"), no, key);
    ((void (*)(object, selector, object))c.send)(plain(&c, defaults, "standardUserDefaults"),
                                                 c.known("registerDefaults:"), table);
    (void)plain(&c, pool, "drain");
    return 1;
}

/* NSWindowStyleMaskFullScreen, which the system sets as it begins and clears as it ends. */
static int fills(const struct calls *c, object window) {
    unsigned long style = ((unsigned long (*)(object, selector))c->send)(window, c->known("styleMask"));
    return (style & (1ul << 14)) != 0;
}

int32_t ceeui_full_screen(uint64_t handle) {
    object window = (object)(uintptr_t)handle;
    struct calls c;
    if (window == NULL || !find(&c, "/System/Library/Frameworks/AppKit.framework/AppKit")) return 0;
    return fills(&c, window) ? 1 : 0;
}

int32_t ceeui_set_full_screen(uint64_t handle, int32_t on) {
    object window = (object)(uintptr_t)handle;
    struct calls c;
    if (window == NULL || !find(&c, "/System/Library/Frameworks/AppKit.framework/AppKit")) return 0;
    if (fills(&c, window) == (on != 0)) return 1;
    object pools = c.named("NSAutoreleasePool");
    if (pools == NULL) return 0;
    object pool = plain(&c, pools, "new");
    ((void (*)(object, selector, object))c.send)(window, c.known("toggleFullScreen:"), NULL);
    (void)plain(&c, pool, "drain");
    return 1;
}
#else
int32_t ceeui_app_to_front(uint64_t window) {
    (void)window;
    return 0;
}

int32_t ceeui_letters_repeat(void) {
    return 0;
}

int32_t ceeui_full_screen(uint64_t window) {
    (void)window;
    return 0;
}

int32_t ceeui_set_full_screen(uint64_t window, int32_t on) {
    (void)window;
    (void)on;
    return 0;
}
#endif
