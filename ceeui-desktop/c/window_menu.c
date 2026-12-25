/* SPDX-License-Identifier: MIT
 *
 * The Window menu of macOS: Minimize, Zoom, full screen and the list of windows, which the system does by itself once an
 * app has such a menu. A menu of lib/std has only items that the program does, and no window of its can be told to fill
 * the screen.
 *
 * ceeui_window_menu: puts that menu after those that the app has, for `window`, an NSWindow, or 0, for which it does
 * nothing. Call it on the window's thread, once after each time the window's menu was set, as that makes the whole bar anew. The
 * menu bar holds what is made, and its items the window, so the window must live as long as the bar does.
 * It gives 1 when it was done, or 0: on other systems, and where there is no menu bar or the system lacks what it needs.
 */
#if defined(__APPLE__)
#define _DARWIN_C_SOURCE
#endif

#include <stdint.h>

#if defined(__APPLE__)
#include <TargetConditionals.h>
#endif

int32_t ceeui_window_menu(uint64_t window);

#if defined(__APPLE__) && TARGET_OS_OSX
#include <dlfcn.h>
#include <stddef.h>

typedef void *object;
typedef void *selector;

#define NO_KEYS 0ul
#define CONTROL (1ul << 18)
#define COMMAND (1ul << 20)

/* What the functions below need of the Objective-C runtime. */
struct calls {
    object (*named)(const char *);
    selector (*known)(const char *);
    void *send;
};

static object plain(const struct calls *c, object to, const char *what) {
    return ((object (*)(object, selector))c->send)(to, c->known(what));
}

static object with(const struct calls *c, object to, const char *what, object one) {
    return ((object (*)(object, selector, object))c->send)(to, c->known(what), one);
}

static void tell(const struct calls *c, object to, const char *what, object one) {
    ((void (*)(object, selector, object))c->send)(to, c->known(what), one);
}

static object text(const struct calls *c, const char *words) {
    return ((object (*)(object, selector, const char *))c->send)(c->named("NSString"), c->known("stringWithUTF8String:"),
                                                                  words);
}

/* An item whose action goes to `to`, which also says whether it can do it. */
static void add(const struct calls *c, object menu, object to, const char *title, const char *action, const char *key,
                unsigned long held) {
    object item = ((object (*)(object, selector, object, selector, object))c->send)(
        menu, c->known("addItemWithTitle:action:keyEquivalent:"), text(c, title), c->known(action), text(c, key));
    if (item == NULL) return;
    tell(c, item, "setTarget:", to);
    ((void (*)(object, selector, unsigned long))c->send)(item, c->known("setKeyEquivalentModifierMask:"), held);
}

int32_t ceeui_window_menu(uint64_t handle) {
    object window = (object)(uintptr_t)handle;
    if (window == NULL) return 0;
    /* The window's code has loaded AppKit the same way, so that no framework is linked. */
    if (dlopen("/System/Library/Frameworks/AppKit.framework/AppKit", RTLD_LAZY) == NULL) return 0;
    struct calls c;
    c.named = (object (*)(const char *))dlsym(RTLD_DEFAULT, "objc_getClass");
    c.known = (selector (*)(const char *))dlsym(RTLD_DEFAULT, "sel_registerName");
    c.send = dlsym(RTLD_DEFAULT, "objc_msgSend");
    if (c.named == NULL || c.known == NULL || c.send == NULL) return 0;
    object pools = c.named("NSAutoreleasePool"), menus = c.named("NSMenu"), items = c.named("NSMenuItem");
    object apps = c.named("NSApplication");
    if (pools == NULL || menus == NULL || items == NULL || apps == NULL || c.named("NSString") == NULL) return 0;

    object pool = plain(&c, pools, "new");
    int32_t done = 0;
    object app = plain(&c, apps, "sharedApplication");
    object bar = app != NULL ? plain(&c, app, "mainMenu") : NULL;
    object menu = bar != NULL ? with(&c, plain(&c, menus, "alloc"), "initWithTitle:", text(&c, "Window")) : NULL;
    object item = menu != NULL ? plain(&c, items, "new") : NULL;
    if (item != NULL) {
        /* To the app's window by name: the one with the keys may be that of a page over it, which can do none. */
        add(&c, menu, window, "Minimize", "performMiniaturize:", "m", COMMAND);
        add(&c, menu, window, "Zoom", "performZoom:", "", NO_KEYS);
        /* The window makes it "Exit Full Screen" when that is what it does. */
        add(&c, menu, window, "Enter Full Screen", "toggleFullScreen:", "f", CONTROL | COMMAND);
        tell(&c, menu, "addItem:", plain(&c, items, "separatorItem"));
        add(&c, menu, app, "Bring All to Front", "arrangeInFront:", "", NO_KEYS);
        tell(&c, item, "setTitle:", text(&c, "Window"));
        tell(&c, item, "setSubmenu:", menu);
        tell(&c, bar, "addItem:", item);
        /* From here on the system adds windows, and what it offers for them, itself: those that it shows anew. */
        tell(&c, app, "setWindowsMenu:", menu);
        object title = plain(&c, window, "title");
        if (title != NULL) {
            ((void (*)(object, selector, object, object, signed char))c.send)(
                app, c.known("addWindowsItem:title:filename:"), window, title, 0);
        }
        done = 1;
    }
    if (item != NULL) (void)plain(&c, item, "release");
    if (menu != NULL) (void)plain(&c, menu, "release");
    (void)plain(&c, pool, "drain");
    return done;
}
#else
int32_t ceeui_window_menu(uint64_t window) {
    (void)window;
    return 0;
}
#endif
