# Building on CeeUI

This page is for a project, or its coding agents, that uses CeeUI from a repository of its own while CeeUI goes on changing:
which commit to take, what is worth knowing first, and how to propose a change without getting in another project's way.

## What to take

Name one commit or [release](https://github.com/CeeSafe/CeeUI/releases) for every CeeUI package, the same in each line. The
newest release is 0.8.0.

```toml
[dependencies]
ceeui = { git = "https://github.com/CeeSafe/CeeUI.git", tag = "v0.8.0", dir = "ceeui" }
ceeui_fonts = { git = "https://github.com/CeeSafe/CeeUI.git", tag = "v0.8.0", dir = "ceeui-fonts" }
ceeui_desktop = { git = "https://github.com/CeeSafe/CeeUI.git", tag = "v0.8.0", dir = "ceeui-desktop" }
```

Name `ceeui-svg` and `ceeui-webview` the same way if you use them. A project that needs what came after the newest release
takes `branch = "main"`, whose newest commit `ceesafec fetch` writes into `ceesafe.lock`, until the next one. Commit the lock.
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
| Work on threads | [`ceeui-tasks`](./app.md) |
| Sites, and pages in HTML, drawn by the system's WebKit | [Web pages in a window](./web-pages.md) |
| Only drawing and measuring text, for an engine or a layout of your own | `Raster`, `Command` and `TextMetrics` in `ceeui`, and `ceeui-fonts` |
| A picture of the window for an agent or a test | [For AI agents](./for-agents.md#look-at-the-window) |

[Platforms and status](./status.md) says what runs where.

## Known traps

Each of these was met in a program with CeeUI 0.6.0, and is still so in 0.8.0 where it does not say otherwise.

- **A loop of your own from before 0.7.0 takes far more memory.** Give the raster its buffers with
  [`RasterStorage`](./desktop.md#the-raster), as `runApp` does: one program went from about 400 MB to 95 MB on Linux.
- **A frame with more elements than `AppRoom.elements` is not laid out at all.** Ask for more room at the start.
- **In 0.8.0 and before, `absolute()` or `fixed()` together with `clip()`**, inside a panel that clips or scrolls, leaves the
  panel's clip in force for everything declared after the panel. Put the clip on an inner element. After it, that is not
  needed.
- **`keyContext` comes before `registerFocusable`** for the same element. The other way round its keys do nothing.
- **Before 0.8.0 the space bar reaches no key binding.** From it, `ctrl-space` works.
- **In 0.8.0 and before, a key with an action also does what it does without.** A binding with Alt types its letter, and
  one with Command or Control and Enter puts a new line into an editor. After it, neither does.
- **In 0.8.0 and before, Tab always moves the focus.** After it, a control keeps one with `ui.takeTab()`.
- **In 0.8.0 and before, a `Ui` has room for 128 key bindings**, and `ui.bind` only gives false for one more. After it,
  there is room for 512.
- **In 0.8.0 and before, Command with an arrow moves the caret by one place on macOS**, and Command with Up does nothing in a
  field. After it, they go to the ends of the line and of the text.
- **In 0.8.0 and before, the wheel's sideways part is dropped**, and a panel that scrolls only sideways keeps the wheel from
  the list it stands in. After it, neither is so.
- **In 0.8.0 and before, a list's rows that are drag sources take the list along** when the mouse drags one. After it, the
  list stays, and the wheel scrolls it.
- **In 0.8.0 and before, `ui.scrollTo` does nothing for a list that is not open yet**, so one that was hidden shows its top
  for a frame. After it, the list opens where it was told.
- **Copy and paste through a control end at 16 KiB.** For more, use the window's own `clipboardText`.
- **A border has one colour**, that of the last call. **In 0.8.0 and before, `borderR` then `borderB` leaves only the line
  below**: use `borderSides` for both. After it, each keeps the sides given before.
- **A list forgets its place** in the first frame that does not show it.
- **In 0.8.0 and before, a held letter does not repeat on macOS**, and an app cannot come to the front after a drop. After
  it, there are [`repeatHeldLetters`](./desktop.md#held-letters) and [`bringToFront`](./desktop.md#the-window-in-use).
- **In 0.8.0 and before, an app cannot make its window fill the screen.** After it, `setFullScreen` does on macOS
  ([Full screen](./desktop.md#full-screen)); not yet on Windows and Linux.
- **In 0.8.0 and before, a few signs are empty boxes on macOS**, such as the long arrow ⟷: they came from its LastResort
  font. After it, they come from a font that has them.
- **Every program has the layout inspector on Ctrl+Alt+I**, or Cmd+Option+I. After 0.8.0, `ui.unbind` takes the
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
