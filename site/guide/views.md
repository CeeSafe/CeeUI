# Views

This page covers writing a window in views, as SwiftUI is written: stacks, text, buttons, modifiers, presses, and
views of your own. Views need ceesafec 0.95.115 or later.

If you know SwiftUI, [Coming from SwiftUI](./swiftui.md) maps its names to CeeUI's and says where they differ.

## A window in views

A view is a call with a block: `VStack { … }` is a column, `HStack { … }` a row. What stands in the block is inside
it. Modifiers follow it, and what happens on a press is a block too.

```ceesafe
import ceeui;

public struct Person {
    public name: String;
    public calls: u32;
}

public struct Book {
    public people: Vector<Person>;
    public online: bool;
}

@builder public fn bookView(ui: borrow mut Ui, app: borrow mut Book) {
    VStack {
        Text("Contacts").title2().bold();
        Divider();
        for (k in 0..app.people.length) {
            HStack {
                Text(app.people[k].name.view());
                Spacer();
                Button("Call") { app.people[k].calls += 1; }
            }
                .maxWidth();
        }
        Toggle("Online", mut app.online);
    }
        .leading()
        .maxWidth()
        .padding(16.0);
}
```

`bookView` is an ordinary function. The host calls it each frame, as it calls any other frame.

It is still immediate mode. There is no `@State`, no binding and no view tree kept between frames: the function runs
when something changed, reads the app's state, and writes to it. `if`, `match` and `for` are CeeSafe's own, so there is
no `ForEach`.

## `@builder`

`@builder` before a function makes each statement draw its view: `Text("Contacts");` is drawn when the statement ends.
The views are drawn into `ui`, the function's `Ui` parameter. The blocks of `VStack` and `HStack` are builder blocks
already.

In a builder body:

- A view is a statement. It ends with `;`, unless it ends with a block: `Button("Call") { … }` needs none.
- A `let`, an assignment and a call that returns nothing do what they always do.
- A call whose result is not a view needs `let _ =` or an `if`: `if (Controls.checkbox(mut ui, …)) { … }`.

Outside a builder body nothing is drawn, and the compiler warns of a view that is dropped (N0410). If a window stays
empty, look for a missing `@builder`.

## The views

| View | What it is |
|---|---|
| `VStack { … }` | A column |
| `HStack { … }` | A row |
| `ScrollView { … }` | A column that fills its parent and scrolls vertically |
| `Text(s)` | A label |
| `FormatText($"{count} items")` | A label with values in it ([Text with values in it](./swiftui.md#text-with-values-in-it)) |
| `Button(title) { … }` | A button, and what a press does |
| `Toggle(title, mut value)` | A title, and at the other end of the row a switch that flips `value` |
| `Spacer()` | Takes the space a stack has left; `.height(v)`, `.width(v)` or `.frame(w, h)` fix its size instead |
| `Divider()` | A one-point line across a column |
| `ZStack { … }` | Views over one another, the later over the earlier |
| `Rectangle()`, `RoundedRectangle(radius)`, `Circle()`, `Capsule()`, `Ellipse()` | A shape that takes the room it is given |
| `LinearGradient(from, to, dir)`, `RadialGradient(from, to)` | A gradient that takes the room it is given |
| `Path(svgData)`, `PathOf(builder.bytes())` | A vector path, from SVG path data or built with `PathBuilder`'s calls |
| `Image(handle)` | An image of the Raster |
| `SystemImage(name)`, `Label(title, systemImage)` | A symbol, and a symbol with a text |
| `List { … }`, `Form { … }`, `Section(header) { … }` | Rows in cards, with a line between each two |
| `OutlineGroup(title, mut selection, items)` | The app's items [in a tree](#a-tree), a row each |
| `DisclosureGroup(title, mut open) { … }` | A title that shows and hides [what is under it](#a-title-that-opens) |
| `HSplitView(mut sizes[..]) { … }`, `VSplitView(mut sizes[..]) { … }` | Views with a line between each two [that a drag moves](#views-that-a-drag-resizes) |
| `EditableTable(title, mut place, mut cells, columns[..])` | Rows of cells [edited as in a spreadsheet](#a-table-that-is-edited) |
| `Sheet(name) { … }`, `Alert(name, title, message) { … }` | A sheet or an alert, while it is presented |
| `ConfirmationDialog(name, title) { … }` | A card of choices at the bottom of the window, while it is presented |
| `SheetWhile(mut shown) { … }`, `AlertWhile`, `ConfirmationDialogWhile` | The same three, while a `bool` of your own is true: see [A sheet shown by your own state](#a-sheet-shown-by-your-own-state) |
| `MenuButton(title) { … }` | A button that opens a menu |
| `TabView { Tab(title, systemImage) { … } }` | Tabs, and the open one's content |
| `NavigationStack { … }`, `NavigationLink(title, value)` | Pages pushed and popped, with a bar and Back |

`VStack` and `HStack` centre their children across their axis and put 8 points between them, as SwiftUI's do.
`ScrollView` starts its children at the top left with no space between them.

The controls are views too: `TextField`, `SecureField`, `TextEditor`, `Slider`, `Stepper`, `Picker`,
`SearchPicker`, `DatePicker`, `DateField`, `ColorPicker` and `ProgressView`. See
[Controls](#controls). Shapes, images and layers are in [Layers, shapes and images](#layers-shapes-and-images), and sheets, menus, tabs and
navigation in [Sheets, menus, tabs and navigation](#sheets-menus-tabs-and-navigation).

## Modifiers

Each returns a changed copy, so they chain. Every view takes these, stacks and `Text`, `Button`, `Toggle` and
`Divider` alike:

```ceesafe view
Text("New").padding(6.0).background(BLUE_600).cornerRadius(Radius.Md);
```

The first four are for stacks only:

| Modifier | What it sets |
|---|---|
| `spacing(v)` | The space between children |
| `leading()`, `center()`, `trailing()` | Where a column's children sit across it. Leading is the left, or the right in a [right-to-left layout](#right-to-left-layouts) |
| `alignTop()`, `alignBottom()` | The same for a row's |
| `justify(Justify)` | Where the children go along the stack's own axis when there is room left |
| `padding(v)`, `paddingX(v)`, `paddingY(v)` | Space inside the edges: all four, left and right, top and bottom |
| `paddingTop(v)`, `paddingBottom(v)`, `paddingLeading(v)`, `paddingTrailing(v)` | Space inside one edge |
| `margin(v)`, `marginX(v)`, `marginY(v)` | Space outside the edges, past the background: all four, left and right, top and bottom |
| `marginTop(v)`, `marginBottom(v)`, `marginLeading(v)`, `marginTrailing(v)` | Space outside one edge |
| `width(v)`, `height(v)`, `frame(width, height)` | A fixed size, in points |
| `maxWidth()`, `maxHeight()` | As wide, or as tall, as the parent lets it be; with a number, up to that many points |
| `minWidth(v)`, `minHeight(v)` | At least this wide, or tall |
| `background(color)` | The fill behind it |
| `cornerRadius(size)` | Rounded corners: points (`12.0`), a `Radius`, or `Corners`, each its own |
| `border(color, width)` | A border |
| `clipped()` | Cuts what it holds to its box, rounded corners included |
| `opacity(o)` | How opaque it is, from 0 to 1 |
| `shadow(ShadowSize)` | A shadow under it |
| `offset(x, y)`, `rotationEffect(degrees)`, `scaleEffect(factor)` | Where it is drawn, turned or scaled; the views around it do not move |
| `blur(radius)` | Drawn blurred |
| `zIndex(i)` | Drawn above siblings with a lower index |
| `absolute(alignment, x, y)` | Out of the flow and over its parent, `x` and `y` points in from `alignment`: see [A view over the others](#a-view-over-the-others) |
| `fixed(alignment, x, y)` | The same over the whole window |
| `allowsHitTesting(false)` | The pointer goes through it, and what it holds, to what is behind |
| `cursor(Cursor)` | The pointer's shape over it |
| `help(text)` | A tip beside the pointer while it is over the view |
| `overlay { … }`, `overlay(alignment) { … }` | Views over it, in a box as large as it is |
| `backgroundView { … }`, `backgroundView(alignment) { … }` | Views behind it, in a box as large as it is |
| `alignment(Alignment)` | Where a ZStack's children, or a box's view, go when there is room to spare |
| `contextMenu { … }` | A menu of buttons, on a secondary click or a long press |
| `navigationTitle(title)` | The title of the NavigationStack around, while the view is drawn |
| `swipeActions { … }` | Buttons a drag towards the view's start shows at its end |
| `onDelete { … }` | A red Delete button the same drag shows |
| `tag(value)` | In a List, a row a click selects, known by `value` |
| `onMove(mut moved)` | In a List, a handle that a drag moves the row by |
| `hidden()` | Not drawn, though it keeps its space: no taps, no focus, nothing for a screen reader |
| `font(look)`, `foregroundColor(color)`, `bold()`, `italic()`, `strikethrough()`, `underline()` | The look of the text inside |
| `scrolls()` | Scrolls what it holds vertically (stacks only) |
| `wrap()` | Its children go on in a new line where they do not fit in one (stacks only) |
| `safeAreaPadding(insets)` | More padding, each edge its own: with `ui.safeArea()`, it keeps clear of a phone's status bar (stacks only) |
| `id(name)`, `idHash(hash)` | Its id: see [Ids](#ids) |
| `onTapGesture { … }`, `focusable()` | Presses: see [A row that is pressed](#a-row-that-is-pressed) |
| `transition(t)`, `animation(spec)` | Ease the view in and out as it comes and goes, or ease its changes: see [Coming and going](#coming-and-going) |
| `onAppear { … }`, `onChange(value) { … }` | Run a block when the view comes, or when a value changes: see [Appearing and changing](#appearing-and-changing) |
| `accessibilityLabel(name)`, `accessibilityRole(role)`, `accessibilitySelected(on)`, `accessibilityHidden()` | What a screen reader is told: see [Accessibility](./accessibility.md#views) |
| `hover((s) => …)`, `active((s) => …)`, `focus((s) => …)` | How it looks while the pointer is over it, while it is pressed, while it has the focus: see [Looks for a state or a width](#looks-for-a-state-or-a-width) |
| `sm((s) => …)`, `md`, `lg`, `xl`, `xxl` | How it looks from a window's width up |
| `styled((s) => …)` | Anything else [Style](./styles.md) has |

`styled` reaches what has no modifier here:

```ceesafe view
VStack { Text("A raised card"); }
    .padding(16.0)
    .background(SLATE_800)
    .marginX(16.0)
    .shadow(ShadowSize.Lg)
    .styled((s) => s.ring(1.0, SLATE_700, 0.0));
```

### A view over the others

`absolute` takes a view out of its parent's flow and puts it over the parent, at one of nine places. The two numbers are
how far in from there it is: from the right and the bottom for `Alignment.BottomTrailing`. In the middle, they go right and
down. Left out, they are 0.

```ceesafe view
var added = 0;
VStack {
    Text("A list, or a map");
    Button("Add") { added += 1; }.absolute(Alignment.BottomTrailing, 20.0, 20.0);
}
    .maxWidth()
    .maxHeight();
```

`fixed` does so over the window, wherever the view is written: a message at its bottom, or a cover over everything. A higher
`zIndex` is on top.

```ceesafe view
Text("Saved")
    .padding(12.0)
    .background(Color.surface)
    .cornerRadius(12.0)
    .fixed(Alignment.Bottom, 0.0, 24.0)
    .zIndex(10)
    .allowsHitTesting(false);
```

`allowsHitTesting(false)` lets the pointer through to what is behind the message. The keyboard and a screen reader still
reach what is in it. SwiftUI has neither `absolute` nor `fixed`. What it has is here too: `.overlay(alignment) { … }`,
where the view underneath holds the one over it.

### Looks for a state or a width

These take a function from a [Style](./styles.md) to the Style with what changes, and are Tailwind's `hover:`, `active:`,
`focus:` and `md:`:

```ceesafe view
var opened = false;
HStack { Text("Ada Lovelace"); }
    .padding(8.0)
    .background(SLATE_800)
    .hover((s) => s.bg(SLATE_700))
    .active((s) => s.bg(SLATE_600))
    .focus((s) => s.ring(2.0, SKY_500, 0.0))
    .md((s) => s.p(16.0))
    .focusable()
    .onTapGesture { opened = true; }
```

A second `hover` adds to the first, and the last wins where both set one property. `focus` shows on a `focusable()` view.
`sm` is for a window 640 points wide or more, `md` 768, `lg` 1024, `xl` 1280 and `xxl` 1536; what the view is without them
is for the narrower ones. The widths are applied first, then `hover`, `active` and `focus`, each over the one before.
All of a view's states and widths together hold up to 48 values; past that `endFrame` returns an error.

### A modifier on a view that is not a stack

On `Text`, `Button`, `Toggle` or `Divider`, the first of these modifiers puts the view in a box, as SwiftUI does, and
the rest are the box's. The box fits the view and centres it, so `Text("OK").frame(80.0, 30.0)` is centred in 80 by
30 points; a `Toggle`'s or a `Divider`'s box is as wide as its parent lets it be, as they are.

What a view has of its own comes before them: `Text("x").bold().padding(4.0)`, and `Button("Go") { … }.id("go")`,
which names the button, not its box. After them, `bold()`, `italic()`, `strikethrough()`,
`underline()`, `font` and `foregroundColor` are the box's, which the text inside takes.

`Spacer` is not put in a box, which would stop it growing: it takes only `width`, `height` and `frame`.

The modifiers come from one interface, `Modified<region r>`, as SwiftUI's come from the `View` protocol: a view
gives only `boxed()`, the box it is put in, and each modifier is a default method that calls it and is the box's
(CeeSafe ADR 0427, an interface with a region). So every view takes the same list, and a new modifier of a stack is
every view's once it is added to the interface. `Labelled` adds `accessibilityLabel` for the views without one of
their own, and `Identified` adds `id` and `idHash`.

### Where they differ from SwiftUI

A modifier sets a property of its own stack (or of the one box it put a view in); it does not wrap the view in
another each time. So the order does not matter:
`.padding(16.0).background(SLATE_800)` and `.background(SLATE_800).padding(16.0)` are the same card, filled to its edge.
When two modifiers set one property, the last wins: `.padding(16.0).paddingTop(4.0)` has 4 points at the top.

For space outside an edge, SwiftUI's padding after a background, use a margin: `.marginTop(10.0)`.

## Right-to-left layouts

For Arabic, Hebrew and other languages written from the right, set the direction before the views:

```ceesafe
import ceeui;

@builder fn invoice(ui: borrow mut Ui) {
    HStack {
        Text("الاسم");                    // at the right in Arabic
        Spacer();
        SystemImage("chevron.forward");   // points left in Arabic
    }
        .paddingLeading(16.0)             // the right edge in Arabic
        .maxWidth();
}

public fn drawInvoice(ui: borrow mut Ui, arabic: bool) {
    ui.setLayoutDirection(if (arabic) LayoutDirection.RightToLeft else LayoutDirection.LeftToRight);
    invoice(mut ui);
}
```

The direction stays until it is set again. An app whose language can change sets it in each frame. `ui.isRightToLeft()`
and `ui.layoutDirection()` tell it.

In a right-to-left layout:

- An `HStack` begins at the right, and so do a `Grid`, a lazy row or grid, a data grid, and a stack that scrolls
  sideways.
- `leading` is the right and `trailing` the left, in every modifier and `Alignment` that names one, and so are the left
  and the right of a [Style](./styles.md) given in `styled`.
- The controls and menus follow: a slider fills from the right, a submenu opens to the left, a row is swiped the other
  way, and the arrow keys go the way they point.
- The lines of a `Text` start at the right, whatever language they are in. `TextAlign.Left` and `Right` stay as written.
- A text field goes by its own text: a left-to-right word is at the left, a right-to-left one at the right. An empty
  field, and a text with no letters, such as `1-3-2/25`, begin at the right. With
  `.multilineTextAlignment(TextAlign.Start)` every text is at the right.
- A symbol named `.forward` or `.backward` turns around: `chevron.forward`, `arrow.backward`. One named `.left` or
  `.right` does not, as in SwiftUI, and neither do `arrow.uturn.backward` and `arrow.uturn.forward`.

These stay as they are in both directions:

- `offset(x, y)`, gradients, shadows and what a gesture reports. `x` goes to the right.
- What is opened in calls (`ui.open(Style.row())`), unless its Style is [`directed`](./layout.md#right-to-left).
- The hours and minutes of a time picker, the colour panel, charts, the title bar, and the lines and gutter of a
  `TextEditor`. A paragraph there goes by its own text.
- A menu opened with `Controls.contextMenu` or `Controls.popup`, which opens to the right of its point.

The words CeeUI writes itself, such as "Back" and "Delete", are in English in both. The direction is the whole
window's: there is no modifier that sets it for one view, but it can be set before a view is drawn and set back after.

## Text

| Modifier | What it sets |
|---|---|
| `title()`, `title2()`, `title3()`, `body()`, `footnote()`, `caption()` | The size: 30, 24, 20, 16, 14 and 12 points |
| `size(points)` | Any size |
| `bold()`, `italic()`, `monospaced()` | The face. They go together, and `italic(false)` is upright |
| `strikethrough()`, `underline()` | A line through the text, or under it, in its colour; none with `false` |
| `foregroundColor(color)` | The colour |
| `multilineTextAlignment(TextAlign)` | Where its lines sit in its width |
| `font(look)` | A whole look: a [`TextStyle`](./text.md#the-look-of-a-label) |

A `Text` takes what it does not set from the stacks around it, so a look is given once:

```ceesafe view
VStack {
    Text("Ada Lovelace").size(16.0).foregroundColor(WHITE);
    Text("+44 20 7946 0000");                             // 13 points, SLATE_400
    Text("London");                                       // the same
}
    .leading()
    .spacing(1.0)
    .font(TextStyle.of().size(13.0).color(SLATE_400));
```

`Button` draws its title in its own look, whatever the stacks give, unless its [style](#a-buttons-look) takes theirs.
`Toggle`'s title takes theirs.

## A button's look

`.buttonStyle(…)` says how a Button is drawn, as SwiftUI's does. What it does stays the same: Tab reaches it, Enter and
Space press it, and a screen reader knows it as a button.

| Style | How it is drawn |
|---|---|
| `ButtonStyle.Automatic` | As its place asks: grey, or a row in the accent colour in a List or a Form. This is what a Button without a style has |
| `ButtonStyle.Bordered` | Grey, in a List too |
| `ButtonStyle.BorderedProminent` | Filled with the accent colour, red when its role is destructive |
| `ButtonStyle.Borderless` | Its title alone, in the accent colour, red when its role is destructive |
| `ButtonStyle.Plain` | Its title alone, in the look the stacks around give their text |
| `ButtonStyle.Custom(f)` | As `f` says |

`f` gets a `Style` and what the button is now, a `ButtonState`, and gives the Style to draw. `.text(…)` on it is the
title's look:

```ceesafe
import ceeui;

fn wide(s: Style, strong: bool) -> Style =>
    s.w(Size.grow()).h(Size.fixed(52.0)).rounded(Radius.Lg).bg(if (strong) TEAL_700 else TEAL_50)
        .active(Style.of().opacity(0.75))
        .text(TextStyle.inherit().size(17.0).bold().color(if (strong) WHITE else TEAL_700));

fn pill(s: Style, b: ButtonState) -> Style =>
    s.px(16.0).py(8.0).rounded(Radius.Full).bg(if (b.isHovered) b.tone(SLATE_600) else b.tone(SLATE_700));

@builder public fn buttons(ui: borrow mut Ui, count: borrow mut u32) {
    let nothing = count == 0;
    VStack {
        Button("Scan") { count += 1; }.buttonStyle(ButtonStyle.Custom((s, b) => wide(s, true)));
        Button("Try again") { count += 1; }.buttonStyle(ButtonStyle.Custom((s, b) => wide(s, false)));
        Button("Filter") { count += 1; }.buttonStyle(ButtonStyle.Custom(pill));
        Button("Save") { count += 1; }.buttonStyle(ButtonStyle.BorderedProminent).disabled(nothing);
    }
}
```

A `ButtonState` has `isPressed`, `isHovered`, `isFocused`, `isDisabled`, `isDark` and `role`, and gives colours:
`ink(tone)`, `tone(slate)` and `accent()`, as `ui.ink`, `ui.tone` and the palette do. `ButtonStyle.Bordered.look(s, b)` is
a built-in look to begin from.

- **To choose between two looks, let one function capture the choice**, as `wide` does above. `Custom(if (strong) a else b)`
  is N0243.
- `.disabled(on)` draws the button pale, and it takes no press and no focus. A look with a `disabled` of its own is drawn as
  that says instead. Read what it depends on into a local first, as `nothing` above: the button's block already borrows
  `count`, so `.disabled(count == 0)` is N0242.
- In a menu and among a row's swipe actions, a Button is drawn as they draw theirs, whatever its style.
- A style is for one Button. There is none yet for all the Buttons in a stack, as SwiftUI has.
- `buttonStyle` and `disabled` are the Button's own, so they come before `padding` and the other modifiers of every view.

## A row that is pressed

`onTapGesture` runs its block when the stack is clicked, and shows the pointing hand over it. `focusable()` lets Tab
reach it, and Enter or Space press it. Give a row that acts as a button both:

```ceesafe
import ceeui;

public struct Shell {
    public page: u32;
}

@builder public fn privacyRow(ui: borrow mut Ui, app: borrow mut Shell) {
    HStack {
        VStack {
            Text("Privacy").size(16.0);
            Text("Last seen, read receipts").caption().foregroundColor(SLATE_400);
        }
            .leading()
            .spacing(1.0);
    }
        .maxWidth()
        .focusable()
        .onTapGesture { app.page = 2; };
}
```

A screen reader then hears one button, named by its texts: "Privacy, Last seen, read receipts".

### When the row and its press use the same state

Both blocks are alive at once, so one cannot change what the other reads: the compiler says N0241. Note the press in a
variable, and act after the view:

```ceesafe
import ceeui;

public struct Profile {
    public name: String;
    public editing: bool;
}

@builder public fn profileRow(ui: borrow mut Ui, app: borrow mut Profile) {
    var tapped = false;
    HStack { Text(app.name.view()); }
        .focusable()
        .onTapGesture { tapped = true; };
    if (tapped) {
        app.editing = true;
    }
}
```

The block runs during the frame, when its view has been drawn. What it changes shows in the views after it, and in
the rest of the window on the next frame.

A click is the innermost view's: a Button or another control in the row takes it, and the row is not tapped. A disabled
button takes none, so there it is the row's.

### Messages

With more than one press, or views in functions of their own, send what a press asks for and handle it in one place after
the view. An `Outbox<A>` keeps the messages; `A` is an enum of yours. Sending borrows only the outbox, so any number of
blocks can send, also on a view that reads what the message changes:

```ceesafe
import ceeui;

public enum Act { Open(usize), Remove(usize), Save }

public struct Shop {
    public items: Vector<u32>;
    public open: usize?;
    public saves: u32;

    public fn run(borrow mut this, act: Act) {
        match (act) {
            Act.Open(k) => { this.open = Some(k); }
            Act.Remove(k) => { let _ = this.items.remove(k); }
            Act.Save => { this.saves += 1; }
        }
    }
}

@builder fn itemRow(ui: borrow mut Ui, app: borrow Shop, k: usize, out: borrow Outbox<Act>) {
    HStack { Text(if (app.items[k] > 9) "Large" else "Small"); }
        .onTapGesture { out.send(Act.Open(k)); }
        .onDelete { out.send(Act.Remove(k)); }
}

@builder public fn shopView(ui: borrow mut Ui, app: borrow mut Shop) {
    let out = Outbox<Act>.create();
    List {
        for (k in 0..app.items.length) {
            itemRow(mut ui, app, k, out);
        }
        Button("Save") { out.send(Act.Save); }
    }
    while (out.take() is Some(act)) {
        app.run(act);
    }
}
```

A row then takes the app as `borrow Shop`: it reads, and what it changes is in `run`. A message must be `Copy`, so it says
which row by an index or an id, not by a `String`. An outbox holds 16 messages, and `lost()` counts any sent past that.

## Appearing and changing

The views are drawn again each frame, so CeeUI compares each frame with the one before:

- `.onAppear { … }` runs its block the first frame the view is drawn. If the view goes away and comes back, the block
  runs again.
- `.onChange(value) { … }` runs its block when `value`, a `u64`, differs from the frame before. It does not run the
  first frame. For a text, pass its hash, worked out before the view that edits it, as below.
- `ui.appeared(name)` and `ui.disappeared(name)` are true for one frame, the frame after the view with that
  [id](#ids) came or went. A view that is no longer drawn cannot run a block, so this is how to do what SwiftUI's
  `.onDisappear` does. Ask each frame. The Ui draws one more frame when a view comes or goes, so the answer is not
  late.

```ceesafe
import ceeui;

public struct Search {
    public query: FieldText;
    public searches: u32;
    public opened: u32;
    public closed: u32;
}

@builder public fn searchView(ui: borrow mut Ui, app: borrow mut Search) {
    if (ui.disappeared("results")) {
        app.closed += 1;
    }
    let queryHash = hashBytes(app.query.bytes()) as u64;
    VStack {
        TextField("Search", mut app.query).onChange(queryHash) { app.searches += 1; };
        if (app.query.view().length > 0) {
            Text("Results").id("results").onAppear { app.opened += 1; };
        }
    }
}
```

Work that takes time, as SwiftUI's `.task` starts, belongs in [background work](./app.md#background-work): start it in
`.onAppear`, and stop it when `ui.disappeared` says the view went.

### Coming and going

`.transition(t)` eases a view in the first frame it is drawn and out after the last. `t` is a `ViewTransition`:
`ViewTransition.opacity()`, `ViewTransition.scale(from)`, `ViewTransition.moved(edge, distance)`, or two of them
`.combined(…)`. Each takes 0.25 s unless `.durationMs(ms)` says otherwise:

```ceesafe
import ceeui;

public struct Editor {
    public saved: bool;
}

@builder public fn editorView(ui: borrow mut Ui, app: borrow mut Editor) {
    VStack {
        if (app.saved) {
            Text("Saved")
                .padding(8.0)
                .background(Color.green)
                .transition(ViewTransition.opacity().combined(ViewTransition.moved(Edge.Top, 20.0)));
        }
        Button("Save") { app.saved = true; };
    }
}
```

After the view is gone from the app's code, the Ui draws what it drew last for as long as the transition takes, over
the rest and where it was. The views around it slide into its room over the same time.

`.animation(spec)` eases every change of a view's colour, opacity, offset and scale, and of the colour and size of a
`Text` or the colour of a `SystemImage` it is on, with a
[TransitionSpec](./styles.md#transitions): `.animation(TransitionSpec.all().durationMs(300.0))`, or
`TransitionSpec.spring()` for a spring that goes a little past and comes back. `.animation(spec, value)` is SwiftUI's
`.animation(_:value:)`: the frame `value` changes, the views in it that the layout moves or sizes anew go from the box
they had to their new one: they slide, and grow or shrink. Read the value before the views whose actions change it, since an
action borrows the app's state:

```ceesafe
import ceeui;

public struct Todo {
    public done: bool;
    public version: u64;
}

@builder public fn todoView(ui: borrow mut Ui, app: borrow mut Todo) {
    let version = app.version; // read before the block that changes it
    VStack {
        if (!app.done) {
            Text("Water the plants").id("plants");
        }
        Text("Call Sam").id("sam");
        Button("Done") {
            app.done = true;
            app.version += 1;
        };
    }
        .animation(TransitionSpec.spring(), version);
}
```

`ui.motion()` gives a view's action SwiftUI's `withAnimation { … }`: what the block changes is eased, wherever it is
drawn, with no value to watch. Views slide, grow and shrink, and colours, opacity, offsets, scales and the size of texts
are eased too:

```ceesafe
import ceeui;

public struct Card {
    public open: bool;
}

@builder public fn cardView(ui: borrow mut Ui, app: borrow mut Card) {
    let open = app.open; // read before the button whose action changes it
    let motion = ui.motion(); // an action cannot reach the Ui, but can hold this
    VStack {
        Button(if (open) "Less" else "More") { motion.withAnimation { app.open = !app.open; } };
        RoundedRectangle(12.0)
            .frame(240.0, if (open) 200.0 else 60.0)
            .background(if (open) Color.green else Color.blue)
            .cornerRadius(Radius.Lg);
        Text("Under the card");
    }
}
```

It takes a spec, `motion.withAnimation(TransitionSpec.spring()) { … }`, and is 0.35 s without one. The block can be in any
action: a button's, also in a menu, an alert or a swiped row, and `.onTapGesture`'s, `.onAppear`'s, `.onChange`'s and
`.onDelete`'s. The action chooses: put an `if` around the block, and the change is only eased when it runs. A view is
drawn anew each frame, so a change made beside the block in the same frame is eased with it.

`.withAnimation(spec)` on a button eases all its action changes, without a block; on a stack it is for every press in it.
For a change the app's own code makes, such as an answer that arrived, call `ui.withAnimation(spec)` in the frame that
makes it.

A view is known from one frame to the next by its `.id`, or by its place while its parent has as many children as
before. So where views come and go, as a list's rows do, give the others an `.id` for them to slide. A text whose words
wrap anew goes to its new lines in pieces, as SwiftUI's does: it is cut where the old lines or the new ones break, and
each piece slides to its new place. A line with right-to-left words is also cut where its direction changes. In a text of
several looks each eases to its own new colour and size, as long as the words and the number of looks stay the same.

These are in their new state at once:

- A text cut short by a line limit, before the change or after it.
- A line of more than 256 characters or 16 changes of direction that has right-to-left words, and one with several signs
  by themselves between right-to-left words and numbers.
- A symbol in several colours.
- What is past the most that move at a time: 64 views, 64 texts and symbols, 512 pieces of text, and 256 looks in texts
  of several.

## Ids

CeeUI keeps the focus, scroll positions and transitions by id. A view without one is known by its place among its
parent's children, so the buttons of a list's rows need no names.

Name a view with `.id("name")` when:

- its place changes while it has the focus or is scrolled, as when rows are added above it;
- the app asks for it by name: `ui.boxOf("name")`, `ui.scrollBy("name", …)`, a test's press.

For a row whose id is made from its data, use `.idHash(hash)`.

## Views of your own

There are two ways. The shorter is a `@builder` function, called with `mut ui`:

```ceesafe
import ceeui;

@builder fn field(ui: borrow mut Ui, name: StringView, value: StringView) {
    HStack {
        Text(name).foregroundColor(SLATE_400);
        Spacer();
        Text(value);
    }
        .maxWidth();
}

@builder public fn aboutView(ui: borrow mut Ui) {
    VStack {
        field(mut ui, "Version", "1.4");
        field(mut ui, "Build", "208");
    }
        .padding(16.0);
}
```

A function that returns a changed stack is a container of your own, with a block and more modifiers after it:

```ceesafe
import ceeui;

fn Card<region r, region u>(content: borrow mut(r) @builder fn(borrow mut Ui<u>)) -> Stack<r, u> =>
    VStack(content).leading().maxWidth().padding(16.0).cornerRadius(Radius.Lg).background(SLATE_800);

@builder public fn cardsView(ui: borrow mut Ui) {
    Card { Text("Storage").bold(); }
    Card { Text("Network").bold(); }.background(SLATE_700);
}
```

A view with modifiers of its own is a struct with a `draw` method, and a function that makes it:

```ceesafe
import ceeui;

public struct MenuRowView<region r> {
    title: StringView<r>;
    color: u32;
    action: borrow mut(r) fn();

    public fn tint(this, color: u32) -> MenuRowView<r> {
        var row = this;
        row.color = color;
        return row;
    }

    @builder public fn draw(this, ui: borrow mut Ui) {
        var row = this;
        HStack { Text(row.title).foregroundColor(row.color); }
            .maxWidth()
            .padding(12.0)
            .focusable()
            .onTapGesture { (row.action)(); };
    }
}

public fn MenuRow<region r>(title: StringView<r>, action: borrow mut(r) fn()) -> MenuRowView<r> =>
    MenuRowView { title: title, color: SLATE_100, action: action };

@builder public fn menuView(ui: borrow mut Ui, choice: borrow mut u32) {
    MenuRow("Rename") { choice = 1; }
    MenuRow("Delete") { choice = 2; }.tint(RED_500);
}
```

## Controls

The controls are views, named as SwiftUI names them. Each edits a field of the app's state through `mut`, as
SwiftUI's take a binding (`$app.volume`):

```ceesafe
import ceeui;

const SIZES: [StringView; 3] = ["Small", "Medium", "Large"];

public struct Order {
    public name: FieldText;
    public password: FieldText;
    public volume: f32;
    public copies: i32;
    public size: usize;
    public gift: bool;
    public sent: f32;
}

@builder public fn orderView(ui: borrow mut Ui, app: borrow mut Order) {
    VStack {
        TextField("Name", mut app.name);
        SecureField("Password", mut app.password);
        Slider("Volume", mut app.volume, 0.0, 1.0);
        Stepper("Copies", mut app.copies, 1, 99);
        Picker("Size", mut app.size, SIZES[..]);
        Picker("Size", mut app.size, SIZES[..]).pickerStyle(PickerStyle.Segmented);
        Toggle("Gift wrap", mut app.gift).toggleStyle(ToggleStyle.Checkbox);
        ProgressView().value(app.sent);
    }
        .leading()
        .padding(16.0);
}
```

| View | What it is |
|---|---|
| [`TextField(title, mut text)`](#text-fields) | A one-line field, showing `title` dimmed while it is empty. `text` is a `FieldText`, or a struct of your own |
| `SecureField(title, mut text)` | The same, showing a dot for each character |
| [`TextEditor(title, mut text)`](#text-of-many-lines) | A text of many lines, edited in place. `text` is an `EditorText` |
| `Slider(title, mut value, min, max)` | A track as wide as its parent, filled to `value`; a press or a drag sets it |
| `Stepper(title, mut value, min, max)` | Its title, and a value with - and +; `.step(n)` steps by `n` |
| `Picker(title, mut selection, items)` | One of `items`, its index in `selection`: a button that opens a list of them |
| [`SearchPicker(title, mut selection, items)`](#one-of-many-items) | One of thousands of items, found by typing. `selection` is a `usize?`, `null` for none |
| [`DatePicker(title, mut value)`](#dates-and-colours) | A date and a time, a `DateTime`: a button that opens a calendar |
| [`DateField(title, mut value, today)`](#a-date-that-is-typed) | A date typed as dd/MM/yyyy, with a button for a calendar. It may be empty |
| [`ColorPicker(title, mut value)`](#dates-and-colours) | A colour, `0xRRGGBBAA`: a button that opens a panel of colours |
| `Toggle(…).toggleStyle(ToggleStyle.Checkbox)` | A checkbox instead of a switch |
| `ProgressView()` | A turning ring; `.value(f)` makes it a bar filled to `f`, 0 to 1 |

- `.pickerStyle(PickerStyle.Segmented)` shows a picker's choices in a row, and `PickerStyle.Radio` in a column with
  a round mark at the chosen one.
- `.labelsHidden()` draws a Toggle, a Stepper, a Picker, a SearchPicker, a DatePicker, a DateField or a ColorPicker
  without its title, for a form that writes the title above the control. Give the title all the same: a screen reader says it, except for
  `PickerStyle.Radio`, whose choices are said by their own names. A menu Picker's button is then as wide as its place,
  and the other controls fit what they hold. It comes before the modifiers.
- A picker's list stays open until a choice, Escape or a press outside closes it. CeeUI keeps that, so the app keeps no
  flag.
- Tab reaches a menu Picker, and Space, Enter, Down or Up opens its list. There the arrows, Home and End move, and Enter,
  Space or Tab chooses. Escape closes the list with the choice as it was. While the list is open, Enter and Escape do not
  press the page's buttons.
- A slider's and a stepper's `title` is what a screen reader calls them. A slider does not draw its title.
- `ProgressView().label("Upload")` is what a reader hears instead of "Loading".

### One of many items

`SearchPicker` is for a choice among many items: an account, a customer, a product. It is a text field that shows the
choice, with a button for its list. The items stay the app's own: a type says how to read them, and nothing is copied.

```ceesafe
import ceeui;

public struct Account {
    public number: String;
    public name: String;
}

public struct Accounts {
    public rows: Vector<Account>;
}

impl PickerItems for Accounts {
    fn count(borrow this) -> usize => this.rows.length;
    fn text(borrow this, index: usize) -> StringView => this.rows[index].name.view();
    fn code(borrow this, index: usize) -> StringView => this.rows[index].number.view();
}

public struct Receipt {
    public accounts: Accounts;
    public account: usize?;
}

@builder public fn receiptView(ui: borrow mut Ui, app: borrow mut Receipt) {
    SearchPicker("Account", mut app.account, app.accounts).prompt("A name or a number");
}
```

The selection is the item's index in the app's items. When the app sorts them or takes one away, it changes the selection
too. `code` may be left out.

Typing finds the items that have every word typed in their code or their text, in any order. Those that begin with the
first word come first, and the others after them, each in the app's order. These are taken as equal:

- Capital and small letters, in the Latin, Greek and Cyrillic scripts. An accent counts: `e` does not find `é`.
- The forms of alef (أ إ آ ا), ة and ه, ى and ي, ؤ and و, ئ and ي, and the Persian ک and ی with the Arabic ones. Vowel marks
  and tatweel do not count.
- Arabic, Persian and Latin digits.

| Key in the field | What it does |
|---|---|
| Down, Up | Opens the list at the choice, with all items; in it, moves by a row |
| Page Down, Page Up | Moves by a page |
| F4 | Opens or closes the list |
| Enter | Chooses the row the arrows are on, and stays in the field |
| Tab | Chooses it, and goes on to the next control |
| Escape | Closes the list, with the choice as it was before the typing |

| Modifier of a `SearchPicker` | What it does |
|---|---|
| `prompt(text)` | Shown dimmed while nothing is chosen |
| `emptyText(text)` | What the list says when nothing is found, `No results` unless this says |
| `required()` | Emptying the field does not clear the choice |
| `onChoose { … }` | Runs the block when the user chose another item, or cleared the choice |
| `labelsHidden()` | The field and its button, without the title |

- The choice changes when an item is taken, and not while the user types.
- A field that is left while it is typed in, as by a click on another one, takes the item whose whole code or text was
  typed, or the only one found. When there is none, or several, the choice is the one from before. Left empty it has no
  choice, unless it is `required()`.
- A press elsewhere, as on a Save above the field, takes it at the press, so the button's block finds it. Save by a
  keyboard shortcut does not leave the field: take the focus with `ui.setFocus(0)` and save in the next frame.
- The items are searched when the text changes and when the list opens, not in each frame. Only the rows in view are drawn.
- It searches the first `SEARCH_ITEMS_MOST` items, 65,536, and the first 512 letters of each, its code and its text
  together. A longer list belongs in a database, which is asked for a part of it.

### Text fields

```ceesafe
import ceeui;

public struct Search {
    public query: FieldText;
    public edits: i32;
    public searches: i32;
}

@builder public fn searchView(ui: borrow mut Ui, app: borrow mut Search) {
    TextField("Search", mut app.query)
        .prompt("A name or a number")
        .onEdit { app.edits += 1; }
        .onSubmit { app.searches += 1; }
        .width(280.0);
}
```

| Modifier of a `TextField` or a `SecureField` | What it does |
|---|---|
| `prompt(text)` | What is shown dimmed while the field is empty, in place of the title; `""` for nothing. A screen reader still says the title |
| `onSubmit { … }` | Runs when Enter is pressed in the field, with everything typed in the text. The focus leaves the field |
| `onEdit { … }` | Runs in each frame in which the user changed the text, for a search as one types. What the app sets does not count |
| `multilineTextAlignment(TextAlign)` | Where the text sits in the field, the prompt and a secret's dots too. `Start` is the left, or the right in a right-to-left layout or for a right-to-left text; `Left`, `Center` and `Right` are as written. A text longer than the field shows its start |

- Give these before the modifiers that put the field in a box, such as `.width(280.0)`. Without a width the field is as
  wide as its parent.
- A block cannot use the text its own field edits, since the field has it (N0241). Note in the block that there is
  something to do, and do it after the view.
- It is the text field of [Editing](./editing.md#the-text-field) and looks the same: the pointer places the caret and a
  drag selects, a double click takes a word, the arrows move the caret (Shift selects, Option or Control by words), and
  typing, Paste, Cut, Copy, Select All and an input method work.
- A text longer than its field shows its start, and scrolls to the caret while the field has the focus. The start of a
  right-to-left text is at the field's right. In a [right-to-left layout](#right-to-left-layouts) an empty field begins
  there too.
- CeeUI keeps the focused field's caret and selection, as SwiftUI does.

A `FieldText` holds up to `FIELD_TEXT_CAPACITY` (256) bytes: `FieldText.of("Ada")`, `FieldText.empty()`,
`text.view()`, `text.set("…")`, `text.clear()`.

For more room, or for a caret the app keeps itself, a struct of your own says where its text is. Its `edit` is `null` when
CeeUI is to keep the caret:

```ceesafe
import ceeui;

public struct Remark {
    buf: [u8; 2048];
    len: usize;
    edit: TextEdit;
}

impl FieldStorage for Remark {
    fn binding(borrow mut this) -> FieldBinding => FieldBinding {
        bytes: borrow mut this.buf[..],
        length: borrow mut this.len,
        edit: Some(borrow mut this.edit),
    };
}

@builder public fn remarkView(ui: borrow mut Ui, remark: borrow mut Remark) {
    TextField("Remark", mut remark);
}
```

`Controls.textField` can edit the same struct's fields, so a screen can move to views one field at a time. A field edits
up to `FIELD_TEXT_MOST` (2,048) bytes.

### Text of many lines

```ceesafe
import ceeui;

public struct Trip {
    public notes: EditorText;
}

@builder public fn notesView(ui: borrow mut Ui, app: borrow mut Trip) {
    VStack {
        TextEditor("Notes", mut app.notes)
            .height(160.0)
            .padding(8.0)
            .border(SLATE_600, 1.0);
    }
        .maxWidth()
        .padding(16.0);
}
```

A `TextEditor(title, mut text)` fills the room it is given, wraps its lines at its width, and scrolls what does not fit.
It draws no frame of its own, and does not draw its title, which is what a screen reader calls it. Its text is in the
look of the views around it; `.font(look)` and `.foregroundColor(color)` give it another.

The keys, the pointer, the clipboard, Undo and an input method work as in the [editors](./editing.md) you call. CeeUI
keeps the caret, the selection and the undo history. A text the app changes itself starts a new history.

An `EditorText` holds up to `EDITOR_TEXT_CAPACITY` (8,192) bytes, and is used as a [`FieldText`](#text-fields) is: `EditorText.of("…")`,
`EditorText.empty()`, `text.view()`, `text.set("…")`, `text.clear()`. For a longer text, or one in several looks, call an
[editor](./editing.md) with a `TextDocument`. All the editors of a frame hold up to `UiCapacity.editorBytes` together
([A frame](./frame.md#capacity)).

### Dates and colours

```ceesafe
import ceeui;

public struct Event {
    public due: DateTime;
    public tint: u32;
}

@builder public fn eventView(ui: borrow mut Ui, app: borrow mut Event, today: Date) {
    Form {
        DatePicker("Due", mut app.due).today(today).range(Some(today), null);
        DatePicker("Day", mut app.due).displayedComponents(DateParts.Date);
        ColorPicker("Tint", mut app.tint);
    }
}
```

`DateTime`, `Date` and `TimeOfDay` are CeeSafe's own types: a day of the calendar and a time on the clock, with no time
zone. The value is changed as the user chooses, and the panel stays open until Escape or a press outside.

| Modifier of a `DatePicker` | What it does |
|---|---|
| `displayedComponents(parts)` | `DateParts.Date`, `DateParts.HourAndMinute`, or `DateParts.All`, the default |
| `range(first, last)` | The days that can be chosen; `null` for no end on that side |
| `datePickerStyle(DatePickerStyle.Graphical)` | The calendar itself, in place of the button that opens it |
| `today(date)` | Marks today's date. The views do not read the clock, so the app gives it |
| `firstWeekday(day)` | The day a week begins with: `Weekday.Monday`, the default, or another |
| `calendarNames(names)` | The months and weekdays in another language than English, a `CalendarNames` |
| `calendar(calendar, names)` | Its days in [another calendar](#another-calendar) than the Gregorian one |

- In the calendar the arrows move the date by a day or a week, and Page Up and Page Down by a month. Enter closes it.
- The time is on a 24-hour clock. Up, Down and typed digits set the hour or the minute that has the focus.
- `ColorPicker(…).supportsOpacity(false)` leaves out the opacity, and what is chosen is opaque.
- A colour that is only looked at stays as it was, to the last bit.

### A date that is typed

```ceesafe
import ceeui;

public struct Voucher {
    public due: Date?;
    public dueWrong: bool;
}

@builder public fn voucherView(ui: borrow mut Ui, app: borrow mut Voucher, today: Date) {
    Form {
        DateField("Due", mut app.due, today).invalid(mut app.dueWrong);
        if (app.dueWrong) {
            Text("This is not a date").caption();
        }
    }
}
```

`today` completes a date that is typed in part, and is where the calendar of an empty field opens. The value is a `Date?`,
or a `Date` for one that is never empty.

An app that keeps its days in a type of its own says how that type is a date, and gives a `Day?`:

```ceesafe
import ceeui;

/// A day, as a count from 1970-01-01.
public struct Day {
    public days: i64;
}

impl DayValue for Day {
    fn toDate(borrow this) -> Date? => Date.fromDaysSinceEpoch(this.days);
    fn fromDate(date: Date) -> Self => Day { days: date.daysSinceEpoch() };
}

@builder public fn paidView(ui: borrow mut Ui, paid: borrow mut (Day?), today: Date) {
    DateField("Paid", mut paid, today).todayButton("Today");
}
```

For a `Day` that is never empty, or a value that is kept in another way, implement `DateStorage`: `date` and `setDate`.

The text is read with Enter and when the field is left, not while it is typed. It is a day, a month and a year, with `/`,
`-`, `.` or spaces between them, in Latin, Arabic or Persian digits. What is left out is that of the date in the field, or
of `today` when it is empty. With 26 December 2026 in it:

| Typed | Read as |
|---|---|
| `12/6/2027`, `12062027` or `2027-06-12` | 12 June 2027 |
| `12/6/27` or `120627` | 12 June 2027: the year that is the nearest |
| `12/6` | 12 June 2026 |
| `12` | 12 December 2026 |

| Key in the field | What it does |
|---|---|
| Up, Down | A day later, a day earlier |
| Page Up, Page Down | A month later, a month earlier |
| F4, Alt-Down | Opens the calendar, where Enter takes a day and Escape closes it with the date as it was |
| Enter | Reads what was typed. When nothing was, it is the default button's |
| Escape | Gives the text of the date back. When nothing was typed, it is the cancel button's |

| Modifier of a `DateField` | What it does |
|---|---|
| `invalid(mut wrong)` | `wrong` is true while the field has a text that was read and is no date |
| `range(first, last)` | The days that can be given; another one typed is as wrong as no date |
| `required()` | Emptying the field does not clear the date |
| `onChoose { … }` | Runs the block when the user gave another date, or cleared it |
| `prompt(text)` | Shown dimmed while it is empty, in place of `dd/mm/yyyy` |
| `todayButton(label)` | A button under the calendar that takes today, with its date on it |
| `labelsHidden()`, `firstWeekday`, `calendarNames`, `calendar` | As those of the other controls and of a `DatePicker` |

- A text that is no date stays in the field, with a red border, and the date is the one from before. **Ask `wrong` before
  saving.** A screen reader does not say the border, so write what is wrong beside the field too.
- When the app gives the field another date, or sets `wrong` to false, the text goes.
- A press elsewhere, as on a Save above the field, reads the text at the press, so the button's block finds the date.
- A shortcut such as Ctrl-S comes while the field still has the focus, before the text is read. Take the focus with
  `ui.setFocus(0)` and save in the next frame.
- The order is always day, month, year.

### Another calendar

`.calendar` gives a `DatePicker` or a `DateField` a calendar of the app's own. The value stays the same `Date`; what
changes is the year, the month and the day that it is written with and typed in. CeeUI has the Gregorian calendar only:
the tables of another one, such as the Um al-Qura calendar, are the app's.

```ceesafe
import ceeui;

/// A calendar from a table: the first day of each month, as days since 1970, and of the month after the last.
public struct TableCalendar {
    public firstYear: i32;
    public starts: Vector<i64>;
}

impl CalendarSystem for TableCalendar {
    fn dayOf(borrow this, date: Date) -> DateComponents? {
        let day = date.daysSinceEpoch();
        for (k in 1..this.starts.length) {
            if (day >= this.starts[k - 1] && day < this.starts[k]) {
                return Some(DateComponents {
                    year: this.firstYear + truncate<i32>((k - 1) / 12),
                    month: truncate<u32>((k - 1) % 12) + 1,
                    day: truncate<u32>(day - this.starts[k - 1]) + 1,
                });
            }
        }
        return null;
    }

    fn dateOf(borrow this, day: DateComponents) -> Date? {
        if (day.year < this.firstYear || day.month < 1 || day.month > 12 || day.day < 1) {
            return null;
        }
        let k = truncate<usize>(day.year - this.firstYear) * 12 + (day.month as usize - 1);
        if (k + 1 >= this.starts.length || this.starts[k] + day.day as i64 > this.starts[k + 1]) {
            return null; // the month is not in the table, or is shorter
        }
        return Date.fromDaysSinceEpoch(this.starts[k] + day.day as i64 - 1);
    }
}

@builder public fn dueView(ui: borrow mut Ui, due: borrow mut (Date?), today: Date, hijri: borrow TableCalendar) {
    var names = CalendarNames.english();
    names.months = [
        "Muharram", "Safar", "Rabi I", "Rabi II", "Jumada I", "Jumada II", "Rajab", "Shaban", "Ramadan", "Shawwal",
        "Dhu al-Qadah", "Dhu al-Hijjah",
    ];
    DateField("Due", mut due, today).calendar(hijri, names);
}
```

- A year has twelve months, and a month 28 to 31 days.
- `dateOf` gives `null` for a day that a month does not have: CeeUI finds the length of a month by asking.
- A date that the calendar does not reach is written as `2040-02-03`, in the Gregorian calendar.

A view is known by its place, as a button is. `.id(name)` gives a control the ids its call has, so
`Stepper(…).id("qty")` has the buttons `"qty~dec"` and `"qty~inc"`, which a test can press. Give `.id` before the
modifiers that put it in a box.

Every other control is the call it always was, inside a stack or outside:

```ceesafe
import ceeui;

public struct Kinds {
    public kind: usize;
}

@builder public fn kindsView(ui: borrow mut Ui, app: borrow mut Kinds) {
    VStack {
        Text("Kind").caption();
        let _ = Controls.listbox(mut ui, "kinds", ["Bug", "Idea"][..], mut app.kind, Size.fixed(80.0));
    }
        .leading();
}
```

The other way works too. A function that uses `ui.open` and `ui.close` can call a `@builder` function between them, so a
window moves to views one part at a time.

## Layers, shapes and images

`ZStack` lays its children over one another, each centred in a box that fits the largest; `.alignment(a)` places them
somewhere else, with an `Alignment`: `TopLeading`, `Top`, `TopTrailing`, `Leading`, `Center`, `Trailing`,
`BottomLeading`, `Bottom` or `BottomTrailing`. A shape takes all the room it is given, as in SwiftUI, so a shape in a
ZStack is as large as the rest:

```ceesafe view
ZStack {
    Circle().fill(Color.blue);
    Text("12").bold().foregroundColor(Color.white);
}
    .frame(32.0, 32.0);
```

`.overlay { … }` and `.backgroundView { … }` lay views over a view and behind it, in a box as large as the view; they
do not make it larger unless what they draw is larger. `.overlay(a) { … }` and `.backgroundView(a) { … }` place
what they draw, as SwiftUI's `alignment:` argument does:

```ceesafe view
Text("Inbox")
    .padding(8.0)
    .backgroundView { RoundedRectangle(8.0).fill(SLATE_800); }
    .overlay(Alignment.TopTrailing) { Circle().fill(Color.red).frame(8.0, 8.0); };
```

SwiftUI's `.background(Color.red)` and `.background { … }` are one name there; CeeSafe has no overloading, so the view
form is `backgroundView`, and `.background(color)` stays a fill.

A shape is filled with the theme's ink unless `.fill(color)` (or `.foregroundColor(color)`) says otherwise.
`.stroke(color, lineWidth)` outlines it instead, and with `.fill` too, both. A `Circle` stays as tall as it is wide;
`Capsule` is a pill, and an `Ellipse` fills its box. `.fillGradient(from, to, dir)` fills a shape with a gradient
along a `GradientDir` (`ToRight`, `ToBottom`, …, or `Radial` from its centre out), and an `Ellipse` or a `Path` as well.
`LinearGradient(from, to, dir)` and `RadialGradient(from, to)` are rectangles filled with one, as SwiftUI's gradients
are views. `.strokeGradient(from, to, dir, width)` draws an outline in one, on any of them.
`.via(color)`, up to six times, takes a gradient through more colours, evenly spaced, as SwiftUI's
`LinearGradient(colors: [a, b, c, d], …)`:

```ceesafe view
ZStack {
    LinearGradient(INDIGO_500, PINK_500, GradientDir.ToBottomRight).via(SKY_500);
    Ellipse().stroke(Color.white, 2.0).frame(120.0, 60.0);
}
    .frame(200.0, 100.0);
```

`.fillStops(stops, dir)` puts each colour where you say, as SwiftUI's `LinearGradient(stops: …)`, and takes up to 32 of
them; `.strokeStops(stops, dir, width)` does so for an outline. Two stops at one place make a hard edge:

```ceesafe view
let stops = [
    GradientStop { color: Color.hex(INDIGO_500), position: 0.0 },
    GradientStop { color: Color.hex(SKY_500), position: 0.2 },
    GradientStop { color: Color.hex(AMBER_500), position: 0.2 },
    GradientStop { color: Color.hex(PINK_500), position: 1.0 },
];
Capsule().fillStops(stops[..], GradientDir.ToRight).frame(200.0, 40.0);
```

`Path(data)` draws SVG path data ("M2 2 L22 12 L2 22 Z"), as SwiftUI's `Path` is a view. Its points are the view's
from its top left, unless `.viewBox(w, h)` stretches a `w` × `h` box of its units over it, as an SVG's viewBox does.
It takes `.fill` and `.stroke` as a shape does; a stroke's width is in its units.

```ceesafe view
Path("M2 2 L22 12 L2 22 Z").viewBox(24.0, 24.0).fill(Color.green).frame(24.0, 24.0);
```

`PathOf(bytes)` draws a path built with `PathBuilder`'s calls (see [Drawing](./drawing.md)), as SwiftUI's
`Path { p in p.move(to: …); p.addLine(to: …) }`, and takes the same modifiers:

```ceesafe
import ceeui;

@builder public fn arrowView(ui: borrow mut Ui) {
    var bytes = [0u8; 128];
    var p = PathBuilder.over(mut bytes[..]);
    p.moveTo(2.0, 2.0);
    p.lineTo(22.0, 12.0);
    p.lineTo(2.0, 22.0);
    p.close();
    PathOf(p.bytes()).viewBox(24.0, 24.0).stroke(SKY_500, 2.0).frame(24.0, 24.0);
}
```

`Image(handle)` draws image `handle` of the Raster (see [Drawing](./drawing.md#images)). The Ui does not know how large an
image is, so a CeeUI image always fills the room it is given, as a SwiftUI image with `.resizable()` does: `.frame`
sizes it and `.aspectRatio(w / h)` keeps its shape. `.resizable()` is there and changes nothing. A screen reader passes
over an image unless `.accessibilityLabel` names it.

```ceesafe view
Image(7).resizable().aspectRatio(16.0 / 9.0).accessibilityLabel("The harbour at dawn").frame(160.0, 90.0);
```

`SystemImage(name)` is SwiftUI's `Image(systemName:)`, by the SF Symbol's name. It is 16 points square in the text's
colour; `.symbolSize(points)` and `.foregroundColor(color)` change that. `.fontWeight(SymbolWeight.Bold)` draws its
line heavier or lighter, from `UltraLight` to `Black`. A filled symbol grows or shrinks at its edges by as much. The
lines cut out of it, as the mark's of `checkmark.circle.fill`, get thinner at a light weight, and keep their width at a
heavy one. `.imageScale(ImageScale.Large)` or `Small` sizes it beside its size.
`Label("Done", "checkmark")` is a symbol and a text in a row, SwiftUI's `Label(title, systemImage:)`, and a `Tab` takes the same names. CeeUI draws its own
symbols, not Apple's, in the same spirit. They are `checkmark`, `chevron.down`, `chevron.right`, `xmark`, `plus`,
`minus` and `circle.fill`, and the ones below. A name with `.right` or `.left` can be written with `.forward` or
`.backward`, and then turns around in a [right-to-left layout](#right-to-left-layouts).

`chevron.left`, `chevron.up`, `arrow.left`, `arrow.right`, `arrow.up`, `arrow.down`, `arrow.clockwise`,
`arrow.uturn.backward`, `arrow.uturn.forward`, `arrow.up.arrow.down`, `repeat`, `circle`, `square`, `square.fill`,
`star`, `star.fill`, `heart`, `heart.fill`, `checkmark.circle`, `checkmark.square`, `xmark.circle`, `plus.circle`,
`plus.square`, `minus.circle`, `info.circle`, `questionmark.circle`, `exclamationmark.triangle`, `trash`, `pencil`,
`square.and.pencil`, `square.and.arrow.up`, `magnifyingglass`, `gearshape`, `sun.max`, `moon`, `house`, `house.fill`,
`person`, `person.fill`, `person.crop.circle`, `bell`, `bell.fill`, `envelope`, `folder`, `folder.fill`, `doc`,
`doc.on.doc`, `calendar`, `clock`, `lock`, `lock.open`, `key`, `eye`, `eye.slash`, `ellipsis`, `line.3.horizontal`,
`line.3.horizontal.decrease`, `list.bullet`, `square.grid.2x2`, `slider.horizontal.3`, `sidebar.left`, `play`,
`play.fill`, `pause.fill`, `stop.fill`, `forward.fill`, `backward.fill`, `speaker.wave.2`, `speaker.slash`, `mic`,
`bookmark`, `bookmark.fill`, `tag`, `paperplane`, `cart`, `creditcard`, `briefcase`, `gift`, `photo`, `camera`,
`link`, `globe`, `cloud`, `bolt.fill`, `flag`, `mappin`, `location`, `phone`, `bubble.left`, `wifi`, `printer`,
`tray`, `archivebox`, `chart.bar`, `lightbulb`, `chevron.left.forwardslash.chevron.right`,
`rectangle.portrait.and.arrow.right`, `checkmark.circle.fill`, `xmark.circle.fill`, `plus.circle.fill`,
`minus.circle.fill`, `info.circle.fill`, `questionmark.circle.fill`, `exclamationmark.circle`,
`exclamationmark.circle.fill`, `exclamationmark.triangle.fill`, `checkmark.square.fill`, `plus.square.fill`,
`ellipsis.circle`, `ellipsis.circle.fill`, `arrow.up.circle`, `arrow.down.circle`, `arrow.left.circle`,
`arrow.right.circle`, `arrow.up.circle.fill`, `arrow.down.circle.fill`, `arrow.left.circle.fill`,
`arrow.right.circle.fill`, `chevron.down.circle`, `chevron.right.circle`, `chevron.up.chevron.down`,
`arrow.counterclockwise`, `arrow.triangle.2.circlepath`, `arrow.up.right`, `arrow.up.left.and.arrow.down.right`,
`arrow.left.arrow.right`, `square.and.arrow.down`, `shuffle`, `trash.fill`, `envelope.fill`, `envelope.open`,
`lock.fill`, `key.fill`, `doc.fill`, `doc.text`, `doc.badge.plus`, `folder.badge.plus`, `clipboard`, `paperclip`,
`tray.fill`, `gearshape.fill`, `sun.max.fill`, `sun.min`, `moon.fill`, `cloud.fill`, `cloud.rain`, `cloud.rain.fill`,
`cloud.bolt`, `cloud.bolt.fill`, `cloud.sun`, `cloud.sun.fill`, `snowflake`, `wind`, `drop`, `drop.fill`, `flame`,
`flame.fill`, `leaf`, `leaf.fill`, `bolt`, `bell.slash`, `bell.badge`, `bell.badge.fill`, `eye.fill`, `person.2`,
`person.2.fill`, `person.badge.plus`, `person.crop.circle.fill`, `hand.thumbsup`, `hand.thumbsup.fill`,
`face.smiling`, `star.leadinghalf.filled`, `heart.slash`, `crown`, `crown.fill`, `trophy`, `shield`, `shield.fill`,
`checkmark.shield`, `checkmark.shield.fill`, `checkmark.seal`, `checkmark.seal.fill`, `pause`, `stop`, `play.circle`,
`play.circle.fill`, `pause.circle`, `pause.circle.fill`, `record.circle`, `forward.end.fill`, `backward.end.fill`,
`speaker.fill`, `speaker.wave.2.fill`, `speaker.slash.fill`, `mic.fill`, `mic.slash`, `music.note`, `headphones`,
`video`, `video.fill`, `camera.fill`, `photo.on.rectangle`, `viewfinder`, `qrcode`, `barcode`, `bookmark.slash`,
`tag.fill`, `flag.fill`, `paperplane.fill`, `location.fill`, `mappin.and.ellipse`, `map`, `phone.fill`,
`bubble.left.fill`, `bubble.right`, `bubble.left.and.bubble.right`, `cart.fill`, `bag`, `creditcard.fill`,
`briefcase.fill`, `gift.fill`, `clock.fill`, `timer`, `stopwatch`, `alarm`, `hourglass`, `power`, `battery.100`,
`battery.25`, `desktopcomputer`, `laptopcomputer`, `iphone`, `ipad`, `applewatch`, `tv`, `keyboard`, `cpu`,
`server.rack`, `externaldrive`, `antenna.radiowaves.left.and.right`, `terminal`, `curlybraces`, `number`, `at`,
`percent`, `dollarsign.circle`, `textformat`, `bold`, `italic`, `underline`, `strikethrough`, `text.alignleft`,
`text.aligncenter`, `text.alignright`, `list.number`, `checklist`, `scissors`, `paintbrush`, `wrench`, `hammer`,
`book`, `book.fill`, `graduationcap`, `building.2`, `car`, `airplane`, `bed.double`, `fork.knife`, `cup.and.saucer`,
`gamecontroller`, `ticket`, `circle.lefthalf.filled`, `square.grid.3x3`, `circle.grid.3x3.fill`, `square.stack`,
`square.on.square`, `rectangle`, `triangle`, `triangle.fill`, `diamond`, `hexagon`, `lightbulb.fill`, `chart.pie`,
`chart.bar.fill`, `chart.line.uptrend.xyaxis`, `arrow.down.left`, `arrow.down.right`, `arrow.up.left`,
`arrow.down.right.and.arrow.up.left`, `arrow.down.to.line`, `arrow.up.to.line`, `arrow.left.and.right`,
`arrow.up.and.down`, `arrow.up.and.down.and.arrow.left.and.right`, `arrow.triangle.branch`, `arrow.triangle.merge`,
`arrow.turn.down.right`, `arrow.uturn.left`, `arrow.uturn.right`, `gobackward`, `goforward`, `gobackward.10`,
`goforward.10`, `backward`, `forward`, `bag.badge.plus`, `bag.fill`, `banknote`, `banknote.fill`, `basket`,
`basket.fill`, `bell.and.waves.left.and.right`, `bell.circle`, `bolt.circle`, `bolt.slash`, `bookmark.circle`,
`building`, `building.2.fill`, `building.columns`, `calendar.badge.plus`, `calendar.badge.clock`, `calendar.circle`,
`cart.badge.plus`, `cart.badge.minus`, `chart.bar.xaxis`, `chart.line.downtrend.xyaxis`, `chart.xyaxis.line`,
`chart.pie.fill`, `chevron.compact.down`, `chevron.left.2`, `chevron.right.2`, `chevron.left.circle`,
`chevron.up.circle`, `circle.dashed`, `clock.arrow.circlepath`, `clock.badge.checkmark`,
`clock.badge.exclamationmark`, `command`, `control`, `option`, `shift`, `escape`, `crop`, `cube`, `cube.fill`,
`delete.left`, `display`, `doc.plaintext`, `doc.richtext`, `doc.text.fill`, `doc.text.magnifyingglass`, `doc.zipper`,
`doc.badge.gearshape`, `folder.badge.gearshape`, `folder.badge.minus`, `externaldrive.badge.plus`,
`externaldrive.fill`, `dollarsign`, `dollarsign.circle.fill`, `eurosign.circle`, `ellipsis.bubble`, `envelope.badge`,
`envelope.badge.fill`, `equal`, `eraser`, `exclamationmark`, `questionmark`, `exclamationmark.lock`,
`exclamationmark.octagon`, `exclamationmark.shield`, `xmark.octagon`, `xmark.octagon.fill`, `xmark.square`,
`xmark.square.fill`, `minus.square`, `plus.app`, `questionmark.app`, `eyedropper`, `faceid`, `touchid`, `film`,
`function`, `gear`, `gearshape.2`, `hand.raised`, `hand.raised.fill`, `hand.thumbsdown`, `hand.thumbsdown.fill`,
`heart.circle`, `house.circle`, `location.circle`, `pencil.circle`, `magnifyingglass.circle`, `star.circle`,
`star.circle.fill`, `mic.circle.fill`, `highlighter`, `increase.indent`, `decrease.indent`, `lightbulb.slash`,
`star.slash`, `location.slash`, `lock.slash`, `pencil.slash`, `wifi.slash`, `video.slash`, `video.slash.fill`,
`mic.slash.fill`, `wifi.exclamationmark`, `link.badge.plus`, `list.bullet.indent`, `list.bullet.rectangle`,
`list.dash`, `list.star`, `lock.open.fill`, `lock.rotation`, `lock.shield`, `lock.shield.fill`, `map.fill`,
`megaphone`, `minus.magnifyingglass`, `plus.magnifyingglass`, `moon.stars`, `moon.stars.fill`, `network`, `newspaper`,
`note.text`, `paintpalette`, `person.3`, `person.3.fill`, `person.badge.minus`, `person.crop.circle.badge.plus`,
`person.crop.square`, `person.fill.checkmark`, `person.fill.xmark`, `person.text.rectangle`, `personalhotspot`,
`phone.arrow.down.left`, `phone.arrow.up.right`, `phone.badge.plus`, `phone.down`, `phone.down.fill`, `pin`,
`pin.fill`, `pin.slash`, `printer.fill`, `puzzlepiece`, `puzzlepiece.fill`, `quote.opening`, `quote.closing`,
`receipt`, `rectangle.expand.vertical`, `rectangle.grid.1x2`, `rectangle.split.2x1`, `rectangle.split.3x1`,
`rectangle.stack`, `square.stack.fill`, `square.fill.on.square`, `square.split.2x2`, `square.dashed`, `repeat.1`,
`return`, `rotate.left`, `rotate.right`, `ruler`, `scanner`, `shippingbox`, `shippingbox.fill`, `sidebar.right`,
`signature`, `slider.vertical.3`, `sparkles`, `wand.and.stars`, `speaker.wave.1`, `speaker.wave.3`, `storefront`,
`sum`, `plusminus`, `multiply`, `switch.2`, `tablecells`, `text.badge.plus`, `text.justify`, `text.magnifyingglass`,
`text.quote`, `text.book.closed`, `textformat.size`, `textformat.abc`, `tray.and.arrow.down`, `tray.and.arrow.up`,
`tray.full`, `tray.2`, `truck.box`, `truck.box.fill`, `video.badge.plus`, `wallet.pass`, `waveform`,
`waveform.path.ecg`, `wrench.and.screwdriver`, `wrench.and.screwdriver.fill`, `airplane.departure`, `airplayaudio`,
`ant`, `antenna.radiowaves.left.and.right.slash`, `archivebox.fill`, `balloon`, `bandage`, `battery.0`, `battery.50`,
`battery.75`, `battery.100.bolt`, `bed.double.fill`, `bicycle`, `bird`, `birthday.cake`, `bold.italic.underline`,
`bolt.heart`, `bolt.horizontal`, `books.vertical`, `box.truck`, `brain`, `brain.head.profile`, `bubble.right.fill`,
`bubble.left.and.bubble.right.fill`, `bus`, `cable.connector`, `camera.filters`, `capslock`, `car.fill`,
`character.cursor.ibeam`, `chart.dots.scatter`, `checkmark.circle.badge.xmark`, `circle.dotted`, `circle.grid.2x2`,
`cloud.drizzle`, `cloud.fog`, `cloud.heavyrain`, `cloud.snow`, `creditcard.and.123`, `cross`, `cross.fill`,
`cross.case`, `deskclock`, `dice`, `die.face.5`, `display.2`, `divide`, `dock.rectangle`, `menubar.rectangle`,
`macwindow`, `door.left.hand.closed`, `door.left.hand.open`, `dot.radiowaves.left.and.right`, `dumbbell`, `ferry`,
`figure.walk`, `figure.run`, `fish`, `flag.checkered`, `fuelpump`, `gamecontroller.fill`, `gauge`,
`gauge.with.needle`, `speedometer`, `greaterthan`, `lessthan`, `guitars`, `hammer.fill`, `hand.tap`, `hare`,
`heart.text.square`, `hourglass.bottomhalf.filled`, `humidity`, `internaldrive`, `key.horizontal`, `ladybug`,
`lamp.desk`, `largecircle.fill.circle`, `smallcircle.filled.circle`, `lasso`, `location.north.fill`, `lungs`,
`macbook`, `macbook.and.iphone`, `magazine`, `medal`, `rosette`, `memorychip`, `music.note.list`, `opticaldisc`,
`paintbrush.pointed`, `paragraphsign`, `party.popper`, `pawprint`, `pawprint.fill`, `pc`, `pencil.tip`, `pills`,
`play.rectangle`, `play.rectangle.fill`, `playpause`, `playpause.fill`, `powerplug`, `questionmark.folder`, `radio`,
`screwdriver`, `sdcard`, `simcard`, `sofa`, `sportscourt`, `staroflife`, `stethoscope`, `studentdesk`, `sun.haze`,
`sunrise`, `sunset`, `takeoutbag.and.cup.and.straw`, `theatermasks`, `thermometer`, `thermometer.medium`, `tornado`,
`tortoise`, `tram`, `tree`, `tv.fill`, `umbrella`, `umbrella.fill`, `washer`, `wineglass`

These are in a circle or a square, have a slash through them, or are plain shapes:

`0.circle`, `0.circle.fill`, `0.square`, `0.square.fill`, `1.circle`, `1.circle.fill`, `1.square`, `1.square.fill`,
`2.circle`, `2.circle.fill`, `2.square`, `2.square.fill`, `3.circle`, `3.circle.fill`, `3.square`, `3.square.fill`,
`4.circle`, `4.circle.fill`, `4.square`, `4.square.fill`, `5.circle`, `5.circle.fill`, `5.square`, `5.square.fill`,
`6.circle`, `6.circle.fill`, `6.square`, `6.square.fill`, `7.circle`, `7.circle.fill`, `7.square`, `7.square.fill`,
`8.circle`, `8.circle.fill`, `8.square`, `8.square.fill`, `9.circle`, `9.circle.fill`, `9.square`, `9.square.fill`,
`arrow.up.square`, `arrow.up.square.fill`, `chevron.up.circle.fill`, `chevron.up.square`, `chevron.up.square.fill`,
`arrow.right.square`, `arrow.right.square.fill`, `chevron.right.circle.fill`, `chevron.right.square`,
`chevron.right.square.fill`, `arrow.down.square`, `arrow.down.square.fill`, `chevron.down.circle.fill`,
`chevron.down.square`, `chevron.down.square.fill`, `arrow.left.square`, `arrow.left.square.fill`,
`chevron.left.circle.fill`, `chevron.left.square`, `chevron.left.square.fill`, `arrow.up.right.circle`,
`arrow.up.right.circle.fill`, `arrow.up.right.square`, `arrow.up.right.square.fill`, `arrow.down.right.circle`,
`arrow.down.right.circle.fill`, `arrow.down.right.square`, `arrow.down.right.square.fill`, `arrow.down.left.circle`,
`arrow.down.left.circle.fill`, `arrow.down.left.square`, `arrow.down.left.square.fill`, `arrow.up.left.circle`,
`arrow.up.left.circle.fill`, `arrow.up.left.square`, `arrow.up.left.square.fill`, `archivebox.circle`,
`archivebox.circle.fill`, `backward.circle`, `backward.circle.fill`, `bag.circle`, `bag.circle.fill`,
`bell.circle.fill`, `bolt.circle.fill`, `book.circle`, `book.circle.fill`, `bookmark.circle.fill`,
`bubble.left.circle`, `bubble.left.circle.fill`, `camera.circle`, `camera.circle.fill`, `car.circle`,
`car.circle.fill`, `cart.circle`, `cart.circle.fill`, `cloud.circle`, `cloud.circle.fill`, `creditcard.circle`,
`creditcard.circle.fill`, `doc.circle`, `doc.circle.fill`, `drop.circle`, `drop.circle.fill`, `envelope.circle`,
`envelope.circle.fill`, `eye.circle`, `eye.circle.fill`, `flag.circle`, `flag.circle.fill`, `flame.circle`,
`flame.circle.fill`, `folder.circle`, `folder.circle.fill`, `forward.circle`, `forward.circle.fill`,
`gamecontroller.circle`, `gamecontroller.circle.fill`, `gearshape.circle`, `gearshape.circle.fill`, `gift.circle`,
`gift.circle.fill`, `hammer.circle`, `hammer.circle.fill`, `hand.raised.circle`, `hand.raised.circle.fill`,
`hand.thumbsdown.circle`, `hand.thumbsdown.circle.fill`, `hand.thumbsup.circle`, `hand.thumbsup.circle.fill`,
`heart.circle.fill`, `house.circle.fill`, `leaf.circle`, `leaf.circle.fill`, `lightbulb.circle`,
`lightbulb.circle.fill`, `location.circle.fill`, `lock.circle`, `lock.circle.fill`, `map.circle`, `map.circle.fill`,
`mic.circle`, `paperplane.circle`, `paperplane.circle.fill`, `pawprint.circle`, `pawprint.circle.fill`,
`person.circle`, `person.circle.fill`, `phone.circle`, `phone.circle.fill`, `pin.circle`, `pin.circle.fill`,
`stop.circle`, `stop.circle.fill`, `tag.circle`, `tag.circle.fill`, `trash.circle`, `trash.circle.fill`,
`tray.circle`, `tray.circle.fill`, `tv.circle`, `tv.circle.fill`, `video.circle`, `video.circle.fill`,
`arrow.clockwise.circle`, `arrow.counterclockwise.circle`, `arrow.left.arrow.right.circle`,
`arrow.triangle.2.circlepath.circle`, `arrow.up.arrow.down.circle`, `arrow.uturn.backward.circle`,
`arrow.uturn.forward.circle`, `line.3.horizontal.circle`, `line.3.horizontal.decrease.circle`, `number.circle`,
`power.circle`, `line.3.horizontal.circle.fill`, `line.3.horizontal.decrease.circle.fill`, `calendar.circle.fill`,
`magnifyingglass.circle.fill`, `pencil.circle.fill`, `power.circle.fill`, `record.circle.fill`,
`exclamationmark.square`, `exclamationmark.square.fill`, `info.square`, `info.square.fill`, `questionmark.square`,
`questionmark.square.fill`, `play.square`, `play.square.fill`, `heart.square`, `heart.square.fill`, `star.square`,
`star.square.fill`, `minus.square.fill`, `dollarsign.square`, `dollarsign.square.fill`,
`exclamationmark.octagon.fill`, `exclamationmark.shield.fill`, `bell.slash.fill`, `bolt.slash.fill`,
`bookmark.slash.fill`, `eye.slash.fill`, `flag.slash`, `flag.slash.fill`, `heart.slash.fill`, `lightbulb.slash.fill`,
`location.slash.fill`, `lock.slash.fill`, `person.slash`, `person.slash.fill`, `pin.slash.fill`, `star.slash.fill`,
`tag.slash`, `tag.slash.fill`, `trash.slash`, `trash.slash.fill`, `app`, `app.fill`, `capsule`, `capsule.fill`,
`diamond.fill`, `hexagon.fill`, `octagon`, `octagon.fill`, `oval`, `oval.fill`, `pentagon`, `pentagon.fill`,
`rectangle.fill`, `seal`, `seal.fill`

`systemIcon(name)` is 0 for a name not among them, and `symbolNameAt(k)` lists them. Each is drawn by the renderer
from its path, so a page of them takes none of the frame's text buffer.

`.symbolRenderingMode(SymbolRenderingMode.Multicolor)`, on a `SystemImage` or a `Label`, draws a symbol in its own
colours, as SwiftUI's `.multicolor` does: a green disc with a white check, a bell with a red dot. The bell itself keeps
`.foregroundColor`'s colour:

```ceesafe view
HStack {
    SystemImage("bell.badge").symbolSize(24.0).symbolRenderingMode(SymbolRenderingMode.Multicolor);
    Label("Saved", "checkmark.circle.fill").symbolRenderingMode(SymbolRenderingMode.Multicolor);
}
```

The others are in one colour either way. These have their own:

`checkmark.circle.fill`, `xmark.circle.fill`, `plus.circle.fill`, `minus.circle.fill`, `info.circle.fill`,
`questionmark.circle.fill`, `exclamationmark.circle.fill`, `exclamationmark.triangle.fill`, `checkmark.shield.fill`,
`checkmark.seal.fill`, `heart.fill`, `star.fill`, `sun.max.fill`, `sun.max`, `cloud.fill`, `cloud.rain.fill`,
`cloud.bolt.fill`, `cloud.sun.fill`, `drop.fill`, `flame.fill`, `leaf.fill`, `bolt.fill`, `bell.badge`,
`bell.badge.fill`, `folder.badge.plus`, `doc.badge.plus`, `person.badge.plus`, `crown.fill`, `flag.fill`, `gift.fill`,
`lightbulb.fill`, `battery.25`, `battery.100`, `phone.fill`, `record.circle`

Two more modes draw a symbol by its parts. `SymbolRenderingMode.Hierarchical` keeps one colour, the secondary parts
half as strong as the primary ones and the tertiary ones a quarter. `.foregroundColors(first, second)` gives the parts
colours of your own, with a `third` if you like, as SwiftUI's palette does. A `Label` takes both, its text in the first
colour:

```ceesafe view
HStack {
    SystemImage("wifi").symbolSize(24.0).symbolRenderingMode(SymbolRenderingMode.Hierarchical);
    SystemImage("person.crop.circle.fill").symbolSize(24.0).foregroundColors(WHITE, INDIGO_500);
}
```

These have parts, and the others are in the first colour:

`checkmark.circle`, `checkmark.square`, `xmark.circle`, `plus.circle`, `plus.square`, `minus.circle`, `info.circle`,
`questionmark.circle`, `exclamationmark.triangle`, `square.and.pencil`, `square.and.arrow.up`, `sun.max`,
`person.crop.circle`, `doc.on.doc`, `clock`, `lock`, `lock.open`, `eye.slash`, `list.bullet`, `speaker.wave.2`,
`speaker.slash`, `globe`, `wifi`, `rectangle.portrait.and.arrow.right`, `checkmark.circle.fill`, `xmark.circle.fill`,
`plus.circle.fill`, `minus.circle.fill`, `info.circle.fill`, `questionmark.circle.fill`, `exclamationmark.circle`,
`exclamationmark.circle.fill`, `exclamationmark.triangle.fill`, `checkmark.square.fill`, `plus.square.fill`,
`ellipsis.circle`, `ellipsis.circle.fill`, `arrow.up.circle`, `arrow.down.circle`, `arrow.left.circle`,
`arrow.right.circle`, `arrow.up.circle.fill`, `arrow.down.circle.fill`, `arrow.left.circle.fill`,
`arrow.right.circle.fill`, `chevron.down.circle`, `chevron.right.circle`, `square.and.arrow.down`, `doc.badge.plus`,
`folder.badge.plus`, `sun.max.fill`, `sun.min`, `cloud.rain`, `cloud.rain.fill`, `cloud.bolt`, `cloud.bolt.fill`,
`cloud.sun`, `cloud.sun.fill`, `flame.fill`, `bell.slash`, `bell.badge`, `bell.badge.fill`, `person.2`,
`person.2.fill`, `person.badge.plus`, `person.crop.circle.fill`, `face.smiling`, `heart.slash`, `checkmark.shield`,
`checkmark.shield.fill`, `checkmark.seal`, `checkmark.seal.fill`, `play.circle`, `play.circle.fill`, `pause.circle`,
`pause.circle.fill`, `record.circle`, `speaker.wave.2.fill`, `speaker.slash.fill`, `mic.slash`, `photo.on.rectangle`,
`bookmark.slash`, `flag.fill`, `mappin.and.ellipse`, `bubble.left.and.bubble.right`, `gift.fill`, `clock.fill`,
`battery.100`, `battery.25`, `antenna.radiowaves.left.and.right`, `dollarsign.circle`, `list.number`, `checklist`,
`square.stack`, `square.on.square`, `lightbulb.fill`, `chart.line.uptrend.xyaxis`

### Colours by name

`Color.red`, `Color.orange`, `Color.yellow`, `Color.green`, `Color.mint`, `Color.teal`, `Color.cyan`, `Color.blue`,
`Color.indigo`, `Color.purple`, `Color.pink`, `Color.brown`, `Color.gray`, `Color.black`, `Color.white` and
`Color.clear` are Apple's system colours, as `u32` values, so every modifier that takes a colour takes them:
`.foregroundColor(Color.red)`. They are the light screen's colours, the same in both themes.

`Color.primary`, `Color.secondary` and `Color.accentColor`, and `Color.page`, `Color.surface`, `Color.field`,
`Color.separator` and `Color.danger`, say what a colour is for, and follow the theme:

```ceesafe view
VStack {
    Text("Ada Lovelace").foregroundColor(Color.primary);
    Text("Last seen today").foregroundColor(Color.secondary);
}
    .padding(16.0)
    .background(Color.surface)
    .border(Color.separator, 1.0);
```

An app gives them its own values once: see [Colours by what they are for](./styles.md#colours-by-what-they-are-for).

## Lists and forms

```ceesafe
import ceeui;

const PEOPLE: [StringView; 3] = ["Ada", "Grace", "Linus"];

public struct Prefs {
    public notify: bool;
    public name: FieldText;
    public signedOut: bool;
}

@builder public fn prefsView(ui: borrow mut Ui, app: borrow mut Prefs) {
    Form {
        Toggle("Notifications", mut app.notify);
        Section("Account") {
            TextField("Name", mut app.name);
            Button("Sign out") { app.signedOut = true; }.role(ButtonRole.Destructive);
        }
            .footer("Signing out keeps your settings.");
        Section("People") {
            for (person in PEOPLE) {
                Text(person);
            }
        }
    }
}
```

`List { … }` fills its parent and scrolls, on a grouped ground. Every view its block draws is a row: a `Text`, a
control, an `HStack`, one for each turn of a `for`. Rows go in a rounded card, with a line between each two. A
`Section(header) { … }` has a card of its own under its header (`""` for none), and `.footer(text)` writes a note
under it. Rows outside any Section go in a card of their own, so a Form can start with a few rows before its first
Section, as SwiftUI's do.

`Form { … }` is a List for settings. A Toggle's switch, a Stepper's value and a menu Picker's choice sit at the end
of their row, after the title. In a List or a Form, a Button is a row in the accent colour, red with
`.role(ButtonRole.Destructive)`, and a `NavigationLink` is a row with a chevron.

`.listStyle(ListStyle.Plain)` draws the rows edge to edge, with no cards, no ground and no room around them.
`ListStyle.InsetGrouped` is the default.

A struct of your own named `List`, `Form` or `Section` hides the view of that name. Rename the struct.

### Lazy stacks and grids

A `LazyVStack` draws only the rows in the window, so a list of thousands costs what a screenful does. A block takes
no parameter, so the block asks the stack which rows to draw. Its rows may be of any height, one view to each: the
stack measures the rows it draws, margins and all, and keeps their sizes, thousands of them. A row it has not drawn yet
below those it draws is taken to be as tall as those it measured; one above them, skipped over, `size` points, so that
where it is does not move as it learns. SwiftUI's lazy stacks guess in the same way, and their scroll bar moves as they
learn. The nearer `size` is to its rows, the less the stack moves them:

```ceesafe
import ceeui;

public struct Mail {
    public subjects: Vector<String>;
}

@builder public fn inboxView(ui: borrow mut Ui, app: borrow mut Mail) {
    ScrollView {
        LazyVStack(app.subjects.length, 44.0) {
            for (k in ui.lazyFirst()..ui.lazyEnd()) {
                Text(app.subjects[k].view()).frame(300.0, 44.0);
            }
        }
    }
}
```

An app that knows how tall its rows are can say so with `.rowSize`, which SwiftUI does not have. Every row is then in
its exact place before it is drawn, so the scroll bar is right and a scroll to a row far away lands on it. The stack
asks for every row in each frame (100,000 of them take about a quarter of a millisecond), so look the size up:

```ceesafe
import ceeui;

public struct Chat {
    public messages: Vector<String>;
    public heights: Vector<f32>;
}

@builder public fn chatView(ui: borrow mut Ui, app: borrow Chat) {
    ScrollView {
        LazyVStack(app.messages.length, 44.0) {
            for (k in ui.lazyFirst()..ui.lazyEnd()) {
                Text(app.messages[k].view()).frame(300.0, app.heights[k]);
            }
        }
            .rowSize((k) => app.heights[k]);
    }
}
```

`LazyHStack(count, size) { … }` does the same along a row. `LazyVGrid(count, columns, size) { … }` puts the items its
block draws in its columns, row by row, and draws only the rows in view. Each row is as tall as its tallest item, and
`size` is a guess for the rows not drawn yet, as a stack's is; `.rowSize` tells the height of a row of items. A
shorter item is in the middle of its row; after `GridColumns.flexible(4).top()` it is at the top, and after
`.bottom()` at the bottom. Its columns are SwiftUI's `GridItem`s: `GridColumns.flexible(4)` is four equal columns
sharing its width, `GridColumns.fixed(3, 100.0)` three columns 100 points wide, and `GridColumns.adaptive(80.0)` as
many columns at least 80 points wide as fit, sharing the width, so a narrower window has fewer:

```ceesafe
import ceeui;

@builder public fn photosView(ui: borrow mut Ui, count: usize) {
    ScrollView {
        LazyVGrid(count, GridColumns.adaptive(80.0), 80.0) {
            for (_ in ui.lazyFirst()..ui.lazyEnd()) {
                Rectangle().fill(SLATE_200).frame(80.0, 80.0);
            }
        }
            .spacing(4.0);
    }
}
```

`GridColumns.of(items)` mixes them, a GridItem for each column, eight at most. The fixed ones have their width, and the
others share what is left: `GridItem.flexible()` is one column, which `GridItem.flexible(50.0, 120.0)` holds to at least
50 and at most 120 points, and `GridItem.adaptive(80.0)` as many columns as fit in its share. An
item is as wide as its column, unless its GridItem has an `.alignment(…)`: then it keeps its own width, and stands
there in its cell, across and down:

```ceesafe
import ceeui;

@builder public fn filesView(ui: borrow mut Ui, count: usize) {
    let size = GridItem.fixed(80.0).alignment(Alignment.Trailing);
    let items = [GridItem.fixed(40.0), GridItem.flexible(), size];
    ScrollView {
        LazyVGrid(count * 3, GridColumns.of(items[..]), 28.0) {
            for (k in ui.lazyFirst()..ui.lazyEnd()) {
                Text(if (k % 3 == 0) "·" else if (k % 3 == 1) "Name" else "Size");
            }
        }
            .spacing(8.0);
    }
}
```

`Grid { GridRow { … } … }` lines its rows' cells up in columns. Each cell is as wide as the widest cell in its column,
and starts at the column's leading edge. `.horizontalSpacing(v)` and `.verticalSpacing(v)` set the space between
columns and between rows. A view between the rows that is not a `GridRow`, such as a `Divider`, takes the whole row:

```ceesafe
import ceeui;

@builder public fn totalsView(ui: borrow mut Ui) {
    Grid {
        GridRow {
            Text("Item");
            Text("Price");
        }
        Divider();
        GridRow {
            Text("Coffee beans");
            Text("12.50");
        }
    }
        .horizontalSpacing(16.0);
}
```

### Selection

```ceesafe
import ceeui;

const CITIES: [StringView; 3] = ["Lisbon", "Oslo", "Kyoto"];

@builder public fn citiesView(ui: borrow mut Ui) {
    HStack {
        List {
            for (k in 0..CITIES.length) {
                Text(CITIES[k]).tag(truncate<u32>(k));
            }
        }
            .id("cities")
            .width(200.0);
        match (ui.selectedTag("cities")) {
            Some(k) => { Text(CITIES[k as usize]).title2(); }
            null => { Text("Choose a city").foregroundColor(SLATE_400); }
        }
    }
        .maxHeight();
}
```

A row with `.tag(value)` is one a click selects. The selected row is drawn on the accent colour, with white text.
After a click the List has the focus: Up and Down move the selection, and Tab reaches the List as one stop. The Ui
keeps each List's selection by its id: `ui.selectedTag(name)` is the selected row's tag, null when none is selected,
and `ui.selectTag(name, tag)` selects one from code, or none for null.

```ceesafe
import ceeui;

public struct Mail {
    public subjects: Vector<String>;
}

@builder public fn mailView(ui: borrow mut Ui, app: borrow mut Mail) {
    let chosen = ui.selectedTagCount("mail");
    VStack {
        FormatText($"{chosen} chosen");
        List {
            for (k in 0..app.subjects.length) {
                Text(app.subjects[k].view()).tag(truncate<u32>(k));
            }
        }
            .id("mail")
            .multipleSelection();
    }
}
```

With `.multipleSelection()`, a click chooses a row or unchooses it, as in SwiftUI's edit mode, and a Shift-click
chooses the rows from the one chosen last to it. With the List
focused, Up and Down choose the row before or after alone, Shift with them adds it, and Command-A (Control-A off
macOS) chooses every row. `ui.isTagSelected(name, tag)` says whether a row is chosen, `ui.selectedTagCount(name)`
how many are, and `ui.selectedTagAt(name, i)` gives each in the order they were chosen. `ui.setTagSelected(name, tag,
chosen)` and `ui.clearSelection(name)` change them from code.

### A tree

`OutlineGroup` shows items under their parents: the accounts of a chart, the folders of a disk, the parts of a menu. The
items stay the app's own, in the order of an open tree: each after its parent. A type says how to read them.

```ceesafe
import ceeui;

public struct Folder {
    public name: String;
    /// 0 at the top, and 1 more than its parent's.
    public depth: usize;
}

public struct Folders {
    public all: Vector<Folder>;
}

impl OutlineItems for Folders {
    fn count(borrow this) -> usize => this.all.length;
    fn depth(borrow this, index: usize) -> usize => this.all[index].depth;
    fn text(borrow this, index: usize) -> StringView => this.all[index].name.view();
    fn symbol(borrow this, index: usize) -> StringView => if (this.all[index].depth == 0) "externaldrive" else "folder";
}

public struct Disk {
    public folders: Folders;
    public open: Vector<bool>;
    public chosen: usize?;
    public shown: usize?;
}

@builder public fn diskView(ui: borrow mut Ui, app: borrow mut Disk) {
    OutlineGroup("Folders", mut app.chosen, app.folders)
        .expansion(mut app.open[..])
        .primaryAction((item) => { app.shown = Some(item); })
        .id("folders")
        .width(260.0);
}
```

`chosen` is the index of the chosen item. `open` has a `bool` for each item, by its index, true for one whose children are
shown. Without `.expansion` all items are shown, and there are no arrows. It fills its parent and scrolls, and draws only
the rows in view.

| Modifier of an `OutlineGroup` | What it does |
|---|---|
| `expansion(mut open[..])` | Items can be opened and closed |
| `onChoose { … }` | Runs the block when the user chose another item |
| `primaryAction((item) => { … })` | Runs the block on a double click or Enter, with the item's index |
| `actsOnClick()` | One click does what a double click does, as in a menu at the side |
| `selectionHidden()` | The chosen row is not drawn as one after a click. It is while the arrow keys move it |
| `rowHeight(v)` | The height of a row, 30 points unless this says |
| `emptyText(text)` | What it says when there are no items |

| Key | What it does |
|---|---|
| Up, Down, Page Up, Page Down, Home, End | Chooses another row |
| Right | Opens the item, and from an open one goes to its first child |
| Left | Closes the item, and from a closed one goes to its parent |
| Enter | The `primaryAction`; without one, opens or closes the item |

- From right to left, Right and Left change places.
- `code`, `symbol`, `isBold` and `isDimmed` of `OutlineItems` give a row a number, a symbol, bold type and grey type. A row
  draws nothing else.
- An item for which `isDisabled` is true is grey, and the user cannot choose, open or close it. The keys pass over it.
- Closing an item that hides the chosen one chooses the closed one.
- An item that the app chooses can be out of view, or hidden. `ui.revealSelection("folders")` opens its parents and scrolls
  to it.
- When the app sorts its items, or adds or removes one, it changes `chosen` and `open` too.
- A press of the other mouse button chooses the row, so `.contextMenu { … }` on the tree is about the chosen item. The tree
  holds `app.chosen`, so its menu's block cannot read it: write `let at = app.chosen;` before the tree, and use `at`.
- A screen reader hears a list, and that a row is open. It does not hear how deep a row is.

### A title that opens

```ceesafe
import ceeui;

public struct Options {
    public advanced: bool;
    public verbose: bool;
}

@builder public fn optionsView(ui: borrow mut Ui, app: borrow mut Options) {
    DisclosureGroup("Advanced", mut app.advanced) {
        Toggle("Write a log", mut app.verbose);
    }
}
```

The block is drawn only while `advanced` is true. A click on the title, Enter and Space change it, and Right and Left open
and close it.

### Views that a drag resizes

From 0.13.0, `HSplitView` puts views beside each other with a line between each two, and a drag of a line gives one view
what it takes from the other: a list of files beside a text. `VSplitView` does it for views under each other. The app keeps
the sizes, so it can save them.

```ceesafe
import ceeui;

public struct Window {
    /// The widths of the files, the text and the outline.
    public across: [f32; 3];
    /// The heights of the text and what is under it.
    public down: [f32; 2];
}

/// The text and the output take what the others leave.
public fn windowOf() -> Window => Window { across: [180.0, 0.0, 160.0], down: [0.0, 120.0] };

@builder public fn windowView(ui: borrow mut Ui, app: borrow mut Window) {
    HSplitView(mut app.across[..]) {
        VStack { Text("Files"); }.minWidth(120.0).maxWidth(400.0);
        VSplitView(mut app.down[..]) {
            VStack { Text("Text"); }.minHeight(100.0);
            VStack { Text("Output"); }.minHeight(60.0);
        }.minWidth(200.0);
        VStack { Text("Outline"); }.minWidth(100.0);
    }
}
```

- A size is in points. The first view whose size is 0 takes what the others leave, and grows with the window. When none
  is 0, the last view does. Once it has its greatest size, the others grow, the last first.
- A drag stops at a view's `.minWidth(v)` and `.maxWidth(v)`, in a `VSplitView` at its `.minHeight(v)` and `.maxHeight(v)`.
  A view without a least size has 48 points.
- A line moves only the two views beside it. A drag does not push the views past them.
- When the window is too small for the sizes, the views are shown smaller, the last first, and none below its least size.
  `sizes` stay as they are, so the views come back when the window grows.
- A split view takes the room it is given. Each view cuts off what does not fit in it.
- Each view is a stack, a control or another split view: put a `Text` in a `VStack`. The sizes are for the first 8
  views. More of them get no line.
- To hide a view, leave it out with an `if`. The sizes go by the order of the views that are there, so hide the last one, or
  change `sizes` with it.
- The pointer can hold a line 3 points to each side of it. A screen reader hears a slider named "Divider" and moves it 16
  points at a time. The arrow keys do not move it.

### A table that is edited

`EditableTable` shows rows of cells under titles, and the user edits them as in a spreadsheet: the lines of an invoice, a
voucher or a price list. The rows stay the app's own. A type says how a cell is read and changed.

```ceesafe
import ceeui;

public struct Line {
    public details: String;
    public account: usize?;
    /// In hundredths.
    public amount: i64;
}

public struct Accounts {
    public names: Vector<String>;
}

impl PickerItems for Accounts {
    fn count(borrow this) -> usize => this.names.length;
    fn text(borrow this, index: usize) -> StringView => this.names[index].view();
}

public struct Lines {
    public all: Vector<Line>;
    public accounts: Accounts;
}

impl EditableCells for Lines {
    fn rows(borrow this) -> usize => this.all.length;

    fn value(borrow this, row: usize, column: usize) -> CellValue => match (column) {
        0 => match (this.all[row].account) { Some(i) => CellValue.Item(i), null => CellValue.Empty },
        1 => CellValue.Text(this.all[row].details.view()),
        _ => CellValue.Number(this.all[row].amount),
    };

    fn change(borrow mut this, row: usize, column: usize, value: CellValue) -> bool {
        match (value) {
            CellValue.Item(i) => { this.all[row].account = Some(i); }
            CellValue.Text(t) => {
                this.all[row].details.clear();
                this.all[row].details.append(t)!;
            }
            CellValue.Number(n) => {
                if (n < 0) {
                    return false;
                }
                this.all[row].amount = n;
            }
            _ => {
                if (column != 0) {
                    return false;
                }
                this.all[row].account = null;
            }
        }
        return true;
    }

    fn choices(borrow this, row: usize, column: usize) -> (borrow dyn PickerItems)? => Some(borrow this.accounts);

    fn addRow(borrow mut this) -> bool {
        this.all.push(Line { details: String.create(), account: null, amount: 0 })!;
        return true;
    }
}

public struct Voucher {
    public lines: Lines;
    public at: CellPlace;
    public wrong: bool;
}

@builder public fn voucherView(ui: borrow mut Ui, app: borrow mut Voucher) {
    let columns = [
        EditableColumn.choice("Account", 180.0),
        EditableColumn.text("Details", 220.0),
        EditableColumn.number("Amount", 110.0, 2).total(),
    ];
    EditableTable("Lines", mut app.at, mut app.lines, columns[..]).invalid(mut app.wrong).id("lines");
}
```

`at` is the cell that the keys are on, `CellPlace.first()` at the start. The table fills its parent and scrolls, and draws
only the rows in view. Its titles and sums stay, and go sideways with the rows.

| Column | Its cells have | It is edited in |
|---|---|---|
| `EditableColumn.text(title, width)` | `CellValue.Text`, up to 512 bytes where it is edited | A text field |
| `EditableColumn.number(title, width, decimals)` | `CellValue.Number`, counted in the last decimal: 1250 is 12.50 with 2 | A text field |
| `EditableColumn.choice(title, width)` | `CellValue.Item`, the index of one of the cell's `choices` | A field that finds, as a [`SearchPicker`](#one-of-many-items)'s |
| `EditableColumn.date(title, width, today)` | `CellValue.Day` | A field with a calendar, as a [`DateField`](#a-date-that-is-typed)'s |
| `EditableColumn.check(title, width)` | `CellValue.Checked` | One click, or Space |

Any of them can be `CellValue.Empty`. There are 32 columns at most.

| Modifier of a column | What it does |
|---|---|
| `total()` | The sum of its numbers is under the rows |
| `locked()` | Its cells are shown in grey and not edited |
| `emptyText(text)` | What the list of a column of choices says when nothing is found |
| `calendar(system, names)`, `firstWeekday(day)` | For a column of dates, as a `DateField`'s |

| Method of `EditableCells` | What it says |
|---|---|
| `rows()`, `value(row, column)` | How many rows there are, and what a cell has |
| `change(row, column, value)` | Takes what the user gave the cell. `false` refuses it |
| `choices(row, column)` | What a cell of a column of choices can be. It may differ from row to row |
| `isLocked(row, column)` | One cell is shown and not edited; none unless this says |
| `addRow()`, `removeRow(row)` | Adds a row at the end, or removes one. `false`, as they are without them, when it does not |

| Modifier of an `EditableTable` | What it does |
|---|---|
| `invalid(mut wrong)` | `wrong` is true while a cell has a text that is no number or no date, or one the app refused. Ask it before saving |
| `columnWidths(mut widths[..])` | The user drags a title's edge, and `widths` has the columns' widths; 0 for a column's own |
| `readOnly(on)` | Nothing is edited, added or removed |
| `rowHeight(v)` | The height of a row, 30 points unless this says |
| `emptyText(text)` | What it says when there are no rows |

| Key | On a cell | While it is edited |
|---|---|---|
| Letters and digits | Begin an edit in place of what is there | |
| Enter | Edits the cell; from a check box or a locked cell goes on | Keeps the text, and goes to the next cell |
| F2 | Edits the cell | |
| Tab, Shift-Tab | The next cell, or the one before | The same, and keeps the text |
| Up, Down | The row above or below | The same, and keeps the text; in a choice and a date they are the list's and the date's |
| Left, Right | The cell beside it | Move in the text |
| Page Up, Page Down | A page of rows | |
| Home, End | The row's first or last cell; with Control, the table's | Move in the text |
| Escape | | Drops what was typed |
| Delete, Backspace | Empties the cell | |
| Control-Delete | `removeRow` | |
| Control-Tab | Leaves the table | The same, and keeps the text |

- From right to left, the columns, and Left and Right, change places.
- Enter and Tab pass over cells that are not edited. Past the last cell they call `addRow`; when that adds none, Tab leaves
  the table.
- A press goes to a cell. A double click edits it, with the caret at the end of its text, and so do two taps of a finger.
  After one press, typing replaces what the cell has.
- The app gets a value when the edit is kept, not at each letter, and not when it is the one that was there. The arrow keys
  in a date give each day.
- A press anywhere else keeps the edit at once, so a Save button above the table finds it. A shortcut that saves takes the
  focus from the table first (`ui.clearFocus()`) and saves a frame later.
- A screen reader or an automation tool finds a text field in each cell that is edited by typing, and
  [writes into it](./accessibility.md#when-a-reader-writes-into-a-text-field).
- A text that is no number or no date stays in its cell, which gets a red border. So does a value that `change` refused.
  The user corrects it, or drops it with Escape.
- Numbers are typed in Latin, Arabic or Persian digits, with `.` or `٫` for the decimals, and `,` or `٬` for thousands: then
  three digits follow it. They are rounded to the column's decimals.
- `change` may change other cells of the row too, as a price changes a total. The app can change any cell between frames; a
  cell that is being edited then shows the app's value, and what was typed in it is gone.
- `ui.revealSelection("lines")` brings the cell that the app put in `at` into view.
- A text longer than 512 bytes is shown, and F2 does not open it: typing replaces it.
- With two tables on a page, a press in one keeps what is edited in the other.
- A screen reader hears a table with its size, and each cell's column. Its press on a cell edits it, and one on a check
  box turns it.
- Cells are not copied and pasted yet, a range of cells cannot be selected, and a cell has no look of the app's own.

### Moving rows

```ceesafe
import ceeui;

public struct Tasks {
    public titles: Vector<String>;
}

@builder public fn tasksView(ui: borrow mut Ui, app: borrow mut Tasks) {
    var moved: RowMove? = null;
    List {
        for (k in 0..app.titles.length) {
            Text(app.titles[k].view()).onMove(mut moved);
        }
    }
    match (moved) {
        Some(m) => {
            let title = app.titles.remove(m.from);
            let _ = app.titles.insert(m.to, title);
        }
        null => {}
    }
}
```

A row with `.onMove(mut moved)` has a handle at its end, three short lines. A drag on the handle carries the row,
and where it is let go `moved` gets a `RowMove`: `from` is the row's place among the List's rows with `.onMove`,
and `to` the place it has after the move. Remove the item at `from` and insert it at `to`, after the List, as its
block still reads the rows. Only the handle starts a move, so a drag elsewhere on the row still scrolls, swipes or
selects.

A row that has `.tag` as well can also be moved from the keyboard: with the List focused, Alt (Option) with Up or
Down moves the selected row a place up or down. The selection stays with the tag, so tag each row with something that
moves with it, such as the item's id, and not with its index.

### Swipe actions

```ceesafe
import ceeui;

public struct Inbox {
    public subjects: Vector<String>;
    public pinned: u32;
}

@builder public fn inboxView(ui: borrow mut Ui, app: borrow mut Inbox) {
    var gone: usize? = null;
    var pin = false;
    List {
        for (k in 0..app.subjects.length) {
            Text(app.subjects[k].view())
                .swipeActions {
                    Button("Pin") { pin = true; };
                    Button("Delete") { gone = Some(k); }.role(ButtonRole.Destructive);
                };
        }
    }
    if (pin) {
        app.pinned += 1;
    }
    match (gone) {
        Some(k) => { let _ = app.subjects.remove(k); }
        null => {}
    }
}
```

A row dragged to the left shows the buttons of its `.swipeActions { … }` at its end. A drag past half their width
leaves them open, and a drag across most of the row presses the first. A press anywhere else, or on any of them,
closes them. `.onDelete { … }` is the same with one red Delete button. `.leadingSwipeActions { … }` puts buttons at
the row's start, which a drag to the right shows, as SwiftUI's `.swipeActions(edge: .leading)` does. A row may have
both. In a [right-to-left layout](#right-to-left-layouts) the drags go the other way. A mouse drag swipes as a finger does, and the release of a swipe clicks nothing under it.

The rows are read while the List is drawn, so its block cannot also remove one. Note what a button asks for in a
variable, as here, and change the rows after the List.

In a List with `.listStyle(ListStyle.Plain)`, a Section's header stays at the top of the List while the section's
rows scroll under it, until the section's end pushes it up, as in SwiftUI's plain lists.

For a list of thousands of rows, use the [list control](./lists-grids-charts.md), which draws only the rows on screen.

## Sheets, menus, tabs and navigation

```ceesafe
import ceeui;

public struct Mail {
    public archived: i32;
    public failed: bool;
}

@builder public fn mailView(ui: borrow mut Ui, app: borrow mut Mail) {
    NavigationStack {
        if (ui.navigationTop() == null) {
            VStack {
                NavigationLink("Inbox", 1);
                NavigationLink("Archive", 2);
                Button("Settings") {}.presents("settings");
            }
                .navigationTitle("Mail");
        } else {
            Text("A mailbox")
                .navigationTitle("Inbox")
                .contextMenu {
                    Button("Archive") { app.archived += 1; };
                    Divider();
                    Button("Delete") {}.role(ButtonRole.Destructive);
                };
        }
    }
        .id("mail");
    Sheet("settings") {
        Text("Settings").bold();
        Button("Done") {}.dismisses();
    }
    if (app.failed) {
        ui.present("failed");
        app.failed = false;
    }
    Alert("failed", "Not sent", "The server did not answer.") {
        Button("OK") {};
    }
}
```

`Sheet(name) { … }` and `Alert(name, title, message) { … }` are statements of their own, drawn above the page, so it
does not matter where they are written. They show while they are presented: `Button(…).presents(name)` presents one
when it is pressed, and a builder body can call `ui.present(name)`, `ui.dismiss(name)` and `ui.isPresented(name)`.
A sheet is a card in the middle of the dimmed window. Escape, Back, a press beside it, or a Button in it with
`.dismisses()` closes it. Every button of an alert closes it, after its action. While a sheet or an alert is up, the
page under it takes no presses, and Tab goes only through what is in it.

`.role(ButtonRole.Destructive)` makes a button's title red, and Escape presses a `ButtonRole.Cancel` button in a sheet
or an alert.

An alert or a `ConfirmationDialog` grows with its text up to 560 points, or to the window's width less 32, and a longer
text wraps.

The keys of an alert:

- Enter presses its default button, drawn in the accent colour: the first that has neither role. With only a Cancel
  button and red ones there is none, so that Enter deletes nothing.
- `.keyboardShortcut(KeyboardShortcut.DefaultAction)` makes another button the default, a Cancel button too.
- When a Cancel button is the only one, Enter and Escape both press it: give the role to the "OK" of a message.
- The arrows and Tab move the focus along the buttons, and Enter presses the one that has it.
- The key that opened the alert does not answer it. The focus it took from the page is given back when it closes, as a
  sheet's is.

```ceesafe view
Alert("delete", "Delete the voucher?", "") {
    Button("Yes") {}.role(ButtonRole.Destructive);
    Button("No") {}.role(ButtonRole.Cancel).keyboardShortcut(KeyboardShortcut.DefaultAction);
}
```

`.dialogIcon(symbol)` puts a symbol beside the title, at the right in a [right-to-left layout](#right-to-left-layouts), or
above the title of a `ConfirmationDialog`. It is 28 points, unless it has a `.symbolSize`. A screen reader does not read
it, so the text says what it is about:

```ceesafe view
Alert("ask", "Delete", "Do you want to delete the voucher?") {
    Button("Yes") {}.role(ButtonRole.Destructive);
    Button("No") {}.role(ButtonRole.Cancel).keyboardShortcut(KeyboardShortcut.DefaultAction);
}.dialogIcon(SystemImage("questionmark.circle.fill").foregroundColor(BLUE_500));
```

On a page or in a sheet, `KeyboardShortcut.DefaultAction` gives a button Enter while nothing but a text field has the
focus, and `KeyboardShortcut.CancelAction` gives it Escape. Under a sheet or an alert the page's buttons get neither.

`ConfirmationDialog(name, title) { … }` is SwiftUI's `.confirmationDialog`: while it is presented, a card at the
bottom of the window shows its title and its buttons, one under another, as an action sheet does. Any of them closes
it, and so do Escape, Back and a press beside it.

```ceesafe
import ceeui;

public struct Draft {
    public discarded: bool;
}

@builder public fn draftView(ui: borrow mut Ui, app: borrow mut Draft) {
    Button("Discard…") {}.presents("discard");
    ConfirmationDialog("discard", "Discard your changes?") {
        Button("Discard") { app.discarded = true; }.role(ButtonRole.Destructive);
        Button("Cancel") {}.role(ButtonRole.Cancel);
    }
}
```

A screen reader hears a sheet's, an alert's or a dialog's card as a dialog.

`.contextMenu { … }` opens a menu at the pointer on a secondary click, or a long press on a touch screen.
`MenuButton(title) { … }` is a button that opens one below it. Their buttons are menu items, each closing the menu
after its action, and a `Divider` separates them. A `MenuButton` in a menu is a submenu: an item with a chevron that
opens its own menu beside it when the pointer is over it, when it is pressed, or with Right from the keyboard (Left
closes it). An item chosen in a submenu closes every menu.

`TabView { … }` shows a bar of its `Tab`s and the open one's content, which fills it. `Tab(title, systemImage) { … }`
takes `SystemImage`'s names. `ui.selectedTab(name)` and `ui.selectTab(name, index)` read and set the open tab of the
TabView whose id is `name`.

`NavigationStack { … }` keeps a path of `u32` values, which the app gives meaning to: a mailbox's number, a contact's
id. Its block draws the page for the top of the path, `ui.navigationTop()`, which is null at the root.
`NavigationLink(title, value)` pushes `value`, and Back pops: the bar's button, or the system's on a phone. The bar
shows the `.navigationTitle` of the page drawn. `ui.navigationPath(name)` and `ui.setNavigationPath(name, path)` read
and set the path from code, `NavigationPath.create()` being the root.

### A sheet shown by your own state

`Sheet`, `Alert` and `ConfirmationDialog` keep by name whether they are shown. To keep it in a field of your own instead,
as SwiftUI's `isPresented: $app.renaming` does, use the form that takes one:

| View | SwiftUI |
|---|---|
| `SheetWhile(mut app.renaming) { … }` | `.sheet(isPresented:)` |
| `AlertWhile(mut app.failed, title, message) { … }` | `.alert(_:isPresented:)` |
| `ConfirmationDialogWhile(mut app.leaving, title) { … }` | `.confirmationDialog(_:isPresented:)` |

It is shown while the field is true, and what closes it, a press beside it, Escape, Back or a button, sets the field to
false. The app may set it at any time.

```ceesafe
import ceeui;

public struct Page {
    public name: FieldText;
    public renaming: bool;
    public discarding: u32?;
}

@builder public fn pageView(ui: borrow mut Ui, app: borrow mut Page) {
    VStack {
        Button("Rename") { app.renaming = true; }
        Button("Discard") { app.discarding = Some(7); }
    }
    SheetWhile(mut app.renaming) {
        TextField("Name", mut app.name);
        Button("Done") {}.dismisses();
    }
        .id("rename");
    // SwiftUI's `.sheet(item:)`: shown while there is a value, which its block may read.
    if (app.discarding is Some(page)) {
        var shown = true;
        SheetWhile(mut shown) {
            Text(if (page == 7) "The seventh page" else "A page");
            Button("Keep") {}.dismisses();
        }
        if (!shown) {
            app.discarding = null;
        }
    }
}
```

- It is a statement after the view with the button that opens it, not a modifier of that view: the view's block sets
  `app.renaming`, so one statement cannot also lend it to the sheet.
- For the same reason its own block cannot use `app.renaming` or call a method of `app`. Close it with `.dismisses()`, and
  [send a message](#messages) for what a method does.
- `.id(name)` is for a sheet with a field in it, so that the focus stays when a view before it comes or goes.

`.contextMenu` is a modifier, and the same rule holds there: on a stack whose own block reads `app`, its buttons send a
message, or use locals made before the statement.

## What a view stands for

A view opens and closes the same elements as the calls you would write, so everything in this guide about layout, ids,
focus and transitions holds for both:

| View | The calls |
|---|---|
| `VStack { … }` | `ui.open(Style.column().items(Items.Center).gap(8.0)); … ui.close();` |
| `HStack { … }` | `ui.open(Style.row().items(Items.Center).gap(8.0)); … ui.close();` |
| `Text(s)` | `ui.label(s, TextStyle.inherit());` |
| `FormatText($"{n} items")` | `ui.labelFormat($"{n} items", TextStyle.inherit());` |
| `Text(s).padding(8.0)` | `ui.open(Style.column().items(Items.Center).justify(Justify.Center).p(8.0)); ui.label(…); ui.close();` |
| `Button(title) { act(); }` | `if (Controls.button(mut ui, id, title)) { act(); }` |
| `Spacer()` | `ui.open(Style.separator()); ui.close();` |
| `ZStack { … }` | `ui.open(Style.row().overlap().center()); … ui.close();` |
| `Rectangle().fill(c)` | `ui.open(Style.box().w(Size.grow()).h(Size.grow()).bg(c)); ui.close();` |

[From calls to views](./calls-and-views.md) has the view for each call, for an app that moves to views.

Views are values on the stack, and a frame in views allocates nothing for them. They cost a little more than the calls:
a contacts screen moved to views took 12 % more instructions a frame. In a part that is drawn thousands of times, calls
are still there.

## Next

- [Coming from SwiftUI](./swiftui.md): SwiftUI's names, and what is written differently.
- [Layout](./layout.md) and [Styles](./styles.md): what `styled` can reach.
- [Text](./text.md): looks, and which scripts are shaped.
- [Accessibility](./accessibility.md#views): what a screen reader hears of a view.
- CeeSafe's guide, [trailing blocks and builder blocks](https://ceesafe.github.io/CeeSafe/guide/closures#builder-blocks):
  the language under this page.
