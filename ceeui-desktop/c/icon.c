/* SPDX-License-Identifier: MIT
 *
 * A window's icon, as the app's package has it.
 *
 * ceeui_window_icon: on Windows, gives `first`, an HWND, the icon numbered 1 in the program's own file, where ceeui-pack
 * puts it, in the title bar's size and the taskbar's. On Linux under X11, tells the display `first` that window `second`
 * is of the program that runs, by the name that Wayland's windows have: a desktop finds the app's menu entry by it, and
 * the icon there. Gives 1 when it was done, or 0: on other systems, and where the program has no such icon. Call it on
 * the window's thread, while the window is open. It keeps nothing; the icons are the system's, shared and never freed.
 */
#if defined(__linux__)
#define _GNU_SOURCE
#endif

#include <stdint.h>

int32_t ceeui_window_icon(uint64_t first, uint64_t second);

#if defined(_WIN32)
#define WIN32_LEAN_AND_MEAN
#include <windows.h>

typedef HANDLE(WINAPI *load_image)(HINSTANCE, LPCWSTR, UINT, int, int, UINT);
typedef LRESULT(WINAPI *send_message)(HWND, UINT, WPARAM, LPARAM);
typedef int(WINAPI *get_metric)(int);

int32_t ceeui_window_icon(uint64_t first, uint64_t second) {
    (void)second;
    /* Loaded by name, so that no program has to link it for this. It stays loaded. */
    HMODULE user = LoadLibraryW(L"user32.dll");
    if (first == 0 || user == NULL) return 0;
    load_image load = (load_image)(void *)GetProcAddress(user, "LoadImageW");
    send_message send = (send_message)(void *)GetProcAddress(user, "SendMessageW");
    get_metric metric = (get_metric)(void *)GetProcAddress(user, "GetSystemMetrics");
    if (load == NULL || send == NULL || metric == NULL) return 0;
    HINSTANCE program = GetModuleHandleW(NULL);
    HANDLE large = load(program, MAKEINTRESOURCEW(1), IMAGE_ICON, metric(SM_CXICON), metric(SM_CYICON), LR_SHARED);
    HANDLE small_one =
        load(program, MAKEINTRESOURCEW(1), IMAGE_ICON, metric(SM_CXSMICON), metric(SM_CYSMICON), LR_SHARED);
    if (large == NULL || small_one == NULL) return 0;
    (void)send((HWND)(uintptr_t)first, WM_SETICON, ICON_BIG, (LPARAM)large);
    (void)send((HWND)(uintptr_t)first, WM_SETICON, ICON_SMALL, (LPARAM)small_one);
    return 1;
}

#elif defined(__linux__) && !defined(__ANDROID__)
#include <dlfcn.h>
#include <stdio.h>
#include <string.h>

/* Xlib's XClassHint. */
struct class_hint {
    char *name;
    char *class_name;
};

int32_t ceeui_window_icon(uint64_t first, uint64_t second) {
    /* The window has it open already. */
    void *x11 = dlopen("libX11.so.6", RTLD_LAZY);
    if (first == 0 || x11 == NULL) return 0;
    int (*set)(void *, unsigned long, struct class_hint *) = NULL;
    int (*flush)(void *) = NULL;
    *(void **)&set = dlsym(x11, "XSetClassHint");
    *(void **)&flush = dlsym(x11, "XFlush");
    char name[64] = {0};
    FILE *comm = fopen("/proc/self/comm", "r");
    if (comm != NULL) {
        if (fgets(name, sizeof name, comm) == NULL) name[0] = '\0';
        name[strcspn(name, "\n")] = '\0';
        (void)fclose(comm);
    }
    int32_t done = 0;
    if (set != NULL && flush != NULL && name[0] != '\0') {
        struct class_hint hint = {name, name};
        (void)set((void *)(uintptr_t)first, (unsigned long)second, &hint);
        (void)flush((void *)(uintptr_t)first);
        done = 1;
    }
    (void)dlclose(x11);
    return done;
}

#else
int32_t ceeui_window_icon(uint64_t first, uint64_t second) {
    (void)first;
    (void)second;
    return 0;
}
#endif
