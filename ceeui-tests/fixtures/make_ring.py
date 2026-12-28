#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Writes fonts/ring.ttf for font_styles_test.cee: make_morx.py's plain font, whose A and B are a square with a square
hole, 100 to 800 and 300 to 600 units across, 0 to 700 and 200 to 500 high. A's contours go as TrueType's do, B's the
other way round, as PostScript's. Only the standard library.

    python3 make_ring.py fonts
"""
import os
import struct
import sys

import make_colr
import make_morx

OUTER = [(100, 0), (100, 700), (800, 700), (800, 0)]
HOLE = [(300, 200), (600, 200), (600, 500), (300, 500)]


def outline(contours):
    points = [p for contour in contours for p in contour]
    out = struct.pack(">hhhhh", len(contours), 100, 0, 800, 700)
    out += struct.pack(">HHH", 3, 7, 0) + bytes([1] * len(points))
    for axis in (0, 1):
        at = 0
        for point in points:
            out += struct.pack(">h", point[axis] - at)
            at = point[axis]
    return out


def font():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "plain.ttf"), "rb") as plain:
        tables = make_morx.tables_of(plain.read())
    count = struct.unpack_from(">H", tables[b"maxp"], 4)[0]
    rings = {make_colr.FIRST_LETTER: outline([OUTER, HOLE]),
             make_colr.FIRST_LETTER + 1: outline([OUTER[::-1], HOLE[::-1]])}
    glyf = b""
    loca = []
    for glyph in range(count):
        loca.append(len(glyf))
        glyf += rings.get(glyph, b"")
        glyf += b"\0" * (-len(glyf) % 4)
    loca.append(len(glyf))
    long = struct.unpack_from(">h", tables[b"head"], 50)[0]
    tables[b"glyf"] = glyf
    tables[b"loca"] = b"".join(struct.pack(">I", at) if long else struct.pack(">H", at // 2) for at in loca)
    return make_morx.built(tables)


if __name__ == "__main__":
    with open(os.path.join(sys.argv[1], "ring.ttf"), "wb") as out:
        out.write(font())
