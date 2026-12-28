#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Checks what runApp (ceeui-desktop) calls, and in which order: builds ceeui-tests/run-app and runs it in CeeSafe's scripted
window, without a screen.

    python3 tools/run_app_check.py
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(ROOT, "ceeui-tests", "run-app")

# An app at rest draws no frames, so the script changes the scale by a hair on every other one (tools/window_png.py).
SCRIPT = ("0:scale:2;1:scale:2.0001;2:scale:2;2:app:background;3:scale:2.0001;3:app:foreground;4:scale:2;4:click:30,15;"
          "5:scale:2.0001;5:key:escape;6:scale:2;6:key:f2;7:scale:2.0001;8:scale:2;9:scale:2.0001;9:app:memory;10:scale:2;11:close")
EXPECTED = ["start, with room for a picture", "update", "frame, light", "frame, text has a width", "after, drawn",
            "event, background", "event, foreground", "frame, pressed", "after, asked",
            "takesKey, Escape", "frame, has F2", "event, memory", "stop"]


def run(script, **more):
    with tempfile.TemporaryDirectory() as work:
        path = os.path.join(work, "script")
        with open(path, "w", encoding="utf-8") as f:
            f.write(script)
        program = os.path.join(APP, "out", "run_app" + (".exe" if os.name == "nt" else ""))
        return subprocess.run([program], env=dict(os.environ, CEESAFE_WINDOW_SCRIPT=path, **more), capture_output=True,
                              text=True, timeout=60)


def main():
    built = subprocess.run(["ceesafec", "build"], cwd=APP, capture_output=True, text=True)
    if built.returncode != 0:
        sys.exit("run_app_check: it does not build:\n" + built.stdout + built.stderr)
    failed = False
    done = run(SCRIPT)
    if done.returncode != 0 or done.stdout.splitlines() != EXPECTED:
        failed = True
        print("run_app_check: code %d, and these calls:\n%s\nnot these:\n%s\n%s" % (
            done.returncode, done.stdout, "\n".join(EXPECTED), done.stderr))
    # A frame that does not fit: the app is stopped, the reason said, and the code is 1.
    small = run(SCRIPT, FEW_ELEMENTS="1")
    if small.returncode != 1 or "run-app: " not in small.stderr or small.stdout.splitlines()[-1:] != ["stop"]:
        failed = True
        print("run_app_check: too few elements gave code %d\n%s\n%s" % (small.returncode, small.stdout, small.stderr))
    # On Linux a desktop's look comes from a program, which this one stands in for: 1 is dark, 2 light.
    if sys.platform == "linux":
        for number, theme in (("1", "dark"), ("2", "light")):
            with tempfile.TemporaryDirectory() as desk:
                portal = os.path.join(desk, "gdbus")
                with open(portal, "w", encoding="utf-8") as f:
                    f.write("#!/bin/sh\necho '(<<uint32 %s>>,)'\n" % number)
                os.chmod(portal, 0o755)
                follows = run(SCRIPT, FOLLOWS="1", PATH=desk + os.pathsep + os.environ["PATH"])
            if "update, now " + theme not in follows.stdout or "frame, " + theme not in follows.stdout:
                failed = True
                print("run_app_check: a %s desktop gave\n%s\n%s" % (theme, follows.stdout, follows.stderr))
    if failed:
        return 1
    print("run_app_check: %d calls in order, and a frame that does not fit is reported" % len(EXPECTED))
    return 0


if __name__ == "__main__":
    sys.exit(main())
