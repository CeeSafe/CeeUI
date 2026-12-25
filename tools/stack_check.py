#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Checks how much stack views take as they nest: a view in a view in a view is as many calls deep, and a thread's stack
can be 512 KiB. Writes a small program of nested views as C, which is not run, and reads the size of each function's
frame from the C compiler (-fstack-usage).

    python3 tools/stack_check.py [--show N]     # --show: also the N largest frames

It needs clang or gcc as `cc`. The budgets are for a 64-bit ARM Mac, where CI runs it.
"""
import argparse
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SOURCE = """import ceeui;

@outOfLine fn mark(count: borrow mut u32) {
    count += 1;
}

@builder fn wide(ui: borrow mut Ui) {
    VStack {
        HStack { Text("1"); }
        HStack { Text("2"); }
        HStack { Text("3"); }
        HStack { Text("4"); }
        HStack { Text("5"); }
        HStack { Text("6"); }.padding(4.0);
        HStack { Text("7"); }.leading();
        HStack { Text("8"); }
        HStack { Text("9"); }
    }
}

@builder fn nested(ui: borrow mut Ui, count: borrow mut u32, name: borrow mut FieldText) {
    VStack {
        Text("one");
        VStack {
            Text("two");
            VStack {
                Text("three");
                Button("Press") { mark(mut count); }
                TextField("Name", mut name);
                mark(mut count);
            }
        }
    }
}

fn main() {
    var storage = [0u8; 65536];
    let memory = FixedBufferAllocator.over(mut storage);
    var ui = Ui.create(memory, UiCapacity.of(64));
    var count: u32 = 0;
    var name = FieldText.empty();
    nested(mut ui, mut count, mut name);
    wide(mut ui);
}
"""

# A function's frame, by the end of its name in the C, and the most it may take in bytes. These are on the stack while what
# is in a view is drawn, or while an app's action runs. Compilers differ: _drawHeld is 736 with clang 21, and 1,136 with the
# older one on CI's macOS 15.
BUDGETS = {"5Stack_draw": 2560, "5Stack_drawIn": 512, "_drawHeld": 1536, "10ButtonView_draw": 1024, "13TextFieldView_draw": 1024}
# A level of nesting: Stack.draw and drawIn, and the block that makes the next stack.
LEVEL = 5120
# A block with nine stacks beside each other: they are to share their place.
WIDE = 5120


def main():
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options.add_argument("--show", type=int, default=0, metavar="N")
    show = options.parse_args().show
    with tempfile.TemporaryDirectory() as work:
        os.mkdir(os.path.join(work, "src"))
        with open(os.path.join(work, "ceesafe.toml"), "w", encoding="utf-8") as f:
            f.write('[package]\nname = "nest"\nversion = "0.1.0"\nkind = "executable"\nceesafec = ">=0.95.114"\n'
                    'out-of-memory = "panic"\n\n'
                    '[dependencies]\nceeui = { path = "%s" }\n' % os.path.join(ROOT, "ceeui"))
        with open(os.path.join(work, "src", "main.cee"), "w", encoding="utf-8") as f:
            f.write(SOURCE)
        for command, where in ((["ceesafec", "fetch"], work), (["ceesafec", "build", "--emit", "c", "-o", "c"], work),
                               ("cc -O2 -std=c11 -I . -w -fstack-usage -c main.c -o main.o".split(), os.path.join(work, "c"))):
            done = subprocess.run(command, cwd=where, capture_output=True, text=True)
            if done.returncode != 0:
                sys.exit("stack_check: %s failed:\n%s%s" % (" ".join(command), done.stdout, done.stderr))
        frames = {}
        with open(os.path.join(work, "c", "main.su"), encoding="utf-8") as f:
            for line in f:
                name, size = line.split("\t")[:2]
                frames[name.split(":")[-1]] = int(size)
    for name, size in sorted(frames.items(), key=lambda x: -x[1])[:show]:
        print("%7d %s" % (size, name))
    problems = 0
    for end, most in BUDGETS.items():
        found = [size for name, size in frames.items() if name.endswith(end)]
        if not found or max(found) > most:
            problems += 1
            print("stack_check: %s takes %s bytes, more than %d" % (end, max(found) if found else "(not found)", most))
    draw = sum(size for name, size in frames.items() if name.endswith(("5Stack_draw", "5Stack_drawIn")))
    blocks = [size for name, size in frames.items() if name.startswith("ceeCB_") and "nested" in name]
    level = draw + max(blocks or [LEVEL])
    if level > LEVEL:
        problems += 1
        print("stack_check: a level of nesting takes %d bytes, more than %d" % (level, LEVEL))
    wide = max([size for name, size in frames.items() if name.startswith("ceeCB_") and "wide" in name] or [WIDE + 1])
    if wide > WIDE:
        problems += 1
        print("stack_check: a block of nine stacks takes %d bytes, more than %d" % (wide, WIDE))
    if problems:
        return 1
    print("stack_check: a level of nested views takes %d bytes of stack, a block of nine stacks %d" % (level, wide))
    return 0


if __name__ == "__main__":
    sys.exit(main())
