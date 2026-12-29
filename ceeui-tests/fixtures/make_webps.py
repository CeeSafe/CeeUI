#!/usr/bin/env python3
"""Writes the fixtures of ceeui-images: WebP files with loss (each quality, size and speed of the encoder takes other
ways), without loss (few colors, many colors, repeats), see-through ones, two that move, and Windows's icons and
cursors with PNG and BMP images of each depth. Pillow's encoders write the WebP files, and the BMP icons are put together
here. Each NAME.webp, .ico or .cur has NAME.rgba, the pixels expected (R, G, B, A bytes, row-major): for WebP what
Pillow (libwebp) decodes, for icons the source values. cases.txt lists the names and sizes.

Usage: make_webps.py OUT_DIR
"""
import io, math, os, random, struct, sys
from PIL import Image

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
rng = random.Random(97)
cases = []


def keep(name, data, image):
    with open(os.path.join(out, name), "wb") as f:
        f.write(data)
    with open(os.path.join(out, name.rsplit(".", 1)[0] + ".rgba"), "wb") as f:
        f.write(image.convert("RGBA").tobytes())
    cases.append(f"{name} {image.width} {image.height}\n")


def photo(w, h, see_through=False):
    """Slopes, a disc with a sharp edge, stripes and noise."""
    image = Image.new("RGBA", (w, h))
    for y in range(h):
        for x in range(w):
            r, g, b = 255 * x // w, 255 * y // h, int(127 + 120 * math.sin((x + y) / 5))
            if (x - w / 2) ** 2 + (y - h / 2) ** 2 < (min(w, h) / 3) ** 2:
                r, g, b = 240, 60 + rng.randrange(30), 40
            if y > 3 * h // 4 and x % 6 < 3:
                r = g = b = 20
            a = max(0, 255 - 255 * (x + y) // (w + h)) if see_through else 255
            image.putpixel((x, y), (r, g, b, a))
    return image


def webp(name, image, **how):
    data = io.BytesIO()
    image.save(data, "WEBP", **how)
    keep(name + ".webp", data.getvalue(), Image.open(io.BytesIO(data.getvalue())))


plain, clear = photo(61, 45).convert("RGB"), photo(50, 35, True)
for quality in (0, 25, 75, 100):
    for method in (0, 4, 6):
        webp(f"loss_q{quality}_m{method}", plain, quality=quality, method=method)
for w, h in ((1, 1), (2, 1), (1, 3), (16, 16), (17, 33)):
    webp(f"loss_{w}x{h}", photo(w, h).convert("RGB"), quality=60)
for quality in (10, 60, 100):
    webp(f"loss_clear_a{quality}", clear, quality=50, alpha_quality=quality)
for method in (0, 3, 6):
    webp(f"exact_m{method}", clear, lossless=True, method=method, exact=True)
webp("exact_plain", plain, lossless=True, quality=100, method=6)
webp("exact_1x1", photo(1, 1), lossless=True, exact=True)
for count in (1, 2, 4, 16, 200):
    colors = [tuple(rng.randrange(256) for _ in range(3)) for _ in range(count)]
    listed = Image.new("RGB", (37, 21))
    listed.putdata([colors[(x // 2 * 7 + y // 3 * 5) % count] for y in range(21) for x in range(37)])
    webp(f"exact_colors{count}", listed, lossless=True, method=6, quality=100)
repeats = Image.new("RGBA", (80, 60))
tile = photo(20, 15, True)
for y in range(0, 60, 15):
    for x in range(0, 80, 20):
        repeats.paste(tile, (x, y))
webp("exact_repeats", repeats, lossless=True, exact=True, quality=100)
for exact in (False, True):
    webp("moves_exact" if exact else "moves_loss", photo(40, 30, True), save_all=True, duration=100, quality=70,
         append_images=[photo(40, 30)], lossless=exact, exact=True)


def bare(pixels, w, h, bits, colors=(), mask=None):
    """A BMP without its file's head: rows from the lowest, and under them the mask."""
    def rows(of, bits):
        data = bytearray()
        for y in reversed(range(h)):
            row = b"".join(of(x, y).to_bytes(bits // 8, "little") for x in range(w)) if bits >= 8 else int(
                "".join(f"{of(x, y):0{bits}b}" for x in range(w)).ljust((w * bits + 7) // 8 * 8, "0"), 2
            ).to_bytes((w * bits + 7) // 8, "big")
            data += row.ljust((w * bits + 31) // 32 * 4, b"\0")
        return bytes(data)
    head = struct.pack("<IiiHHIIiiII", 40, w, 2 * h, 1, bits, 0, 0, 0, 0, len(colors), 0)
    table = b"".join(struct.pack("<I", c) for c in colors)
    return head + table + rows(pixels, bits) + rows(mask or (lambda x, y: 0), 1)


def icon(images, kind=1):
    """`images`: (width, height, bytes) each."""
    at = 6 + 16 * len(images)
    head = struct.pack("<HHH", 0, kind, len(images))
    for w, h, data in images:
        head += struct.pack("<BBBBHHII", w & 255, h & 255, 0, 0, 1, 32, len(data), at)
        at += len(data)
    return head + b"".join(data for _, _, data in images)


def picture(w, h, of):
    image = Image.new("RGBA", (w, h))
    image.putdata([of(x, y) for y in range(h) for x in range(w)])
    return image


def parts(color):
    return color >> 16 & 255, color >> 8 & 255, color & 255


W, H = 19, 13
cut = lambda x, y: int((x * 3 + y) % 5 == 0)
colors = {bits: [rng.randrange(1 << 24) for _ in range(1 << bits)] for bits in (1, 4, 8)}
small = (4, 4, bare(lambda x, y: 0xFF00FF, 4, 4, 24))
for bits, listed in colors.items():
    number = lambda x, y: (x * 5 + y * 11) % len(listed)
    keep(f"icon{bits}.ico", icon([small, (W, H, bare(number, W, H, bits, listed, cut))]),
         picture(W, H, lambda x, y: (0, 0, 0, 0) if cut(x, y) else parts(listed[number(x, y)]) + (255,)))
color = lambda x, y: (x * 13) << 16 | (y * 19) << 8 | (x * y) & 255
keep("icon24.ico", icon([(W, H, bare(color, W, H, 24, mask=cut)), small]),
     picture(W, H, lambda x, y: (0, 0, 0, 0) if cut(x, y) else parts(color(x, y)) + (255,)))
cover = lambda x, y: (x * 29 + y * 7) & 255
keep("pointer32.cur", icon([(W, H, bare(lambda x, y: cover(x, y) << 24 | color(x, y), W, H, 32))], 2),
     picture(W, H, lambda x, y: parts(color(x, y)) + (cover(x, y),)))
# No point covers anything: the mask says it.
keep("icon32_mask.ico", icon([(W, H, bare(color, W, H, 32, mask=cut))]),
     picture(W, H, lambda x, y: (0, 0, 0, 0) if cut(x, y) else parts(color(x, y)) + (255,)))
data = io.BytesIO()
clear.save(data, "PNG")
keep("icon_png.ico", icon([small, (50, 35, data.getvalue()), (W, H, bare(color, W, H, 24))]), clear)
with open(os.path.join(out, "cases.txt"), "w", newline="\n") as f:
    f.writelines(cases)
