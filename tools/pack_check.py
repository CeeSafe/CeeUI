#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Makes an app from ceeui-pack's template, packs it for the desktop this runs on, and looks at what came out: the files,
the names and versions, and each icon's pixels, read with the system's own tools where it has them.

usage: python3 tools/pack_check.py      after `ceesafec build` in ceeui-pack; on Windows and Linux, and on a Mac
"""
import ctypes
import os
import plistlib
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
import time
import zipfile
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WINDOWS = sys.platform == "win32"
PACK = os.path.join(ROOT, "ceeui-pack", "out", "ceeui_pack" + (".exe" if WINDOWS else ""))
NAME = "Pack Täst"
# On Linux so long that a path in the archives is past the 100 bytes tar has for it.
ID = "io.example." + ("long" * 30 + "." if sys.platform == "linux" else "") + "packed"
RED, GREEN = (200, 30, 20, 255), (20, 160, 60, 255)


def fail(what):
    sys.exit(f"pack_check: {what}")


def expect(is_true, what):
    if not is_true:
        fail(what)


def icon_png(side):
    """A picture with a red upper half, a green lower one, and a corner of a quarter's side that is seen through."""
    rows = b"".join(b"\0" + b"".join(bytes((0, 0, 0, 0) if x < side // 4 and y < side // 4 else RED if y < side // 2 else GREEN)
                                    for x in range(side)) for y in range(side))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", side, side, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def png_pixels(png):
    """The side of a PNG that ceeui-pack wrote (8 bits, RGBA, no filters), and its rows."""
    expect(png[:8] == b"\x89PNG\r\n\x1a\n", "an icon is no PNG")
    at, data, side = 8, b"", 0
    while at < len(png):
        size, kind = struct.unpack(">I4s", png[at:at + 8])
        body = png[at + 8:at + 8 + size]
        expect(struct.unpack(">I", png[at + 8 + size:at + 12 + size])[0] == zlib.crc32(kind + body), "a PNG's checksum is wrong")
        if kind == b"IHDR":
            side = struct.unpack(">I", body[:4])[0]
        if kind == b"IDAT":
            data += body
        at += 12 + size
    raw = zlib.decompress(data)
    return side, [raw[y * (side * 4 + 1) + 1:(y + 1) * (side * 4 + 1)] for y in range(side)]


def check_picture(rows, side, what):
    def at(x, y):
        return tuple(rows[y][x * 4:x * 4 + 4])
    expect(at(1, 1)[3] == 0, f"{what}: the corner is not seen through")
    expect(at(side - 2, 1) == RED, f"{what}: the upper half is {at(side - 2, 1)}")
    expect(at(side - 2, side - 2) == GREEN, f"{what}: the lower half is {at(side - 2, side - 2)}")


def run(*command, cwd=None):
    done = subprocess.run(command, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode != 0:
        fail(f"{' '.join(command)}\n{done.stdout}{done.stderr}")
    return done.stdout


def linux(app):
    out = os.path.join(app, "out", "pack")
    machine = {"x86_64": ("x86_64", "amd64"), "aarch64": ("arm64", "arm64")}[os.uname().machine]
    archive = tarfile.open(os.path.join(out, f"packed_app-1.2.0-beta-linux-{machine[0]}.tar.gz"))
    base = "packed_app-1.2.0-beta/"
    menu = archive.extractfile(base + f"share/applications/{ID}.desktop").read().decode()
    for line in (f"Name={NAME}", "Comment=A list of tasks", "Exec=packed_app", f"Icon={ID}", "StartupWMClass=packed_app"):
        expect(line in menu.split("\n"), f"the menu entry has no {line}:\n{menu}")
    expect(archive.getmember(base + "bin/packed_app").mode == 0o755, "the program may not be run")
    for side in (16, 24, 32, 48, 64, 128, 256, 512):
        png = archive.extractfile(f"{base}share/icons/hicolor/{side}x{side}/apps/{ID}.png").read()
        found, rows = png_pixels(png)
        expect(found == side, f"the icon of {side} has {found}")
        check_picture(rows, side, f"the icon of {side}")
    expect(archive.extractfile(base + "share/doc/packed-app/copyright").read() == b"Do as you like.\n", "the licence is not there")
    deb = os.path.join(out, f"packed-app_1.2.0~beta_{machine[1]}.deb")
    if shutil.which("dpkg-deb"):
        for field, wanted in (("Package", "packed-app"), ("Version", "1.2.0~beta"), ("Architecture", machine[1]),
                              ("Maintainer", "A B <ab@example.org>"), ("Description", "A list of tasks")):
            found = run("dpkg-deb", "-f", deb, field).strip()
            expect(found == wanted, f"the .deb's {field} is {found}")
        needs = run("dpkg-deb", "-f", deb, "Depends")
        expect("libc6 (>= 2." in needs and needs.strip().endswith("libsomething1"), f"the .deb depends on {needs}")
        root = os.path.join(app, "root")
        run("dpkg-deb", "-x", deb, root)
        entry = os.path.join(root, f"usr/share/applications/{ID}.desktop")
        if shutil.which("desktop-file-validate"):
            run("desktop-file-validate", entry)
        program = os.path.join(root, "usr/bin/packed_app")
    else:
        archive.extractall(os.path.join(app, "root"))
        program = os.path.join(app, "root", base, "bin/packed_app")
    return program


def windows(app):
    out = os.path.join(app, "out", "pack")
    found = [f for f in os.listdir(out) if f.startswith("packed_app-1.2.0-beta-windows-") and f.endswith(".zip")]
    expect(len(found) == 1, f"no archive in {os.listdir(out)}")
    with zipfile.ZipFile(os.path.join(out, found[0])) as archive:
        expect(archive.testzip() is None, "the zip is damaged")
        expect(archive.namelist() == [f"{NAME}/{NAME}.exe", f"{NAME}/LICENSE.txt"], f"the zip has {archive.namelist()}")
        archive.extractall(os.path.join(app, "root"))
    program = os.path.join(app, "root", NAME, NAME + ".exe")
    if not WINDOWS:
        return None
    from ctypes import wintypes
    kernel, user, gdi, version = (ctypes.WinDLL(n, use_last_error=True) for n in ("kernel32", "user32", "gdi32", "version"))
    kernel.LoadLibraryExW.restype = ctypes.c_void_p
    module = kernel.LoadLibraryExW(program, None, 0x22)
    expect(module, "Windows does not read the program")

    class IconInfo(ctypes.Structure):
        _fields_ = [("icon", wintypes.BOOL), ("x", wintypes.DWORD), ("y", wintypes.DWORD), ("mask", ctypes.c_void_p), ("color", ctypes.c_void_p)]

    user.LoadImageW.restype = ctypes.c_void_p
    user.LoadImageW.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT, ctypes.c_int, ctypes.c_int, wintypes.UINT]
    user.GetIconInfo.argtypes = [ctypes.c_void_p, ctypes.POINTER(IconInfo)]
    gdi.GetBitmapBits.argtypes = [ctypes.c_void_p, wintypes.LONG, ctypes.c_void_p]
    for side in (16, 24, 32, 48, 64, 128, 256):
        icon = user.LoadImageW(module, 1, 1, side, side, 0)
        info = IconInfo()
        expect(icon and user.GetIconInfo(icon, ctypes.byref(info)), f"Windows finds no icon of {side}")
        bits = ctypes.create_string_buffer(side * side * 4)
        expect(gdi.GetBitmapBits(info.color, len(bits), bits) == len(bits), f"the icon of {side} has another size")
        raw = bits.raw
        rows = [b"".join(bytes((raw[k + 2], raw[k + 1], raw[k], raw[k + 3])) for k in range(y * side * 4, (y + 1) * side * 4, 4))
                for y in range(side)]
        check_picture(rows, side, f"the icon of {side}")
    size = version.GetFileVersionInfoSizeW(program, None)
    expect(size > 0, "Windows finds no version")
    data = ctypes.create_string_buffer(size)
    version.GetFileVersionInfoW(program, 0, size, data)
    for key, wanted in (("FileDescription", NAME), ("ProductVersion", "1.2.0-beta"), ("OriginalFilename", NAME + ".exe")):
        value, length = ctypes.c_wchar_p(), wintypes.UINT()
        expect(version.VerQueryValueW(data, f"\\StringFileInfo\\040904b0\\{key}", ctypes.byref(value), ctypes.byref(length)), f"no {key}")
        expect(value.value == wanted, f"{key} is {value.value}")
    check_window_icon(program, user, wintypes)
    return program


def check_window_icon(program, user, wintypes):
    """The program's window has the icon, not the system's plain one."""
    user.SendMessageW.restype = ctypes.c_void_p
    user.SendMessageW.argtypes = [ctypes.c_void_p, wintypes.UINT, ctypes.c_void_p, ctypes.c_void_p]
    started = subprocess.Popen([program])
    icons = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, ctypes.c_void_p, ctypes.c_void_p)
    def look(window, _):
        owner = wintypes.DWORD()
        user.GetWindowThreadProcessId(ctypes.c_void_p(window), ctypes.byref(owner))
        if owner.value == started.pid and user.IsWindowVisible(ctypes.c_void_p(window)):
            icons.append(bool(user.SendMessageW(window, 0x7F, 1, 0) and user.SendMessageW(window, 0x7F, 0, 0)))  # WM_GETICON
        return True

    for _ in range(40):
        time.sleep(0.25)
        icons.clear()
        user.EnumWindows(look, 0)
        if any(icons):
            break
    started.kill()
    started.wait()
    expect(any(icons), f"the window has no icon of its own ({len(icons)} windows)")


def mac(app):
    bundle = os.path.join(app, "out", "pack", NAME + ".app")
    with open(os.path.join(bundle, "Contents/Info.plist"), "rb") as f:
        plist = plistlib.load(f)
    expect(plist.get("CFBundleIconFile") == "AppIcon", "the Info.plist names no icon")
    run("codesign", "--verify", "--strict", bundle)
    icons = os.path.join(app, "made.iconset")
    run("iconutil", "-c", "iconset", os.path.join(bundle, "Contents/Resources/AppIcon.icns"), "-o", icons)
    expect("icon_512x512@2x.png" in os.listdir(icons) and "icon_16x16@2x.png" in os.listdir(icons), f"the icon has {os.listdir(icons)}")
    return os.path.join(bundle, "Contents/MacOS/packed_app")


def main():
    if not os.path.exists(PACK):
        fail("ceeui-pack is not built: (cd ceeui-pack && ceesafec build)")
    target = "windows" if WINDOWS else "macos" if sys.platform == "darwin" else "linux"
    # A Mac's own Python is 3.9, which has no `ignore_cleanup_errors`; only Windows needs it.
    with tempfile.TemporaryDirectory(**({"ignore_cleanup_errors": True} if WINDOWS else {})) as temporary:
        run(PACK, "new", "packed_app", "--ceeui", ROOT, cwd=temporary)
        app = os.path.join(temporary, "packed_app")
        with open(os.path.join(app, "icon.png"), "wb") as f:
            f.write(icon_png(1024))
        with open(os.path.join(app, "small.png"), "wb") as f:
            f.write(icon_png(64))
        with open(os.path.join(app, "LICENSE"), "wb") as f:
            f.write(b"Do as you like.\n")
        run("ceesafec", "fetch", cwd=app)
        refused = subprocess.run([PACK, target, "--icon", "small.png"], cwd=app, capture_output=True, text=True)
        expect(refused.returncode != 0 and "--icon is a square PNG" in refused.stderr, "a small icon was taken")
        # An earlier package's place is a link: it goes, and what it leads to stays.
        kept, stage = os.path.join(temporary, "kept"), os.path.join(app, "out", "pack", target)
        if target == "macos":
            stage = os.path.join(app, "out", "pack", NAME + ".app", "Contents", "MacOS")
        os.makedirs(kept)
        os.makedirs(os.path.dirname(stage), exist_ok=True)
        with open(os.path.join(kept, "file"), "wb") as f:
            f.write(b"kept")
        if WINDOWS:
            run("cmd", "/c", "mklink", "/J", stage, kept)
        else:
            os.symlink(kept, stage)
        run(PACK, target, "--name", NAME, "--id", ID, "--version", "1.2.0-beta", "--icon", "icon.png",
            "--description", "A list of tasks", "--maintainer", "A B <ab@example.org>", "--depends", "libsomething1", cwd=app)
        expect(os.listdir(kept) == ["file"], f"what a link leads to is changed: {os.listdir(kept)}")
        program = {"linux": linux, "windows": windows, "macos": mac}[target](app)
        # The packed program draws a frame, in a scripted window: no screen is needed.
        picture = os.path.join(temporary, "packed.png")
        run(sys.executable, os.path.join(ROOT, "tools", "window_png.py"), program, picture)
        expect(os.path.getsize(picture) > 1000, "the packed program drew nothing")
        if target == "macos":
            run(PACK, target, "--name", NAME, cwd=app)
            left = os.path.join(app, "out", "pack", NAME + ".app", "Contents", "Resources", "AppIcon.icns")
            expect(not os.path.exists(left), "an app packed without an icon keeps the one before")
    print(f"pack_check: {target}: right")


main()
