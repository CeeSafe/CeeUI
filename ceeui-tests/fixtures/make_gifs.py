#!/usr/bin/env python3
"""Writes the GIF decoder's fixtures: every palette size, a full code table with and without a clear code after it,
strings that name the code being made, blocks of one byte, interlaced rows, a local color table, a transparent index,
one past the color table, a frame smaller than its canvas and one that reaches past it, extensions before the image, and a second frame (not to
be decoded). Two more are Pillow's own files. Each NAME.gif has NAME.rgba, the pixels expected (R, G, B, A bytes,
row-major), from the source values, not from a decoder; every file but one is also checked against Pillow's decoding of its
first frame, where the frame covers the canvas (what lies outside it, Pillow fills with a color). cases.txt lists the
names and sizes.

Usage: make_gifs.py OUT_DIR
"""
import io, os, random, struct, sys
from PIL import Image

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
rng = random.Random(89)
cases = []


def lzw(indexes, minimum, clear_when_full=True, clear_first=True, end=True):
    clear = 1 << minimum
    acc = count = 0
    data = bytearray()

    def put(code, size):
        nonlocal acc, count
        acc |= code << count
        count += size
        while count >= 8:
            data.append(acc & 255)
            acc >>= 8
            count -= 8

    table = {(i,): i for i in range(clear)}
    size, following = minimum + 1, clear + 2
    if clear_first:
        put(clear, size)
    string = ()
    for i in indexes:
        if string + (i,) in table:
            string += (i,)
            continue
        put(table[string], size)
        if following < 4096:
            table[string + (i,)] = following
            # The decoder makes each entry one code later than this, so it widens when `following` passes the width.
            if following == 1 << size and size < 12:
                size += 1
            following += 1
        elif clear_when_full:
            put(clear, size)
            table = {(k,): k for k in range(clear)}
            size, following = minimum + 1, clear + 2
        string = (i,)
    put(table[string], size)
    if following < 4096 and following == 1 << size and size < 12:
        size += 1
    if end:
        put(clear + 1, size)
    if count:
        data.append(acc & 255)
    return bytes(data)


def blocks(data, length=255):
    return b"".join(bytes([len(data[i:i + length])]) + data[i:i + length] for i in range(0, len(data), length)) + b"\0"


def colors(n):
    return [(rng.randrange(256), rng.randrange(256), rng.randrange(256)) for _ in range(n)]


def table_bits(palette):
    return len(palette).bit_length() - 2


def interlace(rows):
    return rows[0::8] + rows[4::8] + rows[2::4] + rows[1::2]


def image(rows, minimum, left=0, top=0, local=None, interlaced=False, block=255, **options):
    flags = (0x80 | table_bits(local) if local else 0) | (0x40 if interlaced else 0)
    stored = interlace(rows) if interlaced else rows
    return (b"," + struct.pack("<4HB", left, top, len(rows[0]), len(rows), flags)
            + (b"".join(bytes(c) for c in local) if local else b"") + bytes([minimum])
            + blocks(lzw([i for row in stored for i in row], minimum, **options), block))


def control(transparent):
    return b"!\xf9\x04" + struct.pack("<BHB", 1 if transparent is not None else 0, 10, transparent or 0) + b"\0"


def gif(w, h, palette, body, version=b"89a"):
    flags = 0x80 | table_bits(palette) if palette else 0
    return (b"GIF" + version + struct.pack("<HHBBB", w, h, flags, 0, 0)
            + (b"".join(bytes(c) for c in palette) if palette else b"") + body + b";")


def save(name, data, w, h, rows, palette, transparent=None, left=0, top=0, pillow=True):
    expected = bytearray(4 * w * h)
    for y, row in enumerate(rows):
        for x, i in enumerate(row):
            at = 4 * ((top + y) * w + left + x)
            expected[at:at + 4] = bytes(palette[i]) + bytes([0 if i == transparent else 255])
    seen = Image.open(io.BytesIO(data))
    assert seen.size == (w, h), (name, seen.size)
    if pillow and (len(rows[0]), len(rows)) == (w, h):
        theirs = seen.convert("RGBA").tobytes()
        for at in range(0, len(theirs), 4):
            mine = expected[at:at + 4]
            assert theirs[at + 3] == mine[3] and (mine[3] == 0 or theirs[at:at + 3] == mine[:3]), (name, at // 4)
    open(f"{out}/{name}.gif", "wb").write(data)
    open(f"{out}/{name}.rgba", "wb").write(expected)
    cases.append((name, w, h))


def noise(w, h, n):
    return [[rng.randrange(n) for _ in range(w)] for _ in range(h)]


for bits in range(1, 9):
    pal, rows = colors(1 << bits), noise(13, 11, 1 << bits)
    save(f"colors{1 << bits}", gif(13, 11, pal, image(rows, max(2, bits))), 13, 11, rows, pal)
pal, rows = colors(2), noise(13, 11, 2)
# Most writers give 2 colors 2 bits. Pillow does not read these (it never makes the codes wider); macOS's ImageIO does.
save("one_bit_codes", gif(13, 11, pal, image(rows, 1)), 13, 11, rows, pal, pillow=False)
pal = colors(256)
rows = noise(80, 80, 256)
save("full_table", gif(80, 80, pal, image(rows, 8)), 80, 80, rows, pal)
save("full_table_no_clear", gif(80, 80, pal, image(rows, 8, clear_when_full=False)), 80, 80, rows, pal)
pal4 = colors(4)
one = [[3] * 40 for _ in range(9)]  # every code but the first names itself
save("runs", gif(40, 9, pal4, image(one, 2), b"87a"), 40, 9, one, pal4)
rows = noise(17, 9, 4)
save("one_byte_blocks", gif(17, 9, pal4, image(rows, 2, block=1)), 17, 9, rows, pal4)
save("no_clear_no_end", gif(17, 9, pal4, image(rows, 2, clear_first=False, end=False)), 17, 9, rows, pal4)
for h in (1, 2, 3, 5, 8, 21):
    rows = noise(10, h, 16)
    pal16 = colors(16)
    save(f"interlaced{h}", gif(10, h, pal16, image(rows, 4, interlaced=True)), 10, h, rows, pal16)
rows, local = noise(12, 7, 8), colors(8)
save("local_table", gif(12, 7, pal4, image(rows, 3, local=local)), 12, 7, rows, local)
save("only_local_table", gif(12, 7, None, image(rows, 3, local=local)), 12, 7, rows, local)
rows = noise(12, 7, 4)
save("transparent", gif(12, 7, pal4, control(2) + image(rows, 2)), 12, 7, rows, pal4, transparent=2)
loop = b"!\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00"
comment = b"!\xfe" + blocks(b"a comment, longer than one block " * 12)
save("second_frame", gif(12, 7, pal4, loop + comment + control(1) + image(rows, 2) + control(None)
                         + image(noise(12, 7, 4), 2)), 12, 7, rows, pal4, transparent=1)
small = noise(5, 4, 4)
save("small_frame", gif(12, 9, pal4, control(0) + image(small, 2, left=3, top=2)), 12, 9, small, pal4, 0, 3, 2)
save("past_the_canvas", gif(4, 3, pal4, image(small, 2, left=3, top=2)), 8, 6, small, pal4, None, 3, 2)
save("no_canvas_size", gif(0, 0, pal4, image(small, 2)), 5, 4, small, pal4)

# Pillow's own encoder, on a picture with long runs and on a photo-like one.
flat = Image.new("P", (90, 60))
flat.putpalette([v for c in colors(256) for v in c])
flat.putdata([(x // 9 + y // 7) % 11 for y in range(60) for x in range(90)])
soft = Image.new("RGB", (70, 50))
soft.putdata([(x * 255 // 69, y * 255 // 49, (x * y) % 256) for y in range(50) for x in range(70)])
for name, picture, interlaced in (("pillow_flat", flat, 0), ("pillow_photo", soft.quantize(256), 1)):
    data = io.BytesIO()
    picture.save(data, "GIF", interlace=interlaced)
    w, h = picture.size
    want = picture.convert("RGB").tobytes()
    rows = [[y * w + x for x in range(w)] for y in range(h)]
    save(name, data.getvalue(), w, h, rows, [tuple(want[k:k + 3]) for k in range(0, len(want), 3)])

# A transparent index needs no color, so it may lie past the table, as in files that Pillow makes small.
rows = [[min(i, 4) for i in row] for row in noise(12, 7, 6)]
save("transparent_past_the_table", gif(12, 7, pal4, control(4) + image(rows, 3)), 12, 7, rows, pal4 + [(0, 0, 0)],
     transparent=4)

open(f"{out}/cases.txt", "w").write("".join(f"{n} {w} {h}\n" for n, w, h in cases))
print(f"{len(cases)} fixtures in {out}")
