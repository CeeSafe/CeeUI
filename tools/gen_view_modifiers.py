#!/usr/bin/env python3
"""Writes the modifiers every view takes into ceeui/src/views.cee, control_views.cee, shape_views.cee and
presentation.cee, so that each view has the same list.

SwiftUI puts any view in a box with `.padding`, `.background` or `.frame`. CeeUI does the same: a view's modifier puts
it in a Stack (`boxAround`) and calls the Stack's modifier of that name, which leaves a Stack to chain on. CeeSafe has
no interface a view could take these from (an interface method takes no region, N0216), so each view has its own
one-line copies. They are written here, between two marker lines in those files:

    // modifiers: Text text id idHash
    ...                                   written by this tool
    // end of modifiers

The words after `modifiers:` are the view's OneView variant; `text`, `fills`, `own` or `both`: the box fits the view,
or is as wide as its parent lets it be (for a view that fills its row), or the view's `fills()` says which, or it takes
all the room it is given (a shape, an image); then the extra modifiers it takes, and `-name` for a common one the
view has its own of.

usage: python3 tools/gen_view_modifiers.py [--check]
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = [
    os.path.join(ROOT, "ceeui", "src", name)
    for name in ("views.cee", "control_views.cee", "shape_views.cee", "presentation.cee")
]

# The modifiers of every view, as Stack has them: (name, parameters, arguments).
COMMON = [
    ("padding", "v: f32", "v"),
    ("paddingX", "v: f32", "v"),
    ("paddingY", "v: f32", "v"),
    ("paddingTop", "v: f32", "v"),
    ("paddingBottom", "v: f32", "v"),
    ("paddingLeading", "v: f32", "v"),
    ("paddingTrailing", "v: f32", "v"),
    ("frame", "width: f32, height: f32", "width, height"),
    ("width", "v: f32", "v"),
    ("height", "v: f32", "v"),
    ("maxWidth", "", ""),
    ("maxHeight", "", ""),
    ("background", "color: u32", "color"),
    ("cornerRadius", "radius: Radius", "radius"),
    ("border", "color: u32, width: f32", "color, width"),
    ("clipped", "", ""),
    ("opacity", "o: f32", "o"),
    ("shadow", "size: ShadowSize", "size"),
    ("offset", "x: f32, y: f32", "x, y"),
    ("rotationEffect", "degrees: f32", "degrees"),
    ("scaleEffect", "factor: f32", "factor"),
    ("blur", "radius: f32", "radius"),
    ("zIndex", "index: i32", "index"),
    ("hidden", "", ""),
    ("help", "text: StringView<r>", "text"),
    ("alignment", "a: Alignment", "a"),
    ("overlay", "content: borrow mut(r) @builder fn(borrow mut Ui<u>)", "content"),
    ("overlayAt", "a: Alignment, content: borrow mut(r) @builder fn(borrow mut Ui<u>)", "a, content"),
    ("backgroundView", "content: borrow mut(r) @builder fn(borrow mut Ui<u>)", "content"),
    ("backgroundViewAt", "a: Alignment, content: borrow mut(r) @builder fn(borrow mut Ui<u>)", "a, content"),
    ("contextMenu", "content: borrow mut(r) @builder fn(borrow mut Ui<u>)", "content"),
    ("navigationTitle", "title: StringView<r>", "title"),
    ("swipeActions", "content: borrow mut(r) @builder fn(borrow mut Ui<u>)", "content"),
    ("leadingSwipeActions", "content: borrow mut(r) @builder fn(borrow mut Ui<u>)", "content"),
    ("onDelete", "action: borrow mut(r) fn()", "action"),
    ("tag", "value: u32", "value"),
    ("onMove", "moved: borrow mut(r) (RowMove?)", "moved"),
    ("onTapGesture", "action: borrow mut(r) fn()", "action"),
    ("onAppear", "action: borrow mut(r) fn()", "action"),
    ("transition", "t: ViewTransition", "t"),
    ("animation", "spec: TransitionSpec", "spec"),
    ("onChange", "value: u64, action: borrow mut(r) fn()", "value, action"),
    ("focusable", "", ""),
    ("accessibilityLabel", "name: StringView<r>", "name"),
    ("accessibilityHidden", "", ""),
    ("accessibilityRole", "role: AccessRole", "role"),
    ("accessibilitySelected", "on: bool", "on"),
    ("styled", "change: borrow fn(Style) -> Style", "change"),
]

# Modifiers a view takes when it has none of its own of that name.
EXTRA = {
    "id": ("id", "name: StringView", "name"),
    "idHash": ("idHash", "hash: u32", "hash"),
    "font": ("font", "look: TextStyle", "look"),
    "foregroundColor": ("foregroundColor", "color: u32", "color"),
    "bold": ("bold", "", ""),
}

# Views with no region of their own: their methods take the box's. DividerView is also a variant with no value.
NO_REGION = {"Divider", "Shape", "Symbol"}
UNIT = {"Divider"}

BEGIN = re.compile(r"^(\s*)// modifiers: (.*)$")
END = re.compile(r"^\s*// end of modifiers$")
WIDTH = 120


def split_params(params):
    """`params` split at its top-level commas: a closure type's own parameters stay whole."""
    parts, depth, start = [], 0, 0
    for k, c in enumerate(params):
        if c in "(<":
            depth += 1
        elif c in ")>":
            depth -= 1
        elif c == "," and depth == 0:
            parts.append(params[start:k].strip())
            start = k + 1
    parts.append(params[start:].strip())
    return [part for part in parts if part]


def modifiers(indent, words):
    """The lines between a view's markers."""
    variant, size = words[0], words[1]
    extra = [w for w in words[2:] if not w.startswith("-")]
    own = {w[1:] for w in words[2:] if w.startswith("-")}
    regions = "<region r, region u>" if variant in NO_REGION else "<region u>"
    one = f"OneView.{variant}" if variant in UNIT else f"OneView.{variant}(this)"
    if size == "both":
        box = f"boxFilling({one})"
    else:
        fills = {"text": "false", "fills": "true", "own": "this.fills()"}.get(size)
        if fills is None:
            sys.exit(f"gen_view_modifiers: '{size}' is not 'text', 'fills', 'own' or 'both'")
        # `fills` first: `this.fills()` is read before `this` is moved into the OneView.
        box = f"boxAround({fills}, {one})"
    lines = []
    for name, params, args in [c for c in COMMON if c[0] not in own] + [EXTRA[e] for e in extra]:
        head = f"{indent}public fn {name}{regions}(this{', ' + params if params else ''}) -> Stack<r, u> =>"
        body = f"{box}.{name}({args});"
        if len(head) + 1 + len(body) <= WIDTH:
            lines.append(f"{head} {body}")
        elif len(head) <= WIDTH:
            lines.append(head)
            lines.append(f"{indent}    {body}")
        else:
            # As `ceesafec fmt` writes a head too long for a line: a parameter a line, each with its comma.
            lines.append(f"{indent}public fn {name}{regions}(")
            for param in ["this"] + split_params(params):
                lines.append(f"{indent}    {param},")
            lines.append(f"{indent}) -> Stack<r, u> =>")
            lines.append(f"{indent}    {body}")
    return lines


def rewrite(text):
    out = []
    lines = text.split("\n")
    k = 0
    while k < len(lines):
        line = lines[k]
        out.append(line)
        m = BEGIN.match(line)
        k += 1
        if not m:
            continue
        while k < len(lines) and not END.match(lines[k]):
            k += 1
        if k == len(lines):
            sys.exit(f"gen_view_modifiers: '{line.strip()}' has no '// end of modifiers'")
        out.extend(modifiers(m.group(1), m.group(2).split()))
    return "\n".join(out)


def main():
    stale = []
    for path in FILES:
        with open(path, encoding="utf-8") as f:
            text = f.read()
        written = rewrite(text)
        if written == text:
            continue
        if "--check" in sys.argv[1:]:
            stale.append(os.path.basename(path))
        else:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(written)
    if stale:
        sys.exit(f"gen_view_modifiers: the modifiers of {', '.join(stale)} are not as this tool writes them; run it")


if __name__ == "__main__":
    main()
