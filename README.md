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

These are [views](site/guide/views.md), with SwiftUI's names. The same window can be written as plain calls with
Tailwind-style styles, `ui.open(Style.row().p(space(4.0)).bg(SLATE_900).rounded(Radius.Lg))`, and the two mix freely.

CeeUI is immediate mode: the function runs again when something changes, so there are no widgets to keep in step with
your data. An idle window runs no frames.

## If you know SwiftUI

You know most of CeeUI's views. A `List` in a `NavigationStack`, with sections, controls, symbols and a line that
appears with an animation, is [fifty lines](site/guide/for-agents.md#an-app-that-shows-the-rules):

<img src="docs/trip.png" width="360" alt="A packing list titled Lisbon: four items with symbols and check marks, then a stepper, a switch, a button and a line of text">

| | What is there |
|---|---|
| Stacks and grids | `VStack`, `HStack`, `ZStack`, `Grid`, `ScrollView`, and `LazyVStack`, `LazyHStack` and `LazyVGrid`, whose rows can have any height; `HSplitView` and `VSplitView`, whose lines a drag moves |
| Lists and forms | `List`, `Form` and `Section`, with selection, swipe actions, delete and drag to reorder; `OutlineGroup` and `DisclosureGroup` for a tree; `EditableTable` for cells edited as in a spreadsheet |
| Getting around | `NavigationStack`, `TabView`, menus, context menus, sheets, alerts and confirmation dialogs |
| Controls | `Button`, `Toggle`, `Slider`, `Stepper`, `Picker`, `SearchPicker`, `DatePicker`, `DateField`, `ColorPicker`, `TextField`, `SecureField`, `TextEditor`, `ProgressView` |
| Motion | `withAnimation`, springs, transitions, and text that slides to its new lines |
| Drawing | Shapes, paths, and linear and radial gradients, a linear one with up to 32 stops |
| Symbols | Over 850 of SF Symbols' names, in CeeUI's own drawings, with weights and in several colours |

State is where it differs: a control takes `mut app.online`, not `$online`, and there is no `@State`.
[Coming from SwiftUI](site/guide/swiftui.md) goes through it name by name, and lists
[what is not there yet](site/guide/swiftui.md#not-there-yet).

## Make an app

1. Install the compiler, **ceesafec 0.95.139 or later**:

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

## Write it with an AI agent

A new app has an `AGENTS.md` that tells a coding agent how CeeUI is written. Add CeeSafe's rules, and the compiler as a
tool the agent can call:

```sh
cd tasks
ceesafec agents --agent claude       # or gemini, copilot, cursor
```

[CeeUI for AI agents](site/guide/for-agents.md) is the whole of it: how a view may change the state, the mistakes
models make with the compiler's answer to each, and how an agent looks at the window it wrote. CI compiles those
mistakes too, so the answers stay true. To change CeeUI itself with an agent, there is [AGENTS.md](AGENTS.md).

## What is in it

- **[Views](site/guide/views.md):** SwiftUI's stacks, lists, navigation, sheets and animation, as above.
- **Layout:** rows, columns, wrapping, scrolling and floating elements, with
  [responsive styles](site/guide/styles.md), themes and transitions.
- **[Controls](site/guide/controls.md):** buttons, switches, sliders, tabs, menus and tooltips;
  [lists, data grids and charts](site/guide/lists-grids-charts.md) that build only the rows in view.
- **[Editing](site/guide/editing.md):** text fields, a plain and a rich text editor, undo, the clipboard and input
  methods.
- **[Text](site/guide/text.md) in many scripts:** Arabic, Hebrew, nine Indic scripts and CJK, right-to-left lines,
  colour emoji, and the system's fonts where yours lack a character.
- **[Drawing](site/guide/drawing.md):** a software renderer (`Raster`) with gradients, shadows, blur and blend modes,
  which redraws only what changed; or GPU rendering (`ceeui-gpu`) with Metal, Vulkan and Direct3D 12.
- **[Accessibility](site/guide/accessibility.md):** VoiceOver, NVDA, Orca and TalkBack read the controls and work them,
  and custom text controls can take screen-reader writes.
- **[Phones](site/guide/phones.md):** touch and gestures, safe areas, the soft keyboard, and saved state.
- **[Tools](site/guide/tools.md):** hot reload, a layout inspector, pictures of an app without a screen, and packing
  for macOS, Windows, Linux, iOS, Android and the web.
- **[Other languages](site/guide/bindings.md):** a C API, with bindings for Swift, Rust and Kotlin.

## Where it runs

| System | Window | Drawn by | `ceeui-pack` makes |
|---|---|---|---|
| macOS | AppKit | Software, or Metal (`ceeui-gpu`) | An `.app`, ad hoc or signed with Developer ID and notarized (`--notary-profile`) |
| Windows | Win32 | Software, or Direct3D 12 or Vulkan (`ceeui-gpu`) | A `.zip` with the program, its icon and version in it |
| Linux | Wayland and X11 | Software, or Vulkan (`ceeui-gpu`) | A `.deb` and a `.tar.gz`, with a menu entry and icon |
| iOS | UIKit | Software, or Metal (`ceeui-gpu`) | An `.app` or `.ipa` for the simulator or a device |
| Android 7.1 and later | NativeActivity | Software, or Vulkan (`ceeui-gpu`) | An `.apk` or `.aab` |
| The web | A canvas | Software | A page and a WebAssembly module, for Chrome and Firefox |

Know before you start:

- `ceeui-pack --store` makes builds for the App Store (`ios`) and Google Play (`android`).
- `ceeui-pack` makes no installer for Windows, and signs nothing there.
- Safari cannot run the web build yet, since it lacks 64-bit WebAssembly.

[Platforms and status](site/guide/status.md) has the full list of what works and what is missing.

## The guide

The guide is in [`site/guide`](site/guide/introduction.md). CI compiles its examples, and the one above, against the
library.

| To | Read |
|---|---|
| Learn the basics | [Getting started](site/guide/getting-started.md), [A frame](site/guide/frame.md), [Views](site/guide/views.md), [Coming from SwiftUI](site/guide/swiftui.md) |
| Build a window | [Layout](site/guide/layout.md), [Styles](site/guide/styles.md), [Controls](site/guide/controls.md), [Input](site/guide/input.md), [Drawing](site/guide/drawing.md) |
| Write with an agent | [CeeUI for AI agents](site/guide/for-agents.md) |
| Structure an app | [An app](site/guide/app.md), [A desktop host](site/guide/desktop.md), [Testing](site/guide/testing.md), [Web pages](site/guide/web-pages.md), [Building on CeeUI](site/guide/building-on.md) |
| Ship it | [Packing](site/guide/tools.md#packing), [Phones](site/guide/phones.md), [The web](site/guide/web.md) |

## Working on CeeUI

| Path | What it is |
|---|---|
| `ceeui/` | The library: layout, drawing, text, controls. No C code and no dependencies |
| `ceeui-desktop/`, `ceeui-fonts/`, `ceeui-tasks/` | What an app adds to it: a window, the system's fonts, background work |
| `ceeui-gpu/` | GPU rendering backend (`GpuBackend`, `gpuInit`, `gpuAttach`): Metal, Vulkan and Direct3D 12 |
| `ceeui-svg/` | Icons read from SVG files |
| `ceeui-images/` | WebP, ICO and CUR files read as images |
| `ceeui-webview/` | Web pages in a window, with the system's web view |
| `ceeui-pdf/` | PDF files in a window, drawn by the system |
| `ceeui-web/`, `ceeui-capi/` | The web host, and the C API |
| `ceeui-pack/`, `ceeui-dev/` | The tools: new apps and packing, and hot reload |
| `ceeui-demo/`, `ceeui-demo-tasks/`, `ceeui-hosts/` | The demo, and the programs that show it in a window, on the GPU, on the web, in a terminal or in files |
| `ceeui-tests/` | The tests |

[AGENTS.md](AGENTS.md) has the rules for a change, for people too. Run the tests, and check the guide's examples after
changing the library or a page:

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
- **[ThorVG](https://github.com/thorvg/thorvg):** the software renderer is written to match its output and contains
  none of its code.
- **[renderer.h](https://github.com/TomasBorquez/renderer.h)** by Tomas Borquez: the Tailwind-style API began there.
