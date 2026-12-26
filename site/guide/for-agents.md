# CeeUI for AI agents

This page is for coding agents, and for people who work with them. CeeUI's views carry SwiftUI's names, so a model
writes most of a window from what it knows of SwiftUI. The rest is where it goes wrong: CeeSafe has no named
arguments, no bindings and no closures that keep state, and its compiler checks borrows. Every example here was
compiled, and every error named here is the one the compiler gives.

Read CeeSafe's own [guide for agents](https://ceesafe.github.io/CeeSafe/guide/for-agents) for the language.

## Set up the project

An app made by `ceeui_pack new` has an `AGENTS.md` with the rules of this page in short. Add CeeSafe's to it, in the
app's directory:

```sh
ceesafec agents --agent claude        # or gemini, copilot, cursor
```

It writes CeeSafe's section into `AGENTS.md` and keeps what is there. It also sets up the agent's own files, such as
`CLAUDE.md`, and the `ceesafe` MCP server, whose `ceesafe_check` tool checks the package after an edit.

## Work in this loop

1. Write a small piece: one view, or one change to the state.
2. Run `ceesafec check`. Fix the first error first, since later ones often follow from it.
3. Read the warnings too. N0410 means that a view is made and never drawn.
4. Run `ceesafec build`, then look at the window with [a picture](#look-at-the-window).
5. Run `ceesafec fmt`.

Do not guess a name twice. [Look it up](#look-up-a-name).

## An app that shows the rules

A packing list: a tap ticks an item off, and a button shows and hides a line with an animation.

```ceesafe
import ceeui;

/// One thing to pack, and whether it is in the bag.
public struct Item {
    public name: String;
    public symbol: String;
    public packed: bool;
}

public struct Trip {
    public items: Vector<Item>;
    public days: i32;
    public remind: bool;
    public details: bool;
}

@builder public fn tripView(ui: borrow mut Ui, app: borrow mut Trip) {
    let motion = ui.motion();
    let details = app.details; // read before the button whose action changes it
    var tapped: usize? = null; // the rows read the items, so a tap is noted, and acted on below
    NavigationStack {
        List {
            Section("To pack") {
                for (k in 0..app.items.length) {
                    HStack {
                        SystemImage(app.items[k].symbol.view()).foregroundColor(Color.blue);
                        Text(app.items[k].name.view());
                        Spacer();
                        SystemImage(
                            if (app.items[k].packed) "checkmark.circle.fill" else "circle",
                        ).foregroundColor(Color.green);
                    }
                        .maxWidth()
                        .onTapGesture { tapped = Some(k); }
                }
            }
            Section("Trip") {
                Stepper("Days", mut app.days, 1, 30);
                Toggle("Remind me", mut app.remind);
                Button(if (details) "Less" else "More") {
                    motion.withAnimation { app.details = !app.details; }
                }
                if (details) {
                    Text("Leaves on Friday at 9:40, platform 4.").transition(ViewTransition.opacity());
                }
            }
        }
            .navigationTitle("Lisbon");
    }
    if (tapped is Some(k)) {
        app.items[k].packed = !app.items[k].packed;
    }
}
```

The rules it follows:

- **A view is a `@builder` function** that takes `ui: borrow mut Ui` and the state. It runs again when something
  changes, so there is no `@State`, no `body` and nothing to invalidate.
- **The state is a struct of your own.** It holds text as `String`, or as `FieldText` for a text field. A `StringView`
  is borrowed, so a struct that keeps one needs a region parameter (N0270).
- **A control takes its state as `mut app.field`** where SwiftUI has `$field`.
- **Arguments go by position**, and lengths are `f32`: `16.0`, not `16`.
- **A view that is a statement ends with `;`**, unless it ends with a block.
- **Modifiers with a block or a size of their own go last.** `Text("Hi").bold().padding(4.0)` compiles;
  `Text("Hi").padding(4.0).bold()` may not, since a modifier of all views gives back a stack, not a text.

## Who may change the state

This is the error agents meet most, N0241. A view's block and its press blocks are alive at the same time, so a press
cannot change a field that the view's own block reads:

```ceesafe state
import ceeui;

public struct App {
    public count: u64;
    public open: bool;
    public volume: f32;
    public name: FieldText;
    public title: String;
    public items: Vector<u32>;
}
```

```ceesafe app fails N0241
HStack { Text(if (app.open) "Open" else "Closed"); }
    .onTapGesture { app.open = !app.open; };
```

There are three ways out. Read the value into a `let` before the view:

```ceesafe app
let open = app.open;
HStack { Text(if (open) "Open" else "Closed"); }
    .onTapGesture { app.open = !app.open; };
```

Or note the press in a variable and act after the view. This is the one for lists, whose rows read what the press
changes:

```ceesafe app
var gone: usize? = null;
List {
    for (k in 0..app.items.length) {
        HStack { Text(if (app.items[k] > 9) "Large" else "Small"); }
            .onDelete { gone = Some(k); }
    }
}
if (gone is Some(k)) {
    let _ = app.items.remove(k); // it gives back what it removed, and a builder would draw that
}
```

Or send a message. This is the one for a screen with several presses, or with rows in functions of their own:

```ceesafe
import ceeui;

public enum Act { Toggle(usize), Remove(usize) }

public struct Todo {
    public done: Vector<bool>;

    public fn run(borrow mut this, act: Act) {
        match (act) {
            Act.Toggle(k) => { this.done[k] = !this.done[k]; }
            Act.Remove(k) => { let _ = this.done.remove(k); }
        }
    }
}

@builder fn todoRow(ui: borrow mut Ui, app: borrow Todo, k: usize, out: borrow Outbox<Act>) {
    HStack { Text(if (app.done[k]) "Done" else "To do"); }
        .onTapGesture { out.send(Act.Toggle(k)); }
        .onDelete { out.send(Act.Remove(k)); }
}

@builder public fn todoView(ui: borrow mut Ui, app: borrow mut Todo) {
    let out = Outbox<Act>.create();
    List {
        for (k in 0..app.done.length) {
            todoRow(mut ui, app, k, out);
        }
    }
    while (out.take() is Some(act)) {
        app.run(act);
    }
}
```

What borrows how much:

- A block borrows the fields it names. Two blocks that use different fields of `app` do not conflict.
- A method call such as `app.save()`, or `app` passed whole to a function, borrows all of `app`.
- `ui` is borrowed by the view being built, so an action cannot call `ui.present("name")`. Use the modifier
  `.presents("name")`, or set a flag and call it after the view.

Do not copy the state or restructure the app to silence N0241. One of the ways above always fits.

## Sheets, alerts and animation

A sheet is a statement of its own, and a button presents it by name:

```ceesafe app
VStack {
    Button("Rename") {}.presents("rename");
}
Sheet("rename") {
    TextField("Name", mut app.name);
    Button("Done") {}.dismisses();
}
```

To keep whether it is shown in a field of the app, as SwiftUI's `isPresented` does, use `SheetWhile`, `AlertWhile` or
`ConfirmationDialogWhile`:

```ceesafe app
Button("Rename") { app.open = true; }
SheetWhile(mut app.open) {
    TextField("Name", mut app.name);
    Button("Done") {}.dismisses();
}
```

`withAnimation` belongs to a value that you take from `ui` before the view:

```ceesafe app
let motion = ui.motion();
let open = app.open;
Button(if (open) "Less" else "More") {
    motion.withAnimation { app.open = !app.open; }
}
if (open) {
    Text("Details").transition(ViewTransition.opacity());
}
```

## Text with a number in it

A `Text` takes a `StringView`. A `FormatText` takes `$"…"`, and has a `Text`'s modifiers:

```ceesafe app
FormatText($"{app.count} items").bold();
```

A hole is a name, a field or one of them with a format, `{price:.2}`; work anything else out in a `let` before. A button's
title or an id takes a `StringView`: `var title = String.create();`, `let _ = title.format($"Delete {app.count}");`, then
`title.view()`.

## Mistakes the compiler catches

These use the `App` above.

<!-- guide_check: mistakes -->
| Written | Answer | Write |
|---|---|---|
| `VStack { Text("a"); }.padding(16);` | N0205: expected `f32` | `VStack { Text("a"); }.padding(16.0);` |
| `VStack { Text("a"); }.padding();` | N0209: no default amount | `VStack { Text("a"); }.padding(16.0);` |
| `VStack(alignment: .leading, spacing: 4) { Text("a"); }` | N0100: no named arguments | `VStack { Text("a"); }.leading().spacing(4.0);` |
| `Text("a").frame(maxWidth: .infinity);` | N0100 | `Text("a").maxWidth();` |
| `Image(systemName: "plus");` | N0100 | `SystemImage("plus");` |
| `Text("a").foregroundColor(.red);` | N0102: no leading-dot names | `Text("a").foregroundColor(Color.red);` |
| `Text("a").font(.title);` | N0102 | `Text("a").title();` |
| `Text("a").border(Color.red);` | N0209: the width too | `Text("a").border(Color.red, 1.0);` |
| `Text("a").padding(4.0).title2();` | N0200: a stack has no `title2` | `Text("a").title2().padding(4.0);` |
| `Text(app.open ? "a" : "b");` | N0100: no `? :` | `Text(if (app.open) "a" else "b");` |
| `Text($"{app.count} items");` | N0205: expected `StringView` | `FormatText($"{app.count} items");` |
| `Text("{app.count} items");` | N0400: prints the braces | `FormatText($"{app.count} items");` |
| `Slider("Volume", $app.volume);` | N0001: no bindings | `Slider("Volume", mut app.volume, 0.0, 1.0);` |
| `Slider("Volume", app.volume, 0.0, 1.0);` | N0249: `mut` is missing | `Slider("Volume", mut app.volume, 0.0, 1.0);` |
| `TextField("Title", mut app.title);` | N0268: a `String` is no `FieldStorage` | `TextField("Name", mut app.name);` |
| `ForEach(app.items) { Text("a"); }` | N0200 | `for (item in app.items) { Text("a"); }` |
| `Button("A") { withAnimation { app.count += 1; } }` | N0200 | `let motion = ui.motion(); Button("A") { motion.withAnimation { app.count += 1; } }` |
| `Text("a").background { Rectangle().fill(Color.blue); };` | N0370 | `Text("a").backgroundView { Rectangle().fill(Color.blue); };` |
| `Color.blue;` | N0225: a colour is a number | `Rectangle().fill(Color.blue);` |
| `VStack { Text("a"); }.sheet(mut app.open) { Text("b"); };` | N0200 | `SheetWhile(mut app.open) { Text("b"); }` after the view |
| `Button("A") { ui.present("name"); }` | N0241 | `Button("A") {}.presents("name");` |
| `Button("A") {}.buttonStyle(.borderedProminent);` | N0102 | `Button("A") {}.buttonStyle(ButtonStyle.BorderedProminent);` |
| `Button("A") {}.padding(4.0).disabled(true);` | N0200: a stack has no `disabled` | `Button("A") {}.disabled(true).padding(4.0);` |
| `Text("a").hover(Style.of().bg(SLATE_700));` | N0205: a function | `Text("a").hover((s) => s.bg(SLATE_700));` |
| `Button("A") { app.open.toggle(); }` | N0234 | `Button("A") { app.open = !app.open; }` |
| `app.items.remove(0);` | N0372: a builder draws a statement's value | `let _ = app.items.remove(0);` |
| `Controls.button(mut ui, "a", "A");` | N0372: its answer is dropped | `if (Controls.button(mut ui, "a", "A")) { app.count += 1; }` |

`fn row(ui: borrow mut Ui) { Text("a"); }` without `@builder` gives the warning N0410, and the row is not drawn.

## Mistakes it does not catch

These compile, and the window is wrong. Look for them in the picture.

- **A view kept in a `let` is not drawn.** `let t = Text("a");` shows nothing. Write the view where it goes, or put it
  in a `@builder` function.
- **A colour without its alpha is nearly clear.** A colour is `0xRRGGBBAA`: `0x1E293BFF`, not `0x1E293B`.
- **A symbol CeeUI does not have shows nothing.** `systemIcon("passport") == 0` says that there is none. The
  [list](./views.md#layers-shapes-and-images) has over eight hundred.
- **Text longer than its buffer is cut.** Count the longest text, in bytes.
- **Rows with the same id share their state.** For an id made in a loop, use `.idHash(hash)` with a hash of the row's
  own key.

## Look up a name

`ceesafec doc` and the MCP server's `ceesafe_api` know CeeSafe's library, not CeeUI's. For CeeUI:

- [Coming from SwiftUI](./swiftui.md) has a table from SwiftUI's names to CeeUI's. Look there first.
- The source says what a function takes. It is where `ceesafe.toml` points: the `path` of the dependency or, for a
  `git` one, a directory under `~/.ceesafe/git/checkouts`. The guide is in the same place, in `site/guide`.

```sh
grep -rn "public fn swipeActions" CeeUI/ceeui/src          # what it takes, with its comment above it
(cd CeeUI/ceeui && ceesafec doc --title CeeUI -o /tmp/ceeui-api.md)   # every public name, to search
```

The page that `ceesafec doc` writes has over 13,000 lines. Search it; do not read it into the context.

## Look at the window

A build that passes says nothing about how the window looks. `tools/window_png.py`, in CeeUI's repository, runs the app
without a screen and writes the last frame as a PNG:

```sh
python3 CeeUI/tools/window_png.py --size 390x620 out/trip trip.png
python3 CeeUI/tools/window_png.py --size 390x620 --step click:200,219 --step click:60,404 out/trip after.png
```

The steps press, type and scroll, in order: `click:X,Y`, `type:TEXT`, `key:enter`, `move:X,Y`, and `wheel:0,-200` to
scroll down what is under the pointer. Places are in points from the top left. A PNG has two pixels a point, so halve
what you measure in it.

Take a picture before and after the press you wrote, and check that the change shows. A phone is `--size 390x844`.

The app runs for real while its picture is taken. If it writes files or calls a server, it does so then too.

## Test the logic

Keep what the app does in methods of the state, and test those without a window. [Testing an app](./testing.md) has a
complete test that also presses a button by its id.

## Before you finish

- [ ] `ceesafec check` gives no errors and no warnings.
- [ ] `ceesafec fmt --check` lists no file.
- [ ] You looked at a picture of every window you changed, at a phone's width too if the app runs on phones.
- [ ] Every control that shows only a symbol has an [accessibility label](./accessibility.md#views).
- [ ] The names you used are in CeeUI's source, not only in SwiftUI.
