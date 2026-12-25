#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <shellapi.h>
#include <stdio.h>
static void one(const wchar_t *folder, const char *title, FILEOP_FLAGS flags) {
    wchar_t path[600] = {0};
    swprintf(path, 598, L"%ls\\trash try.txt", folder);
    FILE *f = _wfopen(path, L"w"); if (!f) { printf("no file in %ls\n", folder); return; }
    fputs("x", f); fclose(f);
    SHFILEOPSTRUCTW w = {0}; w.wFunc = FO_DELETE; w.pFrom = path; w.fFlags = flags;
    int code = SHFileOperationW(&w);
    printf("%-28s %ls: code %d (0x%x), aborted %d, still there %d\n", title, path, code, code, w.fAnyOperationsAborted,
           GetFileAttributesW(path) != INVALID_FILE_ATTRIBUTES);
    fflush(stdout);
    DeleteFileW(path);
}
static void bin(const wchar_t *root) {
    SHQUERYRBINFO q = {0}; q.cbSize = sizeof q;
    HRESULT r = SHQueryRecycleBinW(root, &q);
    printf("bin of %ls: 0x%lx, %lld items\n", root, (unsigned long)r, (long long)q.i64NumItems);
}
int main(void) {
    wchar_t temp[400], full[400]; GetTempPathW(400, temp); GetLongPathNameW(temp, full, 400);
    size_t n = wcslen(temp); if (n && temp[n-1] == L'\\') temp[n-1] = 0;
    n = wcslen(full); if (n && full[n-1] == L'\\') full[n-1] = 0;
    printf("temp %ls, long %ls\n", temp, full);
    FILEOP_FLAGS quiet = FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_NOERRORUI | FOF_SILENT;
    const wchar_t *folders[] = {temp, full, L"D:\\a", L"C:\\Users\\Public"};
    for (int i = 0; i < 4; i++) { one(folders[i], "with the warning", quiet | FOF_WANTNUKEWARNING); one(folders[i], "without it", quiet); }
    bin(L"C:\\"); bin(L"D:\\");
    for (int k = 0; k < 2; k++) {
        HKEY key; DWORD v = 99, s = sizeof v;
        if (RegOpenKeyExW(k ? HKEY_LOCAL_MACHINE : HKEY_CURRENT_USER, L"Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\Explorer", 0, KEY_READ, &key) == 0) { RegQueryValueExW(key, L"NoRecycleFiles", 0, 0, (BYTE *)&v, &s); }
        printf("NoRecycleFiles %d: %lu\n", k, v);
    }
    return 0;
}
