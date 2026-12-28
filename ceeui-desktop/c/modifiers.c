/* SPDX-License-Identifier: MIT
 *
 * Which modifier keys are held at this moment, on macOS: it says nothing to a window when one of them goes down or up by
 * itself.
 *
 * ceeui_modifiers_held: takes nothing and keeps nothing. Call it on the window's thread, once a window is open. It gives
 * the sum of 1 for Shift, 2 for Control, 4 for Option and 8 for Command, of those that are held, or -1 where it cannot
 * tell: on other systems, and where macOS lacks what it needs.
 *
 * ceeui_modifiers_watch: has `changed` called on the window's thread each time a modifier key goes down or up while the
 * app is in use, before the event goes on as it would. The window's code queues nothing for such a key, and so sleeps on.
 * Call it on the window's thread, once a window is open. Only the first call does something: it keeps `changed` for as
 * long as the program runs. On other systems, and where macOS lacks what it needs, nothing is ever called.
 */
#if defined(__APPLE__)
#define _DARWIN_C_SOURCE
#endif

#include <stdint.h>

int32_t ceeui_modifiers_held(void);
void ceeui_modifiers_watch(void (*changed)(void));

#if defined(__APPLE__)
#include <TargetConditionals.h>
#endif

#if defined(__APPLE__) && TARGET_OS_OSX
#include <dlfcn.h>
#include <stddef.h>

typedef void *object;
typedef void *selector;

int32_t ceeui_modifiers_held(void) {
    /* Looked up once; the window's code has loaded AppKit, so that no framework is linked. */
    static object events;
    static selector flags;
    static unsigned long (*ask)(object, selector);
    if (ask == NULL) {
        object (*named)(const char *) = (object (*)(const char *))dlsym(RTLD_DEFAULT, "objc_getClass");
        selector (*known)(const char *) = (selector (*)(const char *))dlsym(RTLD_DEFAULT, "sel_registerName");
        void *send = dlsym(RTLD_DEFAULT, "objc_msgSend");
        if (named == NULL || known == NULL || send == NULL) return -1;
        events = named("NSEvent");
        flags = known("modifierFlags");
        if (events == NULL || flags == NULL) return -1;
        ask = (unsigned long (*)(object, selector))send;
    }
    /* The class tells what is held now, an event what was held when it came. Shift, Control, Option and Command are the
     * bits 17 to 20, in this order. */
    return (int32_t)((ask(events, flags) >> 17) & 0xFul);
}

/* A block as the compiler lays it out, written by hand: this file is plain C. A global one holds nothing, and copying it
 * gives itself. */
struct layout {
    unsigned long reserved, size;
};
struct watcher {
    void *isa;
    int32_t flags, reserved;
    object (*run)(struct watcher *, object);
    const struct layout *layout;
};
#define BLOCK_IS_GLOBAL (1 << 28)

static void (*told)(void);

static object note(struct watcher *self, object event) {
    (void)self;
    told();
    return event;
}

void ceeui_modifiers_watch(void (*changed)(void)) {
    static const struct layout layout = {0, sizeof(struct watcher)};
    static struct watcher watcher;
    if (told != NULL || changed == NULL) return;
    object (*named)(const char *) = (object (*)(const char *))dlsym(RTLD_DEFAULT, "objc_getClass");
    selector (*known)(const char *) = (selector (*)(const char *))dlsym(RTLD_DEFAULT, "sel_registerName");
    void *send = dlsym(RTLD_DEFAULT, "objc_msgSend"), *kind = dlsym(RTLD_DEFAULT, "_NSConcreteGlobalBlock");
    object events = named != NULL ? named("NSEvent") : NULL, pools = named != NULL ? named("NSAutoreleasePool") : NULL;
    if (known == NULL || send == NULL || kind == NULL || events == NULL || pools == NULL) return;
    told = changed;
    watcher = (struct watcher){kind, BLOCK_IS_GLOBAL, 0, note, &layout};
    object (*plain)(object, selector) = (object (*)(object, selector))send;
    object pool = plain(pools, known("new"));
    /* 1 << 12 is NSEventMaskFlagsChanged. What comes back stands for the watching, which never ends. */
    object watching = ((object (*)(object, selector, unsigned long long, struct watcher *))send)(
        events, known("addLocalMonitorForEventsMatchingMask:handler:"), 1ull << 12, &watcher);
    if (watching != NULL) (void)plain(watching, known("retain"));
    (void)plain(pool, known("drain"));
}
#else
int32_t ceeui_modifiers_held(void) { return -1; }
void ceeui_modifiers_watch(void (*changed)(void)) { (void)changed; }
#endif
