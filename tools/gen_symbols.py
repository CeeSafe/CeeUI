"""Writes ceeui/src/symbols.cee: SF Symbol names drawn as SVG paths in a 24 x 24 box (CeeUI's own drawings).

`--check` fails when the file is not as this writes it; `--names` prints the names, for the guide."""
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

C = circ(12, 12, 9)
S = False  # stroked
F = True   # filled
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
]

names = [n for n, _, _ in SYMBOLS]
assert len(names) == len(set(names))
n = len(SYMBOLS)

def arr(name, typ, items):
    body = "".join(f"    {i},\n" for i in items)
    return f"const {name}: [{typ}; {n}] = [\n{body}];\n"

out = f"""// SPDX-License-Identifier: MIT
// SF Symbols beyond the renderer's seven icons: CeeUI's own drawings of {n} more, by their SF Symbol names, each SVG path
// data in a 24 x 24 box, stroked 2 units wide with round ends, or filled. `systemIcon(name)` gives a symbol's id, which
// `SystemImage`, `Label` and a `Tab` draw (`Ui.symbolBox`). This file is written by tools/gen_symbols.py.

/// The id of the first symbol drawn as a path: the renderer's icons are below it, and a GPU host keys a symbol's
/// mask by 12 bits of its id.
const SYMBOL_PATH_BASE: u32 = 1024;
/// A symbol drawn at another weight than regular is `SYMBOL_PATH_BASE + weight * SYMBOL_WEIGHT_STEP + k`
/// (`symbolWeighted`), so that a GPU host keeps each weight's mask apart: 1024 + 8 × 128 + 127 stays in 12 bits.
const SYMBOL_WEIGHT_STEP: u32 = 128;
/// The width of a stroked symbol's line in its 24 by 24 box, by weight: regular, then ultralight, thin, light, medium,
/// semibold, bold, heavy and black (`SymbolWeight.code`).
const SYMBOL_STROKES: [f32; 9] = [2.0, 0.8, 1.1, 1.5, 2.3, 2.6, 3.0, 3.4, 3.8];
/// How many symbols are drawn as paths.
const SYMBOL_COUNT: usize = {n};

/// Their SF Symbol names.
{arr("SYMBOL_NAMES", "StringView", [f'"{s}"' for s in names])}
/// Their paths.
{arr("SYMBOL_PATHS", "StringView", [f'"{d}"' for _, d, _ in SYMBOLS])}
/// Whether each is filled (else stroked).
{arr("SYMBOL_FILLED", "bool", ["true" if f else "false" for _, _, f in SYMBOLS])}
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
    if (k >= SYMBOL_COUNT || weight >= SYMBOL_STROKES.length) {{
        return null;
    }}
    builder.clear();
    if (!builder.svg(SYMBOL_PATHS[k]) || builder.overflowed) {{
        return null;
    }}
    let look = if (SYMBOL_FILLED[k]) PathLook.fill(color) else PathLook.stroke(color, SYMBOL_STROKES[weight]);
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

impl<region r> Ui<r> {{
    /// Symbol `icon` (`systemIcon`'s), `size` points square, in `color`; a screen reader passes over it. It is an
    /// icon the backend draws, whose path is built there: it takes none of the frame's bytes.
    /// `stroke`: the line's width of one of the renderer's own icons (0: its own).
    fn symbolBox(borrow mut this, icon: u32, size: f32, color: u32, stroke: f32 = 0.0) {{
        this.open(Style.box().size(Size.fixed(size)).icon(icon, color, stroke));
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
elif "--names" in sys.argv[1:]:
    print(", ".join(f"`{s}`" for s in names))
else:
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(out)
