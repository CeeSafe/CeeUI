/* SPDX-License-Identifier: MIT
 *
 * Puts a file or folder into the trash of macOS or the Recycle Bin of Windows, as the Finder and the Explorer do.
 *
 * ceeui_trash: `path` is a whole path in UTF-8 that ends with a 0. It is read during the call only, and nothing is kept.
 * Any thread may call it. It gives 1 when what has that name is in the trash now, 2 when nothing has that name, 0 when all
 * is as it was, as the system refused or lacks what it needs, and -1 on other systems.
 */
#if defined(__APPLE__)
#define _DARWIN_C_SOURCE
#endif

#include <stddef.h>
#include <stdint.h>

int32_t ceeui_trash(const char *path);

#if defined(__APPLE__)
#include <TargetConditionals.h>
#endif

#if defined(__APPLE__) && TARGET_OS_OSX
#include <dlfcn.h>
#include <errno.h>
#include <sys/stat.h>

typedef void *object;
typedef void *selector;

int32_t ceeui_trash(const char *path) {
    struct stat status;
    if (path != NULL && lstat(path, &status) != 0 && (errno == ENOENT || errno == ENOTDIR)) return 2;
    /* The window's code loads AppKit the same way, so that no framework is linked. */
    if (dlopen("/System/Library/Frameworks/Foundation.framework/Foundation", RTLD_LAZY) == NULL) return 0;
    object (*named)(const char *) = (object (*)(const char *))dlsym(RTLD_DEFAULT, "objc_getClass");
    selector (*known)(const char *) = (selector (*)(const char *))dlsym(RTLD_DEFAULT, "sel_registerName");
    void *send = dlsym(RTLD_DEFAULT, "objc_msgSend");
    if (path == NULL || named == NULL || known == NULL || send == NULL) return 0;
    object pools = named("NSAutoreleasePool"), texts = named("NSString"), places = named("NSURL");
    object managers = named("NSFileManager");
    if (pools == NULL || texts == NULL || places == NULL || managers == NULL) return 0;

    object (*plain)(object, selector) = (object (*)(object, selector))send;
    object (*with_text)(object, selector, const char *) = (object (*)(object, selector, const char *))send;
    object (*with)(object, selector, object) = (object (*)(object, selector, object))send;
    /* The two pointers would tell where it went, and why it did not. */
    signed char (*trash)(object, selector, object, object *, object *) =
        (signed char (*)(object, selector, object, object *, object *))send;

    object pool = plain(pools, known("new"));
    int32_t done = 0;
    object text = with_text(texts, known("stringWithUTF8String:"), path);
    /* It raises for no text, so this has to be asked first. */
    object place = text == NULL ? NULL : with(places, known("fileURLWithPath:"), text);
    object manager = plain(managers, known("defaultManager"));
    if (place != NULL && manager != NULL) {
        done = trash(manager, known("trashItemAtURL:resultingItemURL:error:"), place, NULL, NULL) ? 1 : 0;
    }
    (void)plain(pool, known("drain"));
    return done;
}

#elif defined(_WIN32)
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <shellapi.h>
#include <stdlib.h>

typedef int(WINAPI *file_operation)(LPSHFILEOPSTRUCTW);

int32_t ceeui_trash(const char *path) {
    /* Loaded by name, so that no program has to link it for this. It stays loaded. */
    HMODULE shell = LoadLibraryW(L"shell32.dll");
    file_operation operate =
        shell != NULL ? (file_operation)(void *)GetProcAddress(shell, "SHFileOperationW") : NULL;
    if (path == NULL || operate == NULL) return 0;
    int length = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, path, -1, NULL, 0);
    if (length <= 1) return 0;
    /* It takes a list of names, which a second 0 ends. */
    wchar_t *names = calloc((size_t)length + 1, sizeof *names);
    if (names == NULL) return 0;
    int32_t done = 0;
    int plain = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, path, -1, names, length) == length;
    for (int i = 0; i < length; i += 1) {
        if (names[i] == L'/') names[i] = L'\\';
        /* It would take these as a pattern for many files. No file has them in its name. */
        if (names[i] == L'*' || names[i] == L'?') plain = 0;
    }
    if (plain && GetFileAttributesW(names) == INVALID_FILE_ATTRIBUTES) {
        DWORD why = GetLastError();
        done = why == ERROR_FILE_NOT_FOUND || why == ERROR_PATH_NOT_FOUND ? 2 : 0;
    } else if (plain) {
        SHFILEOPSTRUCTW what = {0};
        what.wFunc = FO_DELETE;
        what.pFrom = names;
        /* Windows asks the user before it deletes for good what the bin cannot hold, and shows nothing else. */
        what.fFlags = FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_WANTNUKEWARNING | FOF_NOERRORUI | FOF_SILENT;
        done = operate(&what) == 0 && !what.fAnyOperationsAborted ? 1 : 0;
    }
    free(names);
    return done;
}

#else
int32_t ceeui_trash(const char *path) {
    (void)path;
    return -1;
}
#endif
