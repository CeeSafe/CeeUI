#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Starts a program with a window and fails when it quits by itself within a few seconds. A build says nothing about
starting: 0.2.0's new apps built, and quit at once.

    python3 tools/stays_open.py [--seconds N] PROGRAM [ARGUMENT ...]

On Linux without a desktop: xvfb-run -a python3 tools/stays_open.py PROGRAM
"""
import argparse
import os
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description="Fails when a program quits by itself.")
    parser.add_argument("--seconds", type=float, default=5)
    parser.add_argument("program")
    parser.add_argument("arguments", nargs=argparse.REMAINDER)
    options = parser.parse_args()
    # What it prints goes straight to this script's output, so a program that quits has said why.
    app = subprocess.Popen([os.path.abspath(options.program)] + options.arguments)
    try:
        code = app.wait(timeout=options.seconds)
    except subprocess.TimeoutExpired:
        app.kill()
        app.wait()
        print("stays_open: %s: open after %g s" % (options.program, options.seconds))
        return 0
    print("stays_open: %s quit by itself, code %d" % (options.program, code), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
