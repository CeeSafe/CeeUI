# This app

A window drawn with [CeeUI](https://github.com/CeeSafe/CeeUI), in the CeeSafe language. `src/app.cee` has the app's
state and the function that shows it; `src/main.cee` opens the window and rarely changes.

Read [CeeUI for AI agents](https://github.com/CeeSafe/CeeUI/blob/main/site/guide/for-agents.md) before writing a view.
It has the mistakes models make and what the compiler says to each.

## The loop

```sh
ceesafec check      # after every edit; fix the first error first, and read the warnings
ceesafec build      # out/<the app's name>
ceesafec fmt        # before you finish
```

Then look at the window. This runs the app without a screen and writes a PNG; the steps are optional:

```sh
python3 CeeUI/tools/window_png.py --size 390x620 --step click:200,120 --step type:Milk out/<name> window.png
```

`CeeUI` is CeeUI's directory: `ceesafe.toml` has its path, or a `git` dependency is under `~/.ceesafe/git/checkouts`.

## How a view is written

```ceesafe
import ceeui;

public struct Counter {
    public count: u64;
    public open: bool;
}

@builder public fn counterView(ui: borrow mut Ui, app: borrow mut Counter) {
    let motion = ui.motion();
    let open = app.open; // read before the button whose action changes it
    var bytes = [0u8; 64];
    var w = TextWriter.create(mut bytes[..]);
    w.format($"Pressed {app.count} times");
    VStack {
        Text(StringView.fromUtf8(w.written()) ?? "").title2().bold();
        Button("Press") { app.count += 1; }
        Button(if (open) "Less" else "More") {
            motion.withAnimation { app.open = !app.open; }
        }
        if (open) {
            Text("Details").transition(ViewTransition.opacity());
        }
    }
        .leading()
        .spacing(12.0)
        .padding(20.0);
}
```

- Views have SwiftUI's names, but arguments go by position, lengths are `f32` (`16.0`), and a view that does not end
  with a block ends with `;`.
- A function that draws views is `@builder`. Without it nothing is drawn (warning N0410).
- State is a struct of your own. A control takes `mut app.field` where SwiftUI has `$field`. There is no `@State`.
- A press cannot change a field that the view around it reads (N0241). Read the field into a `let` before the view, or
  note the press in a variable and act after the view. In a list, always note it, or send a message to an `Outbox` and
  act on what `out.take()` gives after the view.
- `for (k in 0..app.items.length) { … }` stands for `ForEach`, and `if (a) b else c` for `a ? b : c`.
- A sheet is a statement, `Sheet("name") { … }`, that a button shows with `.presents("name")`; `SheetWhile(mut app.open) { … }`
  is shown while the field is true.
- A colour is `0xRRGGBBAA`, or a name such as `Color.blue` or `SLATE_900`. `Color.primary`, `secondary`, `page`,
  `surface`, `separator` and `accentColor` follow the dark or light theme.
- The app can also use plain calls, `ui.open(Style.row().gap(8.0)); … ui.close();`. Both kinds mix. Keep to the kind
  that the file you are in uses.

## Look names up, do not guess

`ceesafec doc` knows only CeeSafe's own library. For CeeUI, search its source, `ceeui/src`, for `public fn NAME`, and
see the table of SwiftUI's names in `site/guide/swiftui.md`.

## Before you finish

- [ ] `ceesafec check` gives no errors and no warnings, and `ceesafec fmt --check` lists no file.
- [ ] You looked at a picture of every window you changed.
- [ ] A control that shows only a symbol has an `.accessibilityLabel("…")`.
