# Working on CeeUI

This is for coding agents, and people, who change CeeUI itself. To write an app with CeeUI, read
[CeeUI for AI agents](site/guide/for-agents.md) instead.

CeeUI is a UI toolkit in CeeSafe. The language, its commands and its common mistakes are in
[ceeui/AGENTS.md](ceeui/AGENTS.md), which `ceesafec agents` writes: do not edit that one by hand.

## Where things are

The root is no package. Each directory with a `ceesafe.toml` is one, and commands run inside it.

| To change | Look in |
|---|---|
| A view or a modifier | `ceeui/src/*views.cee`, `collections.cee`, `menus.cee`, `presentation.cee` |
| A control's behaviour | `ceeui/src/controls.cee`, `text_field.cee`, `text_view.cee`, `list_view.cee` |
| Layout | `ceeui/src/layout_*.cee` |
| Drawing in software | `ceeui/src/raster_*.cee` |
| Drawing on the GPU | `ceeui-gpu/`, `ceeui-hosts/gpu/` |
| The window, the clipboard, a screen reader | `ceeui-desktop/` |
| Icons from SVG files | `ceeui-svg/` |
| WebP, ICO and CUR files | `ceeui-images/`; PNG, JPEG, GIF and BMP are in `ceeui/src/image*.cee` |
| Web pages in a window | `ceeui-webview/` |
| PDF files in a window | `ceeui-pdf/` |
| A new app's files | `ceeui-pack/template/` |
| The guide | `site/guide/*.md` |

## Files that are written by a script

Change the source and run the script. CI fails when `templates.cee` is not what its script writes.

| File | Written by |
|---|---|
| `ceeui-pack/src/templates.cee` | `python3 ceeui-pack/template/make_templates.py` |
| `ceeui/src/symbols.cee` | `python3 tools/gen_symbols.py` |
| `ceeui-images/src/webp_tables.cee` | `python3 tools/gen_webp_tables.py` |
| `ceeui/src/unicode_data.cee`, `indic_data.cee`, `indic_machine_data.cee` | The scripts in `tools/unicode/` |

## Check a change

```sh
(cd ceeui && ceesafec check && ceesafec fmt --check)     # and in every other package you touched
(cd ceeui-tests && ceesafec test)
python3 tools/guide_check.py                             # the README's, the guide's and a new app's examples
python3 tools/run_app_check.py                           # after changing runApp or the Pane
python3 tools/stack_check.py                             # after changing what a stack does as it is drawn
python3 tools/pack_check.py                              # after changing ceeui-pack
python3 tools/web_pages_check.py                         # after changing ceeui-webview; on Linux with xvfb-run -a
(cd site && pnpm install && pnpm run build)              # after changing the guide; fails on a dead link
```

A change that shows needs a look too. `tools/window_png.py` runs a program without a screen and writes a PNG:

```sh
(cd ceeui-hosts/desktop && ceesafec build)
python3 tools/window_png.py --size 1024x640 ceeui-hosts/desktop/out/desktop demo.png
```

## Rules

- **Fix a bug where it is.** Give it a test in `ceeui-tests/tests` that fails without the fix. A bug of the compiler
  goes into [CEESAFE-FINDINGS.md](CEESAFE-FINDINGS.md), with the smallest program that shows it.
- **`ceeui/` has no C code and no dependencies.** What needs the system belongs in `ceeui-desktop`,
  `ceeui-webview` or a host.
- **A view keeps SwiftUI's name and meaning** when SwiftUI has it. Add it to the table in `site/guide/swiftui.md`, and
  describe it in `site/guide/views.md`.
- **A public name has a doc comment** (`///`) that says what it does and what it takes. Agents and people find names by
  searching the source.
- **A frame allocates nothing for its views.** Memory is set aside when the window opens.
- **Views nest, so a view's `draw` keeps little on the stack.** What builds a `Style` goes in an `@outOfLine` function that
  has returned before the content is drawn. `tools/stack_check.py` has the budgets.
- **Every example in the guide compiles.** `tools/guide_check.py` says how a fence marks a frame, a view, or a mistake
  with the error it must give. Say only what you have seen the library do.
- **Write plainly.** No marketing, one term for one thing, and gaps named as gaps.

## Before you finish

- [ ] The tests pass, and the packages you touched pass `ceesafec check` and `ceesafec fmt --check`.
- [ ] The guide says what the library now does, and `guide_check.py` reports 0 problems.
- [ ] You looked at a picture of what changed, in the dark theme and the light one.
