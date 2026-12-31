# A desktop host

This page explains the host of a desktop app: the part that opens the window, sets memory aside, and runs the frames. For
most apps that is one call, [`runApp`](#runapp). The page then goes through what `runApp` does, step by step, for an app
that writes [a loop of its own](#a-loop-of-your-own), and covers the manifest, Linux, the title bar, menus, file drops, the
theme and the environment variables.

## What a host does

The `ceeui` package has no window, reads no files and allocates nothing by itself. A host supplies those:

| The host gives | To |
|---|---|
| Memory, once, at startup | The `Ui`, the `Damage` and the `Raster` |
| Fonts, as bytes | The `Raster` |
| Input and a clock, each frame | The `Ui`, through a `Platform` |
| A place for the pixels | The window |

On a desktop the `ceeui-desktop` package does most of this over CeeSafe's `Window`. Its `Pane` holds one
window's `Ui`, `Damage` and input. The same host also runs on iOS and Android; see [Phones](./phones.md).

## runApp

`runApp`, of `ceeui-desktop`, is a desktop app's window in one call. It opens the window, sets the memory aside, loads the
system's fonts, and runs frames until the window is closed. This is a whole program:

```ceesafe program
import ceeui;
import ceeui_desktop;

struct Counter {
    count: u64;
}

@builder fn counterView(ui: borrow mut Ui, app: borrow mut Counter) {
    VStack {
        FormatText($"Count: {app.count}").title2();
        Button("Add one") { app.count += 1; }
    }
        .maxWidth()
        .maxHeight()
        .background(Color.page);
}

impl WindowApp for Counter {
    fn frame(borrow mut this, ui: borrow mut Ui, _metrics: borrow Raster) {
        counterView(mut ui, mut this);
    }
}

fn main() -> i32 {
    var app = Counter { count: 0 };
    return runApp("Counter", 320, 200, mut app);
}
```

`runApp(title, width, height, mut app)` takes the size in points. It gives the exit code for `main`: 0 once the window was
closed, or 1 when the app cannot run, with the reason on the error output. It must be called on the main thread.

The app's state is a struct with an `impl WindowApp`. Only `frame` must be written. `@builder` cannot be put on a method, so
a frame made of views calls a function that is one, as here.

| Method | When it is called | What it is for |
|---|---|---|
| `frame(ui, metrics)` | Each frame | Declares the window from the state. `metrics` is what the calls that measure text take |
| `start(ui, window, raster)` | Once, before the first frame | The theme, pictures for the raster, `window.waker()` for a thread |
| `update(ui)` | Before each frame | Taking what threads brought |
| `takesKey(ui, key)` | Before a frame, for each key of it | Whether the app takes the key, so that nothing in the frame has it. See [Keys before the frame](./input.md#keys-before-the-frame) |
| `after(ui, window, raster)` | After each frame is shown | What needs the window or the raster: a file dialog, a new picture. `ui.requestFrame()` shows what it changed |
| `event(event)` | On a phone, before the next frame | `WindowAppEvent`: the app left the screen, came back, or memory is short |
| `stop()` | Once, after the last frame | Saving, ending threads |
| `followsSystemLook()` | Once, before `start` | Whether the theme is the system's, [light or dark](#light-and-dark-mode) |
| `room()` | Once, before the pane is made | How much a frame may hold, as an `AppRoom` |

A frame has no window, so it notes what was asked, and `after` does it:

```ceesafe program
import ceeui;
import ceeui_desktop;

struct Notes {
    full: bool; // asked by the frame, done after it
}

impl WindowApp for Notes {
    fn frame(borrow mut this, ui: borrow mut Ui, _metrics: borrow Raster) {
        ui.open(Style.column().w(Size.grow()).h(Size.grow()).p(space(4.0)).bg(Color.page));
        if (Controls.button(mut ui, "full", "Maximize")) {
            this.full = true;
        }
        ui.close();
    }

    fn start(borrow mut this, ui: borrow mut Ui, _window: borrow mut Window, _raster: borrow mut Raster) {
        ui.setDarkMode(false); // it is dark unless this says so
    }

    fn after(borrow mut this, _ui: borrow mut Ui, window: borrow mut Window, _raster: borrow mut Raster) {
        if (this.full) {
            this.full = false;
            window.toggleMaximized();
        }
    }

    fn room(borrow this) -> AppRoom {
        var room = AppRoom.standard();
        room.elements = 8192;
        return room;
    }
}

fn main() -> i32 {
    var app = Notes { full: false };
    return runApp("Notes", 720, 560, mut app);
}
```

| `AppRoom` | A new app's | Meaning |
|---|---|---|
| `elements` | 4096 | The most elements a frame may declare. With more, the app stops and says so |
| `commands` | 16384 | The most render commands a frame may produce |
| `imagePixels` | 0 | The most pixels the pictures may have together; 0 is one frame's |

Room for elements and commands takes memory whether a frame uses it or not: about 3 KB an element, and 80 bytes a command.
Room for pictures takes none until there are pictures.

`runApp` runs one window, with the software renderer. For a second window, the system's menu bar, a title bar of the app's
own, hot reload that keeps the app where it was, or the GPU, write [a loop of your own](#a-loop-of-your-own).

## The manifest

`ceesafe.toml` names the package and its dependencies. This is what `ceeui-pack new tasks --ceeui CeeUI`
writes:

```toml
[package]
name = "tasks"
version = "0.1.0"
kind = "executable"
windowed = true # a GUI program: no console window on Windows
ceesafec = ">=0.78.0"

[dependencies]
ceeui = { path = "CeeUI/ceeui" }
ceeui_fonts = { path = "CeeUI/ceeui-fonts" }
ceeui_desktop = { path = "CeeUI/ceeui-desktop" }
```

| Key | Meaning |
|---|---|
| `kind = "executable"` | A program with a `main` |
| `windowed = true` | A GUI program: Windows opens no console window for it |
| `ceeui` | The toolkit: layout, styles, controls, text, the software renderer |
| `ceeui_desktop` | `Pane`, `DesktopPlatform`, the system's menus, file drops, the title bar, hot reload's side |
| `ceeui_fonts` | `SystemFonts`: fallback fonts from the system for characters the loaded fonts lack |

Without `--ceeui PATH` the dependencies come from GitHub, and `ceesafec fetch` gets them:

```toml
[dependencies]
ceeui = { git = "https://github.com/CeeSafe/CeeUI.git", branch = "main", dir = "ceeui" }
ceeui_fonts = { git = "https://github.com/CeeSafe/CeeUI.git", branch = "main", dir = "ceeui-fonts" }
ceeui_desktop = { git = "https://github.com/CeeSafe/CeeUI.git", branch = "main", dir = "ceeui-desktop" }
```

`branch = "main"` takes the newest commit when `ceesafec fetch` first writes `ceesafe.lock`. To stay with a
[release](https://github.com/CeeSafe/CeeUI/releases), put its tag in place of the branch, the same one in each line:

```toml
ceeui = { git = "https://github.com/CeeSafe/CeeUI.git", tag = "v0.13.0", dir = "ceeui" }
```

## A loop of your own

The rest of the walk, from here to the end of [the loop](#the-loop), is what `runApp` does, written out in a `main`. The
pieces follow one another in one file, for an app called `tasks`. Its source needs three packages:

```ceesafe skip
import ceeui;
import ceeui_desktop;
import ceeui_fonts;
```

### The window

`main` creates the app's state, then opens a window with a title and a size in points.

```ceesafe skip
fn main() -> i32 {
    var app = App.create();
    var window = match (Window.open("tasks", 720, 560)) {
        Ok(w) => w,
        Err(e) => {
            Console.writeError("tasks: cannot open a window: ");
            Console.writeErrorLine(windowError(e));
            return 1;
        }
    };
```

`Window` is CeeSafe's, from its standard library. It is AppKit on macOS, Win32 on Windows, and Wayland or X11 on
Linux. `windowError` is `ceeui-desktop`'s: it turns the reason a window did not open into words.

From 0.13.0, `let _ = showAppIcon(window);` after it gives the window the icon that `ceeui-pack` packs, on Windows and on
Linux under X11. `runApp` does it by itself. macOS and Wayland need no call.

### Memory

All of CeeUI's memory is set aside here, once. A frame allocates nothing.

```ceesafe skip
    // The UI's and the renderer's memory, set aside once: a frame allocates nothing.
    var storage = zeros(PANE_BYTES);
    let memory = FixedBufferAllocator.over(mut storage.viewMut());
```

`zeros(count)` gives that many zero bytes, and the `FixedBufferAllocator` hands them out to what is created from it.
`PANE_BYTES`, 64 MiB, is room for the pane below, with a frame of any size, and for the renderer's small parts. The
renderer's large buffers come [with the raster](#the-raster).

This is room, not use. The system gives large memory as zeros, and a part of it takes none of the machine's memory until
something is written there. A new app sets aside about 350 MB on a desktop, and uses about 60 MB on a Mac.

Do not write a number of your own. One that is too small shows only when the app starts: `Pane.create` fails, and the
window closes at once. For a pane with other capacities, `Pane.bytes(elements, commands, pixels)` says how much is enough,
given what `Pane.create` is given. Add `capacity.restBytes()` when the raster's small parts come from the same memory.

### The pane and its capacities

```ceesafe skip
    var pane = match (Pane.create(memory, 1, 4096, 16384, MAX_PIXELS_WIDTH * MAX_PIXELS_HEIGHT, window.size())) {
        Ok(p) => p,
        Err(_) => {
            Console.writeErrorLine("tasks: not enough memory for the UI");
            return 1;
        }
    };
```

`Pane.create` takes the memory and five more arguments:

| Argument | Here | Meaning |
|---|---|---|
| `id` | `1` | The pane's number. Each window has its own, from 1 |
| `elements` | `4096` | The most elements a frame may declare |
| `commands` | `16384` | The most render commands a frame may produce, for the `Damage` |
| `pixels` | `MAX_PIXELS_WIDTH * MAX_PIXELS_HEIGHT` | The largest frame the pane keeps a copy of, when several windows share a raster |
| `size` | `window.size()` | The window's size in points |

The capacities are limits, not costs per frame. A frame that declares more elements than fit is not laid out, and
`pane.end` reports it. Raise `elements` if that happens. `ui.roomLeft()` tells before the end of the frame how much more it
could hold ([Capacity](./frame.md#capacity)).

A pane has three public parts that the host uses:

| Field | What it is |
|---|---|
| `pane.ui` | The `Ui` the frame function gets |
| `pane.damage` | The `Damage` that finds what changed between frames |
| `pane.platform` | The `DesktopPlatform`: this frame's input, as the `Ui` reads it |

`pane.setZoom(1.5)` draws all that the window shows half as large again, as a browser zooms a page. The `Ui` then has a
smaller window, in points of its own, and the pane turns what the window tells of places into them. The zoom is from
`LEAST_ZOOM`, 0.25, to `MOST_ZOOM`, 5, and `pane.zoom()` tells it. Call it before `pane.begin`. Give `pane.zoom()` to
`WindowBar.draw` and `WindowBar.act` if the program draws its title bar, and multiply by it the places that the program
gives the window itself, such as a web view's.

### The raster

```ceesafe skip
    let capacity = rasterCapacityFor(window);
    var rasterStorage = RasterStorage.create(capacity);
    var raster = match (Raster.over(memory, capacity, rasterStorage.buffers())) {
        Ok(r) => r,
        Err(_) => {
            Console.writeErrorLine("tasks: not enough memory for the renderer");
            return 1;
        }
    };
```

The `Raster` is the software renderer. It also holds the fonts and measures text, which is why the frame function
and `pane.end` take it. [Drawing](./drawing.md) covers the raster's images and the pixel ratio.

`rasterCapacityFor(window)` is a `RasterCapacity`. On a desktop it is for frames up to `MAX_PIXELS_WIDTH` by
`MAX_PIXELS_HEIGHT`, 6016 by 3384 (a 6K screen), with layers and masks, and 96 MiB for the system's fallback fonts,
since a CJK font is tens of megabytes. On a phone it is for the phone's screen. That is about 530 MB of addresses, of
which macOS and Linux give memory only for what is drawn on. Windows counts it all against the memory it can promise.

A `RasterStorage` is the raster's large buffers, for a capacity: the pixels, the layers, the masks, the images and the
fonts. `Raster.over` makes the raster over them, with its small parts from `memory`. A raster can also be made from an
allocator alone, `Raster.create(memory, capacity)`, with `capacity.bytes()` of memory. That is for a program without a
heap: it writes all of the memory as it starts, so all of it is in use from then on.

The raster keeps letters as it drew them, so that the next frame need not draw them anew. `RasterCapacity.glyphCells` is
the room for them, 262,144 numbers of 4 bytes at most by default. A letter of 13 points on a Retina display takes about
400, once for each sixteenth of a pixel that it starts at. More room can help an app that shows many fonts, sizes or Chinese
characters at once; with 0 no letter is kept.

### Fonts

```ceesafe skip
    if (!loadSystemFonts(mut raster)) {
        Console.writeErrorLine("tasks: no fonts found; set CEEUI_FONT_DIR");
        return 1;
    }
    // Fonts for what the loaded ones lack (other scripts, emoji), found among the system's when a frame needs them.
    var systemFonts = SystemFonts.create();
    // The slanted and bold monospaced faces, loaded when a frame first has text in them.
    var styles = SystemStyles.create();
```

`loadSystemFonts` loads three faces into the raster: a regular one as `FONT_18`, a bold one as `FONT_BOLD`, and a
monospaced one as `FONT_MONO`. It takes them from the first of these places that has them:

| Place | Faces |
|---|---|
| `CEEUI_FONT_DIR`, when set | `Arial.ttf`, `Arial Bold.ttf`, `Courier New.ttf` |
| macOS | Arial, Arial Bold, Menlo |
| Windows | Arial, Arial Bold, Courier New |
| Linux with the Microsoft core fonts | Arial, Arial Bold, Courier New |
| Linux with DejaVu | DejaVu Sans, Sans Bold, Sans Mono |
| Android | Droid Sans, Sans Bold (the variable Roboto, drawn at weight 700), Sans Mono |
| Fedora and others | Liberation Sans, Sans Bold, Mono |
| iOS | Helvetica Neue, its bold, Courier New |

When `CEEUI_FONT_DIR` is set, only that directory is tried.

`SystemStyles` loads the family's other faces from the same place, each when a frame first has text in it: the
slanted ones, for `italic()`, and the monospaced font's bold and slanted ones, for `mono()` with `bold()` or `italic()`.
A program that uses none of them loads none. The files are:

| Place | Slanted, bold slanted | Monospaced bold, slanted, bold slanted |
|---|---|---|
| `CEEUI_FONT_DIR` | `Arial Italic.ttf`, `Arial Bold Italic.ttf` | `Courier New Bold.ttf`, `Courier New Italic.ttf`, `Courier New Bold Italic.ttf` |
| macOS | Arial's | Menlo's |
| Windows, the Microsoft core fonts | Arial's | Courier New's |
| DejaVu | Sans Oblique, Sans Bold Oblique | Sans Mono's |
| Fedora and others | Liberation Sans's | Liberation Mono's |
| iOS | Helvetica Neue's | None |
| Android | None | None |

Where the system has no slanted face, the upright one is drawn leaning. Debian and Ubuntu, for one, keep DejaVu Sans's
slanted faces in a package that is often not installed. Where it has no bold monospaced face, the regular one is drawn.

To use fonts of your own, read the files and call `raster.loadFont(id, bytes)` instead. [Text](./text.md) covers fonts
and font ids.

`SystemFonts` supplies fallbacks. It finds, among the system's fonts, faces for the characters that the loaded
fonts lack: other scripts, and emoji. It scans the system's font folders the first time a character is missing,
so text the loaded fonts cover never causes a scan.

### Before the loop

```ceesafe skip
    var share = RasterShare.create();
    pane.ui.setDarkMode(true);
    pane.ui.setSecondaryIsCommand(match (window.nativeHandle()) {
        WindowHandle.AppKit(_, _) => true,
        _ => false,
    });
```

- `RasterShare` records which pane's frame the raster holds. With one window it needs no more attention.
- `setDarkMode(true)` starts the app in the dark theme.
- `setSecondaryIsCommand` says which key `secondary` means in key bindings: Command on macOS (an AppKit window),
  Control elsewhere. See [State, actions and menus](./app.md#actions-and-key-bindings).

### The loop

Each turn of the loop is one frame. This is the whole of it:

```ceesafe skip
    loop {
        if (pane.takeEvents(mut window)) {
            break; // the window was closed
        }
        pane.begin(mut window);
        appFrame(mut pane.ui, mut app, raster);
        if (!pane.end(mut window, raster)) {
            Console.writeErrorLine("tasks: the frame does not fit the UI's capacity");
            return 1;
        }
        if (styles.supplyFrame(mut raster, pane.ui) + systemFonts.supplyFrame(mut raster, pane.ui) > 0) {
            // The same commands draw other glyphs now; the next frame lays them out with the fonts' measures.
            pane.damage.invalidate();
            pane.ui.requestFrame();
        }
        if (!pane.draw(
            mut raster,
            mut share,
            mut window,
            Color.hex(pane.ui.resolve(Color.page)),
        )) {
            Console.writeErrorLine("tasks: the window refused a frame");
            return 1;
        }
        pane.platform.endFrame();
        if (pane.ui.needsFrame()) {
            window.waitFrame();
        } else {
            Window.waitAny(pane.ui.frameDelayMs(IDLE_MS));
        }
    }
    return 0;
}
```

| Step | What it does |
|---|---|
| `pane.takeEvents(mut window)` | Takes the window's events into the platform: pointer, keys, typed text, touches, the safe area. True when the window asks to close |
| `pane.platform.takeKeys(takes)` | If the app wants keys before the `Ui` has them: takes out those that `takes` gives true for |
| `pane.begin(mut window)` | Starts the frame: measures the time since the last one, and gives the `Ui` the input |
| `appFrame(mut pane.ui, mut app, raster)` | Your frame: declares the window from the app's state |
| `pane.end(mut window, raster)` | Lays the frame out, with text measured by the raster. Sets the cursor, and tells the window where the text input is and what a screen reader may read. False when the frame does not fit the capacity |
| `systemFonts.supplyFrame(mut raster, pane.ui)` | Loads fallback fonts for characters in this frame that no loaded font has. It gives how many faces it loaded |
| `styles.supplyFrame(mut raster, pane.ui)` | Loads the slanted and bold monospaced faces this frame has text in, the first time. It gives how many |
| `pane.draw(mut raster, mut share, mut window, clear)` | Draws what changed into the raster over the `clear` color, and shows those boxes in the window. False when the window refused the frame |
| `pane.platform.endFrame()` | Clears the input that lasts one frame: presses, releases, typed characters |
| `window.waitFrame()` or `Window.waitAny(ms)` | Waits for the next frame |

#### After new fonts

When either `supplyFrame` loads a face, the frame just laid out was measured without it. Two calls put that right:

- `pane.damage.invalidate()` makes the next frame draw whole, because the same commands now draw other glyphs.
- `pane.ui.requestFrame()` runs the next frame at once, so the text is laid out with the new font's measures.

#### Drawing

`pane.draw` draws at the window's pixel ratio, so a Retina display gets one pixel per pixel. The largest
frame is a 6K screen's, `MAX_PIXELS_WIDTH` by `MAX_PIXELS_HEIGHT`, either way up, or any other shape with at most as
many pixels and no longer side. A larger window is drawn at a lower ratio, which the window scales up. Before 0.12.0
the largest is 2880 by 1800, so a window as large as a 4K or 5K screen looks blurred.

Only what changed is redrawn, and the window is given only those boxes. When nothing changed, nothing is drawn or
shown. The clear color is what shows where no element has a background; here it is the page's color.

#### Waiting

```ceesafe skip
        if (pane.ui.needsFrame()) {
            window.waitFrame();
        } else {
            Window.waitAny(pane.ui.frameDelayMs(IDLE_MS));
        }
```

| State | Wait |
|---|---|
| `needsFrame()` is true: input arrived, something animates, or the app asked | `window.waitFrame()`: the next frame at the display's pace |
| Otherwise | `Window.waitAny(ms)`: sleep until a window has an event or is woken, or `ms` pass |

`frameDelayMs(idle)` gives the time to the next thing the frame itself needs: a caret's blink, or a timer the frame
asked for with `ui.requestFrameAfter`. With neither it gives `idle`. `IDLE_MS` is the longest wait there is, so an
idle window uses no CPU until an event arrives. A background job's result wakes it; see
[State, actions and menus](./app.md#background-work).

## Linux: Wayland and X11

The desktop host runs on Wayland and on X11, through CeeSafe's `Window`. The host's code is the same for both, and
the same as on macOS and Windows. One thing can differ on Linux:

| Part | What happens |
|---|---|
| Menus | Where the system gives no menu bar (X11), the app draws its menus in the window with `Controls.menuBar` |

The title bar CeeUI draws, the next section, is the same on every desktop system.

## The title bar

A window opened with `WindowStyle.ProgramTitleBar` has no title bar of the system's, where the system allows that.
CeeUI then draws one: the title, and minimize, maximize and close buttons, in the theme. The demo's host opens
its window this way:

```ceesafe skip
    var window = match (Window.openStyled(
        "CeeUI — CeeSafe",
        startWidth,
        startHeight,
        WindowSurface.Frames,
        WindowStyle.ProgramTitleBar,
    )) {
```

`WindowBar`, in `ceeui-desktop`, draws the bar after the app's frame and acts on its buttons after the layout:

```ceesafe skip
        main.begin(mut window);
        demoFrameWith(mut main.ui, mut app, raster, mut jobs);
        let barPress = WindowBar.draw(mut main.ui, window, "CeeUI — CeeSafe");
        if (!main.end(mut window, raster)) {
            Console.writeErrorLine("desktop: the frame does not fit the UI capacity");
            return 1;
        }
        if (WindowBar.act(mut window, main.ui, barPress)) {
            return 0; // its close button
        }
```

| Call | What it does |
|---|---|
| `WindowBar.draw(mut ui, window, title)` | Draws the bar when the window has the program's title bar. Otherwise it draws nothing |
| `WindowBar.act(mut window, ui, press)` | Tells the window where the bar and its buttons are, minimizes or maximizes on a press, and is true when close was pressed |

Both calls do nothing on a window with the system's title bar, so a host can make them on every system. The window
is told where the bar is so that the system moves the window by it and opens the window's menu there. Where the
system keeps buttons of its own in the bar, as macOS does, the bar leaves them clear and draws none.

The bar is 36 points high (`TITLE_BAR_HEIGHT`) and is fixed over the content. The `Pane` adds its height to the
top of the safe area, so a frame that keeps to the safe area stays below it:

```ceesafe frame
ui.open(Style.column().id("page").w(Size.grow()).h(Size.grow()).bg(SLATE_950).safe(ui.safeArea()));
ui.label("Below the title bar", TextStyle.of().color(SLATE_100));
ui.close();
```

A new app's frame does this already. The same call keeps the content clear of a phone's status bar.

`WindowBar` uses `TitleBar`, which is in `ceeui` and knows nothing of windows. A host of another kind can draw
the bar itself:

```ceesafe frame
let press = TitleBar.draw(mut ui, "My app", false);
if (press.close) {
    ui.requestFrame();
}
```

`TitleBar.draw` gives a `TitleBarPress` with `minimize`, `maximize` and `close`. `TitleBar.layout(ui)` says where
the bar and its buttons were laid out.

## The system's menus

An app describes its menus once, in a `MenuModel`. `systemMenu` turns the model into the system's menus, and
`takeMenuChoices` passes chosen items to the next frame as actions.

Before the loop:

```ceesafe skip
    var menuModel = MenuModel.create();
    demoMenu(mut menuModel);
    var menuSet = false;
```

In the loop, before the frame:

```ceesafe skip
        takeMenuChoices(mut window, menuModel, mut main.platform);
```

After the first frame has drawn:

```ceesafe skip
        if (!menuSet) {
            menuSet = true;
            let shown = match (systemMenu(menuModel, main.ui)) {
                Ok(menu) => window.setMenu(menu).isOk(),
                Err(_) => false,
            };
            let _ = shown && addWindowMenu(window); // macOS's own Window menu, after the demo's
            if (!shown) {
                app.setDrawsMenuBar(true); // no menu bar from the system: the demo draws its own
                main.ui.requestFrame();
            }
        }
```

The menus are set after the first frame because that frame binds the actions' keys, and each item's shortcut is
its action's key binding. When `setMenu` fails, the app draws its own bar with `Controls.menuBar`.

`addWindowMenu` adds the Window menu that a Mac app is expected to have: Minimize, Zoom, full screen, and the list of the
app's windows. The system does all of it, to the window that has the keys, so its items are no actions of the app's. Call it
after each `setMenu`, which makes the bar anew, and name none of the app's own menus "Window". Command+M is Minimize's from then on: a binding of
the app's to `secondary-m` is not run on a Mac. On other systems it does nothing and gives `false`.

[State, actions and menus](./app.md#menus) covers describing menus and handling their actions.

## File drops

`Drops`, in `ceeui-desktop`, passes files dragged from the system on to the frame, and keeps the paths of the
last drop.

Before the loop:

```ceesafe skip
    var drops = Drops.create();
```

In the loop, before the frame:

```ceesafe skip
        drops.poll(mut window, mut main.platform);
```

The frame sees a drag of kind `DRAG_FILES`, and a drop target takes it; see
[Input](./input.md#files-from-the-system). The drop's payload value is a number. After the frame, the host asks
`Drops` for that drop's paths and hands them to the app:

```ceesafe skip
        match (app.takeFileDrop()) {
            Some(n) => {
                match (drops.pathsOf(n)) {
                    Some(paths) => {
                        app.filesDropped(truncate<u32>(paths.length));
                        for (p in paths.view()) {
                            app.fileDropped(p.view().bytes());
                        }
                        main.ui.requestFrame();
                    }
                    null => {}
                }
            }
            null => {}
        }
```

`app.takeFileDrop`, `filesDropped` and `fileDropped` are the demo app's own functions. `drops.pathsOf(number)` is
null when `number` is not the last drop.

## The window in use

`ui.windowFocused()` says whether the window is the one that gets the keys. It turns false when the user goes to another app
or another window, and a frame runs when it changes. An app may save its files then:

```ceesafe frame
let front = ui.windowFocused();
ui.label(if (front) "In use" else "Another window is in use", TextStyle.of());
```

It is about one window. An app with several is in use when one of them has the keys, and a web page of `ceeui-webview` that has
them (`pages.hasKeys`) takes them from its window. In a browser it is about the page. A window counts as the one in use from
the start, until the system says otherwise.

When files are dropped on a window, macOS leaves the app that they came from in use. An app that goes on with them, as one
that opens them, may come to the front:

```ceesafe skip
let _ = bringToFront(window); // after a drop that the app took
```

`bringToFront(window)` takes the keys from the app that has them, so call it only for what the user did. The system does it a
little later. On other systems it does nothing and gives false.

## Full screen

A Mac app fills the screen from its Window menu or the window's green button. For a mode of its own, as an editor's without
distractions, it asks for it:

```ceesafe skip
let _ = setFullScreen(window, !isFullScreen(window)); // for a command of the app
```

`isFullScreen(window)` is true however it came about. The system takes about a second, tells the new size as after any other
change, and drops a call that comes while it is at it; `setFullScreen` gives true for that one too. So look at
`isFullScreen` again rather than keep a flag. On other systems both do nothing and give false.

## Held letters

On macOS a held letter offers its accents, or does nothing, where other systems repeat it. An app whose letters are keys, as
a game or an editor with Vim's, wants them repeated. It says so first in `main`, before the window is opened:

```ceesafe skip
fn main() -> i32 {
    let _ = repeatHeldLetters();
    var app = App.create();
    return runApp("Snake", 720, 560, mut app);
}
```

It is for the whole app, its text fields too, which then offer no accents. What the user has set for the app or for all apps
goes before it. On other systems it does nothing and gives false.

## Light and dark mode

The theme is a flag on the `Ui`. The host sets it at startup, and the app may change it in a frame.

| Call | What it does |
|---|---|
| `ui.setDarkMode(on)` | Sets the theme |
| `ui.isDarkMode()` | Reads it |
| `ui.theme(dark, light)` | One of two colors, by the theme |
| `ui.tone(dark)` | A dark theme's color as it is, or, in the light theme, a slate turned over: 50 and 950, 100 and 900, and so on |

```ceesafe frame
let dark = ui.isDarkMode();
ui.open(Style.row().p(space(4.0)).gap(space(3.0)).bg(ui.theme(SLATE_950, SLATE_50)));
ui.label("Theme", TextStyle.of().color(ui.tone(SLATE_100)));
if (Controls.button(mut ui, "theme", if (dark) "Light" else "Dark")) {
    ui.setDarkMode(!dark);
}
ui.close();
```

The built-in controls draw in the theme by themselves. On Android, the pane passes the theme on to the system:
the clock, the battery and the navigation buttons are light over a dark app and dark over a light one (Android 7 keeps its
navigation buttons white). So an app that draws a light page calls `setDarkMode(false)`, even if it takes no colour from
the theme. An iPhone chooses its status bar's colour by what is under it.

The host follows the theme for the clear color:

```ceesafe skip
            Color.hex(pane.ui.resolve(Color.page)),
```

`runApp` starts dark, and the app's `start` may say otherwise. An app that is to look as the system does says so:

```ceesafe skip
impl WindowApp for App {
    fn followsSystemLook(borrow this) -> bool => true;
```

Its first frame is then dark or light as the system is, and it changes when the system does. On Linux the first frames are as
`start` left them, until the desktop has answered. `ui.setDarkMode` still sets the theme, until the system's next change.
Where the system does not tell, the app starts dark as before.

A loop of your own starts a `LookWatch`, which wakes the window when the look changes, and asks it in each frame:

```ceesafe skip
let watch = LookWatch.start(window.waker()) ?? { return 1; }; // null when no thread can be started
// in the loop, before the frame:
if (watch.look().dark is Some(dark)) {
    pane.ui.setDarkMode(dark);
}
```

| System | Dark | `strong`: the user asked for strong contrasts |
|---|---|---|
| macOS | The system's appearance, also when it changes by the time of day | "Increase contrast" |
| Windows | The mode for apps | A contrast theme is on |
| Linux | The desktop's portal, or GNOME's setting, asked through `gdbus` and `gsettings` every five seconds | Not told |
| iOS, Android, the web | Not told: `dark` is null | Not told |

`systemLook()` asks once. The controls have no strong contrasts of their own: `strong` is for an app that has colours for it.

The system's own title bar follows the system, not the app's theme. An app that is dark on a light system, or the other way
round, says so when its theme changes:

```ceesafe skip
let _ = setTitleBarDark(window, pane.ui.isDarkMode()); // null: as the system has it
```

It works on macOS, and on Windows 10 from version 1809. Elsewhere it does nothing and gives false.

The demo's host starts dark unless `CEEUI_LIGHT` is set:

```ceesafe skip
    let dark = match (resumed) {
        Some(r) => r.dark,
        null => Environment.variable("CEEUI_LIGHT") == null,
    };
```

## The trash

`moveToTrash(path)` moves a file or a folder to the system's trash, from where the user can take it back, as `File.remove` of
the standard library does not allow. It takes a whole path:

```ceesafe skip
match (moveToTrash(path)) {
    Ok(_) => {}
    Err(TrashError.Missing) => { this.say("It is not there any more."); }
    Err(TrashError.OtherDisk) => { this.say("It is on another disk than the trash."); }
    Err(TrashError.Refused) => { this.say("The system refused."); }
}
```

macOS and Windows do it themselves. On Linux it is the trash that the desktops share, in the user's home folder. A file on
another disk stays where it is there, and the error says so: ask the user whether to delete it.

It waits for the disk, so call it on another thread for a large folder.

## Environment variables

| Variable | Read by | Effect |
|---|---|---|
| `CEEUI_FONT_DIR=DIR` | `loadSystemFonts` and `SystemStyles`, so `runApp` and the demo | The directory that holds `Arial.ttf`, `Arial Bold.ttf` and `Courier New.ttf`, and their other faces (see [Fonts](#fonts)) |
| `CEEUI_FONT_PATH=DIR` | `SystemFonts` | One more folder to search for fallback fonts |
| `CEEUI_LIGHT=1` | The demo's host | Starts in light mode |
| `CEEUI_DRAWN_MENUS=1` | The demo's host | Draws the menu bar in the window on every system |

```sh
CEEUI_LIGHT=1 CEEUI_FONT_DIR=/usr/share/fonts/truetype/dejavu ./out/desktop
```

## More in the demo's host

`ceeui-hosts/desktop/src/main.cee` is a fuller host. Beyond what `runApp` does it has:

- a second window that shares the app's state and the raster: [Several windows](./app.md#several-windows);
- the system's file dialogs: [File dialogs](./app.md#file-dialogs);
- background jobs that wake the window: [Background work](./app.md#background-work);
- hot reload, and a phone's saved state: [Saving and restoring state](./app.md#saving-and-restoring-state).
