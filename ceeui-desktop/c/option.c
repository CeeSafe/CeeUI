/* SPDX-License-Identifier: MIT
 *
 * Option as a key of its own on macOS. The window's view hands each key to the system's text input, which begins an accent
 * at Option with N and types a sign at Option with B, before the program hears of the key.
 *
 * ceeui_option_is_key: with `on`, a key with Option, and without Control and Command, is no longer handed on by the view
 * of lib/std's windows, so it stays that key; with 0 it is again. A key that comes while something is being composed is
 * handed on all the same, as it is the input method's. Call it on the windows' thread, once one is open; it keeps what the
 * last call said, for all windows of the program, and nothing else.
 * It gives 1 when that is so from now on, or 0: on other systems, and where macOS lacks what it needs.
 */
#if defined(__APPLE__)
#define _DARWIN_C_SOURCE
#endif

#include <stdint.h>

#if defined(__APPLE__)
#include <TargetConditionals.h>
#endif

int32_t ceeui_option_is_key(int32_t on);

#if defined(__APPLE__) && TARGET_OS_OSX
#include <dlfcn.h>
#include <stddef.h>

typedef void *object;
typedef void *selector;

#define CONTROL (1ul << 18)
#define OPTION (1ul << 19)
#define COMMAND (1ul << 20)

static int32_t is_key;
static object changed, above; /* the class that has the method below, and the one it is made from */
static selector (*known)(const char *);
static void *send, *send_super;

/* Takes the place of interpretKeyEvents: of the window's view. */
static void interpret(object self, selector cmd, object events) {
    if (is_key && !((signed char (*)(object, selector))send)(self, known("hasMarkedText"))) {
        object event = ((object (*)(object, selector))send)(events, known("firstObject"));
        unsigned long held = event != NULL ? ((unsigned long (*)(object, selector))send)(event, known("modifierFlags")) : 0;
        if ((held & (CONTROL | OPTION | COMMAND)) == OPTION) return;
    }
    struct { object self, above; } super = {self, above};
    ((void (*)(void *, selector, object))send_super)(&super, cmd, events);
}

int32_t ceeui_option_is_key(int32_t on) {
    if (changed == NULL) {
        if (!on) return 0;
        object (*named)(const char *) = (object (*)(const char *))dlsym(RTLD_DEFAULT, "objc_getClass");
        object (*super_of)(object) = (object (*)(object))dlsym(RTLD_DEFAULT, "class_getSuperclass");
        signed char (*add)(object, selector, void (*)(object, selector, object), const char *) =
            (signed char (*)(object, selector, void (*)(object, selector, object), const char *))dlsym(RTLD_DEFAULT,
                                                                                                     "class_addMethod");
        known = (selector (*)(const char *))dlsym(RTLD_DEFAULT, "sel_registerName");
        send = dlsym(RTLD_DEFAULT, "objc_msgSend");
        send_super = dlsym(RTLD_DEFAULT, "objc_msgSendSuper");
        if (named == NULL || super_of == NULL || add == NULL || known == NULL || send == NULL || send_super == NULL) {
            return 0;
        }
        /* lib/std's view, which does not have the method itself; if it ever does, it is left as it is. */
        object own = named("CeeSafeContentView");
        above = own != NULL ? super_of(own) : NULL;
        if (above == NULL || !add(own, known("interpretKeyEvents:"), interpret, "v@:@")) return 0;
        changed = own;
    }
    is_key = on != 0;
    return is_key;
}
#else
int32_t ceeui_option_is_key(int32_t on) {
    (void)on;
    return 0;
}
#endif
