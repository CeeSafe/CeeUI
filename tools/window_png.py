#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Runs a program with a window, without a screen, and writes the last frame it drew as a PNG: how an agent, or CI, sees
an app. The window is CeeSafe's scripted one (CEESAFE_WINDOW_SCRIPT), so nothing opens on the desktop.

    python3 tools/window_png.py out/tasks tasks.png
    python3 tools/window_png.py --size 390x844 --step click:200,90 --step type:Milk --step key:enter out/tasks tasks.png

The steps are given in order, each once the one before has been drawn: click:X,Y, type:TEXT, key:NAME (tab, enter, escape,
backspace, left, a letter, ...), move:X,Y, wheel:DX,DY for what is under the pointer (move there first), down:0,X,Y and
up:0,X,Y, and the rest of CeeSafe's scripted window (its type-system.md, "Script grammar"). Places are in points from the
window's top left.
"""
import argparse
import os
import struct
import subprocess
import sys
import tempfile
import time
import zlib


def png(width, height, rgba):
    """RGBA rows as a PNG file's bytes."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    row = width * 4
    rows = b"".join(b"\0" + rgba[y * row:(y + 1) * row] for y in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def watch(app, dump, seconds):
    """Waits until the program has drawn nothing new for a second, or for `seconds`: its exit code if it quit, or None."""
    end = time.monotonic() + seconds
    drawn = None  # when the last frame was written, and when that was seen
    while time.monotonic() < end:
        try:
            return app.wait(timeout=0.1)
        except subprocess.TimeoutExpired:
            pass
        if os.path.exists(dump):
            written = os.stat(dump).st_mtime_ns
            if drawn is None or drawn[0] != written:
                drawn = (written, time.monotonic())
            elif time.monotonic() - drawn[1] > 1:
                break
    return None


def whole(dump):
    """The frame in `dump` as (width, height, pixels), or None when the program is still writing it."""
    try:
        with open(dump, "rb") as f:
            head = f.readline().split()
            pixels = f.read()
        w, h = int(head[1]), int(head[2])
    except (OSError, IndexError, ValueError):
        return None
    return (w, h, pixels) if len(pixels) == w * h * 4 else None


def main():
    parser = argparse.ArgumentParser(description="Writes the last frame a program draws as a PNG, without a screen.")
    parser.add_argument("--size", default="720x560", help="the window's size in points, WxH (720x560)")
    parser.add_argument("--scale", type=float, default=2, help="pixels a point (2)")
    parser.add_argument("--step", action="append", default=[], metavar="WHAT",
                        help="input, as click:X,Y, type:TEXT or key:NAME; give it again for the next step")
    parser.add_argument("--seconds", type=float, default=10, help="the longest it runs (10); it ends once nothing moves")
    parser.add_argument("program")
    parser.add_argument("png")
    options = parser.parse_args()
    if not os.path.isfile(options.program):
        parser.error("no program at %s: build it first (ceesafec build)" % options.program)
    width, height = options.size.lower().split("x")
    script = "0:resize:%s,%s;0:scale:%.6g" % (width, height, options.scale)
    # A step comes with a frame, the first once the window has settled and each two after the one before, since a click
    # goes up on the frame after it went down. An app at rest draws no frames, so the steps would never come: a scale a
    # hair off on every other frame has it draw each of them, and the last has the scale asked for.
    last = 2 * len(options.step) + 3
    for frame in range(1, last + 1):
        script += ";%d:scale:%.6g" % (frame, options.scale * (1.00005 if frame % 2 and frame < last else 1))
        if frame % 2 == 0 and frame // 2 <= len(options.step):
            step = options.step[frame // 2 - 1]
            if ";" in step:
                parser.error("a step cannot hold a ';', which ends one: %s" % step)
            script += ";%d:%s" % (frame, step)
    with tempfile.TemporaryDirectory() as work:
        script_path = os.path.join(work, "script")
        dump = os.path.join(work, "frame")
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(script)
        app = subprocess.Popen([os.path.abspath(options.program)],
                               env=dict(os.environ, CEESAFE_WINDOW_SCRIPT=script_path, CEESAFE_WINDOW_DUMP=dump))
        code = watch(app, dump, options.seconds)
        if code is not None:
            print("window_png: %s quit by itself, code %d" % (options.program, code), file=sys.stderr)
            if code != 0:
                return 1
        else:
            # A program that never rests (a caret blinks) may be writing a frame now: a whole one is read before it is ended.
            end = time.monotonic() + 5
            while (frame := whole(dump)) is None and os.path.exists(dump) and time.monotonic() < end:
                time.sleep(0.01)
            app.kill()
            app.wait()
        if not os.path.exists(dump):
            print("window_png: %s drew no frame in %g s" % (options.program, options.seconds), file=sys.stderr)
            return 1
        if code is not None:
            frame = whole(dump)
    if frame is None:
        print("window_png: the frame was cut short: run it again", file=sys.stderr)
        return 1
    w, h, pixels = frame
    with open(options.png, "wb") as f:
        f.write(png(w, h, pixels))
    print("window_png: %s, %d x %d pixels" % (options.png, w, h))
    return 0


if __name__ == "__main__":
    sys.exit(main())
