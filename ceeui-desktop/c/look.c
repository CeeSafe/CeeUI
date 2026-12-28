/* SPDX-License-Identifier: MIT
 *
 * Whether the system is dark, and whether it is to have strong contrasts, on macOS and Windows.
 *
 * ceeui_system_look: takes nothing and keeps nothing. Any thread may call it, and it takes no longer than reading a few
 * values. It gives the sum of 1 when the system is dark and 2 when it asks for strong contrasts ("Increase contrast" on
 * macOS, a contrast theme on Windows), or -1 where it cannot tell: on other systems, and where one lacks what it needs. On
 * Linux it gives -2, unless that is Android: a desktop's programs tell there.
 *
 * ceeui_title_bar_look: draws the title bar of `window`, an NSWindow or an HWND, dark for 1, light for 0, and for -1 as the
 * system would. Gives 1 when it was done, or 0: on other systems, and on Windows before 10's version 1809. Call it on the
 * window's thread. It keeps nothing.
 */
#if defined(__APPLE__)
#define _DARWIN_C_SOURCE
#endif

#include <stdint.h>

int32_t ceeui_system_look(void);
int32_t ceeui_title_bar_look(uint64_t window, int32_t look);

#if defined(__APPLE__)
#include <TargetConditionals.h>
#endif

#if defined(__APPLE__) && TARGET_OS_OSX
#include <dlfcn.h>
#include <stddef.h>

typedef void *object;
typedef void *selector;

int32_t ceeui_system_look(void) {
    /* The window's code loads AppKit the same way, so that no framework is linked. */
    if (dlopen("/System/Library/Frameworks/AppKit.framework/AppKit", RTLD_LAZY) == NULL) return -1;
    object (*named)(const char *) = (object (*)(const char *))dlsym(RTLD_DEFAULT, "objc_getClass");
    selector (*known)(const char *) = (selector (*)(const char *))dlsym(RTLD_DEFAULT, "sel_registerName");
    void *send = dlsym(RTLD_DEFAULT, "objc_msgSend");
    if (named == NULL || known == NULL || send == NULL) return -1;
    object pools = named("NSAutoreleasePool"), texts = named("NSString"), defaults = named("NSUserDefaults");
    object places = named("NSWorkspace");
    if (pools == NULL || texts == NULL || defaults == NULL || places == NULL) return -1;

    object (*plain)(object, selector) = (object (*)(object, selector))send;
    object (*with_text)(object, selector, const char *) = (object (*)(object, selector, const char *))send;
    object (*with)(object, selector, object) = (object (*)(object, selector, object))send;
    signed char (*same)(object, selector, object) = (signed char (*)(object, selector, object))send;
    signed char (*says)(object, selector) = (signed char (*)(object, selector))send;

    object pool = plain(pools, known("new"));
    int32_t look = 0;
    /* The system sets it to "Dark" while it is dark, also where that changes by the time of day, and else to nothing. */
    object key = with_text(texts, known("stringWithUTF8String:"), "AppleInterfaceStyle");
    object dark = with_text(texts, known("stringWithUTF8String:"), "Dark");
    object style = with(plain(defaults, known("standardUserDefaults")), known("stringForKey:"), key);
    if (style != NULL && same(style, known("isEqualToString:"), dark)) look += 1;
    object place = plain(places, known("sharedWorkspace"));
    if (place != NULL && says(place, known("accessibilityDisplayShouldIncreaseContrast"))) look += 2;
    (void)plain(pool, known("drain"));
    return look;
}

int32_t ceeui_title_bar_look(uint64_t handle, int32_t look) {
    object window = (object)(uintptr_t)handle;
    if (window == NULL) return 0;
    if (dlopen("/System/Library/Frameworks/AppKit.framework/AppKit", RTLD_LAZY) == NULL) return 0;
    object (*named)(const char *) = (object (*)(const char *))dlsym(RTLD_DEFAULT, "objc_getClass");
    selector (*known)(const char *) = (selector (*)(const char *))dlsym(RTLD_DEFAULT, "sel_registerName");
    void *send = dlsym(RTLD_DEFAULT, "objc_msgSend");
    if (named == NULL || known == NULL || send == NULL) return 0;
    object pools = named("NSAutoreleasePool"), texts = named("NSString"), looks = named("NSAppearance");
    if (pools == NULL || texts == NULL || looks == NULL) return 0;

    object (*plain)(object, selector) = (object (*)(object, selector))send;
    object (*with_text)(object, selector, const char *) = (object (*)(object, selector, const char *))send;
    object (*with)(object, selector, object) = (object (*)(object, selector, object))send;

    object pool = plain(pools, known("new"));
    object wanted = NULL;
    if (look >= 0) {
        /* The names are the constants' own values. macOS before 10.14 has no dark one. */
        const char *name = look != 0 ? "NSAppearanceNameDarkAqua" : "NSAppearanceNameAqua";
        wanted = with(looks, known("appearanceNamed:"), with_text(texts, known("stringWithUTF8String:"), name));
    }
    int32_t done = look < 0 || wanted != NULL ? 1 : 0;
    if (done) ((void (*)(object, selector, object))send)(window, known("setAppearance:"), wanted);
    (void)plain(pool, known("drain"));
    return done;
}

#elif defined(_WIN32)
#define WIN32_LEAN_AND_MEAN
#include <windows.h>

typedef LSTATUS(WINAPI *get_value)(HKEY, LPCWSTR, LPCWSTR, DWORD, LPDWORD, PVOID, LPDWORD);
typedef BOOL(WINAPI *get_parameter)(UINT, UINT, PVOID, UINT);

int32_t ceeui_system_look(void) {
    /* Loaded by name, so that no program has to link them for this. They stay loaded. */
    HMODULE registry = LoadLibraryW(L"advapi32.dll"), user = LoadLibraryW(L"user32.dll");
    get_value value = registry != NULL ? (get_value)(void *)GetProcAddress(registry, "RegGetValueW") : NULL;
    get_parameter parameter =
        user != NULL ? (get_parameter)(void *)GetProcAddress(user, "SystemParametersInfoW") : NULL;
    if (value == NULL) return -1;
    /* Windows before 10 lacks the value, and is light. 0x10 asks for a number of 32 bits. */
    DWORD light = 1, size = sizeof light;
    if (value(HKEY_CURRENT_USER, L"Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize",
              L"AppsUseLightTheme", 0x10, NULL, &light, &size) != ERROR_SUCCESS) {
        light = 1;
    }
    int32_t look = light == 0 ? 1 : 0;
    HIGHCONTRASTW contrast = {0};
    contrast.cbSize = sizeof contrast;
    if (parameter != NULL && parameter(SPI_GETHIGHCONTRAST, sizeof contrast, &contrast, 0) &&
        (contrast.dwFlags & HCF_HIGHCONTRASTON) != 0) {
        look += 2;
    }
    return look;
}

typedef HRESULT(WINAPI *set_attribute)(HWND, DWORD, LPCVOID, DWORD);
typedef BOOL(WINAPI *set_position)(HWND, HWND, int, int, int, int, UINT);

int32_t ceeui_title_bar_look(uint64_t handle, int32_t look) {
    HWND window = (HWND)(uintptr_t)handle;
    HMODULE frames = LoadLibraryW(L"dwmapi.dll"), user = LoadLibraryW(L"user32.dll");
    set_attribute attribute =
        frames != NULL ? (set_attribute)(void *)GetProcAddress(frames, "DwmSetWindowAttribute") : NULL;
    set_position position = user != NULL ? (set_position)(void *)GetProcAddress(user, "SetWindowPos") : NULL;
    if (window == NULL || attribute == NULL) return 0;
    /* A program that says nothing has a light one, in the dark mode for apps too. DWMWA_USE_IMMERSIVE_DARK_MODE is 20, and
       was 19 before Windows 10's version 2004. */
    BOOL dark = look > 0;
    if (attribute(window, 20, &dark, sizeof dark) < 0 && attribute(window, 19, &dark, sizeof dark) < 0) return 0;
    /* Windows 10 draws the bar anew only when the frame changes. */
    if (position != NULL) {
        (void)position(window, NULL, 0, 0, 0, 0,
                       SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE | SWP_FRAMECHANGED);
    }
    return 1;
}

#elif defined(__linux__) && !defined(__ANDROID__)
int32_t ceeui_system_look(void) { return -2; }

#else
int32_t ceeui_system_look(void) { return -1; }
#endif

#if !(defined(__APPLE__) && TARGET_OS_OSX) && !defined(_WIN32)
int32_t ceeui_title_bar_look(uint64_t window, int32_t look) {
    (void)window;
    (void)look;
    return 0;
}
#endif
