# Building on CeeUI

This page is for a project, or its coding agents, that uses CeeUI from a repository of its own while CeeUI goes on changing:
which commit to take, what is worth knowing first, and how to propose a change without getting in another project's way.

## What to take

Name one commit or [release](https://github.com/CeeSafe/CeeUI/releases) for every CeeUI package, the same in each line. The
newest release is 0.13.0.

```toml
[dependencies]
ceeui = { git = "https://github.com/CeeSafe/CeeUI.git", tag = "v0.13.0", dir = "ceeui" }
ceeui_fonts = { git = "https://github.com/CeeSafe/CeeUI.git", tag = "v0.13.0", dir = "ceeui-fonts" }
ceeui_desktop = { git = "https://github.com/CeeSafe/CeeUI.git", tag = "v0.13.0", dir = "ceeui-desktop" }
```

Name `ceeui-svg`, `ceeui-webview` and `ceeui-pdf` the same way if you use them, and from 0.12.0 `ceeui-images`. A project
that needs what came after the newest release takes `branch = "main"`,
whose newest commit `ceesafec fetch` writes into `ceesafe.lock`, until the next one. Commit the lock.
Move on with a change of its own, run your tests, and read what was merged since.

A project that will change CeeUI too can keep a clone beside its packages, and name it with `path`.

## What is there

| Need | Where |
|---|---|
| A window in one call | [`runApp`](./desktop.md#runapp) |
| Several windows, the system's menu bar, an own title bar | [A loop of your own](./desktop.md#a-loop-of-your-own) |
| Buttons, lists, tabs, menus, sheets | [Views](./views.md), [Controls](./controls.md) |
| Text fields and editors | [Editing text](./editing.md) |
| Shortcuts | [Actions and key bindings](./app.md#actions-and-key-bindings) |
| Icons from SVG files | [`ceeui-svg`](./drawing.md#icons-from-svg-files) |
| Images from WebP, ICO and CUR files | [`ceeui-images`](./drawing.md#webp-files-and-icons-of-windows) |
| Work on threads | [`ceeui-tasks`](./app.md) |
| Sites, and pages in HTML, drawn by the system's WebKit | [Web pages in a window](./web-pages.md) |
| Only drawing and measuring text, for an engine or a layout of your own | `Raster`, `Command` and `TextMetrics` in `ceeui`, and `ceeui-fonts` |
| A picture of the window for an agent or a test | [For AI agents](./for-agents.md#look-at-the-window) |

[Platforms and status](./status.md) says what runs where.

## Known traps

Each of these was met in a program with CeeUI 0.6.0, and is still so in 0.13.0 where it does not say otherwise.

- **A loop of your own from before 0.7.0 takes far more memory.** Give the raster its buffers with
  [`RasterStorage`](./desktop.md#the-raster), as `runApp` does: one program went from about 400 MB to 95 MB on Linux.
- **A frame with more elements than `AppRoom.elements` is not laid out at all.** Ask for more room at the start.
- **Before 0.9.0 `absolute()` or `fixed()` together with `clip()`**, inside a panel that clips or scrolls, leaves the
  panel's clip in force for everything declared after the panel. Put the clip on an inner element. From it, that is not
  needed.
- **Before 0.11.0 `keyContext` comes before `registerFocusable`** for the same element. The other way round its keys
  do nothing. From it, the order does not matter.
- **Before 0.8.0 the space bar reaches no key binding.** From it, `ctrl-space` works.
- **Before 0.9.0 a key with an action also does what it does without.** A binding with Alt types its letter, and
  one with Command or Control and Enter puts a new line into an editor. From it, neither does.
- **Before 0.9.0 Tab always moves the focus.** From it, a control keeps one with `ui.takeTab()`.
- **Before 0.9.0 a `Ui` has room for 128 key bindings**, and `ui.bind` only gives false for one more. From it,
  there is room for 512.
- **Before 0.9.0 Command with an arrow moves the caret by one place on macOS**, and Command with Up does nothing in a
  field. From it, they go to the ends of the line and of the text.
- **Before 0.9.0 the wheel's sideways part is dropped**, and a panel that scrolls only sideways keeps the wheel from
  the list it stands in. From it, neither is so.
- **Before 0.9.0 a list's rows that are drag sources take the list along** when the mouse drags one. From it, the
  list stays, and the wheel scrolls it.
- **Before 0.9.0 `ui.scrollTo` does nothing for a list that is not open yet**, so one that was hidden shows its top
  for a frame. From it, the list opens where it was told.
- **Before 0.9.1 the wheel scrolls 2.5 times as far on macOS** as in the system's own panels. From it, as far.
- **Before 0.11.0 the mouse's middle button reaches no app.** From it, `ui.middlePressedOn(id)` tells of it, to
  close a tab with. A program that writes a whole `Pointer { … }` itself gives it three more fields, or begins with `Pointer.at`.
- **On macOS, while a web page has the keys, `ui.windowFocused()` is false**, as a page is a window of its own there. From
  0.9.1, the modifier keys count as held all the same.
- **Before 0.9.1 Option always types on macOS**, and begins accents. From it, a terminal has it as Meta with
  `ui.takeOption()`.
- **Before 0.9.1 an app cannot make its window fill the screen.** From it, `setFullScreen` does on macOS
  ([Full screen](./desktop.md#full-screen)); not yet on Windows and Linux.
- **Before 0.10.0 the title bar is as the system has it**, under an app of the other theme too. From it,
  [`setTitleBarDark`](./desktop.md#light-and-dark-mode) sets it on macOS and Windows.
- **Before 0.10.0 the Insert key reaches no app.** From it, it is `Key.Insert`, and `insert` in a binding.
- **Before 0.10.0 no text has a line through it or under it.** From it, a look has `strikethrough()` and
  `underline()`. A program that makes a `TextRun` itself gives it `struck` and `underlined`, and a `Backend` that draws text
  itself draws the lines, at `run.lineBox`.
- **Before 0.11.0 `ceeui-svg` leaves out a picture's text** without a word: an icon that is a letter in a box is an empty
  box. From it, text is drawn. A program that draws the shapes itself has the texts from `icon.textAt(k)`,
  in a box `icon.boxWidth` by `icon.boxHeight`.
- **Before 0.11.0 `Items.Baseline` puts texts on one line only where their line heights are as large as their
  letters.** From it, with any `leading`.
- **Before 0.11.0 monospaced text on macOS is in Courier New**, whose letters are thin. From it, it is in Menlo, whose
  letters are taller and 0.3% wider.
- **Dropping a `Task` waits for its jobs**, also for a cancelled one in a slow read. Before 0.11.0 nothing says when that
  is over. From it, `cancel()` the task and drop it once it is [`idle()`](./app.md#background-work).
- **Copy and paste through a control have an end**: 256 KiB in a `runApp` app, `UiCapacity.clipboardBytes`. A longer text is
  not copied or cut, and a longer paste is cut short. For more, use the window's own `clipboardText`. **Before 0.10.0**
  the end is 16 KiB, a multi-line editor pastes 4 KiB at most, and a longer Cut loses the rest.
- **Icons of a shell's prompt are boxes**, as they are characters for private use. Before 0.11.0 load a font with them
  yourself and add it with `raster.addFallback`. From it, use `raster.addPrivateFallback`, which leaves other text alone. A
  program with its own loop can name the fonts instead: [`SystemFonts.privateUseFrom`](./text.md#system-fonts-as-fallbacks).
- **Key bindings have a key before the app does.** Before 0.11.0 an app that wants it first needs a
  `Platform` of its own around the window's. From it, [`takesKey`](./input.md#keys-before-the-frame) gives it each key first.
- **Icons from a font stand on the baseline**, which looks too high beside letters. Before 0.11.0 they cannot be moved.
  From it, [`raster.setFontRise`](./text.md#icons-beside-letters) moves them.
- **A font without a bold face has no bold text.** Before 0.12.0 its plain face stands in. From it, share that face and
  thicken it with [`raster.setFontBold`](./text.md#loading-fonts).
- **`loadImage` reads no WebP and no ICO.** Before 0.12.0 a program needs a reader of its own. From it,
  [`loadImageFile`](./drawing.md#webp-files-and-icons-of-windows) in `ceeui-images` reads them too.
- **A border has one colour**, that of the last call. **Before 0.9.0 `borderR` then `borderB` leaves only the line
  below**: use `borderSides` for both. From it, each keeps the sides given before.
- **A font cannot be found by its name.** Before 0.12.0 a program that lets people name one reads the names in the font
  files itself. From it, [`SystemFonts.loadFamily`](./text.md#a-font-by-its-name) loads the font.
- **A frame with too many elements is lost whole.** Before 0.11.0 nothing tells how much room is left. From it,
  [`ui.roomLeft()`](./frame.md#capacity) does, while the frame is made.
- **Before 0.12.0 the whole window is drawn again whenever anything comes or goes**, as a hint, a row or a word in another
  colour. From it, only [what changed](./drawing.md#incremental-rendering) is.
- **Before 0.12.0 a window of more than 2880 by 1800 pixels is blurred**, as on a 4K or 5K screen: it is drawn smaller and
  scaled up. From it, a window is drawn sharply up to [6016 by 3384](./desktop.md#drawing).
- **Before 0.13.0 `ceeui-pack` makes nothing for Windows and Linux**, and a window has no icon of the app's there. From it, it
  [packs for both](./tools.md#packing-an-app), and a loop of your own calls [`showAppIcon`](./desktop.md#the-window).
- **Before 0.13.0 no view lets a drag resize what is beside it.** From it,
  [`HSplitView` and `VSplitView`](./views.md#views-that-a-drag-resizes) do.
- **Before 0.14.0 an app's own text control cannot read what a screen reader writes.** From it,
  `ui.accessWriteCount()`, `ui.accessWriteAt(i)` and `ui.accessWriteText(w)` are public.
- **Before 0.14.0 the scroll bar of a panel inside another shows outside of it.** From it, the scroll bar is clipped by
  any outer panel.
- **Before 0.14.0 drawing with Metal, Vulkan or Direct3D 12 is only in `ceeui-hosts/gpu`.** From it, `ceeui-gpu`
  provides `GpuBackend`, `gpuInit` and `gpuAttach` as a library package.
- **Before 0.14.0 `ceeui-pack` signs macOS apps ad hoc only.** From it, `--identity` and `--notary-profile` sign
  with Developer ID, notarize via `xcrun notarytool`, and staple the ticket.
- **From 0.12.0 a loop of your own needs more room for its raster**, as windows are drawn sharply up to 6K. One that hands
  it a block of a size written in the program can fail at the start with an `OutOfMemory`. Take
  [`RasterStorage`](./desktop.md#the-raster) instead, which has the size that `rasterCapacityFor` asks for.
- **A list forgets its place** in the first frame that does not show it.
- **Before 0.9.0 a held letter does not repeat on macOS**, and an app cannot come to the front after a drop. From
  it, there are [`repeatHeldLetters`](./desktop.md#held-letters) and [`bringToFront`](./desktop.md#the-window-in-use).
- **Before 0.11.0 a rare sign can change the look of all Arabic or Hebrew** until the program ends: the font found for
  the sign has such letters too, and keeps them. From it, each script has [the font that is best for
  it](./text.md#system-fonts-as-fallbacks).
- **Before 0.9.0 a few signs are empty boxes on macOS**, such as the long arrow ⟷: they came from its LastResort
  font. From it, they come from a font that has them.
- **Before 0.9.0 an Android app closes when the phone's colours change**, as with a new wallpaper. From it, an app
  packed with Android's SDK 36 or later stays open.
- **Every program has the layout inspector on Ctrl+Alt+I**, or Cmd+Option+I. From 0.9.0, `ui.unbind` takes the
  key away.
- **Before 0.8.0 an app cannot ask whether the system is light or dark.** From it, `followsSystemLook` and
  [`LookWatch`](./desktop.md#light-and-dark-mode) tell.
- **Before 0.8.0 an app cannot ask whether its window is the one in use.** From it, `ui.windowFocused()` tells.
- **Before 0.8.0 a picture shown much smaller than it is looks broken up.** From it, each pixel is the mean of what it
  covers.

## Proposing a change

Several projects and people work on CeeUI at the same time, each from its own repository.

1. **Look first.** Read the [open pull requests](https://github.com/CeeSafe/CeeUI/pulls) and the branches changed lately. If
   one touches the same files, say so in yours, or wait for it.
2. **One thing a pull request**, on a branch from the newest `main`, named for what it does: `fix/`, `feat/`, `perf/`, `docs/`.
   A small one is merged soon, and rarely collides.
3. **Fix it here, not only around it.** A workaround in an app helps that app. Until the fix is merged, keep both, and name the
   pull request in the workaround.
4. **Add beside, rather than change.** Other projects compile against the public names. If one must change or go, say in the
   pull request's first lines what an app has to do.
5. **What needs C or the system goes into a package of its own**, or `ceeui-desktop`. `ceeui` has neither.
6. **Follow [AGENTS.md](https://github.com/CeeSafe/CeeUI/blob/main/AGENTS.md):** a test that fails without the fix, the guide, a
   look at the window, and the systems it was run on.
7. **The owner merges.** An agent opens the pull request, answers its review, and leaves the merge to them. It pushes to no
   branch that it did not make, and releases nothing.
