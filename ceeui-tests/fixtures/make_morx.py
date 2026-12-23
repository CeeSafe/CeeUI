#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Writes fonts/morx.ttf and fonts/plain.ttf for morx_test.cee: make_colr.py's font (letters A to L are glyphs 4 to
15), with a space too, as glyph 3. morx.ttf also has a 'morx' table that substitutes E by A and F by B through a
lookup of format 8, and I by C through one of format 10; most of the font's glyphs are below the first of those
lookups, as Apple Color Emoji's space is. plain.ttf has neither that table nor the colour ones. Only the standard
library.

    python3 make_morx.py fonts
"""
import os
import struct
import sys

import make_colr

SPACE = 3


def cmap():
    # Format 4, three segments: the space, A to L, and the end.
    ends = [0x20, ord("L"), 0xFFFF]
    starts = [0x20, ord("A"), 0xFFFF]
    deltas = [(SPACE - 0x20) & 0xFFFF, (make_colr.FIRST_LETTER - ord("A")) & 0xFFFF, 1]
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
    with open(os.path.join(folder, "plain.ttf"), "wb") as f:
        f.write(built({t: d for t, d in tables.items() if t not in (b"COLR", b"CPAL")}))
