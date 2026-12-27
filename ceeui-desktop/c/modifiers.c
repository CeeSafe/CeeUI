/* SPDX-License-Identifier: MIT
 *
 * Which modifier keys are held at this moment, on macOS: it says nothing to a window when one of them goes down or up by
 * itself.
 *
 * ceeui_modifiers_held: takes nothing and keeps nothing. Call it on the window's thread, once a window is open. It gives
 * the sum of 1 for Shift, 2 for Control, 4 for Option and 8 for Command, of those that are held, or -1 where it cannot
 * tell: on other systems, and where macOS lacks what it needs.
 */
#if defined(__APPLE__)
#define _DARWIN_C_SOURCE
#endif

#include <stdint.h>

int32_t ceeui_modifiers_held(void);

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
#else
int32_t ceeui_modifiers_held(void) { return -1; }
#endif
