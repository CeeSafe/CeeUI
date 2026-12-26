"""Writes ceeui/src/symbols.cee: SF Symbol names drawn as SVG paths in a 24 x 24 box (CeeUI's own drawings).

`--check` fails when the file is not as this writes it; `--names` prints the names, for the guide; `--sheet FILE` writes
an SVG page of every symbol, in one colour, in its own, in strengths and in a palette, to look them over."""
import math

def circ(cx, cy, r):
    return f"M{cx - r:g} {cy:g}a{r:g} {r:g} 0 1 0 {2 * r:g} 0a{r:g} {r:g} 0 1 0 {-2 * r:g} 0z"

def star():
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = 9.5 if i % 2 == 0 else 4.0
        pts.append((12 + r * math.cos(a), 12.8 + r * math.sin(a)))
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "z"

def gear():
    pts = []
    for t in range(8):
        a = t * math.pi / 4
        for da, r in ((-0.36, 7.2), (-0.2, 10.0), (0.2, 10.0), (0.36, 7.2)):
            pts.append((12 + r * math.cos(a + da), 12 + r * math.sin(a + da)))
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "z" + circ(12, 12, 3)

def rays():
    out = []
    for t in range(8):
        a = t * math.pi / 4
        x1, y1 = 12 + 7 * math.cos(a), 12 + 7 * math.sin(a)
        x2, y2 = 12 + 9.5 * math.cos(a), 12 + 9.5 * math.sin(a)
        out.append(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}")
    return "".join(out)

def outline(pts, w=2.0):
    """The open polyline `pts`, `w` wide, as a closed polygon with square ends and mitred corners: a cut in a filled
    symbol, or a line of one."""
    h = w / 2
    def side(sign):
        out = []
        for i, (x, y) in enumerate(pts):
            dirs = []
            if i > 0:
                dirs.append((x - pts[i - 1][0], y - pts[i - 1][1]))
            if i < len(pts) - 1:
                dirs.append((pts[i + 1][0] - x, pts[i + 1][1] - y))
            ns = [(-dy / math.hypot(dx, dy), dx / math.hypot(dx, dy)) for dx, dy in dirs]
            nx, ny = sum(n[0] for n in ns), sum(n[1] for n in ns)
            k = h / ((nx * ns[0][0] + ny * ns[0][1]) or 1)
            out.append((x + sign * nx * k, y + sign * ny * k))
        return out
    poly = side(1) + side(-1)[::-1]
    return "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in poly) + "z"

def plus_cut(cx=12, cy=12, a=4.5, h=1.0, turn=0.0):
    pts = [(-h, -a), (h, -a), (h, -h), (a, -h), (a, h), (h, h), (h, a), (-h, a), (-h, h), (-a, h), (-a, -h), (-h, -h)]
    c, s = math.cos(turn), math.sin(turn)
    return "M" + "L".join(f"{cx + x * c - y * s:.2f} {cy + x * s + y * c:.2f}" for x, y in pts) + "z"

def arc(cx, cy, r, a0, a1, n=12):
    """Points on a circle from a0 to a1 degrees, y down."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def half_star():
    """The star with its right half hollow, for the even-odd rule."""
    pts = []
    for i in range(6):
        t = -math.pi / 2 + i * math.pi / 5
        r = 6.6 if i % 2 == 0 else 2.75
        pts.append((12 + r * math.cos(t), 12.8 + r * math.sin(t)))
    return star() + "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "z"

def polygon(n, r, turn=-90.0, cx=12, cy=12):
    return "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in arc(cx, cy, r, turn, turn + 360, n)[:-1]) + "z"

def seal():
    pts = []
    for i in range(24):
        pts.append(arc(12, 12, 10 if i % 2 == 0 else 8.4, i * 15, i * 15, 1)[0])
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "z"

def sun_rays(cx, cy, r0, r1, w=2.0, angles=range(0, 360, 45)):
    return "".join(outline([arc(cx, cy, r0, a, a, 1)[0], arc(cx, cy, r1, a, a, 1)[0]], w) for a in angles)

def flakes():
    out = []
    for a in range(0, 360, 60):
        tip = arc(12, 12, 9.5, a - 90, a - 90, 1)[0]
        knee = arc(12, 12, 6, a - 90, a - 90, 1)[0]
        l = arc(12, 12, 8.6, a - 90 - 19, a - 90 - 19, 1)[0]
        q = arc(12, 12, 8.6, a - 90 + 19, a - 90 + 19, 1)[0]
        out.append(f"M12 12L{tip[0]:.1f} {tip[1]:.1f}M{l[0]:.1f} {l[1]:.1f}L{knee[0]:.1f} {knee[1]:.1f}L{q[0]:.1f} {q[1]:.1f}")
    return "".join(out)

def dots(xs, ys, r):
    return "".join(circ(x, y, r) for y in ys for x in xs)

C = circ(12, 12, 9)
D = circ(12, 12, 10)
S = 0  # stroked
F = 1  # filled
E = 2  # filled by the even-odd rule: a shape inside another is cut out of it

CHECK = outline([(7.8, 12.4), (10.9, 15.5), (16.2, 8.9)])
CROSS = plus_cut(turn=math.pi / 4)
PLUS = plus_cut()
MINUS = "M7.5 11h9v2h-9z"
BANG = "M11 6.5h2v7.2h-2z" + circ(12, 16.6, 1.25)
INFO = "M11 10.5h2v7h-2z" + circ(12, 7.5, 1.25)
QUERY = outline(arc(12, 9.6, 2.7, 185, 390, 14) + [(12, 12.8), (12, 14.4)], 1.9) + circ(12, 17, 1.2)
STAR = star()
HEART = "M12 20C6 16 3 12.5 3 9a4.5 4.5 0 0 1 9-1 4.5 4.5 0 0 1 9 1c0 3.5-3 7-9 11z"
TRIANGLE = "M12 2.8a1.2 1.2 0 0 1 1 .6l9.6 16.8a1.2 1.2 0 0 1-1 1.8H2.4a1.2 1.2 0 0 1-1-1.8L11 3.4a1.2 1.2 0 0 1 1-.6z"
BANG_LOW = "M11 9h2v6.2h-2z" + circ(12, 17.8, 1.25)
CLOUD = "M7 18a4 4 0 0 1-.5-8A6 6 0 0 1 18 9a4.5 4.5 0 0 1 0 9z"
HIGH_CLOUD = "M7 15a4 4 0 0 1-.5-8A6 6 0 0 1 18 6a4.5 4.5 0 0 1 0 9z"
LOW_CLOUD = "M6 20.5a3.5 3.5 0 0 1-.4-7A5.2 5.2 0 0 1 15.6 12.5a4 4 0 0 1 .2 8z"
SHIELD = "M12 2.5l8 3v6c0 5-3.3 8.5-8 10.5-4.7-2-8-5.5-8-10.5v-6z"
DROP = "M12 3c3.5 4.5 6 7.7 6 11a6 6 0 0 1-12 0c0-3.3 2.5-6.5 6-11z"
FLAME = "M12 2.5c1 3.5 6.5 6 6.5 11.5a6.5 6.5 0 0 1-13 0c0-2.5 1.2-4.2 2.5-5.5.3 1.5 1 2.3 2 2.7C9.7 8 10.3 5 12 2.5z"
EMBER = "M12 12.5c.6 1.8 2.8 2.9 2.8 5.2a2.8 2.8 0 0 1-5.6 0c0-2.3 2.2-3.4 2.8-5.2z"
LEAF = "M20 4c1 9-2.5 15-9 15-4 0-6.5-2.5-6.5-6C4.5 7 11 5 20 4z"
BELL = "M6 16v-5a6 6 0 0 1 12 0v5l2 2H4z"
SPEAKER = "M4 9h4l5-4v14l-5-4H4z"
BATTERY = "M1 6h19v12H1zM3 8h15v8H3zM21 10h2v4h-2z"
DIGITS = (outline([(4, 3.9), (5.6, 3), (5.6, 8)], 1.2)
          + outline(arc(5.3, 10.8, 1.6, 180, 380, 10) + [(3.7, 14.4), (7.4, 14.4)], 1.2)
          + outline([(3.8, 16.6), (6.9, 16.6), (5.2, 18.4)] + arc(5.2, 19.9, 1.5, -80, 140, 10), 1.2))
BOOK = "M12 6c-2-1.5-5-2-9-2v14c4 0 7 .5 9 2 2-1.5 5-2 9-2V4c-4 0-7 .5-9 2z"
THUMB = "M8 11l4-8c1.7 0 2.5 1.2 2.2 2.8L13.5 9H19a2 2 0 0 1 2 2.3l-1.1 7A2 2 0 0 1 18 20H8z"
CROWN = "M3 7l4.5 4L12 4l4.5 7L21 7l-2 12H5z"
FLAG = "M5 4h12l-2 4 2 4H5"
HANDSET = "M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a1 1 0 0 1-1 1A16 16 0 0 1 4 5a1 1 0 0 1 1-1z"
PIN = "M12 21s-6-5.5-6-11a6 6 0 0 1 12 0c0 5.5-6 11-6 11z"
SYMBOLS = [
    ("chevron.left", "M15 5l-7 7 7 7", S),
    ("chevron.up", "M5 15l7-7 7 7", S),
    ("arrow.left", "M20 12H4M10 6l-6 6 6 6", S),
    ("arrow.right", "M4 12h16M14 6l6 6-6 6", S),
    ("arrow.up", "M12 20V4M6 10l6-6 6 6", S),
    ("arrow.down", "M12 4v16M6 14l6 6 6-6", S),
    ("arrow.clockwise", "M20 12a8 8 0 1 1-2.34-5.66M20 4v5h-5", S),
    ("arrow.uturn.backward", "M9 14L4 9l5-5M4 9h10.5a5.5 5.5 0 0 1 0 11H11", S),
    ("arrow.uturn.forward", "M15 14l5-5-5-5M20 9H9.5a5.5 5.5 0 0 0 0 11H13", S),
    ("arrow.up.arrow.down", "M7 20V4M3 8l4-4 4 4M17 4v16M13 16l4 4 4-4", S),
    ("repeat", "M17 2l3 3-3 3M4 11V9a4 4 0 0 1 4-4h12M7 22l-3-3 3-3M20 13v2a4 4 0 0 1-4 4H4", S),
    ("circle", C, S),
    ("square", "M4 4h16v16H4z", S),
    ("square.fill", "M4 4h16v16H4z", F),
    ("star", star(), S),
    ("star.fill", star(), F),
    ("heart", "M12 20C6 16 3 12.5 3 9a4.5 4.5 0 0 1 9-1 4.5 4.5 0 0 1 9 1c0 3.5-3 7-9 11z", S),
    ("heart.fill", "M12 20C6 16 3 12.5 3 9a4.5 4.5 0 0 1 9-1 4.5 4.5 0 0 1 9 1c0 3.5-3 7-9 11z", F),
    ("checkmark.circle", C + "M8 12.5l3 3 5-6", S),
    ("checkmark.square", "M4 4h16v16H4zM8 12.5l3 3 5-6", S),
    ("xmark.circle", C + "M9 9l6 6M15 9l-6 6", S),
    ("plus.circle", C + "M12 8v8M8 12h8", S),
    ("plus.square", "M4 4h16v16H4zM12 8v8M8 12h8", S),
    ("minus.circle", C + "M8 12h8", S),
    ("info.circle", C + "M12 11v5M12 8h.01", S),
    ("questionmark.circle", C + "M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .8-1 1.5v.7M12 17h.01", S),
    ("exclamationmark.triangle", "M12 4L2.5 20h19zM12 10v4M12 17h.01", S),
    ("trash", "M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13M10 11v6M14 11v6", S),
    ("pencil", "M4 20l4-1 11-11-3-3L5 16zM14 7l3 3", S),
    ("square.and.pencil", "M11 4H4v16h16v-7M18 3l3 3-9 9H9v-3z", S),
    ("square.and.arrow.up", "M12 3v12M8 7l4-4 4 4M5 11v9h14v-9", S),
    ("magnifyingglass", circ(10.5, 10.5, 6.5) + "M15.5 15.5L21 21", S),
    ("gearshape", gear(), S),
    ("sun.max", circ(12, 12, 4) + rays(), S),
    ("moon", "M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z", S),
    ("house", "M3 11l9-8 9 8M5 10v10h5v-6h4v6h5V10", S),
    ("house.fill", "M12 3l9 8h-2v9h-5v-6h-4v6H5v-9H3z", F),
    ("person", circ(12, 8, 4) + "M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7", S),
    ("person.fill", circ(12, 7.5, 4.5) + "M3.5 21c0-4.7 3.8-8 8.5-8s8.5 3.3 8.5 8z", F),
    ("person.crop.circle", C + circ(12, 10.5, 3) + "M6.2 18.4c1.2-2 3.3-3.4 5.8-3.4s4.6 1.4 5.8 3.4", S),
    ("bell", "M6 16v-5a6 6 0 0 1 12 0v5l2 2H4zM10 21h4", S),
    ("bell.fill", "M6 16v-5a6 6 0 0 1 12 0v5l2 2H4zM10 20h4a2 2 0 0 1-4 0z", F),
    ("envelope", "M3 6h18v12H3zM3 6l9 7 9-7", S),
    ("folder", "M3 6h6l2 2h10v11H3z", S),
    ("folder.fill", "M3 6h6l2 2h10v11H3z", F),
    ("doc", "M6 3h8l5 5v13H6zM14 3v5h5", S),
    ("doc.on.doc", "M8 8h12v13H8zM16 8V3H4v13h4", S),
    ("calendar", "M4 5h16v15H4zM4 10h16M8 3v4M16 3v4", S),
    ("clock", C + "M12 7v5l3 3", S),
    ("lock", "M6 11h12v10H6zM8 11V7a4 4 0 0 1 8 0v4", S),
    ("lock.open", "M6 11h12v10H6zM8 11V7a4 4 0 0 1 7.5-2", S),
    ("key", circ(8, 15, 4) + "M11 12l9-9M17 6l2 2M14.5 8.5l2 2", S),
    ("eye", "M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z" + circ(12, 12, 3), S),
    ("eye.slash", "M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z" + circ(12, 12, 3) + "M3 3l18 18", S),
    ("ellipsis", circ(6, 12, 1.6) + circ(12, 12, 1.6) + circ(18, 12, 1.6), F),
    ("line.3.horizontal", "M4 6h16M4 12h16M4 18h16", S),
    ("line.3.horizontal.decrease", "M4 6h16M7 12h10M10 18h4", S),
    ("list.bullet", "M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01", S),
    ("square.grid.2x2", "M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z", S),
    ("slider.horizontal.3", "M4 6h16M4 12h16M4 18h16M8 4v4M15 10v4M10 16v4", S),
    ("sidebar.left", "M3 4h18v16H3zM9 4v16", S),
    ("play", "M7 4l13 8-13 8z", S),
    ("play.fill", "M7 4l13 8-13 8z", F),
    ("pause.fill", "M6 4h4v16H6zM14 4h4v16h-4z", F),
    ("stop.fill", "M5 5h14v14H5z", F),
    ("forward.fill", "M3 5l9 7-9 7zM12 5l9 7-9 7z", F),
    ("backward.fill", "M21 5l-9 7 9 7zM12 5l-9 7 9 7z", F),
    ("speaker.wave.2", "M4 9h4l5-4v14l-5-4H4zM16 9a4 4 0 0 1 0 6M18.5 6.5a7.5 7.5 0 0 1 0 11", S),
    ("speaker.slash", "M4 9h4l5-4v14l-5-4H4zM17 9l5 6M22 9l-5 6", S),
    ("mic", "M9 4a3 3 0 0 1 6 0v7a3 3 0 0 1-6 0zM5 11a7 7 0 0 0 14 0M12 18v3", S),
    ("bookmark", "M6 3h12v18l-6-5-6 5z", S),
    ("bookmark.fill", "M6 3h12v18l-6-5-6 5z", F),
    ("tag", "M3 12V3h9l9 9-9 9zM7.5 7.5h.01", S),
    ("paperplane", "M21 3L3 11l7 3 3 7zM10 14L21 3", S),
    ("cart", "M3 4h2l2.5 11h11L21 7H6.5M9 19.5h.01M18 19.5h.01", S),
    ("creditcard", "M3 6h18v12H3zM3 10h18M7 15h3", S),
    ("briefcase", "M3 8h18v12H3zM9 8V5h6v3M3 13h18", S),
    ("gift", "M4 11h16v10H4zM3 7h18v4H3zM12 7v14M12 7c-2-4-6-4-5-1 .5 1 2 1 5 1zM12 7c2-4 6-4 5-1-.5 1-2 1-5 1z", S),
    ("photo", "M3 5h18v14H3zM3 16l5-5 4 4 3-3 6 6M15.5 8.5h.01", S),
    ("camera", "M3 8h4l2-3h6l2 3h4v11H3z" + circ(12, 13.5, 3.5), S),
    ("link", "M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1", S),
    ("globe", C + "M3 12h18M12 3c2.5 2.5 3.5 5.5 3.5 9s-1 6.5-3.5 9M12 3c-2.5 2.5-3.5 5.5-3.5 9s1 6.5 3.5 9", S),
    ("cloud", "M7 18a4 4 0 0 1-.5-8A6 6 0 0 1 18 9a4.5 4.5 0 0 1 0 9z", S),
    ("bolt.fill", "M13 2L4 14h7l-1 8 9-12h-7z", F),
    ("flag", "M5 21V4M5 4h12l-2 4 2 4H5", S),
    ("mappin", "M12 21s-6-5.5-6-11a6 6 0 0 1 12 0c0 5.5-6 11-6 11z" + circ(12, 10, 2.5), S),
    ("location", "M21 3L3 10.5l8 2.5 2.5 8z", S),
    ("phone", "M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a1 1 0 0 1-1 1A16 16 0 0 1 4 5a1 1 0 0 1 1-1z", S),
    ("bubble.left", "M4 5h16v11H9l-5 4z", S),
    ("wifi", "M2 9a15 15 0 0 1 20 0M5.5 12.5a10 10 0 0 1 13 0M9 16a5 5 0 0 1 6 0M12 19.5h.01", S),
    ("printer", "M7 9V3h10v6M7 17H4v-8h16v8h-3M7 14h10v7H7z", S),
    ("tray", "M3 13l3-8h12l3 8v6H3zM3 13h5l1 2h6l1-2h5", S),
    ("archivebox", "M3 4h18v4H3zM5 8v12h14V8M10 12h4", S),
    ("chart.bar", "M4 21h16M7 17v-5M12 17V5M17 17V9", S),
    ("lightbulb", "M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.9.7 1.5 1.6 1.5 2.6V17h4v-.5c0-1 .6-1.9 1.5-2.6A6 6 0 0 0 12 3z", S),
    ("chevron.left.forwardslash.chevron.right", "M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16", S),
    ("rectangle.portrait.and.arrow.right", "M10 4H4v16h6M14 8l4 4-4 4M18 12H9", S),
    ("checkmark.circle.fill", D + CHECK, E),
    ("xmark.circle.fill", D + CROSS, E),
    ("plus.circle.fill", D + PLUS, E),
    ("minus.circle.fill", D + MINUS, E),
    ("info.circle.fill", D + INFO, E),
    ("questionmark.circle.fill", D + QUERY, E),
    ("exclamationmark.circle", C + "M12 7.5v5.5M12 16.5h.01", S),
    ("exclamationmark.circle.fill", D + BANG, E),
    ("exclamationmark.triangle.fill", TRIANGLE + BANG_LOW, E),
    ("checkmark.square.fill", "M3 3h18v18H3z" + CHECK, E),
    ("plus.square.fill", "M3 3h18v18H3z" + PLUS, E),
    ("ellipsis.circle", C + "M8 12h.01M12 12h.01M16 12h.01", S),
    ("ellipsis.circle.fill", D + dots((7.5, 12, 16.5), (12,), 1.3), E),
    ("arrow.up.circle", C + "M12 16V8M8.5 11.5L12 8l3.5 3.5", S),
    ("arrow.down.circle", C + "M12 8v8M8.5 12.5L12 16l3.5-3.5", S),
    ("arrow.left.circle", C + "M16 12H8M11.5 8.5L8 12l3.5 3.5", S),
    ("arrow.right.circle", C + "M8 12h8M12.5 8.5L16 12l-3.5 3.5", S),
    ("arrow.up.circle.fill", D + "M12 6.2l5 5-1.4 1.4L13 10v7.5h-2V10l-2.6 2.6L7 11.2z", E),
    ("arrow.down.circle.fill", D + "M12 17.8l5-5-1.4-1.4L13 14V6.5h-2V14l-2.6-2.6L7 12.8z", E),
    ("arrow.left.circle.fill", D + "M6.2 12l5-5 1.4 1.4L10 11h7.5v2H10l2.6 2.6L11.2 17z", E),
    ("arrow.right.circle.fill", D + "M17.8 12l-5-5-1.4 1.4L14 11H6.5v2H14l-2.6 2.6 1.4 1.4z", E),
    ("chevron.down.circle", C + "M8 10.5l4 4 4-4", S),
    ("chevron.right.circle", C + "M10.5 8l4 4-4 4", S),
    ("chevron.up.chevron.down", "M7.5 9L12 4.5 16.5 9M7.5 15l4.5 4.5 4.5-4.5", S),
    ("arrow.counterclockwise", "M4 12a8 8 0 1 0 2.34-5.66M4 4v5h5", S),
    ("arrow.triangle.2.circlepath", "M4 11a8 8 0 0 1 14-4.5L20 9M20 4v5h-5M20 13a8 8 0 0 1-14 4.5L4 15M4 20v-5h5", S),
    ("arrow.up.right", "M6 18L18 6M9 6h9v9", S),
    ("arrow.up.left.and.arrow.down.right", "M4 10V4h6M4 4l6.5 6.5M20 14v6h-6M20 20l-6.5-6.5", S),
    ("arrow.left.arrow.right", "M4 8h16M16 4l4 4-4 4M20 16H4M8 12l-4 4 4 4", S),
    ("square.and.arrow.down", "M12 3v12M8 11l4 4 4-4M5 11v9h14v-9", S),
    ("shuffle", "M3 7h4c5 0 5 10 10 10h4M18 14l3 3-3 3M3 17h4c1.5 0 2.5-.9 3.3-2.2M13.7 9.2C14.5 7.9 15.5 7 17 7h4M18 4l3 3-3 3", S),
    ("trash.fill", "M9 2.5h6V5h5.5v2.5h-17V5H9zM5 9h14l-1 13H6z", F),
    ("envelope.fill", "M2.5 5h19v14h-19z" + outline([(2, 6), (12, 13.6), (22, 6)], 1.6), E),
    ("envelope.open", "M3 10l9-7 9 7v11H3zM3 10l9 6 9-6", S),
    ("lock.fill", "M5 10.5h14V21H5z" + outline([(8, 10.5)] + arc(12, 7, 4, 180, 360) + [(16, 10.5)]), F),
    ("key.fill", circ(8, 15, 5) + circ(7, 16, 1.6) + outline([(11.4, 11.6), (20.5, 2.5)]) + outline([(17.5, 6.9), (20, 9.4)]), E),
    ("doc.fill", "M5 2.5h8V9h6v12.5H5zM14.5 2.5L19 7.5h-4.5z", F),
    ("doc.text", "M6 3h8l5 5v13H6zM14 3v5h5M9.5 13h6M9.5 17h6", S),
    ("doc.badge.plus", "M19 11V8l-5-5H5v18h7M14 3v5h5M18 15v6M15 18h6", S),
    ("folder.badge.plus", "M21 12V8H11L9 6H3v13h9M18 15v6M15 18h6", S),
    ("clipboard", "M9 5H5v16h14V5h-4M9 3h6v4H9z", S),
    ("paperclip", "M19.5 11.5l-7.8 7.8a5 5 0 0 1-7-7l8.3-8.3a3.3 3.3 0 0 1 4.7 4.7l-8.2 8.2a1.6 1.6 0 0 1-2.3-2.3l7.3-7.3", S),
    ("tray.fill", "M6 4h12l4 9v8H2v-8zM7.3 6L4.2 13H9l1 2.5h4l1-2.5h4.8L16.7 6z", E),
    ("gearshape.fill", gear(), E),
    ("sun.max.fill", circ(12, 12, 5) + sun_rays(12, 12, 7, 10.5), F),
    ("sun.min", circ(12, 12, 4) + "M12 5h.01M12 19h.01M5 12h.01M19 12h.01M7 7h.01M17 17h.01M7 17h.01M17 7h.01", S),
    ("moon.fill", "M21 14.5A9 9 0 1 1 9.5 3a7.5 7.5 0 0 0 11.5 11.5z", F),
    ("cloud.fill", CLOUD, F),
    ("cloud.rain", HIGH_CLOUD + "M8 18l-1 3M12.5 18l-1 3M17 18l-1 3", S),
    ("cloud.rain.fill", HIGH_CLOUD + outline([(8.2, 17), (6.9, 21.5)]) + outline([(12.7, 17), (11.4, 21.5)]) + outline([(17.2, 17), (15.9, 21.5)]), F),
    ("cloud.bolt", "M7 15a4 4 0 0 1-.5-8A6 6 0 0 1 18 6a4.5 4.5 0 0 1 0 9M13 11l-3 5h4l-2 5", S),
    ("cloud.bolt.fill", HIGH_CLOUD + "M12.5 16h4l-2 2.5h2.5L11.5 23l1.5-3.5h-2.5z", F),
    ("cloud.sun", LOW_CLOUD + "M12.5 8.2a4 4 0 1 1 6.3 4.5M16 2v1M22.5 9h-1M20.9 4.1l-.7.7M11.1 4.1l.7.7", S),
    ("cloud.sun.fill", LOW_CLOUD + "M11.5 8.3A4.5 4.5 0 1 1 20 12c-1-1.6-2.5-2.4-4-2.5-1-1-2.5-1.5-4.5-1.2z" + sun_rays(16, 8, 5.8, 8, 1.6, (-90, -135, -45, 0)), F),
    ("snowflake", flakes(), S),
    ("wind", "M3 9h11a3 3 0 1 0-3-3M3 13h15a3 3 0 1 1-3 3M3 17h7a2 2 0 1 1-2 2", S),
    ("drop", DROP, S),
    ("drop.fill", DROP, F),
    ("flame", FLAME, S),
    ("flame.fill", FLAME, F),
    ("leaf", LEAF + "M4 21c1.5-5 5-8.5 10-10.5", S),
    ("leaf.fill", LEAF + outline([(5.5, 21.5), (8, 15.5), (15, 9.5)], 1.6), E),
    ("bolt", "M13 2L4 14h7l-1 8 9-12h-7z", S),
    ("bell.slash", BELL + "M10 21h4M3 3l18 18", S),
    ("bell.badge", "M13 5.1A6 6 0 0 0 6 11v5l-2 2h16l-2-2v-3M10 21h4" + circ(18, 6, 2.5), S),
    ("bell.badge.fill", "M12.8 5.1A6 6 0 0 0 6 11v5l-2 2h16l-2-2v-4.5a5.5 5.5 0 0 1-5.2-6.4zM10 20h4a2 2 0 0 1-4 0z" + circ(18, 6, 4), F),
    ("eye.fill", "M12 4.5c7 0 11 7.5 11 7.5s-4 7.5-11 7.5S1 12 1 12s4-7.5 11-7.5z" + circ(12, 12, 4.2) + circ(12, 12, 2.2), E),
    ("person.2", circ(9, 8, 3.5) + "M2 20c0-4 3-6 7-6s7 2 7 6M15.5 4.8a3.5 3.5 0 0 1 0 6.4M18 14.5c2.5.7 4 2.5 4 5.5", S),
    ("person.2.fill", circ(9, 7.5, 4) + "M1 20.5c0-4.5 3.5-7 8-7s8 2.5 8 7zM15 3.9a4 4 0 0 1 0 7.2c1-2.2 1-5 0-7.2zM17 14c3.5.5 6 2.7 6 6.5h-4c0-2.7-.6-4.8-2-6.5z", F),
    ("person.badge.plus", circ(10, 8, 4) + "M2 21c0-4.4 3.6-7 8-7 1.2 0 2.4.2 3.4.6M18 14v6M15 17h6", S),
    ("person.crop.circle.fill", D + circ(12, 9.5, 3.4) + "M6 18c.9-2.4 3.2-3.8 6-3.8s5.1 1.4 6 3.8a8.5 8.5 0 0 1-12 0z", E),
    ("hand.thumbsup", THUMB + "M8 11H3.5v9H8", S),
    ("hand.thumbsup.fill", "M9 10.5l3.5-8c2 0 3.2 1.5 2.8 3.3L14.5 8.5H20a2 2 0 0 1 2 2.3l-1.2 8.4A2 2 0 0 1 18.8 21H9zM2.5 10.5h4.5V21H2.5z", F),
    ("face.smiling", C + "M8.5 14c1.8 2.5 5.2 2.5 7 0M9 9.5h.01M15 9.5h.01", S),
    ("star.leadinghalf.filled", half_star(), E),
    ("heart.slash", HEART + "M3 3l18 18", S),
    ("crown", CROWN, S),
    ("crown.fill", CROWN, F),
    ("trophy", "M7 4h10v6a5 5 0 0 1-10 0zM7 6H3.5c0 3 1.5 4.8 3.7 5M17 6h3.5c0 3-1.5 4.8-3.7 5M12 15v5M8 20h8", S),
    ("shield", SHIELD, S),
    ("shield.fill", SHIELD, F),
    ("checkmark.shield", SHIELD + "M8.5 12l2.5 2.5 4.5-5", S),
    ("checkmark.shield.fill", SHIELD + CHECK, E),
    ("checkmark.seal", seal() + "M8.5 12.2l2.5 2.5 4.5-5", S),
    ("checkmark.seal.fill", seal() + CHECK, E),
    ("pause", "M7 4h3v16H7zM14 4h3v16h-3z", S),
    ("stop", "M5 5h14v14H5z", S),
    ("play.circle", C + "M10 8l6 4-6 4z", S),
    ("play.circle.fill", D + "M9.5 7l8 5-8 5z", E),
    ("pause.circle", C + "M10 8.5v7M14 8.5v7", S),
    ("pause.circle.fill", D + "M8.5 7.5H11v9H8.5zM13 7.5h2.5v9H13z", E),
    ("record.circle", C + circ(12, 12, 4), S),
    ("forward.end.fill", "M5 5l11 7-11 7zM17 5h3v14h-3z", F),
    ("backward.end.fill", "M19 5L8 12l11 7zM4 5h3v14H4z", F),
    ("speaker.fill", SPEAKER, F),
    ("speaker.wave.2.fill", SPEAKER + outline(arc(12, 12, 5.5, -40, 40), 2) + outline(arc(12, 12, 9, -45, 45), 2), F),
    ("speaker.slash.fill", SPEAKER + plus_cut(19, 12, 4.2, 1.0, math.pi / 4), F),
    ("mic.fill", "M8 6a4 4 0 0 1 8 0v5a4 4 0 0 1-8 0z" + outline(arc(12, 11, 7, 180, 0)) + "M11 19h2v3h-2z", F),
    ("mic.slash", "M9 7V6a3 3 0 0 1 6 0v5M9 11a3 3 0 0 0 4.5 2.6M5 11a7 7 0 0 0 11 5.7M19 11c0 1-.2 2-.6 2.9M12 18v3M3 3l18 18", S),
    ("music.note", circ(8, 18, 3) + "M11 18V4l7 2v4l-7-2", S),
    ("headphones", "M4 18v-5a8 8 0 0 1 16 0v5M4 14h3v6H4zM17 14h3v6h-3z", S),
    ("video", "M3 6h12v12H3zM15 11l6-4v10l-6-4", S),
    ("video.fill", "M2 5.5h13v13H2zM16.5 10.5L22 6.5v11l-5.5-4z", F),
    ("camera.fill", "M2 7h4.5l2-3h7l2 3H22v13H2z" + circ(12, 13.2, 4.5) + circ(12, 13.2, 2.5), E),
    ("photo.on.rectangle", "M7 8h14v12H7zM7 17l4-4 3 3 3-2.5 4 3.5M17 11.5h.01M17 5V4H3v12h1", S),
    ("viewfinder", "M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5", S),
    ("qrcode", "M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h2v2h-2zM19 14h1M14 20h1M18.5 18.5h1.5v1.5h-1.5z", S),
    ("barcode", "M4 5v14M7.5 5v14M12 5v14M15.5 5v14M20 5v14", S),
    ("bookmark.slash", "M6 8v13l6-5 6 5v-3M8 3h10v10M3 3l18 18", S),
    ("tag.fill", "M2.5 12.5v-10h10l9.5 9.5-10 10z" + circ(7.2, 7.2, 1.7), E),
    ("flag.fill", "M4 2.5h15l-3 5.2 3 5.3H6v9H4z", F),
    ("paperplane.fill", "M22 2L2 11l7.5 3L18 6l-8 8.5L13 22z", F),
    ("location.fill", "M22 2L2 10.5l9.5 2L13.5 22z", F),
    ("mappin.and.ellipse", "M12 17s-4.5-4-4.5-8.3a4.5 4.5 0 0 1 9 0C16.5 13 12 17 12 17zM12 8.7h.01M6 15.5c-1.8.6-3 1.5-3 2.5 0 1.7 4 3 9 3s9-1.3 9-3c0-1-1.2-1.9-3-2.5", S),
    ("map", "M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2zM9 4v14M15 6v14", S),
    ("phone.fill", HANDSET, F),
    ("bubble.left.fill", "M3 4h18v13H9.5L3 21.5z", F),
    ("bubble.right", "M20 5H4v11h11l5 4z", S),
    ("bubble.left.and.bubble.right", "M3 4h12v8H7l-4 3zM18 9h3v11l-4-3H9v-2", S),
    ("cart.fill", "M2 3h3.5l.8 3H22l-2.5 10h-12L4.2 5H2z" + circ(9, 19.5, 1.8) + circ(17.5, 19.5, 1.8), F),
    ("bag", "M5 8h14l1 13H4zM8.5 11V7a3.5 3.5 0 0 1 7 0v4", S),
    ("creditcard.fill", "M2 5h20v3.5H2zM2 11h20v8H2zM5 14.5v1.8h5v-1.8z", E),
    ("briefcase.fill", "M2 7h6V4h8v3h6v6H2zM10 7h4V6h-4zM2 14.5h20V20H2z", E),
    ("gift.fill", "M2.5 7h8.7v4.5H2.5zM12.8 7h8.7v4.5h-8.7zM4 13h7.2v8.5H4zM12.8 13H20v8.5h-7.2zM12 6C10 2 5.5 2 6 4.5 6.3 6 9 6 12 6zM12 6c2-4 6.5-4 6-1.5C17.7 6 15 6 12 6z", F),
    ("clock.fill", D + outline([(12, 6.5), (12, 12.4), (15.6, 16)]), E),
    ("timer", "M12 13l-3-4M12 5a8 8 0 1 1-7.2 4.5M12 5v3", S),
    ("stopwatch", circ(12, 14, 7.5) + "M12 10v4M10 3h4M12 3v3.5M18.5 6.5l1.2 1.2", S),
    ("alarm", circ(12, 13, 7.5) + "M12 9v4l2.5 2M3 6l3-3M21 6l-3-3M6.5 19L5 21M17.5 19l1.5 2", S),
    ("hourglass", "M6 3h12M6 21h12M7.5 3v3.5L12 12l4.5-5.5V3M7.5 21v-3.5L12 12l4.5 5.5V21", S),
    ("power", "M12 3v8M7 6a8 8 0 1 0 10 0", S),
    ("battery.100", BATTERY + "M4.5 9.5h12v5h-12z", E),
    ("battery.25", BATTERY + "M4.5 9.5h3v5h-3z", E),
    ("desktopcomputer", "M3 4h18v12H3zM12 16v4M8 20h8", S),
    ("laptopcomputer", "M5 5h14v10H5zM2 19h20", S),
    ("iphone", "M7 2.5h10v19H7zM11 5h2", S),
    ("ipad", "M5 3h14v18H5zM10.5 18h3", S),
    ("applewatch", "M7 7h10v10H7zM9 7l.5-4h5l.5 4M9 17l.5 4h5l.5-4", S),
    ("tv", "M3 5h18v12H3zM8 20h8", S),
    ("keyboard", "M2 6h20v12H2zM6 10h.01M10 10h.01M14 10h.01M18 10h.01M8 14.5h8", S),
    ("cpu", "M6 6h12v12H6zM10 10h4v4h-4zM9 3v3M15 3v3M9 18v3M15 18v3M3 9h3M3 15h3M18 9h3M18 15h3", S),
    ("server.rack", "M3 4h18v7H3zM3 13h18v7H3zM7 7.5h.01M7 16.5h.01M12 7.5h5M12 16.5h5", S),
    ("externaldrive", "M5 6h14l2 8v5H3v-5zM3 14h18M17 16.5h.01", S),
    ("antenna.radiowaves.left.and.right", circ(12, 11, 1.5) + "M12 13v8M8 15a5.5 5.5 0 0 1 0-8M16 7a5.5 5.5 0 0 1 0 8M5 18a10 10 0 0 1 0-14M19 4a10 10 0 0 1 0 14", S),
    ("terminal", "M3 4h18v16H3zM7 9l3 3-3 3M12.5 15H17", S),
    ("curlybraces", "M9 4C6 4 7 7 7 9s-1 3-3 3c2 0 3 1 3 3s-1 5 2 5M15 4c3 0 2 3 2 5s1 3 3 3c-2 0-3 1-3 3s1 5-2 5", S),
    ("number", "M9.5 4l-2 16M16.5 4l-2 16M4.5 9h16M3.5 15h16", S),
    ("at", circ(12, 12, 3.5) + "M15.5 8.5V13a2.5 2.5 0 0 0 5 0v-1a8.5 8.5 0 1 0-3.5 6.9", S),
    ("percent", circ(7, 7, 2.8) + circ(17, 17, 2.8) + "M18.5 5.5l-13 13", S),
    ("dollarsign.circle", C + "M14.8 9.2C14.3 8.2 13.3 7.8 12 7.8c-1.6 0-2.8.8-2.8 2.1 0 3 5.8 1.3 5.8 4.2 0 1.3-1.3 2.1-3 2.1-1.4 0-2.5-.5-3-1.6M12 6v12", S),
    ("textformat", "M2.5 18L7.5 6l5 12M4.3 14h6.4M21 11v7" + circ(18, 14.7, 3), S),
    ("bold", "M7 4h6a4 4 0 0 1 0 8H7zM7 12h7a4 4 0 0 1 0 8H7z", S),
    ("italic", "M10 4h8M6 20h8M14 4l-4 16", S),
    ("underline", "M7 4v7a5 5 0 0 0 10 0V4M5 20h14", S),
    ("strikethrough", "M4 12h16M17 7.5C16.5 5.3 14.5 4 12 4 9 4 7 5.5 7 7.8c0 1.7 1 2.7 2.5 3.4M7 16.5c.5 2.2 2.5 3.5 5 3.5 3 0 5-1.5 5-3.8 0-.8-.2-1.5-.6-2.1", S),
    ("text.alignleft", "M4 6h16M4 10h10M4 14h16M4 18h10", S),
    ("text.aligncenter", "M4 6h16M7 10h10M4 14h16M7 18h10", S),
    ("text.alignright", "M4 6h16M10 10h10M4 14h16M10 18h10", S),
    ("list.number", "M10 5h11v2H10zM10 11h11v2H10zM10 17h11v2H10z" + DIGITS, F),
    ("checklist", "M3 6l1.8 1.8L8 4.5M3 13l1.8 1.8L8 11.5M3 20l1.8 1.8L8 18.5M12 6h9M12 13h9M12 20h9", S),
    ("scissors", circ(6, 6, 3) + circ(6, 18, 3) + "M8.5 7.7L20 17M8.5 16.3L20 7", S),
    ("paintbrush", "M20 3c-4 2-8 6-10 9.5l2 2C15.5 12.5 19 8.5 21 4zM8.5 14a3 3 0 0 0-3 3c0 1.8-1 3-2.5 3.5 4 1 8-.3 8-3.5a3 3 0 0 0-2.5-3z", S),
    ("wrench", "M20.5 7.5a5.5 5.5 0 0 1-7.5 6L6.5 20a2.1 2.1 0 0 1-3-3L10 10.5a5.5 5.5 0 0 1 6.5-7.3L13.5 6.5v3.5H17z", S),
    ("hammer", "M4 8c2-3.5 6-5 10-4l3 3 2-.5 2.5 2.5-3 3L16 9.5l.5-1-2-2-3 3zM11.5 9.5l-8 8 3 3 8-8", S),
    ("book", BOOK + "M12 6v14", S),
    ("book.fill", "M11.2 6C9 4.5 6 4 2.5 4v14.5c3.5 0 6.5.5 8.7 2zM12.8 6c2.2-1.5 5.2-2 8.7-2v14.5c-3.5 0-6.5.5-8.7 2z", F),
    ("graduationcap", "M12 4L1.5 9.5 12 15l10.5-5.5zM6 12v5c3 3 9 3 12 0v-5M22 10v6", S),
    ("building.2", "M4 21V4h9v17M13 9h7v12M2 21h20M7.5 8h2M7.5 12h2M7.5 16h2M16.5 13h.01M16.5 17h.01", S),
    ("car", "M3 17v-5l2.5-6h13L21 12v5zM3 12h18M7 14.5h.01M17 14.5h.01M5 17v2.5M19 17v2.5", S),
    ("airplane", "M10.5 9V4.5a1.5 1.5 0 0 1 3 0V9l8 5v2l-8-2.5V18l2.5 2v1.5L12 20.5l-4 1V20l2.5-2v-4.5l-8 2.5v-2z", S),
    ("bed.double", "M3 20v-7h18v7M3 17h18M5 13V6h14v7M8 13v-3h8v3", S),
    ("fork.knife", "M7 3v18M4 3v5a3 3 0 0 0 6 0V3M17 21V3c-2.5 1-3.5 5-3.5 10H17", S),
    ("cup.and.saucer", "M4 6h13v6a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5zM17 8h1.5a2.5 2.5 0 0 1 0 5H17M3 21h15", S),
    ("gamecontroller", "M7 7h10a5 5 0 0 1 5 5c0 4-1 6.5-3 6.5S16 15 14.5 15h-5C8 15 7 18.5 5 18.5S2 16 2 12a5 5 0 0 1 5-5zM8 9.5v3M6.5 11h3M15.5 10h.01M17.5 12h.01", S),
    ("ticket", "M3 6h18v4a2 2 0 0 0 0 4v4H3v-4a2 2 0 0 0 0-4zM14 6v2M14 11v2M14 16v2", S),
    ("circle.lefthalf.filled", D + "M12 4a8 8 0 0 1 0 16z", E),
    ("square.grid.3x3", "M4 4h16v16H4zM9.3 4v16M14.7 4v16M4 9.3h16M4 14.7h16", S),
    ("circle.grid.3x3.fill", dots((5, 12, 19), (5, 12, 19), 2.4), F),
    ("square.stack", "M4 10h16v11H4zM6 6.5h12M8 3h8", S),
    ("square.on.square", "M8 8h12v12H8zM16 8V4H4v12h4", S),
    ("rectangle", "M2.5 6h19v12h-19z", S),
    ("triangle", polygon(3, 10, cy=14), S),
    ("triangle.fill", polygon(3, 11, cy=14), F),
    ("diamond", polygon(4, 10), S),
    ("hexagon", polygon(6, 10), S),
    ("lightbulb.fill", "M12 2a7 7 0 0 0-4.2 12.6c1 .8 1.7 1.7 1.7 2.9h5c0-1.2.7-2.1 1.7-2.9A7 7 0 0 0 12 2zM9.5 19h5v1.5a2.5 2 0 0 1-5 0z", F),
    ("chart.pie", "M10.5 4a8.5 8.5 0 1 0 9.5 9.5h-9.5zM14 3.5a7 7 0 0 1 6.5 6.5H14z", S),
    ("chart.bar.fill", "M3 13h4.5v8H3zM9.75 3h4.5v18h-4.5zM16.5 8H21v13h-4.5z", F),
    ("chart.line.uptrend.xyaxis", "M4 3v17h17M7.5 15l4-5 3 3L20 6M16 6h4v4", S),
]

# More of them, many made of those above: moved() into a circle or turned over, struck through, or with a badge.
def path_of(name):
    return next(d for s, d, _ in SYMBOLS if s == name)

def moved(d, s=1.0, dx=0.0, dy=0.0, flipx=False, flipy=False):
    """Path `d`, `s` times as large about the middle of the box, turned over across or down, then moved."""
    import re
    x = y = x0 = y0 = 0.0
    fx, fy = -s if flipx else s, -s if flipy else s
    def at(px, py):
        return f"{12 + (px - 12) * fx + dx:.2f} {12 + (py - 12) * fy + dy:.2f}"
    out = []
    for verb, rest in re.findall(r"([A-Za-z])([^A-Za-z]*)", d):
        up, rel = verb.upper(), verb.islower()
        if up == "Z":
            out.append("z")
            x, y = x0, y0
            continue
        size = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "A": 7}[up]
        nums = [float(v) for v in re.findall(r"-?(?:\d+\.\d*|\.\d+|\d+)", rest)]
        assert nums and len(nums) % size == 0, (verb, rest)
        for i in range(0, len(nums), size):
            v = nums[i:i + size]
            bx, by = (x, y) if rel else (0.0, 0.0)
            if up == "H":
                x = bx + v[0]
                out.append("L" + at(x, y))
            elif up == "V":
                y = by + v[0]
                out.append("L" + at(x, y))
            elif up == "A":
                x, y = bx + v[5], by + v[6]
                sweep = int(v[4]) ^ (flipx != flipy)
                out.append(f"A{v[0] * s:.2f} {v[1] * s:.2f} 0 {int(v[3])} {sweep} {at(x, y)}")
            else:
                pts = [(bx + v[k], by + v[k + 1]) for k in range(0, size, 2)]
                x, y = pts[-1]
                name = "L" if up == "M" and i > 0 else up
                out.append(name + " ".join(at(*p) for p in pts))
                if name == "M":
                    x0, y0 = x, y
    return "".join(out)

def spark(cx, cy, r):
    """A star of four points with hollow sides."""
    k = r * 0.18
    return (f"M{cx:g} {cy - r:g}C{cx + k:g} {cy - k:g} {cx + k:g} {cy - k:g} {cx + r:g} {cy:g}"
            f"C{cx + k:g} {cy + k:g} {cx + k:g} {cy + k:g} {cx:g} {cy + r:g}"
            f"C{cx - k:g} {cy + k:g} {cx - k:g} {cy + k:g} {cx - r:g} {cy:g}"
            f"C{cx - k:g} {cy - k:g} {cx - k:g} {cy - k:g} {cx:g} {cy - r:g}z")

def cog(cx, cy, r, hole):
    """A small gear."""
    pts = []
    for t in range(8):
        a = t * math.pi / 4
        for da, q in ((-0.36, 0.72), (-0.2, 1.0), (0.2, 1.0), (0.36, 0.72)):
            pts.append((cx + r * q * math.cos(a + da), cy + r * q * math.sin(a + da)))
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "z" + circ(cx, cy, hole)

def rects(xs, ys, w, h):
    return "".join(f"M{x:g} {y:g}h{w:g}v{h:g}h{-w:g}z" for y in ys for x in xs)

SLASH = "M3 3l18 18"
SLASH_CUT = outline([(3, 3), (21, 21)])
SQUARE = "M4 4h16v16H4z"
BIG_SQUARE = "M3 3h18v18H3z"
APP = "M8 3.5h8A4.5 4.5 0 0 1 20.5 8v8a4.5 4.5 0 0 1-4.5 4.5H8A4.5 4.5 0 0 1 3.5 16V8A4.5 4.5 0 0 1 8 3.5z"
OCTAGON = polygon(8, 9.6, 22.5)
# Badges, at the lower right, and a circle open there.
ADD, LESS = "M18 15v6M15 18h6", "M15 18h6"
DONE, WRONG = "M14.5 18.5l2.5 2.5 4.5-5.5", "M15.5 15.5l5 5M20.5 15.5l-5 5"
ALERT = "M18 14.5v3M18 21h.01"
def cogwheel(cx, cy, r=2.2, teeth=4.6):
    """A gear small enough for a badge: a ring, and a dot for each tooth."""
    return circ(cx, cy, r) + "".join(f"M{x:.1f} {y:.1f}h.01" for x, y in arc(cx, cy, teeth, 0, 315, 7))
COG = cogwheel(17.5, 17.5)
OPEN_RING = "M20.9 11A9 9 0 1 0 11 20.9"
LOCK_SMALL = "M9 11.5h6V16H9zM10.3 11.5V10a1.7 1.7 0 0 1 3.4 0v1.5"
LOCK_CUT = "M8.5 11h7v5.5h-7z" + outline([(10, 11)] + arc(12, 9.4, 2, 180, 360, 8) + [(14, 11)], 1.4)
PHONE = path_of("phone")
CARD_BOX = "M12 2.5l8.5 4.6v9.8L12 21.5l-8.5-4.6V7.1zM3.5 7.1L12 11.7l8.5-4.6M12 11.7v9.8"
HAND = ("M7 12.5V6.5a1.5 1.5 0 0 1 3 0V11 4.5a1.5 1.5 0 0 1 3 0V11 5.5a1.5 1.5 0 0 1 3 0V12 8.5a1.5 1.5 0 0 1 3 0V15"
        "a6.5 6.5 0 0 1-12 3.5L3.8 14a1.6 1.6 0 0 1 2.6-1.8z")
QUOTE = "M10.3 6.2C6 7.2 3.5 10 3.5 14.2a3.4 3.4 0 1 0 3.9-3.3c.2-1.3 1.2-2.4 3.4-3z"
SIDE_PERSON = circ(4.6, 9.2, 1.9) + "M1.5 17.5c0-2 1-3.4 2.7-3.9"
SIDE_FILLED = circ(4.6, 9, 2.6) + "M.7 18.5c0-3.2 1.7-5.3 4.2-5.3.7 0 1.3.2 1.8.5-1.4 1.2-2.3 2.8-2.5 4.8z"
TRAY_LOW = "M3 13.5h5L9.2 16h5.6L16 13.5h5V20H3z"
DOLLAR_CUT = outline(arc(12, 9.7, 2.4, -25, -270, 12) + arc(12, 14.5, 2.4, -90, 155, 12)[1:], 1.6) + "M11.2 5h1.6v1.5h-1.6zM11.2 17.7h1.6v1.5h-1.6z"
WRENCH = "M20.8 6.7l-3 3-3.3-3.3 3-3a4.7 4.7 0 0 0-5.9 5.9L3.5 17.2l3.3 3.3 8.1-8.1a4.7 4.7 0 0 0 5.9-5.7z"

SYMBOLS += [
    ("arrow.down.left", "M18 6L6 18M15 18H6V9", S),
    ("arrow.down.right", "M6 6l12 12M9 18h9V9", S),
    ("arrow.up.left", "M18 18L6 6M15 6H6v9", S),
    ("arrow.down.right.and.arrow.up.left", "M4 4l6.5 6.5M10.5 4.5v6h-6M20 20l-6.5-6.5M13.5 19.5v-6h6", S),
    ("arrow.down.to.line", "M12 3v13M6.5 10.5L12 16l5.5-5.5M4 21h16", S),
    ("arrow.up.to.line", "M12 21V8M6.5 13.5L12 8l5.5 5.5M4 3h16", S),
    ("arrow.left.and.right", "M3 12h18M7 8l-4 4 4 4M17 8l4 4-4 4", S),
    ("arrow.up.and.down", "M12 3v18M8 7l4-4 4 4M8 17l4 4 4-4", S),
    ("arrow.up.and.down.and.arrow.left.and.right",
     "M12 2.5v19M2.5 12h19M9.5 5L12 2.5 14.5 5M9.5 19l2.5 2.5 2.5-2.5M5 9.5L2.5 12 5 14.5M19 9.5l2.5 2.5-2.5 2.5", S),
    ("arrow.triangle.branch", circ(6, 5, 2) + circ(6, 19, 2) + "M6 7v10M6 15c0-4 11.5-2 11.5-9M14 8.5L17.5 5 21 8.5", S),
    ("arrow.triangle.merge", "M5 21c0-6 7-5 7-11V4M19 21c0-6-7-5-7-11M8 8l4-4 4 4", S),
    ("arrow.turn.down.right", "M5 4v7a4 4 0 0 0 4 4h11M15.5 10.5L20 15l-4.5 4.5", S),
    ("arrow.uturn.left", path_of("arrow.uturn.backward"), S),
    ("arrow.uturn.right", path_of("arrow.uturn.forward"), S),
    ("gobackward", "M11.5 4.5A8 8 0 1 1 4 12.5M15 1.5l-3.5 3 3.5 3", S),
    ("goforward", "M12.5 4.5A8 8 0 1 0 20 12.5M9 1.5l3.5 3-3.5 3", S),
    ("gobackward.10", "M11.5 4.5A8 8 0 1 1 4 12.5M15 1.5l-3.5 3 3.5 3M8.5 11l1.3-1v6M14 10c-2 0-2 6 0 6s2-6 0-6z", S),
    ("goforward.10", "M12.5 4.5A8 8 0 1 0 20 12.5M9 1.5l3.5 3-3.5 3M8.8 11l1.3-1v6M14.3 10c-2 0-2 6 0 6s2-6 0-6z", S),
    ("backward", path_of("backward.fill"), S),
    ("forward", path_of("forward.fill"), S),
    ("bag.badge.plus", "M19.5 11L19.3 8H4.7L3.7 21H12M8.5 11V6.5a3.5 3.5 0 0 1 7 0V11" + ADD, S),
    ("bag.fill", "M3.7 7.5h16.6L21.5 22h-19z" + outline([(8, 7.5)] + arc(12, 6, 4, 180, 360) + [(16, 7.5)]), F),
    ("banknote", "M2.5 6h19v12h-19z" + circ(12, 12, 2.7) + "M6 12h.01M18 12h.01", S),
    ("banknote.fill", "M1 5h22v14H1z" + circ(12, 12, 3.4) + circ(4.8, 12, 1.2) + circ(19.2, 12, 1.2), E),
    ("basket", "M3 10h18l-2.5 10h-13zM7.5 10L11 4M16.5 10L13 4M9.5 14v2M14.5 14v2", S),
    ("basket.fill", "M2 9.5h20L19 21.5H5z" + outline([(7, 9.5), (10.8, 3)]) + outline([(13.2, 3), (17, 9.5)]), F),
    ("bell.and.waves.left.and.right", "M7.5 16v-4.5a4.5 4.5 0 0 1 9 0V16l1.5 2H6zM10.5 21h3M5 4.5A9 9 0 0 0 2.5 9.5M19 4.5a9 9 0 0 1 2.5 5", S),
    ("bell.circle", C + "M8.5 14.5v-3a3.5 3.5 0 0 1 7 0v3l1 1h-9z", S),
    ("bolt.circle", C + "M12.8 6.8L8.8 13h3l-.6 4.2 4-6.2h-3z", S),
    ("bolt.slash", path_of("bolt") + SLASH, S),
    ("bookmark.circle", C + "M9.3 7.8h5.4v8.4L12 14l-2.7 2.2z", S),
    ("building", "M6 21V3h12v18M4 21h16M10 7h.01M14 7h.01M10 11h.01M14 11h.01M10.5 21v-5h3v5", S),
    ("building.2.fill", "M3 2.5h11.5V22H3zM16 8.5h5.5V22H16z" + rects((5.7, 9.8), (6, 10, 14), 2, 2) + rects((17.8,), (12, 16), 1.9, 1.9), E),
    ("building.columns", "M3 8.5L12 3l9 5.5zM5.5 9v8M10 9v8M14 9v8M18.5 9v8M3 20.5h18", S),
    ("calendar.badge.plus", "M20 11V5H4v15h7M4 10h16M8 3v4M16 3v4" + ADD, S),
    ("calendar.badge.clock", "M20 10V5H4v15h6M4 10h16M8 3v4M16 3v4" + circ(17.5, 17.5, 4.5) + "M17.5 15.3v2.4l1.5 1", S),
    ("calendar.circle", C + "M8 8.5h8V16H8zM8 11.3h8", S),
    ("cart.badge.plus", "M2.5 4h2L7 15h11.5l1-4M8.5 19.5h.01M17.5 19.5h.01M16.5 2.5v6M13.5 5.5h6", S),
    ("cart.badge.minus", "M2.5 4h2L7 15h11.5l1-4M8.5 19.5h.01M17.5 19.5h.01M13.5 5.5h6", S),
    ("chart.bar.xaxis", "M3 18h18M6.5 14v-3.5M12 14V4M17.5 14V7.5M6.5 21.5h.01M12 21.5h.01M17.5 21.5h.01", S),
    ("chart.line.downtrend.xyaxis", "M4 3v17h17M7.5 6l4 5 3-3 5.5 7M16 15h4v-4", S),
    ("chart.xyaxis.line", "M4 3v17h17M7.5 15.5l3.5-5 3.5 2.5L20 6", S),
    ("chart.pie.fill", "M10.5 3.2A9 9 0 1 0 20.8 13.5H10.5zM13 2.5a8.5 8.5 0 0 1 8.5 8.5H13z", F),
    ("chevron.compact.down", "M4 10l8 4 8-4", S),
    ("chevron.left.2", "M11.5 5l-7 7 7 7M19.5 5l-7 7 7 7", S),
    ("chevron.right.2", "M4.5 5l7 7-7 7M12.5 5l7 7-7 7", S),
    ("chevron.left.circle", C + "M13.5 8l-4 4 4 4", S),
    ("chevron.up.circle", C + "M8 13.5l4-4 4 4", S),
    ("circle.dashed", "".join("M{0[0]:.1f} {0[1]:.1f}A9 9 0 0 1 {1[0]:.1f} {1[1]:.1f}".format(*arc(12, 12, 9, a - 12, a + 12, 1)) for a in range(0, 360, 45)), S),
    ("clock.arrow.circlepath", "M4 12.5a8.2 8.2 0 1 1 2.6 5.6M1.5 9.5l2.6 3 3-2.5M12.2 7.5V12.5l3 1.8", S),
    ("clock.badge.checkmark", OPEN_RING + "M12 7v5l2 1.2" + DONE, S),
    ("clock.badge.exclamationmark", OPEN_RING + "M12 7v5l2 1.2" + ALERT, S),
    ("command", "M9 9h6v6H9zM9 9H6.5A2.5 2.5 0 1 1 9 6.5zM15 9V6.5A2.5 2.5 0 1 1 17.5 9zM15 15h2.5a2.5 2.5 0 1 1-2.5 2.5zM9 15v2.5A2.5 2.5 0 1 1 6.5 15z", S),
    ("control", "M5 14.5l7-7 7 7", S),
    ("option", "M3 5h5.5l7.5 14h5M14 5h7", S),
    ("shift", "M12 3L3 12.5h5V20h8v-7.5h5z", S),
    ("escape", "M12 3.5A8.5 8.5 0 1 1 3.5 12M13 13L4 4M4 10V4h6", S),
    ("crop", "M7 2v15h15M2 7h15v15", S),
    ("cube", CARD_BOX, S),
    ("cube.fill", "M12 1.5l8.6 4.9L12 11.2 3.4 6.4zM2.5 8l8.6 4.9v9.6L2.5 17.6zM21.5 8l-8.6 4.9v9.6l8.6-4.9z", F),
    ("delete.left", "M8.5 5H21v14H8.5L2.5 12zM12 9.5l5 5M17 9.5l-5 5", S),
    ("display", "M3 4h18v12H3zM12 16v4M8 20h8", S),
    ("doc.plaintext", "M5 3h14v18H5zM9 8h6M9 12h6M9 16h3", S),
    ("doc.richtext", "M5 3h14v18H5zM8.5 7h7M8.5 17.5h7M8.5 14l2.5-3.5 1.8 2 1-1L15.5 14z", S),
    ("doc.text.fill", path_of("doc.fill") + rects((8,), (12, 16), 8, 1.7), E),
    ("doc.text.magnifyingglass", "M18 9V8l-5-5H5v18h5M13 3v5h5M8.5 12.5h1.5" + circ(16, 16, 3.7) + "M18.7 18.7l3 3", S),
    ("doc.zipper", "M6 3h8l5 5v13H6zM14 3v5h5M10 6.5h.01M10 10h.01M10 13.5h.01M10 17v.5", S),
    ("doc.badge.gearshape", "M19 11V8l-5-5H5v18h6M14 3v5h5" + COG, S),
    ("folder.badge.gearshape", "M21 11V8H11L9 6H3v13h8" + COG, S),
    ("folder.badge.minus", "M21 12V8H11L9 6H3v13h9" + LESS, S),
    ("externaldrive.badge.plus", "M21 11.5L18 5H6l-3 8v6h8M3 13h9" + ADD, S),
    ("externaldrive.fill", "M5.5 4h13l3 7.5h-19zM2 13h20v7H2z" + circ(18, 16.5, 1.2), E),
    ("dollarsign", "M16.5 8c-.4-1.9-2-3-4.5-3-2.7 0-4.5 1.3-4.5 3.3 0 4.7 9.3 2.3 9.3 7.2 0 2.2-2 3.5-4.8 3.5-2.7 0-4.6-1.2-5-3.2M12 2.5v19", S),
    ("dollarsign.circle.fill", D + DOLLAR_CUT, E),
    ("eurosign.circle", C + "M15.5 8.7a4.3 4.3 0 1 0 0 6.6M7 11h5.5M7 13.4h5", S),
    ("ellipsis.bubble", path_of("bubble.left") + "M8 11h.01M12 11h.01M16 11h.01", S),
    ("envelope.badge", "M14 6H3v12h18v-6M3 6l9 7 4-3" + circ(19.5, 6, 2.5), S),
    ("envelope.badge.fill", "M2.5 5h11.4a5.6 5.6 0 0 0 7.6 6.2V19h-19z" + outline([(3.4, 7), (11, 12.8), (14.6, 10.1)], 1.5) + circ(19.3, 6, 3.7), E),
    ("equal", "M5 9h14M5 15h14", S),
    ("eraser", "M9 20l-6-6L13.5 3.5l7 7L11 20zM8 9l7 7M9 20h12", S),
    ("exclamationmark", "M12 4v10.5M12 19.5h.01", S),
    ("questionmark", "M8 8.5a4 4 0 1 1 6 3.4c-1.3.8-2 1.6-2 2.9v.5M12 19.5h.01", S),
    ("exclamationmark.lock", "M5 11h14v10H5zM8 11V7a4 4 0 0 1 8 0v4M12 14v1.5M12 18.3h.01", S),
    ("exclamationmark.octagon", OCTAGON + "M12 7.5v5.5M12 16.5h.01", S),
    ("exclamationmark.shield", SHIELD + "M12 7.5v5.5M12 16.5h.01", S),
    ("xmark.octagon", OCTAGON + "M9 9l6 6M15 9l-6 6", S),
    ("xmark.octagon.fill", polygon(8, 10.8, 22.5) + CROSS, E),
    ("xmark.square", SQUARE + "M9 9l6 6M15 9l-6 6", S),
    ("xmark.square.fill", BIG_SQUARE + CROSS, E),
    ("minus.square", SQUARE + "M8 12h8", S),
    ("plus.app", APP + "M12 8v8M8 12h8", S),
    ("questionmark.app", APP + "M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .8-1 1.5v.7M12 17h.01", S),
    ("eyedropper", "M11.5 7.5l5 5M13 9l-8 8-1 3 3-1 8-8M14 10l4-4.8a2 2 0 0 1 2.8 2.8L16 12", S),
    ("faceid", "M4 8V4h4M16 4h4v4M20 16v4h-4M8 20H4v-4M8.5 9v1M15.5 9v1M12.3 9v4h-1M9 15.8c1.8 1.4 4.2 1.4 6 0", S),
    ("touchid", "M5.5 19.5C6.8 17.5 7.5 15 7.5 12a4.5 4.5 0 0 1 9 0c0 3-.3 5.5-1 8M12 12c0 3.8-.5 6.5-1.8 9.5M3.5 14.5V12a8.5 8.5 0 0 1 17 0v3", S),
    ("film", "M3 4h18v16H3zM7.5 4v16M16.5 4v16M3 9.3h4.5M3 14.7h4.5M16.5 9.3H21M16.5 14.7H21M7.5 12h9", S),
    ("function", "M14 4.5c-3-1.5-4.5.5-5 3.5L7.5 17c-.4 2.5-1.7 3.7-4 3M6 10h6.5M14.5 12l6 7M20.5 12l-6 7", S),
    ("gear", circ(12, 12, 6) + rays() + circ(12, 12, 1.2), S),
    ("gearshape.2", cog(8.5, 8.5, 6.8, 1.9) + cogwheel(18, 18, 1.8, 4.2), S),
    ("hand.raised", HAND, S),
    ("hand.raised.fill", HAND, F),
    ("hand.thumbsdown", moved(path_of("hand.thumbsup"), flipy=True), S),
    ("hand.thumbsdown.fill", moved(path_of("hand.thumbsup.fill"), flipy=True), F),
    ("heart.circle", C + moved(HEART, 0.5, dy=0.4), S),
    ("house.circle", C + "M7.5 11.7L12 7.6l4.5 4.1M9 11.5V16h6v-4.5", S),
    ("location.circle", C + moved(path_of("location"), 0.48, -0.4, 0.4), S),
    ("pencil.circle", C + moved(path_of("pencil"), 0.5), S),
    ("magnifyingglass.circle", C + circ(11, 11, 3) + "M13.5 13.5l2.7 2.7", S),
    ("star.circle", C + moved(STAR, 0.5), S),
    ("star.circle.fill", D + moved(STAR, 0.66), E),
    ("mic.circle.fill", D + "M10 8.3a2 2 0 0 1 4 0v3.5a2 2 0 0 1-4 0z" + outline(arc(12, 11.8, 3.8, 5, 175, 10), 1.4) + "M11.3 16.3h1.4v2.2h-1.4z", E),
    ("highlighter", "M9.5 13.5L18 3.5l3.5 3L13 16.5zM9.5 13.5L7 19l6-2.5M3 21h7", S),
    ("increase.indent", "M4 5h16M12 9.7h8M12 14.3h8M4 19h16M4 9.5L7 12l-3 2.5", S),
    ("decrease.indent", "M4 5h16M12 9.7h8M12 14.3h8M4 19h16M7 9.5L4 12l3 2.5", S),
    ("lightbulb.slash", path_of("lightbulb") + SLASH, S),
    ("star.slash", STAR + SLASH, S),
    ("location.slash", path_of("location") + SLASH, S),
    ("lock.slash", path_of("lock") + SLASH, S),
    ("pencil.slash", path_of("pencil") + SLASH, S),
    ("wifi.slash", path_of("wifi") + SLASH, S),
    ("video.slash", path_of("video") + SLASH, S),
    ("video.slash.fill", path_of("video.fill") + SLASH_CUT, E),
    ("mic.slash.fill", path_of("mic.fill") + SLASH_CUT, E),
    ("wifi.exclamationmark", "M2 9a15 15 0 0 1 20 0M5.5 12.5a10 10 0 0 1 8.5-2.3M9 16a5 5 0 0 1 4-1.1M12 19.5h.01M18.5 12.5V17M18.5 20.5h.01", S),
    ("link.badge.plus", moved(path_of("link"), 0.85, -2, -2) + ADD, S),
    ("list.bullet.indent", "M9 5h11M13 12h7M9 19h11M4.5 5h.01M8.5 12h.01M4.5 19h.01", S),
    ("list.bullet.rectangle", "M3 4h18v16H3zM11 9h6M11 15h6M7 9h.01M7 15h.01", S),
    ("list.dash", "M10 6h10M10 12h10M10 18h10M4 6h2M4 12h2M4 18h2", S),
    ("list.star", moved(STAR, 0.3, -7, -6) + "M11 6h9M11 12h9M11 18h9M5 12h.01M5 18h.01", S),
    ("lock.open.fill", "M5 10.5h14V21H5z" + outline([(8, 10.5)] + arc(12, 7, 4, 180, 345)), F),
    ("lock.rotation", "M20.5 12A8.5 8.5 0 1 1 18 6M20.5 2.5V6.5h-4" + LOCK_SMALL, S),
    ("lock.shield", SHIELD + LOCK_SMALL, S),
    ("lock.shield.fill", "M12 1.5l9 3.3v6.4c0 5.6-3.7 9.5-9 11.6-5.3-2.1-9-6-9-11.6V4.8z" + LOCK_CUT, E),
    ("map.fill", "M2.5 5.5L8 3v15.5L2.5 21zM9.5 3l5 2.5V21l-5-2.5zM16 5.5L21.5 3v15.5L16 21z", F),
    ("megaphone", "M4 9.5v5l3 .5 12 4V5L7 9zM8 15.5l1.5 4.5h3L11 16.5M22 11v2", S),
    ("minus.magnifyingglass", path_of("magnifyingglass") + "M8 10.5h5", S),
    ("plus.magnifyingglass", path_of("magnifyingglass") + "M8 10.5h5M10.5 8v5", S),
    ("moon.stars", moved(path_of("moon"), 0.85, -2, 2) + "M17.5 3v4M15.5 5h4M20.5 10.5h.01", S),
    ("moon.stars.fill", moved(path_of("moon.fill"), 0.85, -2, 2) + spark(17, 5, 3.6) + spark(21, 11, 2.2), F),
    ("network", circ(12, 4.5, 2) + circ(4.5, 19, 2) + circ(19.5, 19, 2) + circ(12, 13, 2) + "M12 6.5V11M10.3 14.2L6 17.6M13.7 14.2L18 17.6", S),
    ("newspaper", "M3 5h14v15H5a2 2 0 0 1-2-2zM17 9.5h4V18a2 2 0 0 1-4 0M6.5 9h7M6.5 12.5h7M6.5 16h4", S),
    ("note.text", "M4 4h16v11l-5 5H4zM20 15h-5v5M8 8.5h8M8 12.5h4", S),
    ("paintpalette", "M12 3a9 9 0 0 0 0 18c1.7 0 2.2-1.1 1.7-2.3-.7-1.7.2-2.7 1.9-2.7H18a3 3 0 0 0 3-3.4C20.5 7 16.7 3 12 3zM7.5 12.5h.01M9.2 8h.01M14 7.2h.01M17.5 10.5h.01", S),
    ("person.3", circ(12, 8.5, 3) + "M6.5 19.5c0-3.3 2.5-5.5 5.5-5.5s5.5 2.2 5.5 5.5" + SIDE_PERSON + moved(SIDE_PERSON, flipx=True), S),
    ("person.3.fill", circ(12, 8, 3.7) + "M5.6 20.5c0-4.2 2.8-7 6.4-7s6.4 2.8 6.4 7z" + SIDE_FILLED + moved(SIDE_FILLED, flipx=True), F),
    ("person.badge.minus", circ(10, 8, 4) + "M2 21c0-4.4 3.6-7 8-7 1.2 0 2.4.2 3.4.6M15 17h6", S),
    ("person.crop.circle.badge.plus", OPEN_RING + circ(12, 10, 3) + "M6.2 18.4c1.2-2 3-3.2 5.3-3.4" + ADD, S),
    ("person.crop.square", SQUARE + circ(12, 10, 3) + "M6.5 19.5c.8-2.7 2.9-4 5.5-4s4.7 1.3 5.5 4", S),
    ("person.fill.checkmark", circ(9, 7.5, 4.4) + "M1 21c0-4.7 3.4-7.8 8-7.8 1.6 0 3 .4 4.3 1.1L11 17l4 4z" + outline([(13.5, 17), (16.5, 20), (22.3, 13)]), F),
    ("person.fill.xmark", circ(9, 7.5, 4.4) + "M1 21c0-4.7 3.4-7.8 8-7.8 1.6 0 3 .4 4.3 1.1L15 17.5 12.5 21z" + moved(CROSS, 0.95, 6.8, 5.5), F),
    ("person.text.rectangle", "M2.5 5h19v14h-19z" + circ(8, 10, 1.9) + "M5 15.8c.3-1.6 1.4-2.4 3-2.4s2.7.8 3 2.4M14.5 10H18M14.5 14H18", S),
    ("personalhotspot", circ(8.3, 12, 5) + circ(15.7, 12, 5), S),
    ("phone.arrow.down.left", PHONE + "M20.5 3.5L15 9M19.5 9H15V4.5", S),
    ("phone.arrow.up.right", PHONE + "M15 9l5.5-5.5M16 3.5h4.5V8", S),
    ("phone.badge.plus", PHONE + "M18 3v6M15 6h6", S),
    ("phone.down", "M2.5 14.5C2.5 11 7 8.5 12 8.5s9.5 2.5 9.5 6v2.5l-5-1-.8-3c-2.4-.7-5-.7-7.4 0l-.8 3-5 1z", S),
    ("phone.down.fill", "M1.5 14.5C1.5 10.5 6.5 7.5 12 7.5s10.5 3 10.5 7v3.5l-7-1.4-.8-3c-1.8-.4-3.6-.4-5.4 0l-.8 3-7 1.4z", F),
    ("pin", "M8.5 3h7M10 3v6.5L6 14.5h12L14 9.5V3M12 14.5V21.5", S),
    ("pin.fill", "M7.5 2h9v2H15v5.2l4.5 6h-15l4.5-6V4H7.5zM11 15.2h2V22.5h-2z", F),
    ("pin.slash", "M8.5 3h7M10 3v6.5L6 14.5h12L14 9.5V3M12 14.5V21.5" + SLASH, S),
    ("printer.fill", "M7 2.5h10V7H7zM3 8h18v10h-3.5v-4h-11v4H3zM8 15.5h8v6H8z", F),
    ("puzzlepiece", "M4 8h4.5C7 3.8 14 3.8 12.5 8H17v4c4.2-1.5 4.2 5.5 0 4v5H4v-5c3.2 1.2 3.2-5.2 0-4z", S),
    ("puzzlepiece.fill", "M3 7h4.8C6.3 1.8 14.7 1.8 13.2 7H18v4.3c5.2-1.5 5.2 6.9 0 5.4V22H3v-5.3c3.7 1 3.7-6.4 0-5.4z", F),
    ("quote.opening", QUOTE + moved(QUOTE, dx=10), F),
    ("quote.closing", moved(QUOTE, flipx=True, flipy=True) + moved(QUOTE, dx=-10, flipx=True, flipy=True), F),
    ("receipt", "M5 3l2.3 1.5L9.7 3 12 4.5 14.3 3l2.4 1.5L19 3v18l-2.3-1.5-2.4 1.5L12 19.5 9.7 21l-2.4-1.5L5 21zM9 9.5h6M9 14h6", S),
    ("rectangle.expand.vertical", "M4 9.5h16v5H4zM9.5 4.5L12 2l2.5 2.5M9.5 19.5L12 22l2.5-2.5", S),
    ("rectangle.grid.1x2", "M3 4h18v6.5H3zM3 13.5h18V20H3z", S),
    ("rectangle.split.2x1", "M3 5h18v14H3zM12 5v14", S),
    ("rectangle.split.3x1", "M3 5h18v14H3zM9 5v14M15 5v14", S),
    ("rectangle.stack", "M3 10h18v10.5H3zM5 6.5h14M7.5 3h9", S),
    ("square.stack.fill", "M3 9h18v12.5H3zM5 5.5h14v2H5zM7.5 2.5h9v1.7h-9z", F),
    ("square.fill.on.square", "M8.5 8.5H22V22H8.5zM2 2h13.5v5h-2V4H4v9.5h3v2H2z", F),
    ("square.split.2x2", "M4 4h16v16H4zM12 4v16M4 12h16", S),
    ("square.dashed", "M4 8V4h4M16 4h4v4M20 16v4h-4M8 20H4v-4M11.5 4h1M11.5 20h1M4 11.5v1M20 11.5v1", S),
    ("repeat.1", path_of("repeat") + "M11 10.5l1.5-1V15", S),
    ("return", "M20 5v6a3 3 0 0 1-3 3H4M8.5 9.5L4 14l4.5 4.5", S),
    ("rotate.left", "M4 11h10v10H4zM9.5 2.5L7 5l2.5 2.5M7 5h7.5A5.5 5.5 0 0 1 20 10.5V13", S),
    ("rotate.right", moved("M4 11h10v10H4zM9.5 2.5L7 5l2.5 2.5M7 5h7.5A5.5 5.5 0 0 1 20 10.5V13", flipx=True), S),
    ("ruler", "M2 16L16 2l6 6L8 22zM6 12l2.5 2.5M9.5 8.5L12 11M13 5l2.5 2.5", S),
    ("scanner", "M3 13h18v6H3zM3.5 12.5L19 5M7 16h.01M11 16h6", S),
    ("shippingbox", CARD_BOX + "M7.7 4.8l8.5 4.6v3.5", S),
    ("shippingbox.fill", "M12 1.5l3.2 1.8-8.6 4.9-3.2-1.8zM17 4.3l3.6 2.1-8.6 4.8-3.6-2zM2.5 8l8.6 4.9v9.6L2.5 17.6zM21.5 8l-8.6 4.9v9.6l8.6-4.9z", F),
    ("sidebar.right", "M3 4h18v16H3zM15 4v16", S),
    ("signature", "M3 16.5c3-1 7-8.5 6-11.5-.7-2-3 .5-3 5 0 5 2.5 7 4.5 3.5.8-1.5 1.5-2.5 2-1.5.5 1.5 1 2 2 .8.8-1 1.5-.8 2 .2.5.8 1.5 1 4.5.5M3 21h18", S),
    ("slider.vertical.3", "M6 4v16M12 4v16M18 4v16M4 8h4M10 15h4M16 10h4", S),
    ("sparkles", spark(10, 13, 8.5) + spark(18.5, 5, 4) + spark(19, 19.5, 3), F),
    ("wand.and.stars", "M3.5 20.5L14.5 9.5M11.5 9.5l3 3M18.5 3v4M16.5 5h4M8 3.5v3M6.5 5h3M19 14v3M17.5 15.5h3", S),
    ("speaker.wave.1", SPEAKER + "M16 9a4 4 0 0 1 0 6", S),
    ("speaker.wave.3", "M1.5 9H5l4.5-4v14L5 15H1.5zM12.7 9.5a3.5 3.5 0 0 1 0 5M15.7 7a7 7 0 0 1 0 10M18.7 4.5a10.5 10.5 0 0 1 0 15", S),
    ("storefront", "M4 12v9h16v-9M3 8.5L5 3.5h14l2 5a3 3 0 0 1-6 .5 3 3 0 0 1-6 0 3 3 0 0 1-6-.5zM9.5 21v-5h5v5", S),
    ("sum", "M18 7.5V4H6l7 8-7 8h12v-3.5", S),
    ("plusminus", "M12 3v11M6.5 8.5h11M6.5 20h11", S),
    ("multiply", "M6 6l12 12M18 6L6 18", S),
    ("switch.2", "M7 3.5h10a3.5 3.5 0 0 1 0 7H7a3.5 3.5 0 0 1 0-7zM7 13.5h10a3.5 3.5 0 0 1 0 7H7a3.5 3.5 0 0 1 0-7zM7.5 7h.01M16.5 17h.01", S),
    ("tablecells", "M3 4h18v16H3zM3 9.3h18M3 14.7h18M9 4v16M15 4v16", S),
    ("text.badge.plus", "M4 5h16M4 10h16M4 15h7M4 20h7" + ADD, S),
    ("text.justify", "M4 5h16M4 9.7h16M4 14.3h16M4 19h16", S),
    ("text.magnifyingglass", "M3 5h13M3 10h4M3 15h4M3 20h7" + circ(14.5, 13, 4.5) + "M18 16.5l3.5 3.5", S),
    ("text.quote", "M4 4v16M8.5 6H20M8.5 12H20M8.5 18h7", S),
    ("text.book.closed", "M19 3H7a2.5 2.5 0 0 0-2.5 2.5v13A2.5 2.5 0 0 0 7 21h12zM4.5 18.5A2.5 2.5 0 0 1 7 16h12M9 7.5h6", S),
    ("textformat.size", "M2 18l3.5-9L9 18M3.2 15h4.6M11 18l5-13 5 13M12.7 13.7h6.6", S),
    ("textformat.abc", "M2 16.5L5 7.5l3 9M3 13.7h4M10.7 7.5v9h2.2a2.5 2.5 0 0 0 0-5h-2.2M10.7 7.5h1.8a2 2 0 0 1 0 4M22 9a3.2 4.5 0 1 0 0 6", S),
    ("tray.and.arrow.down", "M12 2.5v8M8.5 7.5l3.5 3.5 3.5-3.5" + TRAY_LOW, S),
    ("tray.and.arrow.up", "M12 11V3M8.5 6.5L12 3l3.5 3.5" + TRAY_LOW, S),
    ("tray.full", "M6 9.5h12M7.5 5.5h9" + TRAY_LOW, S),
    ("tray.2", "M3 4.5h5L9 7h6l1-2.5h5V10H3zM3 14h5l1 2.5h6l1-2.5h5v5.5H3z", S),
    ("truck.box", "M4.5 17H2V5h12v12H9.5M14 9h4l4 4v4h-2M15 17h-1" + circ(7, 17.5, 2.3) + circ(17.5, 17.5, 2.3), S),
    ("truck.box.fill", "M1 4h13v12.5h-3.6a3.6 3.6 0 0 0-6.8 0H1zM15.5 8h3.3l4.2 4.5v4h-1.6a3.6 3.6 0 0 0-5.9-1.5z" + circ(7, 18, 2.4) + circ(18, 18, 2.4), F),
    ("video.badge.plus", "M11 18H3V6h12v6M15 10.5l6-3.5v6" + ADD, S),
    ("wallet.pass", "M5 3h14v18H5zM5 8h14M5 12.5h4a3 3 0 0 0 6 0h4", S),
    ("waveform", "M4 10v4M8 6.5v11M12 3v18M16 7.5v9M20 10v4", S),
    ("waveform.path.ecg", "M2 12.5h4.5l2.5-8 4.5 15 3-9 1.2 2H22", S),
    ("wrench.and.screwdriver", WRENCH + "M3 3l3 1 4.5 4.5M15.5 15.5l5 5", S),
    ("wrench.and.screwdriver.fill", WRENCH + "M2 3.5L3.5 2l4 1.5 4 4L9 10 4 5.5zM16 14l5.5 5.5-2 2L14 16z", F),
]

WAVES = "M8.5 15.5a5 5 0 0 1 0-7M15.5 8.5a5 5 0 0 1 0 7M5.5 18.5a9.2 9.2 0 0 1 0-13M18.5 5.5a9.2 9.2 0 0 1 0 13"
LUNG = "M10 8.5C9.5 6 6.5 7 5 10.5S3 18 3.5 20c2.5.8 6 0 6.5-2z"
MASK = "M3 5c3 1 6 1 9 0v6c0 4-2 6.5-4.5 7.5C5 17.5 3 15 3 11z"
PAW = "M12 11.5c-3 0-5.5 3-5.5 5.7 0 3.6 3.5 2.3 5.5 2.3s5.5 1.3 5.5-2.3c0-2.7-2.5-5.7-5.5-5.7z"
UMBRELLA_HOOK = outline([(12, 12.5), (12, 18.5)] + arc(9.8, 18.5, 2.2, 0, 180, 10)[1:])

SYMBOLS += [
    ("airplane.departure", "M3 20.5h18M3.5 12l2.5 2.5L20 10c1.7-.7 1-2.8-.8-2.4l-5 1.1L8.5 5l-2.3.7 3.8 4.7-3.5 1-1.5-1z", S),
    ("airplayaudio", "M12 16.5l4.5 5h-9zM5.5 16.5a9 9 0 1 1 13 0M8.5 13.5a5 5 0 1 1 7 0", S),
    ("ant", circ(12, 5.5, 2) + circ(12, 10.5, 1.8) + "M12 12.5a3 4 0 1 0 .01 0zM10.5 10L5 7M13.5 10L19 7M10.3 11.5L4 12.5M13.7 11.5L20 12.5M9.5 15L5 20M14.5 15l4.5 5M11 3.5L9.5 2M13 3.5L14.5 2", S),
    ("antenna.radiowaves.left.and.right.slash", path_of("antenna.radiowaves.left.and.right") + SLASH, S),
    ("archivebox.fill", "M2 3h20v5H2zM3.5 9.5h17V21h-17z" + rects((9,), (12,), 6, 2), E),
    ("balloon", "M12 2.5a6 7 0 0 1 2 13.5h-4a6 7 0 0 1 2-13.5zM10.5 16l-1 2h5l-1-2M12 18c-2 1.5 2 2.5 0 4", S),
    ("bandage", "M3.8 14.2L14.2 3.8a4.2 4.2 0 0 1 6 6L9.8 20.2a4.2 4.2 0 0 1-6-6zM7.5 10.5l6 6M10.5 7.5l6 6M12 12h.01", S),
    ("battery.0", BATTERY, E),
    ("battery.50", BATTERY + "M4.5 9.5h6v5h-6z", E),
    ("battery.75", BATTERY + "M4.5 9.5h9v5h-9z", E),
    ("battery.100.bolt", BATTERY + "M4.5 9.5h12v5h-12z" + "M12.3 8.2L7.6 12.6h2.9l-1.6 3.2 4.9-4.5h-2.9z", E),
    ("bed.double.fill", "M3 4.5h18v7h-2V10a2 2 0 0 0-2-2h-3a2 2 0 0 0-2 1 2 2 0 0 0-2-1H7a2 2 0 0 0-2 2v1.5H3zM2 13h20v7h-2.5v-2h-15v2H2z", F),
    ("bicycle", circ(5.5, 16, 3.8) + circ(18.5, 16, 3.8) + "M5.5 16L9 8.5h6L18.5 16M9 8.5l3.5 7.5L15 8.5M5.5 16h7M7.5 5.5h3M9 8.5v-3M15 8.5L14 5h2.5", S),
    ("bird", "M21.5 7.5l-3.5-1.7A4.5 4.5 0 0 0 10.5 8.5L2.5 17.5c8 2.5 15.5 0 15.5-7.5V9zM15 8.5h.01M10.5 18.5v3M14 17.5v4", S),
    ("birthday.cake", "M4 12h16v9H4zM4 16c2.7 2 5.3-2 8 0s5.3-2 8 0M8 12V8.5M12 12V8.5M16 12V8.5M8 4.5v.5M12 4.5v.5M16 4.5v.5", S),
    ("bold.italic.underline", "M2.5 6v10h2.8a2.6 2.6 0 0 0 0-5.2H2.5M2.5 6H5a2.4 2.4 0 0 1 0 4.8M13.5 6l-2.5 10M17 6v5a2.5 2.5 0 0 0 5 0V6M17 19h5", S),
    ("bolt.heart", HEART + "M12.5 8l-2.5 3.7h4L11.5 15.5", S),
    ("bolt.horizontal", "M22 11.5L10 20v-6.5H2L14 4v7.5z", S),
    ("books.vertical", "M3 4h4.5v16H3zM7.5 7H12v13H7.5zM14 5.5l4-1L21.5 19l-4 1z", S),
    ("box.truck", "M4.5 17H2V4h13v13H9.5M15 9h4l3 4v4h-2.5M15 17h-.5" + circ(7, 17.5, 2.3) + circ(17.2, 17.5, 2.3), S),
    ("brain", "M12 5.5a3 3 0 0 0-5.5.5A3.5 3.5 0 0 0 4 11a3.5 3.5 0 0 0 1 5.5A3.6 3.6 0 0 0 12 18.5zM12 5.5a3 3 0 0 1 5.5.5A3.5 3.5 0 0 1 20 11a3.5 3.5 0 0 1-1 5.5A3.6 3.6 0 0 1 12 18.5zM7.5 11c1.5 0 2 .7 2 2M16.5 11c-1.5 0-2 .7-2 2", S),
    ("brain.head.profile", "M9.5 21.5V18.5H7A1.5 1.5 0 0 1 5.5 17V14l-2-.5 2-4A8 8 0 1 1 18 16.5v5M13 7a2.3 2.3 0 0 1 2.3 2.3 2.3 2.3 0 0 1-1 4.2H11a2.2 2.2 0 0 1-.8-4.2A2.7 2.7 0 0 1 13 7z", S),
    ("bubble.right.fill", moved(path_of("bubble.left.fill"), flipx=True), F),
    ("bubble.left.and.bubble.right.fill", "M1.5 3H16v9.5H8L4.5 16v-3.5h-3zM17.5 8.5h5V18H20.5v3.5L17 18H8.5v-3.5l.8-.5h8.2z", F),
    ("bus", "M5 3.5h14v14H5zM5 11h14M8 17.5v3M16 17.5v3M8.5 14.3h.01M15.5 14.3h.01M2.5 7.5v3M21.5 7.5v3", S),
    ("cable.connector", "M7.5 8h9v5l-2 2.5h-5l-2-2.5zM9.5 8V3h5v5M12 15.5V22", S),
    ("camera.filters", circ(12, 8.3, 5) + circ(8.2, 15, 5) + circ(15.8, 15, 5), S),
    ("capslock", "M12 2.5L3.5 11H8v4.5h8V11h4.5zM8 20.5h8", S),
    ("car.fill", "M6 4.5h12l2 5.5a3 3 0 0 1 2 3v5h-1.5v2.5h-3V18h-11v2.5h-3V18H2v-5a3 3 0 0 1 2-3zM7.5 6.5L6.2 10h11.6l-1.3-3.5z" + circ(6, 14, 1.3) + circ(18, 14, 1.3), E),
    ("character.cursor.ibeam", "M2.5 18l4.5-12 4.5 12M4 14h6M15.5 4h5M15.5 20h5M18 4v16", S),
    ("chart.dots.scatter", "M4 3v17h17M8.5 15.5h.01M11 10h.01M15 13.5h.01M14 6.5h.01M19 9h.01", S),
    ("checkmark.circle.badge.xmark", OPEN_RING + "M8 12l3 3 5-6" + WRONG, S),
    ("circle.dotted", "".join(f"M{x:.1f} {y:.1f}h.01" for x, y in arc(12, 12, 9, 0, 330, 11)), S),
    ("circle.grid.2x2", dots((7.2, 16.8), (7.2, 16.8), 3.2), S),
    ("cloud.drizzle", HIGH_CLOUD + "M8 18v.5M12.5 18v.5M17 18v.5M10.2 21.5v.3M14.7 21.5v.3", S),
    ("cloud.fog", HIGH_CLOUD + "M5 18.3h14M8 21.7h8", S),
    ("cloud.heavyrain", HIGH_CLOUD + "M7.5 18l-2 4M11.5 18l-2 4M15.5 18l-2 4M19.5 18l-2 4", S),
    ("cloud.snow", HIGH_CLOUD + "M7.5 18.5h.01M12 18.5h.01M16.5 18.5h.01M9.7 21.8h.01M14.3 21.8h.01", S),
    ("creditcard.and.123", "M21.5 11V5h-19v12H9M2.5 9h19M12.5 16.5l1.2-.7V21.5M17 16.2h4l-2.3 2.3a1.5 1.5 0 1 1-1.5 2.5", S),
    ("cross", "M9 3h6v6h6v6h-6v6H9v-6H3V9h6z", S),
    ("cross.fill", "M8.5 2.5h7v6h6v7h-6v6h-7v-6h-6v-7h6z", F),
    ("cross.case", "M3 7h18v13H3zM9 7V4h6v3M12 10.5v6M9 13.5h6", S),
    ("deskclock", circ(12, 11, 8) + "M12 6.5V11.5l3 1.5M6.5 17.5L4.5 21.5M17.5 17.5l2 4", S),
    ("dice", "M3 9h12v12H3zM8.5 5.5L11 3h10v10l-2.5 2.5M6.7 12.7h.01M11.3 17.3h.01M9 15h.01M17 7h.01", S),
    ("die.face.5", SQUARE + "M8.3 8.3h.01M15.7 8.3h.01M12 12h.01M8.3 15.7h.01M15.7 15.7h.01", S),
    ("display.2", "M13 14H2V4h15v3M8 14v5M5 19h5M13.5 10H22v7h-8.5zM17.7 17v3M15.5 20.5h4.5", S),
    ("divide", "M4 12h16" + "M12 5.5v.5M12 18v.5", S),
    ("dock.rectangle", "M3 5h18v14H3zM7 15.5h10", S),
    ("menubar.rectangle", "M3 5h18v14H3zM3 9.5h18M13 7.2h5", S),
    ("macwindow", "M3 4h18v16H3zM3 9h18M6.5 6.5h.01M10 6.5h.01", S),
    ("door.left.hand.closed", "M6 21V3h12v18M3 21h18M9.5 12.5h.01", S),
    ("door.left.hand.open", "M3 21h4M20.5 21H15M18.5 21V4H14M7 3.5L14 2v20l-7-1.5zM11 12.5h.01", S),
    ("dot.radiowaves.left.and.right", "M12 12h.01" + WAVES, S),
    ("dumbbell", "M7 6v12M17 6v12M3.5 9v6M20.5 9v6M7 12h10", S),
    ("ferry", "M3 14.5h18L18 20.5H6zM6 14.5V9h12v5.5M9.5 9V4.5h5V9", S),
    ("figure.walk", circ(13, 3.8, 1.8) + "M12.5 8.5L11.5 14.5l3 3 1 4.5M11.5 14.5L10.2 18.5 7.5 22M12.5 8.5L8.5 10.5 7.5 14M12.7 9.2L14.8 12l3 1", S),
    ("figure.run", circ(15.5, 3.8, 1.8) + "M13.5 8.5L10 14l4 2.5-1 5.5M10 14l-2 3.5H3.5M13.5 8.5L8.5 8 6 11.5M13.7 9l2.5 3.5h3.8", S),
    ("fish", "M2.5 12c3.5-5.5 10-6.5 14.5-1.5L21.5 7v10L17 13.5c-4.5 5-11 4-14.5-1.5zM7.5 11h.01", S),
    ("flag.checkered", "M5 21.5V4h14v10H5M5 9h14M12 4v10", S),
    ("fuelpump", "M5 21V4h9v17M3 21h13M5 10h9M14 12h1.5a1.5 1.5 0 0 1 1.5 1.5V17a1.8 1.8 0 0 0 3.6 0V8.5L17.5 5.5", S),
    ("gamecontroller.fill", "M7.5 6h9a6 6 0 0 1 5.6 5.2l.9 5a2.7 2.7 0 0 1-4.7 2.1L15.8 15.5H8.2l-2.5 2.8A2.7 2.7 0 0 1 1 16.2l.9-5A6 6 0 0 1 7.5 6z" + plus_cut(8, 10.8, 2.4, 0.8) + circ(14.8, 12.3, 1.1) + circ(17.3, 9.5, 1.1), E),
    ("gauge", C + "M12 13L15.5 8.5M7.5 13h.01M8.8 9h.01M16.5 13h.01M12 7h.01", S),
    ("gauge.with.needle", "M5.5 19a9.3 9.3 0 1 1 13 0" + circ(12, 14, 2) + "M13.3 12.3L16 8.5", S),
    ("speedometer", C + "M12 14.5V7.5M7.5 12h.01M16.5 12h.01M9 17.3h6", S),
    ("greaterthan", "M6 5l12 7-12 7", S),
    ("lessthan", "M18 5L6 12l12 7", S),
    ("guitars", "M14.5 9.5L20 4M18.5 2.5l3 3M14.5 9.5c-1.5-1.5-3.5-1.5-4.5.2-.6 1-1.4 1.3-2.5 1.5-4 .8-5 5-2.3 7.6s6.8 1.7 7.6-2.3c.2-1.1.5-1.9 1.5-2.5 1.7-1 1.7-3 .2-4.5zM9 15h.01", S),
    ("hammer.fill", "M10.6 2.8l3.6 3.6-7.8 7.8-3.6-3.6z" + outline([(10.5, 10.5), (20.3, 20.3)], 3.4), F),
    ("hand.tap", "M9.5 21.5L5.5 15.5a1.6 1.6 0 0 1 2.5-2l1.5 1.5V7.5a1.5 1.5 0 0 1 3 0V12l4.5 1a2.5 2.5 0 0 1 2 2.8L18.2 21.5zM6.2 9a5 5 0 1 1 9.6 0", S),
    ("hare", "M12.5 8.5C11.5 5.5 9.5 3 8 3S7.5 6.5 9.5 9C6 9.5 3.5 12.5 3.5 16v3.5H17c3 0 4.5-1.7 4.5-3.7 0-2.5-3-6.8-9-7.3zM16.5 13.5h.01M10 19.5c0-2.5-1.5-4-3.5-4", S),
    ("heart.text.square", SQUARE + moved(HEART, 0.34, -3, -2.6) + "M14.5 9.5h2M7.5 16h9", S),
    ("hourglass.bottomhalf.filled", "M5 2h14v4.5L13.8 12 19 17.5V22H5v-4.5L10.2 12 5 6.5zM7 4v1.7l5 5.3 5-5.3V4z", E),
    ("humidity", "M9 4.5c2.5 3.3 4.5 5.6 4.5 8.5a4.5 4.5 0 0 1-9 0c0-2.9 2-5.2 4.5-8.5zM15 6.5h6M17.5 11h3.5M17 15.5h4", S),
    ("internaldrive", "M3 6h18v12H3zM3 12.5h18M17.5 15.3h.01", S),
    ("key.horizontal", circ(6.8, 12, 4) + "M10.8 12H22v3.5M17.5 12v3", S),
    ("ladybug", "M12 7.5a6 7 0 1 0 .01 0zM12 7.5v14M8.5 8.5a3.5 3.5 0 0 1 7 0M9.3 12.5h.01M14.7 12.5h.01M9.5 17h.01M14.5 17h.01M6 11.5L3.5 9.5M18 11.5l2.5-2M6.5 18L4 20M17.5 18l2.5 2M10 5.2L8.5 3M14 5.2L15.5 3", S),
    ("lamp.desk", "M4 21h10M9 21V13.5L14 7M12 3l8 6.5-4 1.5L10.5 6.5z", S),
    ("largecircle.fill.circle", D + circ(12, 12, 8) + circ(12, 12, 5.6), E),
    ("smallcircle.filled.circle", D + circ(12, 12, 8) + circ(12, 12, 3.2), E),
    ("lasso", "M6 15.5C4 14.5 3 12.5 3 10.5 3 6.5 7 4 12 4s9 2.5 9 6.5S17 17 12 17c-1 0-2-.1-3-.3" + circ(7.2, 17, 2) + "M6 19c0 1.5-1 2.5-2.5 3", S),
    ("location.north.fill", "M12 2l8 19.5-8-4.5-8 4.5z", F),
    ("lungs", "M12 3v8M12 11l-2 1.5M12 11l2 1.5" + LUNG + moved(LUNG, flipx=True), S),
    ("macbook", "M5 5h14v11H5zM2 19.5h20", S),
    ("macbook.and.iphone", "M12.5 16H5V5h13v2.5M2 19.5h10.5M16 11h6v10h-6z", S),
    ("magazine", "M7 3h12v18H7zM7 3L4 5.5v13L7 21M10.5 7.5h5M10.5 11.5h5", S),
    ("medal", circ(12, 15.5, 5.5) + "M8 11.5L4.5 3h5L12 7.5 14.5 3h5L16 11.5M12 14.5v2", S),
    ("rosette", circ(12, 9, 6.5) + circ(12, 9, 2) + "M8.5 15L7 22l5-2.5 5 2.5-1.5-7", S),
    ("memorychip", "M3 7h18v9.5H3zM6.5 16.5V20M10.2 16.5V20M13.8 16.5V20M17.5 16.5V20M7 11.7h3M14 11.7h3", S),
    ("music.note.list", "M3 6h10M3 11h10M3 16h5M18 4.5v12M18 4.5L22 7" + circ(15.5, 17, 2.5), S),
    ("opticaldisc", C + circ(12, 12, 2) + "M7 12a5 5 0 0 1 5-5", S),
    ("paintbrush.pointed", "M20.8 3.2L9.5 11.5l3 3zM9.5 11.5c-3 0-4 2-4 4 0 1.7-1 2.7-2.5 3.3 5 2.7 9.5.4 9.5-4.3", S),
    ("paragraphsign", "M18.5 4H10a4.5 4.5 0 0 0 0 9h2M12 4v16.5M16 4v16.5", S),
    ("party.popper", "M3 21l5-12.5 7.5 7.5zM13 8c0-2 1.5-2.5 1-5M16 11.5c2 0 2.5-1.5 5-1M17.5 6.5h.01M20.5 3.5h.01M19.5 15.5h.01M9.5 4.5h.01", S),
    ("pawprint", PAW + circ(4.5, 11, 1.6) + circ(9, 6, 1.8) + circ(15, 6, 1.8) + circ(19.5, 11, 1.6), S),
    ("pawprint.fill", PAW + circ(4.5, 11, 2.3) + circ(9, 5.8, 2.6) + circ(15, 5.8, 2.6) + circ(19.5, 11, 2.3), F),
    ("pc", "M7 3h10v18H7zM10.5 7h3M10.5 10.5h3M12 17h.01", S),
    ("pencil.tip", "M12 2.5l5.5 13L15.5 21h-7L6.5 15.5zM12 3v9M12 14h.01", S),
    ("pills", "M3.6 9.4a4 4 0 0 1 5.7-5.7l5 5a4 4 0 0 1-5.7 5.7zM6.5 11.8l5.3-5.3" + circ(17, 17, 4.3) + "M14.3 19.7l5.4-5.4", S),
    ("play.rectangle", "M2.5 5h19v14h-19zM10 9v6l5-3z", S),
    ("play.rectangle.fill", "M1.5 4h21v16h-21zM9.5 8v8l7-4z", E),
    ("playpause", "M3 5l9.5 7L3 19zM16.5 5v14M21 5v14", S),
    ("playpause.fill", "M2.5 4.5l10.5 7.5-10.5 7.5zM15 5h2.5v14H15zM19.5 5H22v14h-2.5z", F),
    ("powerplug", "M8 2.5V8M16 2.5V8M5 8h14v3a7 7 0 0 1-14 0zM12 18v4", S),
    ("questionmark.folder", path_of("folder") + "M10.3 12a1.8 1.8 0 1 1 2.5 1.6c-.5.2-.8.4-.8.9M12 16.8h.01", S),
    ("radio", "M3 9h18v11.5H3zM6 9l12-6" + circ(16, 14.7, 2.3) + "M6.5 12.7h4M6.5 16.7h4", S),
    ("screwdriver", "M20.5 3.5l-3.5 1-6.5 6.5 2.5 2.5L19.5 7zM11.5 12.5L4 20", S),
    ("sdcard", "M5.5 8.5L11 3h8v18H5.5zM11.5 7.5v2M15 7v2.5", S),
    ("simcard", "M5 3h9l5 5v13H5zM8.5 11.5h7v6h-7zM12 11.5v6", S),
    ("sofa", "M5 10.5V7a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v3.5M2.5 12.5a2 2 0 0 1 4 0V14.5h11V12.5a2 2 0 0 1 4 0V19h-19zM5.5 19v2M18.5 19v2", S),
    ("sportscourt", "M2.5 5h19v14h-19zM12 5v14" + circ(12, 12, 2.6) + "M2.5 9.5h3v5h-3M21.5 9.5h-3v5h3", S),
    ("staroflife", "M12 3v18M4.2 7.5l15.6 9M19.8 7.5l-15.6 9", S),
    ("stethoscope", "M5.5 3h-2v6a4.5 4.5 0 0 0 9 0V3h-2M8 13.5V16a5 5 0 0 0 10 0v-2" + circ(18, 11.5, 2.3), S),
    ("studentdesk", "M2.5 7h19v4h-19zM5 11v10M19 11v10M8.5 11v4.5h7V11", S),
    ("sun.haze", "M7 13a5 5 0 1 1 10 0M12 2.5v1.5M4.5 5.5l1 1M19.5 5.5l-1 1M2 13h1.5M20.5 13H22M3 17h18M6 21h12", S),
    ("sunrise", "M7 17a5 5 0 0 1 10 0M2 17h1.5M20.5 17H22M4.8 9.8l1 1M19.2 9.8l-1 1M3 21h18M12 8.5V2.5M9 5.3l3-2.8 3 2.8", S),
    ("sunset", "M7 17a5 5 0 0 1 10 0M2 17h1.5M20.5 17H22M4.8 9.8l1 1M19.2 9.8l-1 1M3 21h18M12 2.5V8.5M9 5.7l3 2.8 3-2.8", S),
    ("takeoutbag.and.cup.and.straw", "M2.5 10h10.5v11H2.5zM2.5 10l2-4.5h6.5l2 4.5M16 21h4l1.5-10h-6M18.5 11l1-7.5H22", S),
    ("theatermasks", MASK + "M15.5 8.5c2 .4 4 .2 5.5-.3V14c0 4-2 6.5-4.5 7.5-1.5-.6-2.8-1.7-3.6-3.2M6 9.5h.01M9.3 9.5h.01M5.8 13c1.1 1 2.5 1 3.6 0M17.5 12.5h.01M15.5 17c.8-.8 1.8-.9 2.7-.3", S),
    ("thermometer", "M9.5 5a2.5 2.5 0 0 1 5 0v8.5a4.5 4.5 0 1 1-5 0zM12 17.5h.01", S),
    ("thermometer.medium", "M9.5 5a2.5 2.5 0 0 1 5 0v8.5a4.5 4.5 0 1 1-5 0zM12 9.5v8", S),
    ("tornado", "M4 4h16M6 8h13M9 12h8M10.5 16h5M12 20h2", S),
    ("tortoise", "M2.5 16.5a7.8 7.8 0 0 1 15.5 0zM17.7 14.5c0-2.5.8-4 2.3-4 2.7 0 2.5 5.5-2 6M5.5 16.5v3M15 16.5v3M7.5 13L10.2 10l2.7 3", S),
    ("tram", "M6 5.5h12v11.5H6zM6 11.5h12M9 2.5h6M12 2.5v3M9 17l-2.5 4.5M15 17l2.5 4.5M9.3 14.3h.01M14.7 14.3h.01", S),
    ("tree", "M12 2.5L6.5 10H9l-4.5 6.5h15L15 10h2.5zM12 16.5v5", S),
    ("tv.fill", "M2 5h20v12.5H2zM7 19h10v2H7z", F),
    ("umbrella", "M3 12.5a9 9 0 0 1 18 0zM12 12.5v6a2.2 2.2 0 0 1-4.4 0M12 3.5v-1", S),
    ("umbrella.fill", "M2.5 12.5a9.5 9.5 0 0 1 19 0zM11 1.2h2v2h-2z" + UMBRELLA_HOOK, F),
    ("washer", "M4 3h16v18H4z" + circ(12, 13.7, 4) + "M7.5 6.5h.01M11 6.5h.01", S),
    ("wineglass", "M7 3h10l.5 5a5.5 5.5 0 0 1-11 0zM12 13.5V21M8.5 21h7", S),
]
# A symbol in its own colours (SwiftUI's `.symbolRenderingMode(.multicolor)`): its layers from the back, each a path, how
# it is drawn, and its colour, 0 for the symbol's own (`.foregroundColor`). One not here has one colour in both.
# In the hierarchical and palette modes the last layer is the primary one and one behind it the secondary, but for those
# of FIRST_LEADS, whose first is the primary one.
# Families: a symbol in a circle, in a square or with a slash through it, made of the drawings above.
HAVE = {name: d for name, d, _ in SYMBOLS}
def add(name, d, how):
    """A symbol of a family, unless it is drawn above."""
    if name not in HAVE:
        HAVE[name] = d
        SYMBOLS.append((name, d, how))

RING, FRAME = D + circ(12, 12, 8), BIG_SQUARE + "M5 5h14v14H5z"
def rings(name, cut):
    """`cut` in a ring and in a frame, and left out of a disc and of a square."""
    add(name + ".circle", RING + cut, E)
    add(name + ".circle.fill", D + cut, E)
    add(name + ".square", FRAME + cut, E)
    add(name + ".square.fill", BIG_SQUARE + cut, E)

# 0 to 9, as shapes that do not cross themselves.
TWO = arc(12, 10.3, 2.3, 190, 390, 10) + [(9.8, 16), (14.6, 16)]
THREE = [(9.7, 8), (14.2, 8), (11.8, 11.2)] + arc(11.8, 13.6, 2.4, -80, 150, 10)
FIVE = [(14.1, 8), (10.4, 8), (10, 11.7)] + arc(11.8, 13.5, 2.5, -120, 140, 10)
SIX = "M13 7.2h2.1L12.56 10.4A3.25 3.25 0 1 1 9.19 11.98z" + circ(12, 13.6, 1.55)
DIGIT_SHAPES = [
    "M12 7.2c1.9 0 3.1 1.9 3.1 4.8s-1.2 4.8-3.1 4.8-3.1-1.9-3.1-4.8 1.2-4.8 3.1-4.8z"
    "M12 8.9c-.9 0-1.4 1.1-1.4 3.1s.5 3.1 1.4 3.1 1.4-1.1 1.4-3.1-.5-3.1-1.4-3.1z",
    outline([(10, 9.8), (12.6, 8.1), (12.6, 16.8)], 1.7),
    outline(TWO, 1.7),
    outline(THREE, 1.6),
    "M12 7.2h2.1V13h1.5v1.6h-1.5v2.2h-1.7v-2.2H8.4v-1.5zM12.4 9.7L10.3 13h2.1z",
    outline(FIVE, 1.7),
    SIX,
    outline([(9.4, 8), (14.2, 8), (11, 16.8)], 1.7),
    "M10.25 11.79A2.65 2.65 0 1 1 13.75 11.79A2.9 2.9 0 1 1 10.25 11.79z" + circ(12, 9.8, 1.05) + circ(12, 14.1, 1.25),
    moved(SIX, flipx=True, flipy=True),
]
for k, cut in enumerate(DIGIT_SHAPES):
    rings(str(k), cut)

def turned(pts, degrees):
    """The points turned about the middle of the box."""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return [(12 + (x - 12) * c - (y - 12) * s, 12 + (x - 12) * s + (y - 12) * c) for x, y in pts]
UP = [(12, 6.2), (17, 11.2), (15.6, 12.6), (13, 10), (13, 17.5), (11, 17.5), (11, 10), (8.4, 12.6), (7, 11.2)]
for way, degrees in (("up", 0), ("right", 90), ("down", 180), ("left", 270), ("up.right", 45), ("down.right", 135),
                     ("down.left", 225), ("up.left", 315)):
    rings("arrow." + way, "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in turned(UP, degrees)) + "z")
    if degrees % 90 == 0:
        rings("chevron." + way, outline(turned([(8, 13.8), (12, 9.8), (16, 13.8)], degrees)))

# Those drawn above, filled, this much smaller in a filled circle, and a little more so in a ring.
for name, small in (
        ("archivebox", 0.52), ("backward", 0.5), ("bag", 0.55), ("bell", 0.58), ("bolt", 0.6), ("book", 0.55),
        ("bookmark", 0.58), ("bubble.left", 0.55), ("camera", 0.55), ("car", 0.55), ("cart", 0.55), ("cloud", 0.6),
        ("creditcard", 0.55), ("doc", 0.55), ("drop", 0.58), ("envelope", 0.55), ("eye", 0.6), ("flag", 0.55),
        ("flame", 0.58), ("folder", 0.55), ("forward", 0.5), ("gamecontroller", 0.6), ("gearshape", 0.6),
        ("gift", 0.52), ("hammer", 0.55), ("hand.raised", 0.58), ("hand.thumbsdown", 0.55), ("hand.thumbsup", 0.55),
        ("heart", 0.6), ("house", 0.55), ("leaf", 0.58), ("lightbulb", 0.58), ("location", 0.55), ("lock", 0.55),
        ("map", 0.55), ("mic", 0.55), ("paperplane", 0.55), ("pawprint", 0.6), ("person", 0.55), ("phone", 0.58),
        ("pin", 0.55), ("stop", 0.48), ("tag", 0.55), ("trash", 0.55), ("tray", 0.55), ("tv", 0.55), ("video", 0.55)):
    add(name + ".circle", RING + moved(HAVE[name + ".fill"], small * 0.88), E)
    add(name + ".circle.fill", D + moved(HAVE[name + ".fill"], small), E)
for name, small in (("arrow.clockwise", 0.5), ("arrow.counterclockwise", 0.5), ("arrow.left.arrow.right", 0.5),
                    ("arrow.triangle.2.circlepath", 0.55), ("arrow.up.arrow.down", 0.5), ("arrow.uturn.backward", 0.48),
                    ("arrow.uturn.forward", 0.48),
                    ("line.3.horizontal", 0.45), ("line.3.horizontal.decrease", 0.45), ("number", 0.5),
                    ("power", 0.5)):
    add(name + ".circle", C + moved(HAVE[name], small), S)
add("line.3.horizontal.circle.fill", D + rects((7,), (7.8, 11.2, 14.6), 10, 1.6), E)
add("line.3.horizontal.decrease.circle.fill",
    D + rects((6.8,), (8,), 10.4, 1.6) + rects((8.6,), (11.4,), 6.8, 1.6) + rects((10.4,), (14.8,), 3.2, 1.6), E)
add("calendar.circle.fill", D + "M7.4 7.6h9.2v2.2H7.4zM7.4 11h9.2v5.6H7.4z", E)
add("magnifyingglass.circle.fill",
    D + circ(11, 11, 4.2) + circ(11, 11, 2.4) + outline([(14.1, 14.1), (17, 17)], 2), E)
add("pencil.circle.fill", D + "M7 17l.8-3.2 6-6 2.4 2.4-6 6zM14.7 6.9l.7-.7a1 1 0 0 1 1.4 0l1 1a1 1 0 0 1 0 1.4l-.7.7z", E)
add("power.circle.fill", D + outline(arc(12, 12.6, 4.6, -50, 230, 16), 1.8) + "M11.1 6h1.8v6h-1.8z", E)
add("record.circle.fill", D + circ(12, 12, 4), E)
for name, cut in (("exclamationmark", BANG), ("info", INFO), ("questionmark", QUERY), ("play", "M9.5 7l8 5-8 5z"),
                  ("heart", moved(HEART, 0.58, dy=0.4)), ("star", moved(STAR, 0.6))):
    rings(name, cut)
add("minus.square.fill", BIG_SQUARE + MINUS, E)
add("dollarsign.square", SQUARE + HAVE["dollarsign.circle"][len(C):], S)
add("dollarsign.square.fill", BIG_SQUARE + DOLLAR_CUT, E)
add("exclamationmark.octagon.fill", OCTAGON + BANG, E)
add("exclamationmark.shield.fill", SHIELD + moved(BANG, 0.9), E)
for name in ("bell", "bolt", "bookmark", "eye", "flag", "heart", "lightbulb", "location", "lock", "person", "pin", "star",
             "tag", "trash"):
    add(name + ".slash", HAVE[name] + SLASH, S)
    add(name + ".slash.fill", HAVE[name + ".fill"] + SLASH_CUT, E)
for name, d in (("app", APP), ("capsule", "M8 6.5h8a5.5 5.5 0 0 1 0 11H8a5.5 5.5 0 0 1 0-11z"),
                ("diamond", HAVE["diamond"]), ("hexagon", HAVE["hexagon"]), ("octagon", OCTAGON),
                ("oval", "M12 6c5 0 9 2.6 9 6s-4 6-9 6-9-2.6-9-6 4-6 9-6z"), ("pentagon", polygon(5, 9.6, cy=12.8)),
                ("rectangle", HAVE["rectangle"]), ("seal", seal())):
    add(name, d, S)
    add(name + ".fill", d, F)

RED, ORANGE, YELLOW, GREEN = 0xFF3B30FF, 0xFF9500FF, 0xFFCC00FF, 0x34C759FF
CYAN, BLUE, GRAY, WHITE, BLACK = 0x32ADE6FF, 0x007AFFFF, 0x8E8E93FF, 0xFFFFFFFF, 0x000000FF
CLOUD_GRAY = 0xC7C7CCFF
RAIN = outline([(8.2, 17), (6.9, 21.5)]) + outline([(12.7, 17), (11.4, 21.5)]) + outline([(17.2, 17), (15.9, 21.5)])
def on_disc(color, cut):
    return [(D, F, color), (cut, F, WHITE)]
COLORS = {
    "checkmark.circle.fill": on_disc(GREEN, CHECK),
    "xmark.circle.fill": on_disc(RED, CROSS),
    "plus.circle.fill": on_disc(GREEN, PLUS),
    "minus.circle.fill": on_disc(RED, MINUS),
    "info.circle.fill": on_disc(BLUE, INFO),
    "questionmark.circle.fill": on_disc(BLUE, QUERY),
    "exclamationmark.circle.fill": on_disc(RED, BANG),
    "exclamationmark.triangle.fill": [(TRIANGLE, F, YELLOW), (BANG_LOW, F, BLACK)],
    "checkmark.shield.fill": [(SHIELD, F, GREEN), (CHECK, F, WHITE)],
    "checkmark.seal.fill": [(seal(), F, BLUE), (CHECK, F, WHITE)],
    "heart.fill": [(HEART, F, RED)],
    "star.fill": [(STAR, F, YELLOW)],
    "sun.max.fill": [(sun_rays(12, 12, 7, 10.5), F, YELLOW), (circ(12, 12, 5), F, YELLOW)],
    "sun.max": [(rays(), S, YELLOW), (circ(12, 12, 4), S, YELLOW)],
    "cloud.fill": [(CLOUD, F, CLOUD_GRAY)],
    "cloud.rain.fill": [(HIGH_CLOUD, F, CLOUD_GRAY), (RAIN, F, CYAN)],
    "cloud.bolt.fill": [(HIGH_CLOUD, F, CLOUD_GRAY), ("M12.5 16h4l-2 2.5h2.5L11.5 23l1.5-3.5h-2.5z", F, YELLOW)],
    "cloud.sun.fill": [(circ(16, 8, 4.5) + sun_rays(16, 8, 5.8, 8, 1.6, (-90, -135, -45, 0)), F, YELLOW), (LOW_CLOUD, F, CLOUD_GRAY)],
    "drop.fill": [(DROP, F, CYAN)],
    "flame.fill": [(FLAME, F, ORANGE), (EMBER, F, YELLOW)],
    "leaf.fill": [(LEAF + outline([(5.5, 21.5), (8, 15.5), (15, 9.5)], 1.6), E, GREEN)],
    "bolt.fill": [("M13 2L4 14h7l-1 8 9-12h-7z", F, YELLOW)],
    "bell.badge": [("M13 5.1A6 6 0 0 0 6 11v5l-2 2h16l-2-2v-3M10 21h4", S, 0), (circ(18, 6, 3.5), F, RED)],
    "bell.badge.fill": [("M12.8 5.1A6 6 0 0 0 6 11v5l-2 2h16l-2-2v-4.5a5.5 5.5 0 0 1-5.2-6.4zM10 20h4a2 2 0 0 1-4 0z", F, 0), (circ(18, 6, 4), F, RED)],
    "folder.badge.plus": [("M21 12V8H11L9 6H3v13h9", S, 0), ("M18 15v6M15 18h6", S, GREEN)],
    "doc.badge.plus": [("M19 11V8l-5-5H5v18h7M14 3v5h5", S, 0), ("M18 15v6M15 18h6", S, GREEN)],
    "person.badge.plus": [(circ(10, 8, 4) + "M2 21c0-4.4 3.6-7 8-7 1.2 0 2.4.2 3.4.6", S, 0), ("M18 14v6M15 17h6", S, GREEN)],
    "crown.fill": [(CROWN, F, YELLOW)],
    "flag.fill": [("M4 2.5h2V22H4z", F, GRAY), ("M6 2.5h13l-3 5.2 3 5.3H6z", F, RED)],
    "gift.fill": [("M2.5 7h19v4.5h-19zM4 13h16v8.5H4z", F, RED), ("M11 7h2v14.5h-2zM12 6C10 2 5.5 2 6 4.5 6.3 6 9 6 12 6zM12 6c2-4 6.5-4 6-1.5C17.7 6 15 6 12 6z", F, YELLOW)],
    "lightbulb.fill": [("M12 2a7 7 0 0 0-4.2 12.6c1 .8 1.7 1.7 1.7 2.9h5c0-1.2.7-2.1 1.7-2.9A7 7 0 0 0 12 2z", F, YELLOW), ("M9.5 19h5v1.5a2.5 2 0 0 1-5 0z", F, GRAY)],
    "battery.25": [(BATTERY, E, 0), ("M4.5 9.5h3v5h-3z", F, RED)],
    "battery.100": [(BATTERY, E, 0), ("M4.5 9.5h12v5h-12z", F, GREEN)],
    "phone.fill": [(HANDSET, F, GREEN)],
    "record.circle": [(C, S, 0), (circ(12, 12, 5), F, RED)],
}
# One with a badge that adds or takes away: the badge green or red, and leading.
for name, d, how in SYMBOLS:
    for badge, color in ((ADD, GREEN), (LESS, RED)):
        if d.endswith(badge) and how == S and name not in COLORS:
            COLORS[name] = [(d[:-len(badge)], S, 0), (badge, S, color)]
FIRST_LEADS = {"cloud.rain.fill", "cloud.bolt.fill", "lightbulb.fill"}

# Symbols of one colour with parts for the hierarchical and palette modes: the parts of the path that are not its
# primary one, each cut out of the drawing above, with its level (1 secondary, 2 tertiary).
def slashed(name):
    """A slashed symbol: the slash leads."""
    d, how = DRAWN[name]
    assert d.endswith(SLASH)
    return [(d[:-len(SLASH)], how, 1), (SLASH, how, 0)]

def parted(name, *behind):
    d, how = DRAWN[name]
    out = []
    for part, level in behind:
        assert d.count(part) == 1, (name, part)
        d = d.replace(part, "")
        out.append((part, how, level))
    return out + [(d, how, 0)]

DRAWN = {name: (d, how) for name, d, how in SYMBOLS}
PARTS = {name: slashed(name) for name, (d, _) in DRAWN.items() if d.endswith(SLASH)}
# A mark in a circle or a square: the mark leads.
for name, (d, how) in DRAWN.items():
    for ring in (C, RING, D):
        if d.startswith(ring) and d != ring and name not in COLORS and name != "circle.lefthalf.filled":
            PARTS[name] = [(ring, F if ring == D else how, 1), (d[len(ring):], how, 0)]
            break
    for frame in (SQUARE, FRAME, BIG_SQUARE):
        if d.startswith(frame) and name.endswith((".square", ".square.fill")) and name not in COLORS:
            PARTS[name] = [(frame, F if frame == BIG_SQUARE else how, 1), (d[len(frame):], how, 0)]
            break
PARTS.update({
    "checkmark.square": parted("checkmark.square", (SQUARE, 1)),
    "plus.square": parted("plus.square", (SQUARE, 1)),
    "checkmark.square.fill": parted("checkmark.square.fill", ("M3 3h18v18H3z", 1)),
    "plus.square.fill": parted("plus.square.fill", ("M3 3h18v18H3z", 1)),
    "exclamationmark.triangle": parted("exclamationmark.triangle", ("M12 4L2.5 20h19z", 1)),
    "checkmark.shield": parted("checkmark.shield", (SHIELD, 1)),
    "checkmark.seal": parted("checkmark.seal", (seal(), 1)),
    "square.and.arrow.up": parted("square.and.arrow.up", ("M5 11v9h14v-9", 1)),
    "square.and.arrow.down": parted("square.and.arrow.down", ("M5 11v9h14v-9", 1)),
    "square.and.pencil": parted("square.and.pencil", ("M11 4H4v16h16v-7", 1)),
    "rectangle.portrait.and.arrow.right": parted("rectangle.portrait.and.arrow.right", ("M10 4H4v16h6", 1)),
    "speaker.wave.2": parted("speaker.wave.2", ("M18.5 6.5a7.5 7.5 0 0 1 0 11", 2), ("M16 9a4 4 0 0 1 0 6", 1)),
    "speaker.wave.2.fill": parted("speaker.wave.2.fill", (outline(arc(12, 12, 9, -45, 45), 2), 2),
                                  (outline(arc(12, 12, 5.5, -40, 40), 2), 1)),
    "speaker.slash": parted("speaker.slash", (SPEAKER, 1)),
    "speaker.slash.fill": parted("speaker.slash.fill", (SPEAKER, 1)),
    "wifi": parted("wifi", ("M2 9a15 15 0 0 1 20 0", 2), ("M5.5 12.5a10 10 0 0 1 13 0", 1)),
    "antenna.radiowaves.left.and.right": parted("antenna.radiowaves.left.and.right",
                                                ("M5 18a10 10 0 0 1 0-14M19 4a10 10 0 0 1 0 14", 2),
                                                ("M8 15a5.5 5.5 0 0 1 0-8M16 7a5.5 5.5 0 0 1 0 8", 1)),
    "person.2": parted("person.2", ("M15.5 4.8a3.5 3.5 0 0 1 0 6.4M18 14.5c2.5.7 4 2.5 4 5.5", 1)),
    "person.2.fill": parted("person.2.fill", ("M15 3.9a4 4 0 0 1 0 7.2c1-2.2 1-5 0-7.2zM17 14c3.5.5 6 2.7 6 6.5h-4c0-2.7-.6-4.8-2-6.5z", 1)),
    "doc.on.doc": parted("doc.on.doc", ("M16 8V3H4v13h4", 1)),
    "square.on.square": parted("square.on.square", ("M16 8V4H4v12h4", 1)),
    "square.stack": parted("square.stack", ("M8 3h8", 2), ("M6 6.5h12", 1)),
    "photo.on.rectangle": parted("photo.on.rectangle", ("M17 5V4H3v12h1", 1)),
    "bubble.left.and.bubble.right": parted("bubble.left.and.bubble.right", ("M18 9h3v11l-4-3H9v-2", 1)),
    "list.bullet": parted("list.bullet", ("M9 6h11M9 12h11M9 18h11", 1)),
    "list.number": parted("list.number", ("M10 5h11v2H10zM10 11h11v2H10zM10 17h11v2H10z", 1)),
    "checklist": parted("checklist", ("M12 6h9M12 13h9M12 20h9", 1)),
    "chart.line.uptrend.xyaxis": parted("chart.line.uptrend.xyaxis", ("M4 3v17h17", 1)),
    "lock": parted("lock", ("M8 11V7a4 4 0 0 1 8 0v4", 1)),
    "lock.open": parted("lock.open", ("M8 11V7a4 4 0 0 1 7.5-2", 1)),
    "cloud.rain": parted("cloud.rain", ("M8 18l-1 3M12.5 18l-1 3M17 18l-1 3", 1)),
    "cloud.bolt": parted("cloud.bolt", ("M13 11l-3 5h4l-2 5", 1)),
    "cloud.sun": [(DRAWN["cloud.sun"][0][len(LOW_CLOUD):], S, 1), (LOW_CLOUD, S, 0)],
    "sun.min": parted("sun.min", ("M12 5h.01M12 19h.01M5 12h.01M19 12h.01M7 7h.01M17 17h.01M7 17h.01M17 7h.01", 1)),
    "mappin.and.ellipse": parted("mappin.and.ellipse", ("M6 15.5c-1.8.6-3 1.5-3 2.5 0 1.7 4 3 9 3s9-1.3 9-3c0-1-1.2-1.9-3-2.5", 1)),
    "exclamationmark.circle": [(C, S, 1), (DRAWN["exclamationmark.circle"][0][len(C):], S, 0)],
})
assert not set(PARTS) & set(COLORS)

listed = [n for n, _, _ in SYMBOLS]  # as they are here, for the guide
SYMBOLS.sort(key=lambda s: s[0].encode())  # `pathSymbol` finds a name by halves
names = [n for n, _, _ in SYMBOLS]
assert len(names) == len(set(names))
assert all(k in names for k in COLORS)
n = len(SYMBOLS)
def level(name, k, count):
    lead = 0 if name in FIRST_LEADS else count - 1
    return 0 if k == lead else 1
# Each layer: its symbol, path, how it is drawn, colour and level.
LAYERS = [(names.index(name), d, how, color, level(name, k, len(layers)))
          for name, layers in COLORS.items() for k, (d, how, color) in enumerate(layers)]
LAYERS += [(names.index(name), d, how, 0, lv) for name, layers in PARTS.items() for d, how, lv in layers]
KINDS = [how for _, _, how in SYMBOLS] + [how for _, _, how, _, _ in LAYERS]
assert len(KINDS) <= 4096  # SYMBOL_WEIGHT_STEP

def tidy(d):
    """Numbers without zeros that say nothing: 2.500 is 2.5."""
    import re
    return re.sub(r"(\.\d*?)0+(?=\D|$)", lambda m: "" if m[1] == "." else m[1], d)

def packed(name, items):
    """Strings as `name`_TEXT, PACK of them in each, and where each begins in its own: two bytes a string, where one of
    its own takes 16 and what the loader must know to move it."""
    rows = [items[i:i + PACK] for i in range(0, len(items), PACK)]
    starts = [sum(len(s) for s in row[:k]) for row in rows for k in range(len(row))]
    assert max(starts) < 65536 and all(len("".join(row)) < 16000 for row in rows)  # MSVC's longest literal
    return arr(name + "_TEXT", "StringView", ['"' + "".join(row) + '"' for row in rows]) + arr(name + "_STARTS", "u16", starts)

PACK = 32

PATHS = [tidy(d) for _, d, _ in SYMBOLS]
# Where a layer's drawing is: a part of its symbol's own, or one after all of those, whose number stands for the place.
PLACES = []
for k, d, _, _, _ in LAYERS:
    d = tidy(d)
    at = PATHS[k].find(d)
    if at < 0:
        PATHS.append(d)
    PLACES.append((at, len(d)) if at >= 0 else (len(PATHS) - 1, 0))

def arr(name, typ, items):
    body = "".join(f"    {i},\n" for i in items)
    return f"static {name}: [{typ}; {len(items)}] = [\n{body}];\n"

out = f"""// SPDX-License-Identifier: MIT
// SF Symbols beyond the renderer's seven icons: CeeUI's own drawings of {n} more, by their SF Symbol names, each SVG path
// data in a 24 x 24 box, stroked 2 units wide with round ends, or filled. `systemIcon(name)` gives a symbol's id, which
// `SystemImage`, `Label` and a `Tab` draw (`Ui.symbolBox`); some have colours of their own too. This file is written by tools/gen_symbols.py.

/// The id of the first symbol drawn as a path: the renderer's icons are below it, and a GPU host keys a symbol's
/// mask by 18 bits of its id.
const SYMBOL_PATH_BASE: u32 = 1024;
/// A symbol drawn at another weight than regular is `SYMBOL_PATH_BASE + weight * SYMBOL_WEIGHT_STEP + k`
/// (`symbolWeighted`), so that a GPU host keeps each weight's mask apart.
const SYMBOL_WEIGHT_STEP: u32 = 4096;
/// Added to a symbol's id: drawn in layers, in their own colours, or each as strong as its level, or with a colour for
/// each level. The layout draws it as an icon for each of its layers (`symbolLayer`), so no backend sees it.
const SYMBOL_IN_COLORS: u32 = 1048576;
const SYMBOL_IN_STRENGTHS: u32 = 2097152;
const SYMBOL_IN_PALETTE: u32 = 4194304;
/// The width of a stroked symbol's line in its 24 by 24 box, by weight: regular, then ultralight, thin, light, medium,
/// semibold, bold, heavy and black (`SymbolWeight.code`).
static SYMBOL_STROKES: [f32; 9] = [2.0, 0.8, 1.1, 1.5, 2.3, 2.6, 3.0, 3.4, 3.8];
/// How many symbols are drawn as paths.
const SYMBOL_COUNT: usize = {n};
/// How many layers the symbols that have some have together. Their paths follow the symbols'.
const SYMBOL_LAYERS: usize = {len(LAYERS)};

/// Their SF Symbol names, in the order of their bytes.
{packed("SYMBOL_NAMES", names)}
/// Their paths, then the layers'.
{packed("SYMBOL_PATHS", PATHS)}
/// How each is drawn: 0 stroked, 1 filled, 2 filled by the even-odd rule.
{arr("SYMBOL_KINDS", "u8", KINDS)}
/// The symbol each layer is of, a symbol's from the back.
{arr("LAYER_SYMBOLS", "u32", [k for k, _, _, _, _ in LAYERS])}
/// The colour of each layer, 0 for the symbol's own.
{arr("LAYER_COLORS", "u32", [f"0x{c:08X}" for _, _, _, c, _ in LAYERS])}
/// The level of each layer: 0 primary, 1 secondary, 2 tertiary.
{arr("LAYER_LEVELS", "u8", [lv for _, _, _, _, lv in LAYERS])}
/// Where each layer's drawing is: the part of its symbol's from here, as long as LAYER_LENGTHS says, or for a length of 0
/// the drawing of this number.
{arr("LAYER_PLACES", "u16", [at for at, _ in PLACES])}
{arr("LAYER_LENGTHS", "u16", [length for _, length in PLACES])}
/// Where string `k` of those packed {PACK} together ends in its own `length` bytes: at the next one's place.
fn packedEnd(starts: Slice<u16>, k: usize, length: usize) -> usize =>
    if (k + 1 == starts.length || (k + 1) % {PACK} == 0) length else starts[k + 1] as usize;

fn symbolName(k: usize) -> StringView<static> {{
    let row = SYMBOL_NAMES_TEXT[k / {PACK}];
    return row[SYMBOL_NAMES_STARTS[k] as usize..packedEnd(SYMBOL_NAMES_STARTS[..], k, row.length)];
}}

/// The path of symbol `k`, or past the symbols of a layer.
fn symbolDrawing(k: usize) -> StringView<static> {{
    if (k < SYMBOL_COUNT) {{
        return packedDrawing(k);
    }}
    let from = LAYER_PLACES[k - SYMBOL_COUNT] as usize;
    let length = LAYER_LENGTHS[k - SYMBOL_COUNT] as usize;
    if (length == 0) {{
        return packedDrawing(from);
    }}
    return packedDrawing(LAYER_SYMBOLS[k - SYMBOL_COUNT] as usize)[from..from + length];
}}

fn packedDrawing(k: usize) -> StringView<static> {{
    let row = SYMBOL_PATHS_TEXT[k / {PACK}];
    return row[SYMBOL_PATHS_STARTS[k] as usize..packedEnd(SYMBOL_PATHS_STARTS[..], k, row.length)];
}}

/// The id of the symbol called `name` drawn as a path, or 0.
fn pathSymbol(name: StringView) -> u32 {{
    var from: usize = 0;
    var to: usize = SYMBOL_COUNT;
    while (from < to) {{
        let k = (from + to) / 2;
        let one = symbolName(k);
        if (one == name) {{
            return SYMBOL_PATH_BASE + truncate<u32>(k);
        }}
        var at: usize = 0;
        while (at < one.length && at < name.length && one[at] == name[at]) {{
            at += 1;
        }}
        if (at < name.length && (at == one.length || one[at] < name[at])) {{
            from = k + 1;
        }} else {{
            to = k;
        }}
    }}
    return 0;
}}

/// The name of the `k`th symbol drawn as a path, or null past the last: for a picker of them, and tests.
public fn symbolNameAt(k: usize) -> StringView? => if (k < SYMBOL_COUNT) Some(symbolName(k)) else null;

/// The path of symbol `id` (`systemIcon`'s, drawn as a path) into `builder`, and how to draw it in `color` in a 24
/// by 24 view box over the icon's square; null for the renderer's own icons, or when the path does not fit.
public fn symbolPath(id: u32, builder: borrow mut PathBuilder, color: Color) -> PathLook? {{
    if (id < SYMBOL_PATH_BASE) {{
        return null;
    }}
    let k = ((id - SYMBOL_PATH_BASE) % SYMBOL_WEIGHT_STEP) as usize;
    let weight = ((id - SYMBOL_PATH_BASE) / SYMBOL_WEIGHT_STEP) as usize;
    if (k >= SYMBOL_KINDS.length || weight >= SYMBOL_STROKES.length) {{
        return null;
    }}
    builder.clear();
    if (!builder.svg(symbolDrawing(k)) || builder.overflowed) {{
        return null;
    }}
    if (SYMBOL_KINDS[k] != 0 && SYMBOL_STROKES[weight] < SYMBOL_STROKES[0]) {{
        let share = SYMBOL_STROKES[weight] / SYMBOL_STROKES[0];
        thinPath(mut builder, SYMBOL_KINDS[k] == 2, share, (SYMBOL_STROKES[0] - SYMBOL_STROKES[weight]) / 2.0);
    }}
    let look = match (SYMBOL_KINDS[k]) {{
        0 => PathLook.stroke(color, SYMBOL_STROKES[weight]),
        1 => PathLook.fill(color),
        _ => PathLook.fill(color).withEvenOdd(),
    }};
    return Some(look.viewBox(24.0, 24.0));
}}

/// The line to draw about a filled symbol in the path `symbolPath` gave for `id`, at a weight heavier than regular: as
/// much wider as a stroked symbol's, half of it outside. `verbs` becomes the part of `path` it goes about: all of it, or
/// the first shape of one with others cut out of it, whose cuts stay as wide as they are. Null for the others.
fn symbolEdge(id: u32, look: PathLook, path: Slice<u8>, verbs: borrow mut usize) -> PathLook? {{
    let weight = ((id - SYMBOL_PATH_BASE) / SYMBOL_WEIGHT_STEP) as usize;
    let more = SYMBOL_STROKES[weight] - SYMBOL_STROKES[0];
    if (look.width > 0.0 || more <= 0.0) {{
        return null;
    }}
    verbs = if (look.evenOdd) firstShape(path) else path.length;
    return Some(PathLook.stroke(look.color, more).viewBox(24.0, 24.0));
}}

/// Symbol `id` (`systemIcon`'s) drawn at weight `code` (`SymbolWeight.code`, 0 for regular): another id for a
/// symbol drawn as a path; the renderer's own icons keep theirs, and take the weight as their line's width.
fn symbolWeighted(id: u32, code: u32) -> u32 {{
    if (id < SYMBOL_PATH_BASE || id - SYMBOL_PATH_BASE >= truncate<u32>(SYMBOL_COUNT) || code >= 9) {{
        return id;
    }}
    return id + code * SYMBOL_WEIGHT_STEP;
}}

/// Symbol `id`, weighted or not, drawn in layers as `mode` says (SYMBOL_IN_COLORS, SYMBOL_IN_STRENGTHS or
/// SYMBOL_IN_PALETTE): another id for a symbol that has some, and for SYMBOL_IN_COLORS some with a colour.
fn symbolLayered(id: u32, mode: u32) -> u32 {{
    if (id < SYMBOL_PATH_BASE) {{
        return id;
    }}
    let k = (id - SYMBOL_PATH_BASE) % SYMBOL_WEIGHT_STEP;
    for (at in 0..SYMBOL_LAYERS) {{
        if (LAYER_SYMBOLS[at] == k && (mode != SYMBOL_IN_COLORS || LAYER_COLORS[at] != 0)) {{
            return id + mode;
        }}
    }}
    return id;
}}

/// `icon`, a symbol drawn in layers, as layer `at` of all the layers draws it; null for a layer of another symbol.
/// `inks`: a palette's second and third colours. A layer is as transparent as the icon, a secondary one half as strong
/// and a tertiary one a quarter when drawn in strengths.
fn symbolLayer(icon: Icon, inks: [Color; 2], at: usize) -> Icon? {{
    let id = icon.id % SYMBOL_IN_COLORS;
    let mode = icon.id - id;
    let k = (id - SYMBOL_PATH_BASE) % SYMBOL_WEIGHT_STEP;
    if (LAYER_SYMBOLS[at] != k) {{
        return null;
    }}
    var layer = icon;
    layer.id = id - k + truncate<u32>(SYMBOL_COUNT + at);
    let level = LAYER_LEVELS[at] as usize;
    if (mode == SYMBOL_IN_COLORS) {{
        if (LAYER_COLORS[at] != 0) {{
            layer.color = Color.hex(LAYER_COLORS[at]);
            layer.color.a = icon.color.a;
        }}
    }} else if (level > 0) {{
        if (mode == SYMBOL_IN_PALETTE) {{
            layer.color = inks[level - 1];
        }} else {{
            layer.color.a = icon.color.a / (if (level == 1) 2 else 4);
        }}
    }}
    return Some(layer);
}}

impl<region r> Ui<r> {{
    /// Symbol `icon` (`systemIcon`'s), `size` points square, in `color`; a screen reader passes over it. It is an
    /// icon the backend draws, whose path is built there: it takes none of the frame's bytes.
    /// `stroke`: the line's width of one of the renderer's own icons (0: its own).
    /// `second`, `third`: a palette's other colours.
    @outOfLine
    fn symbolBox(
        borrow mut this,
        icon: u32,
        size: f32,
        color: u32,
        stroke: f32 = 0.0,
        second: u32 = 0,
        third: u32 = 0,
    ) {{
        var look = Style.box().size(Size.fixed(size)).icon(icon, color, stroke);
        look.props.symbolInks = [Color.hex(second), Color.hex(third)];
        this.open(look);
        this.accessHide();
        this.close();
    }}
}}
"""
import os
import sys

target = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ceeui", "src", "symbols.cee")
if "--check" in sys.argv[1:]:
    with open(target, encoding="utf-8") as f:
        if f.read() != out:
            sys.exit("gen_symbols: symbols.cee is not as this tool writes it; run it")
elif "--sheet" in sys.argv[1:]:
    def drawn(d, how, ink):
        if how == S:
            return f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        return f'<path d="{d}" fill="{ink}" fill-rule="{"evenodd" if how == E else "nonzero"}"/>'
    cells = [(name, [(d, how, "#111")]) for name, d, how in SYMBOLS]
    cells += [(name, [(d, how, f"#{c:08X}" if c else "#111") for d, how, c in layers]) for name, layers in COLORS.items()]
    # Those with layers, in strengths and in a palette.
    for inks in (("#0a5cff", "#0a5cff80", "#0a5cff40"), ("#111", "#ff3b30", "#34c759")):
        cells += [(name, [(d, how, inks[lv]) for k, d, how, _, lv in LAYERS if names[k] == name])
                  for name in names if name in PARTS or len(COLORS.get(name, [])) > 1]
    across, w, h = 18, 76, 72
    page = "".join(
        f'<g transform="translate({k % across * w + 14} {k // across * h + 6}) scale(2)">'
        + "".join(drawn(*layer) for layer in layers) + "</g>"
        + f'<text x="{k % across * w + 38}" y="{k // across * h + 64}" font-size="6.5" text-anchor="middle">{name[-24:]}</text>'
        for k, (name, layers) in enumerate(cells))
    tall = (len(cells) + across - 1) // across * h
    with open(sys.argv[sys.argv.index("--sheet") + 1], "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {across * w} {tall}" width="{across * w}" height="{tall}">'
                f'<rect width="100%" height="100%" fill="#fff"/>{page}</svg>')
elif "--names" in sys.argv[1:]:
    print(", ".join(f"`{s}`" for s in listed))
else:
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(out)
