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

# A symbol in its own colours (SwiftUI's `.symbolRenderingMode(.multicolor)`): its layers from the back, each a path, how
# it is drawn, and its colour, 0 for the symbol's own (`.foregroundColor`). One not here has one colour in both.
# In the hierarchical and palette modes the last layer is the primary one and one behind it the secondary, but for those
# of FIRST_LEADS, whose first is the primary one.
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
FIRST_LEADS = {"cloud.rain.fill", "cloud.bolt.fill", "lightbulb.fill"}

# Symbols of one colour with parts for the hierarchical and palette modes: the parts of the path that are not its
# primary one, each cut out of the drawing above, with its level (1 secondary, 2 tertiary).
SLASH = "M3 3l18 18"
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
SQUARE = "M4 4h16v16H4z"
PARTS = {name: slashed(name) for name in ("eye.slash", "bell.slash", "heart.slash", "mic.slash", "bookmark.slash")}
# A mark in a circle: the mark leads.
for name, (d, how) in DRAWN.items():
    for ring in (C, D):
        if d.startswith(ring) and d != ring and name not in COLORS and name != "circle.lefthalf.filled":
            PARTS[name] = [(ring, F if how == E else how, 1), (d[len(ring):], how, 0)]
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
PATHS = [(d, how) for _, d, how in SYMBOLS] + [(d, how) for _, d, how, _, _ in LAYERS]
assert len(PATHS) <= 1024

def tidy(d):
    """Numbers without zeros that say nothing: 2.500 is 2.5."""
    import re
    return re.sub(r"(\.\d*?)0+(?=\D|$)", lambda m: "" if m[1] == "." else m[1], d)

def arr(name, typ, items):
    body = "".join(f"    {i},\n" for i in items)
    return f"const {name}: [{typ}; {len(items)}] = [\n{body}];\n"

out = f"""// SPDX-License-Identifier: MIT
// SF Symbols beyond the renderer's seven icons: CeeUI's own drawings of {n} more, by their SF Symbol names, each SVG path
// data in a 24 x 24 box, stroked 2 units wide with round ends, or filled. `systemIcon(name)` gives a symbol's id, which
// `SystemImage`, `Label` and a `Tab` draw (`Ui.symbolBox`); some have colours of their own too. This file is written by tools/gen_symbols.py.

/// The id of the first symbol drawn as a path: the renderer's icons are below it, and a GPU host keys a symbol's
/// mask by 18 bits of its id.
const SYMBOL_PATH_BASE: u32 = 1024;
/// A symbol drawn at another weight than regular is `SYMBOL_PATH_BASE + weight * SYMBOL_WEIGHT_STEP + k`
/// (`symbolWeighted`), so that a GPU host keeps each weight's mask apart.
const SYMBOL_WEIGHT_STEP: u32 = 1024;
/// Added to a symbol's id: drawn in layers, in their own colours, or each as strong as its level, or with a colour for
/// each level. The layout draws it as an icon for each of its layers (`symbolLayer`), so no backend sees it.
const SYMBOL_IN_COLORS: u32 = 1048576;
const SYMBOL_IN_STRENGTHS: u32 = 2097152;
const SYMBOL_IN_PALETTE: u32 = 4194304;
/// The width of a stroked symbol's line in its 24 by 24 box, by weight: regular, then ultralight, thin, light, medium,
/// semibold, bold, heavy and black (`SymbolWeight.code`).
const SYMBOL_STROKES: [f32; 9] = [2.0, 0.8, 1.1, 1.5, 2.3, 2.6, 3.0, 3.4, 3.8];
/// How many symbols are drawn as paths.
const SYMBOL_COUNT: usize = {n};
/// How many layers the symbols that have some have together. Their paths follow the symbols'.
const SYMBOL_LAYERS: usize = {len(LAYERS)};

/// Their SF Symbol names.
{arr("SYMBOL_NAMES", "StringView", [f'"{s}"' for s in names])}
/// Their paths, then the layers'.
{arr("SYMBOL_PATHS", "StringView", [f'"{tidy(d)}"' for d, _ in PATHS])}
/// How each is drawn: 0 stroked, 1 filled, 2 filled by the even-odd rule.
{arr("SYMBOL_KINDS", "u8", [how for _, how in PATHS])}
/// The symbol each layer is of, a symbol's from the back.
{arr("LAYER_SYMBOLS", "u32", [k for k, _, _, _, _ in LAYERS])}
/// The colour of each layer, 0 for the symbol's own.
{arr("LAYER_COLORS", "u32", [f"0x{c:08X}" for _, _, _, c, _ in LAYERS])}
/// The level of each layer: 0 primary, 1 secondary, 2 tertiary.
{arr("LAYER_LEVELS", "u8", [lv for _, _, _, _, lv in LAYERS])}
/// The id of the symbol called `name` drawn as a path, or 0.
fn pathSymbol(name: StringView) -> u32 {{
    for (k in 0..SYMBOL_COUNT) {{
        if (SYMBOL_NAMES[k] == name) {{
            return SYMBOL_PATH_BASE + truncate<u32>(k);
        }}
    }}
    return 0;
}}

/// The name of the `k`th symbol drawn as a path, or null past the last: for a picker of them, and tests.
public fn symbolNameAt(k: usize) -> StringView? => if (k < SYMBOL_COUNT) Some(SYMBOL_NAMES[k]) else null;

/// The path of symbol `id` (`systemIcon`'s, drawn as a path) into `builder`, and how to draw it in `color` in a 24
/// by 24 view box over the icon's square; null for the renderer's own icons, or when the path does not fit.
public fn symbolPath(id: u32, builder: borrow mut PathBuilder, color: Color) -> PathLook? {{
    if (id < SYMBOL_PATH_BASE) {{
        return null;
    }}
    let k = ((id - SYMBOL_PATH_BASE) % SYMBOL_WEIGHT_STEP) as usize;
    let weight = ((id - SYMBOL_PATH_BASE) / SYMBOL_WEIGHT_STEP) as usize;
    if (k >= SYMBOL_PATHS.length || weight >= SYMBOL_STROKES.length) {{
        return null;
    }}
    builder.clear();
    if (!builder.svg(SYMBOL_PATHS[k]) || builder.overflowed) {{
        return null;
    }}
    let look = match (SYMBOL_KINDS[k]) {{
        0 => PathLook.stroke(color, SYMBOL_STROKES[weight]),
        1 => PathLook.fill(color),
        _ => PathLook.fill(color).withEvenOdd(),
    }};
    return Some(look.viewBox(24.0, 24.0));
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
    print(", ".join(f"`{s}`" for s in names))
else:
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(out)
