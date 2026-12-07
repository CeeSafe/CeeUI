#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Writes fonts/var.ttf: a small variable TrueType font for variable_font_test.cee. Only the standard library: the
tables are written by hand.

Units per em 1000, ascent 800, descent -200. One axis, 'wght', 100 to 900, default 400; avar maps its normalized 0.5
to 0.75 (so weight 650 is 0.75 of the way to the heaviest). gvar has one tuple a glyph, peaking at the heaviest:

  'I' (glyph 1): the hexagon (100,0) (200,-100) (300,0) (300,700) (200,700) (100,700), advance 400. Its tuple names
      points 0, 2, 3 and 5 (x +0, +200, +200, +0) and the advance's phantom point (+200): points 1 and 4 have their
      deltas inferred (IUP), +100 each. At weight 900 the right edge is at 500, the notch's tip at 300, the advance 600.
  'J' (glyph 2): glyph 1 as a component at (500, 0), advance 900. Its tuple names all its points: the component
      moves +100, the advance phantom +300.

    python3 make_var.py fonts
"""
import os
import struct
import sys

HEXAGON = [(100, 0), (200, -100), (300, 0), (300, 700), (200, 700), (100, 700)]
NUM_GLYPHS = 3
ADVANCES = [500, 400, 900]


def f2(v):
    return struct.pack(">h", round(v * 16384))


def simple(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    out = struct.pack(">hhhhh", 1, min(xs), min(ys), max(xs), max(ys))
    out += struct.pack(">HH", len(pts) - 1, 0) + bytes([1] * len(pts))
    px = py = 0
    for x, _ in pts:
        out += struct.pack(">h", x - px)
        px = x
    for _, y in pts:
        out += struct.pack(">h", y - py)
        py = y
    return out


def composite():
    # ARG_1_AND_2_ARE_WORDS | ARGS_ARE_XY_VALUES, glyph 1 at (500, 0).
    return struct.pack(">hhhhh", -1, 600, -100, 800, 700) + struct.pack(">HHhh", 0x0003, 1, 500, 0)


def glyf_and_loca():
    glyf = bytearray()
    loca = []
    for g in range(NUM_GLYPHS):
        loca.append(len(glyf))
        if g == 1:
            glyf += simple(HEXAGON)
        elif g == 2:
            glyf += composite()
        while len(glyf) % 4:
            glyf += b"\0"
    loca.append(len(glyf))
    return bytes(glyf), b"".join(struct.pack(">I", o) for o in loca)


def cmap():
    # 'I' (0x49) and 'J' (0x4A) to glyphs 1 and 2.
    first, last = 0x49, 0x4A
    delta = (1 - first) & 0xFFFF
    seg = 2
    sub = struct.pack(">HHHHHHH", 4, 16 + 8 * seg, 0, seg * 2, 4, 1, 0)
    sub += struct.pack(">HH", last, 0xFFFF) + b"\0\0" + struct.pack(">HH", first, 0xFFFF)
    sub += struct.pack(">HH", delta, 1) + struct.pack(">HH", 0, 0)
    return struct.pack(">HHHHI", 0, 1, 3, 1, 12) + sub


def fvar():
    axis = b"wght" + struct.pack(">iiiHH", 100 << 16, 400 << 16, 900 << 16, 0, 256)
    return struct.pack(">HHHHHHHH", 1, 0, 16, 2, 1, 20, 0, 8) + axis


def avar():
    pairs = [(-1.0, -1.0), (0.0, 0.0), (0.5, 0.75), (1.0, 1.0)]
    return struct.pack(">HHHH", 1, 0, 0, 1) + struct.pack(">H", len(pairs)) + b"".join(f2(a) + f2(b) for a, b in pairs)


def words(values):
    return bytes([0x40 | (len(values) - 1)]) + b"".join(struct.pack(">h", v) for v in values)


def zeros(n):
    return bytes([0x80 | (n - 1)])


def variation(points, dx):
    """One tuple peaking at wght 1.0 with private point numbers (None: all points)."""
    if points is None:
        packed = b"\0"
    else:
        steps = [points[0]] + [b - a for a, b in zip(points, points[1:])]
        packed = bytes([len(points), len(points) - 1]) + bytes(steps)
    data = packed + words(dx) + zeros(len(dx))
    header = struct.pack(">HH", len(data), 0x8000 | 0x2000) + f2(1.0)
    out = struct.pack(">HH", 1, 4 + len(header)) + header + data
    return out + b"\0" * (len(out) % 2)


def gvar():
    datas = [b"", variation([0, 2, 3, 5, 7], [0, 200, 200, 0, 200]), variation(None, [100, 0, 300, 0, 0])]
    offsets = [0]
    for d in datas:
        offsets.append(offsets[-1] + len(d))
    header_size = 20 + 2 * (NUM_GLYPHS + 1)
    head = struct.pack(">HHHHIHHI", 1, 0, 1, 0, header_size, NUM_GLYPHS, 0, header_size)
    return head + b"".join(struct.pack(">H", o // 2) for o in offsets) + b"".join(datas)


def font():
    glyf, loca = glyf_and_loca()
    tables = {
        b"head": struct.pack(">IIIIHHQQhhhhHHhhh", 0x00010000, 0x00010000, 0, 0x5F0F3CF5, 0, 1000, 0, 0,
                             100, -100, 1100, 800, 0, 8, 2, 1, 0),
        b"hhea": struct.pack(">IhhhHhhhhhh4hhH", 0x00010000, 800, -200, 0, 1200, 0, 0, 1100, 1, 0, 0,
                             0, 0, 0, 0, 0, NUM_GLYPHS),
        b"maxp": struct.pack(">IH13H", 0x00010000, NUM_GLYPHS, 6, 1, 6, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1),
        b"hmtx": b"".join(struct.pack(">Hh", a, 0) for a in ADVANCES),
        b"cmap": cmap(),
        b"loca": loca,
        b"glyf": glyf,
        b"post": struct.pack(">IIhhIIIII", 0x00030000, 0, 0, 0, 0, 0, 0, 0, 0),
        b"fvar": fvar(),
        b"avar": avar(),
        b"gvar": gvar(),
    }
    tags = sorted(tables)
    n = len(tags)
    shift = 1
    while shift * 2 <= n:
        shift *= 2
    out = struct.pack(">IHHHH", 0x00010000, n, shift * 16, shift.bit_length() - 1, n * 16 - shift * 16)
    at = 12 + 16 * n
    body = b""
    for tag in tags:
        data = tables[tag]
        out += struct.pack(">4sIII", tag, 0, at + len(body), len(data))
        body += data + b"\0" * (-len(data) % 4)
    return out + body


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else "fonts"
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "var.ttf"), "wb") as f:
        f.write(font())
