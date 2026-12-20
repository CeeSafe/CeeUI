# CeeUI

CeeUI is a UI toolkit for macOS, Windows, Linux, iOS, Android and the web. It is written in
[CeeSafe](https://ceesafe.github.io/CeeSafe/), a memory-safe language that compiles to C, and needs nothing installed
but the CeeSafe compiler and the system's C compiler.

![The CeeUI demo: two charts over a sortable table of 10,000 orders](docs/data.png)

## What an app looks like

A window is a function. It reads your app's state and says what to show, and a press runs a block that changes the
state.

```ceesafe
import ceeui;

public struct Contacts {
    public online: bool;
    public calls: u32;
}

@builder public fn contactsView(ui: borrow mut Ui, app: borrow mut Contacts) {
    VStack {
        Text("Contacts").title2().bold();
        Toggle("Online", mut app.online);
        Divider();
        for (name in ["Ada Lovelace", "Grace Hopper", "Katherine Johnson"]) {
            HStack {
                Text(name);
                Spacer();
                Button("Call") { app.calls += 1; }
            }
                .maxWidth();
        }
    }
        .leading()
        .maxWidth()
        .maxHeight()
        .padding(20.0)
        .spacing(12.0)
        .foregroundColor(SLATE_100)
        .background(SLATE_900);
}
```

<img src="docs/contacts.png" width="360" alt="The window this code draws: a title, a switch, and three names with a Call button each">

These are [views](site/guide/views.md), in the style of SwiftUI. The same window can be written as plain calls with
Tailwind-style styles, `ui.open(Style.row().p(space(4.0)).bg(SLATE_900).rounded(Radius.Lg))`, and the two mix freely.

CeeUI is immediate mode: the function runs again when something changes, so there are no widgets to keep in step with
your data. An idle window runs no frames.

## Make an app

1. Install the compiler, **ceesafec 0.95.115 or later**:

   ```sh
   curl -fsSL https://ceesafe.github.io/CeeSafe/install.sh | sh     # macOS and Linux
   ```

   ```powershell
   irm https://ceesafe.github.io/CeeSafe/install.ps1 | iex          # Windows
   ```

2. Make an app from the template and run it, on macOS or Linux:

   ```sh
   git clone https://github.com/CeeSafe/CeeUI
   (cd CeeUI/ceeui-pack && ceesafec build)
   CeeUI/ceeui-pack/out/ceeui_pack new tasks --ceeui CeeUI
   cd tasks
   ceesafec fetch
   ceesafec build
   out/tasks
   ```

   A window opens with a list of tasks to add to, tick off and delete. Change it in `src/app.cee`.

[Getting started](site/guide/getting-started.md) goes on from here.

To see everything CeeUI has, run the demo in the picture above, from your clone. This works on Windows too:

```sh
cd CeeUI/ceeui-hosts/desktop
ceesafec build
./out/desktop
```

## What is in it

- **Layout:** rows, columns, wrapping, scrolling and floating elements, with
  [responsive styles](site/guide/styles.md), themes and transitions.
- **[Controls](site/guide/controls.md):** buttons, switches, sliders, tabs, menus and tooltips;
  [lists, data grids and charts](site/guide/lists-grids-charts.md) that build only the rows in view.
- **[Editing](site/guide/editing.md):** text fields, a plain and a rich text editor, undo, the clipboard and input
  methods.
- **[Text](site/guide/text.md) in many scripts:** Arabic, Hebrew, nine Indic scripts and CJK, right-to-left lines,
  colour emoji, and the system's fonts where yours lack a character.
- **Drawing:** a software renderer with gradients, shadows, blur and blend modes, which redraws only what changed; or
  Metal, Vulkan and Direct3D 12.
- **[Accessibility](site/guide/accessibility.md):** VoiceOver, NVDA, Orca and TalkBack read the controls and work them.
- **[Phones](site/guide/phones.md):** touch and gestures, safe areas, the soft keyboard, and saved state.
- **[Tools](site/guide/tools.md):** hot reload, a layout inspector, and packing for macOS, iOS, Android and the web.
- **[Other languages](site/guide/bindings.md):** a C API, with bindings for Swift, Rust and Kotlin.

## Where it runs

| System | Window | Drawn by | `ceeui-pack` makes |
|---|---|---|---|
| macOS | AppKit | Software, or Metal | An `.app`, signed for your own Mac |
| Windows | Win32 | Software, or Direct3D 12 or Vulkan | Nothing yet: run the program `ceesafec build` makes |
| Linux | Wayland and X11 | Software, or Vulkan | Nothing yet: run the program `ceesafec build` makes |
| iOS | UIKit | Software, or Metal | An `.app` for the simulator or a device |
| Android 7.1 and later | NativeActivity | Software, or Vulkan | An `.apk` signed with the debug key |
| The web | A canvas | Software | A page and a WebAssembly module, for Chrome and Firefox |

Know before you start:

- `ceeui-pack --store` makes builds for the App Store and Google Play, but there is no notarization for macOS.
- `ceeui-pack` does not run on Windows.
- Safari cannot run the web build yet, since it lacks 64-bit WebAssembly.

[Platforms and status](site/guide/status.md) has the full list of what works and what is missing.

## The guide

The guide is in [`site/guide`](site/guide/introduction.md). CI compiles its examples, and the one above, against the
library.

| To | Read |
|---|---|
| Learn the basics | [Getting started](site/guide/getting-started.md), [A frame](site/guide/frame.md), [Views](site/guide/views.md), [Coming from SwiftUI](site/guide/swiftui.md) |
| Build a window | [Layout](site/guide/layout.md), [Styles](site/guide/styles.md), [Controls](site/guide/controls.md), [Input](site/guide/input.md), [Drawing](site/guide/drawing.md) |
| Structure an app | [An app](site/guide/app.md), [A desktop host](site/guide/desktop.md), [Testing](site/guide/testing.md) |
| Ship it | [Packing](site/guide/tools.md#packing), [Phones](site/guide/phones.md), [The web](site/guide/web.md) |

## Working on CeeUI

| Path | What it is |
|---|---|
| `ceeui/` | The library: layout, drawing, text, controls. No C code and no dependencies |
| `ceeui-desktop/`, `ceeui-fonts/`, `ceeui-tasks/` | What an app adds to it: a window, the system's fonts, background work |
| `ceeui-web/`, `ceeui-capi/` | The web host, and the C API |
| `ceeui-pack/`, `ceeui-dev/` | The tools: new apps and packing, and hot reload |
| `ceeui-demo/`, `ceeui-demo-tasks/`, `ceeui-hosts/` | The demo, and the programs that show it in a window, on the GPU, on the web, in a terminal or in files |
| `ceeui-tests/` | The tests |

Run the tests, and check the guide's examples after changing the library or a page:

```sh
(cd ceeui-tests && ceesafec test)
python3 tools/guide_check.py
```

CI does both, and builds the demo's desktop, GPU, headless, browser and terminal programs on macOS, Windows and Linux.
CeeUI is also checked against other implementations:

- **Text:** line breaking, word and grapheme boundaries and bidirectional order pass Unicode 16's own test files, and
  shaping is compared with HarfBuzz's glyph by glyph.
- **Drawing:** in a comparison of 500 random frames with ThorVG, 490 were identical; the rest are known differences.
- **Layout:** it was compared with the C original by a differential fuzzer.

[CEESAFE-FINDINGS.md](CEESAFE-FINDINGS.md) records what building CeeUI found in CeeSafe itself, and
[ClayWind-PORT-PLAN.md](ClayWind-PORT-PLAN.md) how it was ported from C.

## Credits and licence

CeeUI is under the MIT licence ([LICENSE](LICENSE)). It began as ClayWind, a C toolkit, and was renamed in November
2026.

- **[Clay](https://github.com/nicbarker/clay)** by Nic Barker: the layout engine is a port of Clay 0.14's, altered for
  CeeSafe. Clay is under the zlib licence ([THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).
- **[ThorVG](https://github.com/thorvg/thorvg):** the software renderer is written to match its output and contains none
  of its code.
- **[renderer.h](https://github.com/TomasBorquez/renderer.h)** by Tomas Borquez: the Tailwind-style API began there.
