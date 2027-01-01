# What CeeUI is

This page says what CeeUI is, what it runs on, what is in it, and how its repository is laid out.

## A UI toolkit in CeeSafe

CeeUI is an immediate-mode UI toolkit with Tailwind-flavoured styles. It is written in
[CeeSafe](https://ceesafe.github.io/CeeSafe/), a memory-safe systems language that compiles to C.

An app is a function, the frame. It runs whenever something changed and declares the whole window from the app's
state. There are no widget objects to create and keep in step with your data.

```ceesafe
import ceeui;

public struct Hello {
    public greeted: bool;
}

public fn helloFrame(ui: borrow mut Ui, app: borrow mut Hello) {
    ui.open(Style.column().w(Size.grow()).h(Size.grow()).center().gap(space(4.0)).bg(SLATE_950));
    ui.label(if (app.greeted) "Hello." else "Nobody greeted yet.", TextStyle.of().size(20.0).color(SLATE_100));
    if (Controls.button(mut ui, "greet", "Greet")) {
        app.greeted = true;
    }
    ui.close();
}
```

The same window can be written in [views](./views.md), as SwiftUI is. Each view draws what those calls draw:

```ceesafe
import ceeui;

public struct Hello {
    public greeted: bool;
}

@builder public fn helloFrame(ui: borrow mut Ui, app: borrow mut Hello) {
    VStack {
        Text(if (app.greeted) "Hello." else "Nobody greeted yet.").title3().foregroundColor(SLATE_100);
        Button("Greet") { app.greeted = true; }
    }
        .justify(Justify.Center)
        .maxWidth()
        .maxHeight()
        .spacing(space(4.0))
        .background(SLATE_950);
}
```

The parts under that function are CeeUI's own:

| Part | What it is |
|---|---|
| Layout engine | A port of [Clay](https://github.com/nicbarker/clay) 0.14's layout core: rows and columns, grow, fit, fixed and percent sizes, wrapping, floating elements, scrolling |
| Style builder | `Style`, built Tailwind-fashion: `Style.row().p(space(4.0)).bg(SLATE_900).rounded(Radius.Lg)` |
| Software renderer | `Raster`: anti-aliased paths, rounded rectangles, borders, gradients, images, shadows, filters, blend modes |
| GPU backends | The GPU host draws the same frames with Metal, Vulkan or Direct3D 12 |
| Fonts | TrueType and OpenType (CFF) fonts and collections, read and rendered by the toolkit |
| Text shaping | OpenType GSUB and GPOS, Arabic joining, Indic scripts, bidirectional lines, colour emoji, line breaking |
| Controls | Buttons, text fields, lists, a data grid, charts, menus and more |

Nothing is installed but the CeeSafe compiler, `ceesafec`. [Getting started](./getting-started.md) takes you from
there to a window of your own.

## What it runs on

One app runs on each of these:

| System | How it is drawn |
|---|---|
| macOS | A native window (AppKit); the software renderer, or Metal in the GPU host |
| Windows | A native window (Win32); the software renderer, or Direct3D 12 or Vulkan in the GPU host |
| Linux | A window on Wayland or X11; the software renderer, or Vulkan in the GPU host |
| iOS | An app packed by `ceeui-pack`; Metal in the GPU host |
| Android | An `.apk` packed by `ceeui-pack`; Vulkan in the GPU host |
| The web | A WebAssembly module that draws onto a canvas with the software renderer |

There are three more hosts for the demo: a headless one that writes frames to files, one that streams frames to a
browser page, and one that draws a small dashboard in a terminal.

[A desktop host](./desktop.md), [Phones](./phones.md) and [The web](./web.md) describe each kind of host.
[Status](./status.md) says what has been run where, and what is missing.

## What is in it

- [A frame](./frame.md): how a frame runs, when it runs, and what is kept between frames.
- [Views](./views.md): a window written as SwiftUI is, with stacks, text, buttons and modifiers.
- [Layout](./layout.md): rows, columns, sizes, alignment, wrapping, floating elements and scrolling.
- [Styles](./styles.md): the style builder, colours, variants, responsive styles, themes and transitions.
- [Text](./text.md): labels, fonts, rich text and text shaping.
- [Controls](./controls.md): buttons, checkboxes, sliders, radio buttons, tabs, tooltips and menus.
- [Lists, grids and charts](./lists-grids-charts.md): the virtual list, the data grid and charts.
- [Editing](./editing.md): text fields and text editing.
- [Input](./input.md): the pointer, the keys, touch gestures, and drag and drop.
- [Drawing](./drawing.md): vector paths.
- [An app](./app.md): an app's state, and background work.
- [A desktop host](./desktop.md), [Phones](./phones.md) and [The web](./web.md): the hosts.
- [Accessibility](./accessibility.md): what a screen reader is told.
- [Bindings](./bindings.md): CeeUI from C.
- [Tools](./tools.md): packing, hot reload and the layout inspector.
- [Testing](./testing.md): the test suite.
- [CeeUI for AI agents](./for-agents.md): the rules, and the mistakes models make.

## The packages

The repository is a set of CeeSafe packages. An app depends on `ceeui`, and on the hosted packages it needs.

| Path | What it is |
|---|---|
| `ceeui/` | The library: layout, the renderer, fonts, images, controls, `Ui`, `Style`, transitions and damage tracking |
| `ceeui-fonts/` | System font discovery for hosts: fallback fonts for the characters a frame's fonts lack |
| `ceeui-desktop/` | What a desktop app needs around CeeUI: `runApp`, `DesktopPlatform` over CeeSafe's `Window`, the system's fonts, `Pane`, the system's menus, file drops, and hot reload's side in the app |
| `ceeui-tasks/` | Background work for a UI: a `Task` runs jobs on threads, and their results wake the window |
| `ceeui-svg/` | Icons read from SVG files, as a view |
| `ceeui-images/` | WebP, ICO and CUR files read as images |
| `ceeui-gpu/` | GPU rendering backend (`GpuBackend`, `gpuInit`, `gpuAttach`): Metal, Vulkan and Direct3D 12 |
| `ceeui-webview/` | Web pages in a window, with the system's web view: macOS, and Linux with X11 |
| `ceeui-pdf/` | PDF files in a window, drawn by the system: macOS, Windows, iOS and Android |
| `ceeui-web/` | The web host: a CeeUI app as a WebAssembly module in a browser |
| `ceeui-capi/` | CeeUI for C: a C header, and bindings built on it |
| `ceeui-demo/` | The demo app, and `ScriptPlatform`, a scripted input source for tests |
| `ceeui-demo-tasks/` | What the demo's hosts share: its saved state and its background jobs |
| `ceeui-dev/` | Hot reload: rebuilds an app when its sources change and restarts it where it was |
| `ceeui-pack/` | Packing: an app as a macOS `.app`, a Windows `.zip`, a Linux `.deb`, an iOS `.app`, an Android `.apk` or a web page; and `new`, a new app from its template |
| `ceeui-hosts/desktop/` | The demo in a native window |
| `ceeui-hosts/headless/` | The demo rendered to files: screenshots, golden tests and benchmarks |
| `ceeui-hosts/browser/` | An HTTP and WebSocket server that streams the demo to a `<canvas>` page |
| `ceeui-hosts/terminal/` | A small dashboard drawn in a terminal, with mouse and keyboard |
| `ceeui-hosts/gpu/` | The demo drawn by the GPU: Metal, Vulkan or Direct3D 12 |
| `ceeui-hosts/web/` | The demo on the web host |
| `ceeui-tests/` | The test suite (`ceesafec test`) |

`ceeui` itself is not hosted: it reads no files and opens no windows. A host gives it input through a
`Platform` and takes its drawing through a `Backend`. [A frame](./frame.md) shows both.

## Credits

CeeUI stands on [Clay](https://github.com/nicbarker/clay) by Nic Barker. The layout model, the element and
sizing rules and the layout algorithms are Clay's. The layout engine here (`ceeui/src/layout_*.cee`) is a port
of them, altered for CeeSafe. Clay is under the zlib licence; its notice is in the repository's
`THIRD_PARTY_NOTICES.md`.

The software renderer is written from scratch to match the output of [ThorVG](https://github.com/thorvg/thorvg),
and contains none of its code. The Tailwind-style API began as
[TomasBorquez/renderer.h](https://github.com/TomasBorquez/renderer.h).

CeeUI is under the MIT licence.
