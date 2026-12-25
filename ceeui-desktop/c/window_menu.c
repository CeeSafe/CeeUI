/* SPDX-License-Identifier: MIT
 *
 * The Window menu of macOS: Minimize, Zoom, full screen and the list of windows, which the system does by itself once an
 * app has such a menu. A menu of lib/std has only items that the program does, and no window of its can be told to fill
 * the screen.
 *
 * ceeui_window_menu: puts that menu after those that the app has, and `window`, an NSWindow, in its list. With 0 it does
 * nothing. Call it on the window's thread, once after each time the window's menu was set, as that makes the whole bar
 * anew. Its items do what they say to the window that has the keys, whichever of the app's that is.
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

/* What the items' target below calls with, for as long as the program runs. */
static struct calls own;

/* The window that the items are for: the one with the keys, or the window it lies over when it is that of a page or a
   panel, which can do none of this. NULL when no window has the keys. */
static object front(void) {
    object window = plain(&own, plain(&own, own.named("NSApplication"), "sharedApplication"), "keyWindow");
    for (;;) {
        object under = window != NULL ? plain(&own, window, "parentWindow") : NULL;
        if (under == NULL) return window;
        window = under;
    }
}

/* All three items: the action goes on to that window as it is. */
static void act(object self, selector action, object sender) {
    (void)self;
    object window = front();
    if (window != NULL) ((void (*)(object, selector, object))own.send)(window, action, sender);
}

/* Whether it can. The window also names the item "Exit Full Screen" when that is what it does. */
static signed char can(object self, selector action, object item) {
    (void)self;
    object window = front();
    return window != NULL ? ((signed char (*)(object, selector, object))own.send)(window, action, item) : 0;
}

/* The one target of the items, made once; an item does not hold it. NULL when it cannot be made. */
static object target(const struct calls *c) {
    static object made;
    if (made != NULL) return made;
    object (*pair)(object, const char *, size_t) =
        (object (*)(object, const char *, size_t))dlsym(RTLD_DEFAULT, "objc_allocateClassPair");
    void (*done)(object) = (void (*)(object))dlsym(RTLD_DEFAULT, "objc_registerClassPair");
    signed char (*method)(object, selector, void (*)(void), const char *) =
        (signed char (*)(object, selector, void (*)(void), const char *))dlsym(RTLD_DEFAULT, "class_addMethod");
    if (pair == NULL || done == NULL || method == NULL) return NULL;
    object kind = pair(c->named("NSObject"), "CeeUIWindowMenuTarget", 0);
    if (kind == NULL) return NULL;
    static const char *const actions[] = {"performMiniaturize:", "performZoom:", "toggleFullScreen:"};
    for (size_t i = 0; i < 3; i += 1) (void)method(kind, c->known(actions[i]), (void (*)(void))act, "v@:@");
    (void)method(kind, c->known("validateMenuItem:"), (void (*)(void))can, "c@:@");
    done(kind);
    own = *c;
    made = plain(c, kind, "new");
    return made;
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
    object to = target(&c);
    object bar = app != NULL && to != NULL ? plain(&c, app, "mainMenu") : NULL;
    object menu = bar != NULL ? with(&c, plain(&c, menus, "alloc"), "initWithTitle:", text(&c, "Window")) : NULL;
    object item = menu != NULL ? plain(&c, items, "new") : NULL;
    if (item != NULL) {
        add(&c, menu, to, "Minimize", "performMiniaturize:", "m", COMMAND);
        add(&c, menu, to, "Zoom", "performZoom:", "", NO_KEYS);
        add(&c, menu, to, "Enter Full Screen", "toggleFullScreen:", "f", CONTROL | COMMAND);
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
