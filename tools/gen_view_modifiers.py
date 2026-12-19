#!/usr/bin/env python3
"""Writes the modifiers every view takes into ceeui/src/views.cee, so that each view has the same list.

SwiftUI puts any view in a box with `.padding`, `.background` or `.frame`. CeeUI does the same: a view's modifier puts
it in a Stack (`boxAround`) and calls the Stack's modifier of that name, which leaves a Stack to chain on. CeeSafe has
no interface a view could take these from (an interface method takes no region, N0216), so each view has its own
one-line copies. They are written here, between two marker lines in views.cee:

    // modifiers: Text text id idHash
    ...                                   written by this tool
    // end of modifiers

The words after `modifiers:` are the view's OneView variant, `text` or `fills` (the box fits the view, or is as wide
as its parent lets it be, for a view that fills its row), then the extra modifiers it takes.

usage: python3 tools/gen_view_modifiers.py [--check]
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIEWS = os.path.join(ROOT, "ceeui", "src", "views.cee")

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
    ("onTapGesture", "action: borrow mut(r) fn()", "action"),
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

BEGIN = re.compile(r"^(\s*)// modifiers: (.*)$")
END = re.compile(r"^\s*// end of modifiers$")
WIDTH = 120


def modifiers(indent, words):
    """The lines between a view's markers."""
    variant, size, extra = words[0], words[1], words[2:]
    if size not in ("text", "fills"):
        sys.exit(f"gen_view_modifiers: '{size}' is not 'text' or 'fills'")
    # A view with no region of its own (DividerView) takes the box's region as the method's.
    has_region = variant != "Divider"
    regions = "<region u>" if has_region else "<region r, region u>"
    one = f"OneView.{variant}(this)" if has_region else f"OneView.{variant}"
    box = f"boxAround({one}, {'true' if size == 'fills' else 'false'})"
    lines = []
    for name, params, args in COMMON + [EXTRA[e] for e in extra]:
        head = f"{indent}public fn {name}{regions}(this{', ' + params if params else ''}) -> Stack<r, u> =>"
        body = f"{box}.{name}({args});"
        if len(head) + 1 + len(body) <= WIDTH:
            lines.append(f"{head} {body}")
        else:
            lines.append(head)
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
    with open(VIEWS, encoding="utf-8") as f:
        text = f.read()
    written = rewrite(text)
    if "--check" in sys.argv[1:]:
        if written != text:
            sys.exit("gen_view_modifiers: views.cee's modifiers are not as this tool writes them; run it")
        return
    if written != text:
        with open(VIEWS, "w", encoding="utf-8", newline="\n") as f:
            f.write(written)


if __name__ == "__main__":
    main()
