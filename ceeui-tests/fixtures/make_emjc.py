#!/usr/bin/env python3
"""Writes the emjc fixtures (an iPhone's emoji picture format, see ceeui/src/image_emjc.cee) into a directory:

    python3 fixtures/make_emjc.py fixtures/images

The pictures are made up here, none is Apple's. Each uses all five row filters and differences too big for a byte, and
each file holds another kind of LZFSE block: emjc_fse "bvx2", emjc_lzvn "bvxn", emjc_stored "bvx-". Runs on a Mac only,
for its libcompression. Each .rgba holds the pixels expected, by the rules iOS 26.5 draws the real ones by.
"""
import ctypes
import struct
import sys

LZFSE = 0x801


def compress(data):
    lib = ctypes.CDLL("/usr/lib/libcompression.dylib")
    encode = lib.compression_encode_buffer
    encode.restype = ctypes.c_size_t
    encode.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_int]
    room = len(data) * 2 + 1000
    out = ctypes.create_string_buffer(room)
    count = encode(out, room, data, len(data), None, LZFSE)
    return out.raw[:count]


def stored(data):
    return b"bvx-" + struct.pack("<I", len(data)) + data + b"bvx$"


def half_away(v):
    return int((v + (v > 0) - (v < 0)) / 2)


def picture(w, h, at):
    values, alphas, filters, differences, big, pixels = [], [], [], [], {}, b""
    zero = [0, 0, 0]
    for y in range(h):
        rule = y % 5
        filters.append(rule)
        for x in range(w):
            alpha, v = at(x, y)
            left = values[-1] if x else zero
            up = values[-w] if y else zero
            corner = values[-w - 1] if x and y else zero
            above = x == 0 or (y > 0 and abs(left[0] - corner[0]) < abs(up[0] - corner[0]))
            for c in range(3):
                mean = int((left[c] + up[c] + 1) / 2) if x and y else left[c] + up[c]
                d = v[c] - [0, up[c] if above else left[c], left[c], up[c], mean][rule]
                if abs(d) >= 128:
                    big[len(differences)] = abs(d) // 128
                differences.append(abs(d) % 128 * 2 + (d < 0))
            values.append(v)
            alphas.append(alpha)
            red = half_away(v[1])
            base = v[0] - int(v[2] / 2)
            rgb = (base + red, base + v[2], base - (v[1] - red))
            pixels += bytes([*(max(0, min(255, z)) for z in rgb), alpha])
    appendix, at_byte = [], 0
    for j in sorted(big):
        while j - at_byte > 63:
            appendix.append(63 * 4)
            at_byte += 64
        appendix.append((j - at_byte) * 4 + big[j])
        at_byte = j + 1
    header = struct.pack("<4s6H", b"emj1", 256, 41217, w, h, len(appendix), 0)
    return header, bytes(alphas + filters + differences + appendix), pixels


def disc(x, y):
    far = (x - 20) ** 2 + (y - 20) ** 2
    return (
        255 if far < 300 else 128 if far < 380 else 0,
        [
            (x * 6 + y * 3) % 256 if (x // 8 + y // 8) % 3 else 200,
            x * 5 - y * 4 if y % 7 < 4 else 60 - x * 2,
            y * 3 - x * 2 if x % 9 < 6 else -90,
        ],
    )


def main():
    folder = sys.argv[1]
    for name, w, h, pack, block in (
        ("emjc_fse", 40, 40, compress, b"bvx2"),
        ("emjc_lzvn", 12, 9, compress, b"bvxn"),
        ("emjc_stored", 12, 9, stored, b"bvx-"),
    ):
        header, raw, pixels = picture(w, h, disc)
        packed = pack(raw)
        assert packed[:4] == block, f"{name}: {packed[:4]}"
        with open(f"{folder}/{name}.emjc", "wb") as f:
            f.write(header + packed)
        with open(f"{folder}/{name}.rgba", "wb") as f:
            f.write(pixels)


main()
