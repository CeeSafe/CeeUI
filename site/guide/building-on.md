# Building on CeeUI

This page is for a project, or its coding agents, that uses CeeUI from a repository of its own while CeeUI goes on changing:
which commit to take, what is worth knowing first, and how to propose a change without getting in another project's way.

## What to take

Name one commit or [release](https://github.com/CeeSafe/CeeUI/releases) for every CeeUI package, the same in each line. The
newest release is 0.7.1.

```toml
[dependencies]
ceeui = { git = "https://github.com/CeeSafe/CeeUI.git", tag = "v0.7.1", dir = "ceeui" }
ceeui_fonts = { git = "https://github.com/CeeSafe/CeeUI.git", tag = "v0.7.1", dir = "ceeui-fonts" }
ceeui_desktop = { git = "https://github.com/CeeSafe/CeeUI.git", tag = "v0.7.1", dir = "ceeui-desktop" }
```

[Web pages in a window](./web-pages.md) came after 0.7.1. They show the system's WebKit, and a project that draws pages
itself has no use for them. One that needs them takes `branch = "main"`, whose newest
commit `ceesafec fetch` writes into `ceesafe.lock`, until the next release. Commit the lock. Move on with a change of its own,
run your tests, and read what was merged since.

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

Each of these was met in a program with CeeUI 0.6.0, and the code behind it is the same in 0.7.1.

- **A loop of your own from before 0.7.0 takes far more memory.** Give the raster its buffers with
  [`RasterStorage`](./desktop.md#the-raster), as `runApp` does: one program went from about 400 MB to 95 MB on Linux.
- **A frame with more elements than `AppRoom.elements` is not laid out at all.** Ask for more room at the start.
- **`absolute()` or `fixed()` together with `clip()`** clips everything declared after it. Put the clip on an inner element.
- **`keyContext` comes before `registerFocusable`** for the same element. The other way round its keys do nothing.
- **In 0.7.1 the space bar reaches no key binding.** After it, `ctrl-space` works.
- **A binding with Alt also types its letter** on Linux.
- **Tab always moves the focus.** A control cannot keep it.
- **The wheel's sideways part is dropped.**
- **Copy and paste through a control end at 16 KiB.** For more, use the window's own `clipboardText`.
- **`borderR` then `borderB` leaves only the line below.** Use `borderSides` for both.
- **A list forgets its place** in the first frame that does not show it.
- **Every program has the layout inspector on Ctrl+Alt+I**, or Cmd+Option+I.
- **In 0.7.1 an app cannot ask whether the system is light or dark.** After it, `followsSystemLook` and
  [`LookWatch`](./desktop.md#light-and-dark-mode) tell.
- **In 0.7.1 an app cannot ask whether its window is the one in use.** After it, `ui.windowFocused()` tells.
- **In 0.7.1 a picture shown much smaller than it is looks broken up.** Make it smaller first, or take a later commit, which
  draws the mean of what each pixel covers.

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
