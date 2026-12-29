#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Writes ceeui-images/src/webp_tables.cee, the tables of numbers that WebP is defined by, from the sources of libwebp
(BSD licence, see THIRD_PARTY_NOTICES.md). The written file is checked in.

    python3 tools/gen_webp_tables.py LIBWEBP

LIBWEBP holds tree_dec.c, quant_dec.c and vp8l_dec.c, which are in src/dec of https://github.com/webmproject/libwebp.
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def numbers(file, name, count):
    with open(os.path.join(sys.argv[1], file), encoding="utf-8") as f:
        text = re.sub(r"/\*.*?\*/|//[^\n]*", "", f.read(), flags=re.S)
    body = re.search(rf"\b{name}\s*(?:\[\w+(?: - 1)?\]\s*)+=\s*(\{{.*?\}});", text, re.S).group(1)
    found = [int(n, 0) for n in re.findall(r"0x[0-9a-f]+|\d+", body)]
    assert len(found) == count, f"{name} has {len(found)} numbers, not {count}"
    return found


# A place is written in one byte: so many rows up, and 8 less so many to the left.
near = [half for n in numbers("vp8l_dec.c", "kCodeToPlane", 120) for half in (n & 15, n >> 4)]
tables = [
    ("How far a step goes for each quality: of the first number of a block, and of the others.", "STEPS_FIRST", "i32",
     numbers("quant_dec.c", "kDcTable", 128)),
    ("See `STEPS_FIRST`.", "STEPS_REST", "i32", numbers("quant_dec.c", "kAcTable", 128)),
    ("How likely each turn is at first, by the sort of a block, the band of a number, what is around it, and the turn.",
     "CHANCES", "u8", numbers("tree_dec.c", "CoeffsProba0", 1056)),
    ("How likely each of those is to be told anew.", "RENEWALS", "u8",
     numbers("tree_dec.c", "CoeffsUpdateProba", 1056)),
    ("How likely each turn is on the way to the sort of a small block, by those above and to the left.", "SORT_CHANCES",
     "u8", numbers("tree_dec.c", "kBModesProba", 900)),
    ("The places that short distances stand for: 8 less so many to the left, and so many rows up.", "NEAR_PLACES", "u8",
     near),
]
with open(os.path.join(ROOT, "ceeui-images/src/webp_tables.cee"), "w", encoding="utf-8", newline="\n") as f:
    f.write("// SPDX-License-Identifier: BSD-3-Clause\n"
            "// Written by tools/gen_webp_tables.py from the sources of libwebp (THIRD_PARTY_NOTICES.md): do not edit.\n")
    for note, name, kind, all in tables:
        f.write(f"\n/// {note}\nstatic {name}: [{kind}; {len(all)}] = [\n")
        for i in range(0, len(all), 20):
            f.write("    " + ", ".join(map(str, all[i:i + 20])) + ",\n")
        f.write("];\n")
