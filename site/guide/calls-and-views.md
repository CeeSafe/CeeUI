# From calls to views

A window can be written in calls (`ui.open`, `Controls.button`) or in [views](./views.md) (`VStack`, `Button`). The two
draw the same elements and mix freely, so an app written in calls can move to views a part at a time, or stay as it is.
This page has the view for each call.

## One card, both ways

In calls:

```ceesafe
import ceeui;

public struct Profile {
    public online: bool;
    public calls: u32;
}

public fn profileCard(ui: borrow mut Ui, app: borrow mut Profile) {
    ui.open(
        Style.column().w(Size.fixed(280.0)).p(space(4.0)).gap(space(3.0)).bg(Color.surface).rounded(Radius.Lg)
            .border(1.0, Color.separator),
    );
    ui.label("Ada Lovelace", TextStyle.of().lg().bold().color(Color.primary));
    ui.open(Style.row().w(Size.grow()).gap(space(2.0)).items(Items.Center));
    ui.labelFormat($"{app.calls} calls", TextStyle.of().color(Color.secondary));
    ui.open(Style.separator());
    ui.close();
    if (Controls.button(mut ui, "call", "Call")) {
        app.calls += 1;
    }
    ui.close();
    ui.close();
}
```

In views:

```ceesafe
import ceeui;

public struct Profile {
    public online: bool;
    public calls: u32;
}

@builder public fn profileCard(ui: borrow mut Ui, app: borrow mut Profile) {
    VStack {
        Text("Ada Lovelace").font(TextStyle.of().lg().bold().color(Color.primary));
        HStack {
            FormatText($"{app.calls} calls").foregroundColor(Color.secondary);
            Spacer();
            Button("Call") { app.calls += 1; }.id("call");
        }
            .maxWidth();
    }
        .leading()
        .width(280.0)
        .padding(16.0)
        .spacing(12.0)
        .background(Color.surface)
        .cornerRadius(Radius.Lg)
        .border(Color.separator, 1.0);
}
```

What to watch for when a part moves:

- **`@builder`.** A function that draws views needs it. Without it nothing shows (warning N0410).
- **A stack centres its children** across its axis and puts 8 points between them. `Style.column()` and `Style.row()` start
  at the left and the top, with nothing between. So a column becomes `VStack { … }.leading().spacing(0.0)` where it had
  neither `items` nor `gap`.
- **A press is a block**, not an `if`. The block and the view around it are alive at once, so what the block changes cannot
  be read in the same view (N0241): see [A press and the view it is on](./swiftui.md#a-press-and-the-view-it-is-on).
- **An id.** A button's is its title unless `.id` says otherwise. Where a test or `ui.setFocus` uses the old id, keep it.
- **Lengths are points.** `space(4.0)` is 16.0. It can stay, since it is only a function.

## Containers

| Call | View |
|---|---|
| `ui.open(Style.column()); … ui.close();` | `VStack { … }.leading().spacing(0.0)` |
| `ui.open(Style.column().items(Items.Center).gap(8.0)); … ui.close();` | `VStack { … }` |
| `ui.open(Style.row()); … ui.close();` | `HStack { … }.alignTop().spacing(0.0)` |
| `ui.open(Style.row().items(Items.Center).gap(8.0)); … ui.close();` | `HStack { … }` |
| `ui.open(Style.row().overlap().center()); … ui.close();` | `ZStack { … }` |
| `ui.open(Style.separator()); ui.close();` | `Spacer()` |
| `.scroll(ScrollAxis.Vertical)` with an `.id("list")` | `.scrolls()` with an `.id("list")` |

## Styles

What is after the dot in a `Style` is a modifier of the view:

| `Style` | Modifier |
|---|---|
| `.p(v)`, `.px(v)`, `.py(v)` | `.padding(v)`, `.paddingX(v)`, `.paddingY(v)` |
| `.pt(v)`, `.pb(v)`, `.pl(v)`, `.pr(v)` | `.paddingTop(v)`, `.paddingBottom(v)`, `.paddingLeading(v)`, `.paddingTrailing(v)` |
| `.m(v)`, `.mx(v)`, `.my(v)` | `.margin(v)`, `.marginX(v)`, `.marginY(v)` |
| `.mt(v)`, `.mb(v)`, `.ml(v)`, `.mr(v)` | `.marginTop(v)`, `.marginBottom(v)`, `.marginLeading(v)`, `.marginTrailing(v)` |
| `.gap(v)` | `.spacing(v)` |
| `.w(Size.fixed(v))`, `.h(Size.fixed(v))` | `.width(v)`, `.height(v)`, or both with `.frame(w, h)` |
| `.w(Size.grow())`, `.h(Size.grow())` | `.maxWidth()`, `.maxHeight()` |
| `.w(Size.grow()).maxW(300.0)` | `.maxWidth(300.0)` |
| `.minW(v)`, `.minH(v)` | `.minWidth(v)`, `.minHeight(v)` |
| `.bg(color)` | `.background(color)` |
| `.rounded(Radius.Lg)`, `.corners(Corners.all(12.0))` | `.cornerRadius(Radius.Lg)`, `.cornerRadius(12.0)` |
| `.border(1.0, color)` | `.border(color, 1.0)`: the colour comes first |
| `.shadow(size)`, `.opacity(o)`, `.blur(r)` | The same |
| `.clip()` | `.clipped()` |
| `.items(Items.Start)` in a column, `Items.End` | `.leading()`, `.trailing()` |
| `.items(Items.Start)` in a row, `Items.End` | `.alignTop()`, `.alignBottom()` |
| `.justify(j)`, `.wrap()`, `.cursor(c)` | The same |
| `.absolute().left(x).top(y)` | `.absolute(Alignment.TopLeading, x, y)` |
| `.absolute().inset(true, true).right(20.0).bottom(20.0)` | `.absolute(Alignment.BottomTrailing, 20.0, 20.0)` |
| `.fixed().left(0.0).top(0.0)` | `.fixed()` |
| `.z(i)` | `.zIndex(i)` |
| `.translate(x, y)`, `.rotate(d)`, `.scale(f)` | `.offset(x, y)`, `.rotationEffect(d)`, `.scaleEffect(f)` |
| `.safe(insets)` | `.safeAreaPadding(insets)` |
| `.hover(Style.of().bg(c))` | `.hover((s) => s.bg(c))`; `.active`, `.focus`, `.sm`, `.md` and the rest alike |

`.passthrough()` lets the pointer through one floating element. `.allowsHitTesting(false)` does that for any view, with
what it holds.

Three have no modifier of their own: `.ring`, `.gradient` and `.blend`. `.styled((s) => s.ring(2.0, SKY_500, 0.0))` reaches
those and everything else a `Style` has.

## Text and controls

| Call | View |
|---|---|
| `ui.label("Hello", TextStyle.inherit())` | `Text("Hello")` |
| `ui.label("Hello", look)` | `Text("Hello").font(look)` |
| `ui.labelFormat($"{n} items", TextStyle.inherit())` | `FormatText($"{n} items")` |
| `if (Controls.button(mut ui, "add", "Add")) { app.add(); }` | `Button("Add") { app.add(); }.id("add")` |
| `Controls.switchToggle(mut ui, "wifi", "Wi-Fi", mut app.wifi)`, with its label beside it | `Toggle("Wi-Fi", mut app.wifi)` |
| `Controls.textField(mut ui, metrics, "name", mut buf[..], mut len, mut edit)` | `TextField("Name", mut app.name)`, `name` a `FieldText`, which holds all three, or [a struct of your own](./views.md#text-fields) that does |
| `Controls.textFieldWith(mut ui, metrics, "no", mut buf[..], mut len, mut edit, "Number", -1.0)` | `TextField("Voucher", mut app.no).id("no").prompt("Number")` |
| `Controls.passwordField(…)` | `SecureField("Password", mut app.password)` |
| `Controls.slider(mut ui, "volume", mut app.volume, 0.0, 1.0, 200.0)` | `Slider("Volume", mut app.volume, 0.0, 1.0)` |
| `Controls.dropdown(mut ui, "size", SIZES[..], mut app.size, mut app.open)` | `Picker("Size", mut app.size, SIZES[..])`, which keeps whether it is open |

The last four look a little different in views: they are drawn as SwiftUI's are.

## A part at a time

A `@builder` function is called like any other, so a part in views can go in a window in calls:

```ceesafe
import ceeui;

@builder fn statusView(ui: borrow mut Ui, left: u32) {
    HStack {
        FormatText($"{left} left").foregroundColor(Color.secondary);
        Spacer();
        Text("Saved");
    }
        .maxWidth()
        .padding(8.0);
}

public fn windowFrame(ui: borrow mut Ui, left: u32) {
    ui.open(Style.column().w(Size.grow()).h(Size.grow()).bg(Color.page));
    ui.label("Tasks", TextStyle.of().xl().color(Color.primary));
    statusView(mut ui, left);
    ui.close();
}
```

And a call can stand among views, where it is drawn in its place:

```ceesafe view
VStack {
    Text("Progress");
    ui.open(Style.box().w(Size.fixed(200.0)).h(Size.fixed(6.0)).bg(SKY_500).rounded(Radius.Full));
    ui.close();
}
    .leading();
```

So start with a part that is small and changes often, look at it, and go on from there. A part that is drawn thousands of
times in a frame may stay in calls, which cost [a little less](./views.md#what-a-view-stands-for).

## Next

- [Views](./views.md): every view and modifier.
- [Coming from SwiftUI](./swiftui.md): the same table from SwiftUI's side.
- [Styles](./styles.md) and [Layout](./layout.md): what a `Style` can say.
