# Platforms and status

This page says where CeeUI runs, what works on each system, which compiler it needs, and what is not there yet.

## Systems

| System | Window | Renderers | Screen reader | Packing |
|---|---|---|---|---|
| macOS | AppKit | `Raster`; Metal | VoiceOver | A `.app`, signed ad hoc |
| Windows | Win32 | `Raster`; Direct3D 12, or Vulkan | NVDA | A `.zip` with the program, its icon and version in it |
| Linux | Wayland and X11 | `Raster`; Vulkan | Orca | A `.deb` and a `.tar.gz` |
| iOS | UIKit | `Raster`; Metal | VoiceOver | A `.app` for the simulator, or signed for a device |
| Android | A `NativeActivity` | `Raster`; Vulkan | TalkBack | An `.apk`, signed with the debug key |
| The web | A canvas in a page | `Raster` | The browser's, through ARIA | A page and a WebAssembly module |

`Raster` is the software renderer. The GPU host (`ceeui-hosts/gpu`) draws with the system's GPU API instead.

Notes on the table:

- **macOS.** Every host builds and runs on macOS.
- **Windows.** The desktop host has run on Windows 11. The GPU host uses Vulkan with `CEEUI_GPU=vulkan`, or when
  Direct3D 12 cannot start.
- **Linux.** The desktop host runs on Wayland and on X11, with a title bar CeeUI draws. It has run on Ubuntu
  under X11.
- **iOS and Android.** The desktop host, built for each, runs the demo on an iPhone and on an Android phone. The iOS
  Simulator's Metal cannot run the GPU host; an iPhone can. [Phones](./phones.md) has the rest.
- **The web.** It is 64-bit WebAssembly, which Chrome and Firefox run and Safari does not yet. [The web](./web.md) has
  the rest.
- **Packing.** `ceeui-pack` packs for a desktop on that desktop, and needs a Mac for iOS and a Unix for Android and the
  web. See [Packing](./tools.md#packing).

## The other hosts

| Host | Status |
|---|---|
| The headless host | Renders the demo to files: screenshots, golden tests and benchmarks |
| The browser host | An HTTP and WebSocket server that streams the demo to a canvas. It streams a fixed 1024 × 640 frame |
| The terminal host | Runs its own small dashboard. The full demo is laid out for pixels, not character cells |

The browser host is not the web host: it runs the app on a server and streams its frames. The web host runs the app
in the browser.

## The compiler

CeeUI needs only the CeeSafe compiler, `ceesafec`, and the system's C compiler.

| What | ceesafec |
|---|---|
| The release CeeUI is tested with in CI | 0.95.139 |
| The least for `ceeui-desktop`, and so for every windowed app | 0.95.139 |
| The least for `ceeui` alone, as the web, browser, terminal and headless hosts use it | 0.95.115 |

A release build leaves out the code an app does not use, so its file is smaller on macOS, iOS and Linux. Each package
states its least version in its `ceesafe.toml`. The screen readers of the table last read the demo with CeeSafe 0.94.3.

CI builds and tests on macOS 15, Ubuntu 24.04 and Windows 2025.

## Accessibility

The controls tell a screen reader what they are, and take its presses, focus and steps. Lists, menus, the menu
bar, tabs and the data grid are containers. With CeeSafe 0.94.3 the demo is read and worked by VoiceOver on macOS
and on an iPhone, NVDA on Windows, Orca on Linux and TalkBack on an Android phone. On the web a page keeps the
app's elements for the browser's reader.

[Accessibility](./accessibility.md) has what each reader gets.

## Not there yet

Accessibility:

- The place of a list's row on iOS, which has none to give.
- Dragging.
- A reader setting a field's text itself on iOS and the web. [What the other systems
  take](./accessibility.md#when-a-reader-writes-into-a-text-field)
- Reading by character in a field outside macOS.
- TalkBack's focus rectangle: the window's surface is the app's.
- NVDA's and Orca's table keys do not yet step from a data grid's row into its cells.

The web host:

- Colour emoji.
- The system's own fonts.
- File dialogs.
- Drag and drop from outside.
- A second window.
- Safari, which does not yet run 64-bit WebAssembly.

Web pages in a window ([`ceeui-webview`](./web-pages.md)):

- Windows, Wayland, iOS and Android.
- Saving files, finding text in a page, zoom, and the questions that sites ask.

Packing:

- macOS: no Developer ID or notarization.
- Windows: no installer, and no signature.
- Linux: no `.rpm`, Flatpak or AppImage.
- Android: a build for Google Play (`--store`) needs Firebase, since only the Gradle build makes one.
- On Windows `ceeui-pack` does not pack for Android or the web.

Not ported from the C version of ClayWind:

- The debug view.
- Clay's built-in transitions. CeeUI has its own transition engine.
