#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Writes fonts/morx.ttf, fonts/ligature.ttf and fonts/plain.ttf for morx_test.cee: make_colr.py's
font (letters A to L are glyphs 4 to 15), with a space too, as glyph 3. morx.ttf also has a 'morx' table that substitutes E by A and F by B through a
lookup of format 8, and I by C through one of format 10; most of the font's glyphs are below the first of those
lookups, as Apple Color Emoji's space is. ligature.ttf has a 'morx' table that makes C of A and B beside each other,
and the Arabic letters U+0627 to U+0632 for A to L. plain.ttf has neither that table nor the colour ones. Only the standard
library.

    python3 make_morx.py fonts
"""
import os
import struct
import sys

import make_colr

SPACE = 3


def cmap(first=ord("A")):
    # Format 4, three segments: the space, the twelve letters, and the end.
    ends = [0x20, first + 11, 0xFFFF]
    starts = [0x20, first, 0xFFFF]
    deltas = [(SPACE - 0x20) & 0xFFFF, (make_colr.FIRST_LETTER - first) & 0xFFFF, 1]
    n = len(ends)
    sub = struct.pack(">HHHHHHH", 4, 16 + 8 * n, 0, n * 2, 4, 1, 2)
    sub += struct.pack(f">{n}H", *ends) + b"\0\0" + struct.pack(f">{n}H", *starts)
    sub += struct.pack(f">{n}H", *deltas) + struct.pack(f">{n}H", *[0] * n)
    return struct.pack(">HHHHI", 0, 1, 3, 1, 12) + sub


def morx():
    a = make_colr.FIRST_LETTER
    # First glyph, count, values; format 10 begins with the size of a value.
    lookups = [struct.pack(">HHHHH", 8, a + 4, 2, a, a + 1), struct.pack(">HHHHH", 10, 2, a + 8, 1, a + 2)]
    subtables = b""
    for lookup in lookups:
        lookup += b"\0" * (-len(lookup) % 4)
        # Length, coverage (type 4, noncontextual), and the features it belongs to.
        subtables += struct.pack(">III", 12 + len(lookup), 4, 1) + lookup
    chain = struct.pack(">IIII", 1, 16 + len(subtables), 0, len(lookups)) + subtables
    return struct.pack(">HHI", 2, 0, 1) + chain


def ligature():
    a = make_colr.FIRST_LETTER
    # Classes 4 and 5 are A and B. State 2 is after an A.
    classes = struct.pack(">HHHHH", 8, a, 2, 4, 5) + b"\0\0"
    states = struct.pack(">18H", *[0, 0, 0, 0, 1, 0] * 2, *[0, 0, 0, 0, 1, 2])
    # Next state, flags (0x8000 keeps the glyph, 0x2000 makes the ligature) and the first action.
    entries = struct.pack(">9H", 0, 0, 0, 2, 0x8000, 0, 0, 0xA000, 0) + b"\0\0"
    # From the last glyph back: what to add to a glyph for its place in the components; the last one stores.
    actions = struct.pack(">II", -(a + 1) & 0x3FFFFFFF, 0xC0000000 | (1 - a & 0x3FFFFFFF))
    components = struct.pack(">HH", 0, 0)
    ligatures = struct.pack(">HH", a + 2, 0)
    parts = [classes, states, entries, actions, components, ligatures]
    offsets = [28 + sum(len(p) for p in parts[:k]) for k in range(len(parts))]
    body = struct.pack(">7I", 6, *offsets) + b"".join(parts)
    # Coverage: type 2, a ligature, in the order on the screen.
    subtable = struct.pack(">III", 12 + len(body), 2, 1) + body
    chain = struct.pack(">IIII", 1, 16 + len(subtable), 0, 1) + subtable
    return struct.pack(">HHI", 2, 0, 1) + chain


def tables_of(font):
    count = struct.unpack_from(">H", font, 4)[0]
    tables = {}
    for k in range(count):
        tag, _, at, size = struct.unpack_from(">4sIII", font, 12 + 16 * k)
        tables[tag] = font[at:at + size]
    return tables


def built(tables):
    n = len(tables)
    shift = n.bit_length() - 1
    out = struct.pack(">IHHHH", 0x00010000, n, 16 << shift, shift, n * 16 - (16 << shift))
    at = 12 + 16 * n
    body = b""
    for tag in sorted(tables):
        data = tables[tag]
        out += struct.pack(">4sIII", tag, 0, at + len(body), len(data))
        body += data + b"\0" * (-len(data) % 4)
    return out + body


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else "fonts"
    os.makedirs(folder, exist_ok=True)
    tables = tables_of(make_colr.font())
    tables[b"cmap"] = cmap()
    with open(os.path.join(folder, "morx.ttf"), "wb") as f:
        f.write(built({**tables, b"morx": morx()}))
    plain = {t: d for t, d in tables.items() if t not in (b"COLR", b"CPAL")}
    with open(os.path.join(folder, "plain.ttf"), "wb") as f:
        f.write(built(plain))
    with open(os.path.join(folder, "ligature.ttf"), "wb") as f:
        f.write(built({**plain, b"cmap": cmap(0x0627), b"morx": ligature()}))
