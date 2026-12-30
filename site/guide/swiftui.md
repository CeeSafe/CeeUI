# Coming from SwiftUI

CeeUI's [views](./views.md) read as SwiftUI does: `VStack { … }`, `Text("Hi").bold()`, `Button("Save") { … }`,
`.padding`, `.sheet`, `NavigationStack`. This page is for someone who knows SwiftUI. It covers what is the same, what
is written differently, and why.

## One screen, both ways

In SwiftUI:

```swift
struct SettingsView: View {
    @State private var name = ""
    @State private var volume = 0.5
    @State private var notify = true
    @State private var showingAbout = false

    var body: some View {
        NavigationStack {
            VStack(alignment: .leading, spacing: 12) {
                TextField("Name", text: $name)
                Slider(value: $volume, in: 0...1)
                Toggle("Notifications", isOn: $notify)
                Button("About") { showingAbout = true }
            }
            .padding()
            .navigationTitle("Settings")
        }
        .sheet(isPresented: $showingAbout) {
            Text("CeeUI")
        }
    }
}
```

In CeeUI:

```ceesafe
import ceeui;

public struct Settings {
    public name: FieldText;
    public volume: f32;
    public notify: bool;
}

@builder public fn settingsView(ui: borrow mut Ui, app: borrow mut Settings) {
    NavigationStack {
        VStack {
            TextField("Name", mut app.name);
            Slider("Volume", mut app.volume, 0.0, 1.0);
            Toggle("Notifications", mut app.notify);
            Button("About") {}.presents("about");
        }
            .leading()
            .spacing(12.0)
            .padding(16.0)
            .navigationTitle("Settings");
    }
    Sheet("about") {
        Text("CeeUI");
        Button("Done") {}.dismisses();
    }
}
```

The differences in this example are the ones you will meet most:

- The view is a function marked `@builder`, not a struct with a `body`. Its state is a struct of the app's, passed
  in, so there is no `@State`.
- `mut app.volume` is the binding (`$volume`). A control edits the field in place.
- Arguments SwiftUI names are modifiers: `VStack(alignment: .leading, spacing: 12)` is `VStack { … }.leading()
  .spacing(12.0)`.
- Most modifiers have no default arguments: `.padding()` is `.padding(16.0)`.
- The sheet is a statement of its own, presented by name. The reason is under
  [Bindings with a block](#bindings-with-a-block).
- Each statement ends with `;` unless it ends with a block, and each number is a float literal: `12.0`, not `12`.

## It is immediate mode

SwiftUI keeps a tree of views and works out what changed. CeeUI keeps no tree: the host calls the function each frame
something changed, and the function draws the whole window again from the app's state. In practice:

- **State is a plain struct** you own. Nothing has to be `@Observable`, `@Published` or wrapped: the next frame reads
  the struct again. See [State, actions and menus](./app.md#state-is-a-struct).
- **A binding is `borrow mut`.** A view of your own takes `value: borrow mut T` where SwiftUI takes `@Binding`.
- **The environment is `ui`.** What SwiftUI reads from `@Environment`, CeeUI's views ask the `Ui` for, and so can your
  code: `ui.isDarkMode()`, `ui.screenSize()`, `ui.navigationTop()`.
- **`if`, `match` and `for` are the language's.** There is no `ForEach`, no `Group` and no `@ViewBuilder` type: a
  `for` over the rows draws a view for each.
- **Identity is by place**, as SwiftUI's structural identity is. Give `.id("name")` to a view whose place changes
  while it has the focus or is scrolled, or that code asks for by name. See [Ids](./views.md#ids).

What CeeUI does keep between frames is small and kept by id: the focus, scroll positions, transitions under way, a
text field's caret, and which sheets are up, which tab is open and each navigation's path.

## Name by name

| SwiftUI | CeeUI |
|---|---|
| `@main struct A: App { … WindowGroup { … } }` | `runApp("Tasks", 720, 560, mut app)` in `main`, with an `impl WindowApp` that has the frame ([A desktop host](./desktop.md#runapp)) |
| `struct V: View { var body … }` | `@builder fn v(ui: borrow mut Ui, …) { … }`, or a struct with a `draw` method for modifiers of its own ([Views of your own](./views.md#views-of-your-own)) |
| `@State var x` | A field of the app's state struct |
| `@Binding var x: T` | A parameter `x: borrow mut T`; at the call, `mut app.x` |
| `ForEach(items) { item in … }` | `for (item in items) { … }` |
| `LazyVStack { ForEach(items) { … } }` | `LazyVStack(count, estimatedRowHeight) { for (k in ui.lazyFirst()..ui.lazyEnd()) { … } }`: rows of any height, guessed until they are drawn, as SwiftUI's; `.rowSize((k) => heights[k])` tells them |
| `LazyHStack { … }` | `LazyHStack(count, estimatedItemWidth) { … }`, as `LazyVStack` |
| `LazyVGrid(columns: Array(repeating: GridItem(.flexible()), count: 4)) { … }` | `LazyVGrid(count, GridColumns.flexible(4), estimatedRowHeight) { … }`, as `LazyVStack`: rows as tall as their items |
| `GridItem(.flexible(), alignment: .top)` | `GridColumns.flexible(4).top()`, for every column |
| `GridItem(.flexible(), alignment: .trailing)`, for one column | `GridItem.flexible().alignment(Alignment.Trailing)`, in `GridColumns.of` |
| `GridItem(.fixed(100))`, three of them | `GridColumns.fixed(3, 100.0)` |
| `GridItem(.adaptive(minimum: 80))` | `GridColumns.adaptive(80.0)` |
| `[GridItem(.fixed(100)), GridItem(.flexible())]` | `GridColumns.of(items[..])`, `let items = [GridItem.fixed(100.0), GridItem.flexible()];` |
| `Grid { GridRow { … } }` | `Grid { GridRow { … } }`; `.horizontalSpacing(v)`, `.verticalSpacing(v)` |
| `List { … }`, `List(items) { item in … }` | `List { … }`, with a `for` in it |
| `Form { … }` | `Form { … }` |
| `Section("Account") { … } footer: { Text("…") }` | `Section("Account") { … }.footer("…")` |
| `.listStyle(.plain)` | `.listStyle(ListStyle.Plain)` |
| `.swipeActions { … }` | `.swipeActions { … }` on the row |
| `.swipeActions(edge: .leading) { … }` | `.leadingSwipeActions { … }` on the row |
| `List(items, children: \.children) { … }`, `OutlineGroup` | `OutlineGroup("Folders", mut app.chosen, app.folders).expansion(mut app.open[..])`: rows of a symbol, a code and a text |
| `HSplitView { … }`, `VSplitView { … }` | `HSplitView(mut app.widths[..]) { … }`, `VSplitView(mut app.heights[..]) { … }`: the app keeps the sizes |
| `Table` with a `TextField` in its cells | `EditableTable("Lines", mut app.at, mut app.lines, columns[..])`, edited as in a spreadsheet; SwiftUI has no view for it |
| `DisclosureGroup("Advanced", isExpanded: $open) { … }` | `DisclosureGroup("Advanced", mut app.open) { … }` |
| `List(selection: $sel) { … .tag(x) }` | `List { … .tag(x) }.id("name")`, `ui.selectedTag("name")` |
| `List(selection: $set) { … .tag(x) }` (a `Set`) | `List { … .tag(x) }.id("name").multipleSelection()`, `ui.isTagSelected("name", x)` |
| Section headers pinned in a plain `List` | `.listStyle(ListStyle.Plain)`: they stay at the top |
| `ForEach … .onMove { from, to in … }` | `.onMove(mut moved)` on each row; `moved` is a `RowMove` after the List |
| `ForEach … .onDelete { offsets in … }` | `.onDelete { gone = Some(k); }` on each row, removed after the List |
| `VStack(alignment: .leading, spacing: 4)` | `VStack { … }.leading().spacing(4.0)` |
| `ZStack(alignment: .topLeading)` | `ZStack { … }.alignment(Alignment.TopLeading)` |
| `.frame(width: 80, height: 30)` | `.frame(80.0, 30.0)` |
| `.frame(maxWidth: .infinity)`, `.frame(maxWidth: 300)` | `.maxWidth()`, `.maxWidth(300.0)` |
| `.frame(minWidth: 60)`, `.frame(minHeight: 40)` | `.minWidth(60.0)`, `.minHeight(40.0)` |
| `.padding()` | `.padding(16.0)` |
| `.font(.title2)`, `.font(.caption)` | `.title2()`, `.caption()` |
| `.bold()`, `.italic()`, `.italic(false)`, `.monospaced()` | The same |
| `.strikethrough()`, `.underline()`, `.underline(false)` | The same; the line has the text's colour and no pattern |
| `.foregroundStyle(.red)` | `.foregroundColor(Color.red)` |
| `.background(.blue)` | `.background(Color.blue)` |
| `Color.primary`, `Color.secondary`, `Color.accentColor` | The same; and `Color.page`, `surface`, `field`, `separator` and `danger` for UIKit's `systemBackground` and the like |
| `HStack(alignment: .top)`, `.bottom` | `HStack { … }.alignTop()`, `.alignBottom()` |
| `.background { RoundedRectangle(…) }` | `.backgroundView { RoundedRectangle(8.0).fill(…); }` |
| `.overlay(alignment: .topTrailing) { … }` | `.overlay(Alignment.TopTrailing) { … }` |
| `.cornerRadius(12)` | `.cornerRadius(12.0)`; it rounds the background, and `.clipped()` cuts what is inside to it |
| `.clipShape(RoundedRectangle(cornerRadius: 8))` | `.cornerRadius(8.0).clipped()` |
| `.allowsHitTesting(false)` | The same |
| `.safeAreaPadding()` | `.safeAreaPadding(ui.safeArea())`, on a stack |
| `Ellipse()`, `Capsule()` | `Ellipse()`, `Capsule()` |
| `LinearGradient(colors: [.red, .blue], startPoint: .leading, endPoint: .trailing)` | `LinearGradient(RED_500, BLUE_500, GradientDir.ToRight)` |
| `LinearGradient(colors: [.red, .green, .blue], …)` | `LinearGradient(RED_500, BLUE_500, dir).via(GREEN_500)`; eight colours at most, and `.fillStops(stops, dir)` for more |
| `LinearGradient(stops: [.init(color: .red, location: 0.2), …], …)` | `Rectangle().fillStops(stops, dir)`, of `GradientStop { color: Color.hex(RED_500), position: 0.2 }`; `.strokeStops(stops, dir, width)` for an outline; 32 stops at most |
| `RadialGradient(…)`, `.fill(LinearGradient(…))` | `RadialGradient(from, to)`, `.fillGradient(from, to, dir)`, on an `Ellipse` and a `Path` too |
| `Image(systemName: "bell.badge").symbolRenderingMode(.multicolor)` | `SystemImage("bell.badge").symbolRenderingMode(SymbolRenderingMode.Multicolor)` |
| `Image("logo")`, an SVG file, and `.renderingMode(.template)` | `Svg(app.logo)` and `.template()`, from [`ceeui-svg`](./drawing.md#icons-from-svg-files) |
| `.symbolRenderingMode(.hierarchical)` | `.symbolRenderingMode(SymbolRenderingMode.Hierarchical)` |
| `Image(systemName: "wifi").foregroundStyle(.blue, .gray)` | `SystemImage("wifi").foregroundColors(BLUE_500, SLATE_400)`; a `Label` has it too |
| `.strokeBorder(LinearGradient(…), lineWidth: 4)` | `.strokeGradient(from, to, dir, 4.0)`, on a shape or a `Path` |
| `Path { p in p.move(to: …); p.addLine(to: …) }` | `PathOf(p.bytes())` after `p.moveTo(…)`, `p.lineTo(…)` on a `PathBuilder`; or `Path("M0 0 L10 10")`, SVG path data |
| `Text("\(count) items")` | `FormatText($"{count} items")` ([below](#text-with-values-in-it)) |
| `TextField("Name", text: $name)` | `TextField("Name", mut app.name)`, `name` a `FieldText` or [a struct of your own](./views.md#text-fields) |
| `TextField("Name", text: $name, prompt: Text("Ada"))` | `TextField("Name", mut app.name).prompt("Ada")` |
| `TextField(…).onSubmit { … }` | `TextField(…).onSubmit { … }`, before the other modifiers |
| `.multilineTextAlignment(.leading)` on a `TextField` | `.multilineTextAlignment(TextAlign.Start)`, before the modifiers; `.trailing` is `Right`, or `Left` in a right-to-left layout |
| `Slider(value: $v, in: 0...1)` | `Slider("Volume", mut app.v, 0.0, 1.0)` |
| `Stepper("Copies", value: $n, in: 1...99)` | `Stepper("Copies", mut app.n, 1, 99)` |
| `Picker("Size", selection: $s) { ForEach … }` | `Picker("Size", mut app.s, SIZES[..])` |
| A `Picker` in a `.searchable` list | `SearchPicker("Account", mut app.account, app.accounts)`, a field that finds one of many items; SwiftUI has none |
| `.labelsHidden()` | `.labelsHidden()` on a Toggle, Stepper, Picker, SearchPicker, DatePicker, DateField or ColorPicker itself, before the modifiers. A stack does not pass it on |
| `TextEditor(text: $notes)` | `TextEditor("Notes", mut app.notes)`, `notes` an `EditorText` |
| `DatePicker("Due", selection: $due)` | `DatePicker("Due", mut app.due)`, `due` a `DateTime` |
| `DatePicker("Due", selection: $due, in: now..., displayedComponents: .date)` | `DatePicker("Due", mut app.due).range(Some(today), null).displayedComponents(DateParts.Date)` |
| `.datePickerStyle(.graphical)` | `.datePickerStyle(DatePickerStyle.Graphical)` |
| `.datePickerStyle(.field)` | `DateField("Due", mut app.due, today)`, which may be empty and has a button for a calendar |
| `.environment(\.calendar, hijri)` | `.calendar(hijri, names)` on a DatePicker or DateField itself, a calendar of the app's own |
| `ColorPicker("Tint", selection: $tint, supportsOpacity: false)` | `ColorPicker("Tint", mut app.tint).supportsOpacity(false)`, `tint` a `u32` |
| `Image(systemName: "plus")` | `SystemImage("plus")` |
| `.fontWeight(.bold)`, `.imageScale(.large)` on a symbol | `.fontWeight(SymbolWeight.Bold)`, `.imageScale(ImageScale.Large)` |
| `Image("photo").resizable()` | `Image(handle)` |
| `Label("Add", systemImage: "plus")` | `Label("Add", "plus")` |
| `Button("Delete", role: .destructive)` | `Button("Delete") { … }.role(ButtonRole.Destructive)` |
| `.buttonStyle(.borderedProminent)` | `.buttonStyle(ButtonStyle.BorderedProminent)`, on each button: a stack does not pass it on |
| A `ButtonStyle` of your own, with `makeBody(configuration:)` | `.buttonStyle(ButtonStyle.Custom(f))`, `f` from a `Style` and a `ButtonState` to a `Style`: see [A button's look](./views.md#a-buttons-look) |
| `.disabled(!ready)` on a button | `.disabled(!ready)` |
| `.keyboardShortcut("s")`, `.keyboardShortcut("p", modifiers: [.command, .shift])` | `.keyboardShortcut("secondary-s")`, `.keyboardShortcut("secondary-shift-p")` |
| `.keyboardShortcut(.defaultAction)`, `.cancelAction` | `.keyboardShortcut(KeyboardShortcut.DefaultAction)`, `KeyboardShortcut.CancelAction` |
| `.onHover { … }` to change a look | `.hover((s) => …)` |
| `.sheet(isPresented: $show) { … }` | `SheetWhile(mut app.show) { … }`, or `Sheet("name") { … }`, shown by `.presents("name")` or `ui.present("name")` |
| `.alert("Title", isPresented: $show) { … } message: { … }` | `AlertWhile(mut app.show, "Title", "Message") { … }`, or `Alert("name", "Title", "Message") { … }` |
| `.confirmationDialog("Title", isPresented: $show) { … }` | `ConfirmationDialogWhile(mut app.show, "Title") { … }`, or `ConfirmationDialog("name", "Title") { … }` |
| `.dialogIcon(Image(systemName: "questionmark.circle"))` | `.dialogIcon(SystemImage("questionmark.circle"))` on the `Alert` or the `ConfirmationDialog` |
| `.environment(\.layoutDirection, .rightToLeft)` | `ui.setLayoutDirection(LayoutDirection.RightToLeft)`, before the views: see [Right-to-left layouts](./views.md#right-to-left-layouts) |
| `@Environment(\.layoutDirection)` | `ui.layoutDirection()`, `ui.isRightToLeft()` |
| `Image(systemName: "chevron.forward")` | `SystemImage("chevron.forward")`: turns around in a right-to-left layout, as `chevron.backward` does |
| `@Environment(\.dismiss)` | `.dismisses()` on the button that dismisses |
| `Menu("Sort") { … }` | `MenuButton("Sort") { … }` |
| A `Menu` inside a `Menu` | A `MenuButton` inside a `MenuButton`: a submenu |
| `.contextMenu { … }` | `.contextMenu { … }` |
| `TabView(selection: $tab) { … .tabItem { … } }` | `TabView { Tab("Inbox", "plus") { … } }.id("tabs")`, `ui.selectedTab("tabs")` |
| `NavigationStack(path: $path) { … }` | `NavigationStack { … }.id("nav")`, `ui.navigationPath("nav")` |
| `.navigationDestination(for: Int.self) { id in … }` | `if (ui.navigationTop() == null) { … } else { … }` in the stack's block |
| `NavigationLink("Alice", value: 7)` | `NavigationLink("Alice", 7)` |
| `@FocusState` | `ui.hasFocusNamed("name")`, `ui.setFocus(hashId("name"))` |
| `GeometryReader` | `ui.containerSize("name")`: the size a named element had last frame |
| `.animation(.easeInOut, value: x)` | `.animation(TransitionSpec.all(), x)`: when `x` changes, the views in it slide, grow and shrink to their new boxes; the view's own colour, opacity, offset and scale changes are eased |
| `Button("More") { withAnimation { open.toggle() } }` | `Button("More") { motion.withAnimation { app.open = !app.open; } }`, after `let motion = ui.motion();`; or `Button("More") { app.open = !app.open; }.withAnimation()` |
| `withAnimation(.spring()) { … }` | `motion.withAnimation(TransitionSpec.spring()) { … }` |
| `withAnimation { … }` in the app's own code | `ui.withAnimation(TransitionSpec.standard())` in the frame that makes the change |
| `.animation(.spring())` | `.animation(TransitionSpec.spring())`, `Ease.Spring` |
| `.transition(.opacity)`, `.scale`, `.move(edge: .top)` | `.transition(ViewTransition.opacity())`, `ViewTransition.scale(0.0)`, `ViewTransition.moved(Edge.Top, distance)` |
| `.transition(.opacity.combined(with: .scale))` | `ViewTransition.opacity().combined(ViewTransition.scale(0.5))` |
| `.onTapGesture { … }`, `.help("…")`, `.hidden()` | The same |
| `.onAppear { … }` | The same |
| `.onChange(of: value) { … }` | `.onChange(value) { … }`, `value` a `u64` (a text by its `hashBytes(…) as u64`) |
| `.onDisappear { … }` | `if (ui.disappeared("name")) { … }`, for the view with `.id("name")` |
| `.task { … }` | `.onAppear { … }` starting [background work](./app.md#background-work), stopped when `ui.disappeared` |
| `.accessibilityLabel("…")`, `.accessibilityHidden(true)` | `.accessibilityLabel("…")`, `.accessibilityHidden()` |

## Modifiers

Every view takes the common modifiers. On a view that is not a stack, the first of them puts the view in a box, as
SwiftUI does, and the rest are the box's. Where they differ:

- **The order does not matter.** A modifier sets a property of its stack; it does not wrap the view again. So
  `.padding(16.0).background(SLATE_800)` and `.background(SLATE_800).padding(16.0)` are the same card, filled to its
  edge. When two set one property, the last wins.
- **`.offset(x, y)` moves to the right** in a right-to-left layout too.
- **Space outside the background** (SwiftUI's padding after a background) is a margin: `.marginTop(10.0)`.
- **What a view has of its own comes first**: `Text("x").bold().padding(4.0)`. After the box is made, `bold()`,
  `italic()`, `strikethrough()`, `underline()`, `font` and `foregroundColor` are the box's, which the text inside takes.
- **`.styled((s) => …)` reaches everything else** a [Style](./styles.md) has: gradients, rings, blending. Hover, press
  and focus looks and a window's widths have modifiers: `.hover((s) => …)`, `.md((s) => …)`.

## Written differently, because of CeeSafe

### No named arguments, no overloading

A modifier says what SwiftUI's argument labels say (`.spacing(12.0)`, `.alignment(…)`, `.step(5)`), and arguments are
given in their order. A parameter can have a default, but only a few do. Where SwiftUI has one name for two things,
CeeUI has two names:

- `.background(color)` is a fill, and `.backgroundView { … }` draws views behind.
- `.overlay { … }` is centred, and `.overlay(alignment) { … }` places what it draws: the alignment is a parameter
  with a default, written before the block.
- `Image(handle)` is a picture, and `SystemImage(name)` a symbol.

### Text with values in it

SwiftUI's `Text("\(count) items")` is `FormatText($"{count} items")`. It has a name of its own because a `Text` takes text
that is there, and `$"…"` has none until something writes it. It takes a `Text`'s modifiers:

```ceesafe
import ceeui;

@builder public fn itemsView(ui: borrow mut Ui, count: u64) {
    let items = if (count == 1) "item" else "items";
    FormatText($"{count} {items}").bold();
}
```

A hole names a value or its fields, `{app.count}`, with a format after a colon if it needs one, `{price:.2}`; a value to
work out goes into a `let` first.

A button's title and an id take text that is there. A `String` holds it, and takes `$"…"` in parts, some of them only at
times:

```ceesafe
import ceeui;

@builder public fn orderButton(ui: borrow mut Ui, lines: u64, paid: StringView, opened: borrow mut bool) {
    var title = String.create();
    let _ = title.format($"{lines} lines");
    if (paid.length > 0) {
        let _ = title.format($", {paid} paid");
    }
    Button(title.view()) { opened = true; }
}
```

Such a `String` is allocated in every frame; a `FormatText` allocates nothing.

### Bindings with a block

SwiftUI hands a sheet its flag: `.sheet(isPresented: $app.showing) { Button("Save") { app.save() } }`. In CeeSafe a
block borrows what it uses until its view is built, and `app.save()` uses all of `app`, so the statement cannot also lend
`app.showing` to the sheet. For the same reason, a view's own block and a block in one of its modifiers cannot both
change the same field.

- **A sheet is a statement of its own**, after the view: `SheetWhile(mut app.showing) { … }`, `AlertWhile`,
  `ConfirmationDialogWhile`. Or it keeps the flag itself, by name: `Sheet("name") { … }`, presented by
  `Button(…).presents("name")` or `ui.present("name")`. `.dismisses()` stands for `dismiss()`.
- **What calls a method is sent as a message**: `Button("Save") { out.send(Act.Save); }`, and after the view
  `while (out.take() is Some(act)) { app.run(act); }`. See [Messages](./views.md#messages).
- A `TabView` keeps its open tab and a `NavigationStack` its path. Read and set them with `ui.selectedTab`,
  `ui.selectTab`, `ui.navigationPath` and `ui.setNavigationPath`.

The controls take bindings as SwiftUI's do (`Toggle("Online", mut app.online)`), since they have no block.

### A press and the view it is on

A press's block and the view's own block are alive at once, so one cannot change what the other reads (N0241). Note
the press in a variable and act after the view, as
[When the row and its press use the same state](./views.md#when-the-row-and-its-press-use-the-same-state) shows, or send
a [message](./views.md#messages).

### Colours are numbers

A colour is a `u32`, `0xRRGGBBAA`. `Color.red`, `Color.blue` and the rest of Apple's system colours are there by name,
and so is Tailwind's palette (`BLUE_500`, `SLATE_800`). They are the same in both themes; `Color.primary`,
`Color.surface` and the others [by what they are for](./styles.md#colours-by-what-they-are-for) follow it. A colour is not
a view: for SwiftUI's `Color.blue` as a view, write `Rectangle().fill(Color.blue)`.

### Images do not know their size

The Ui does not know how large an image is, so `Image(handle)` always fills the room it is given, as a resizable
SwiftUI image does. Size it with `.frame`, and keep its shape with `.aspectRatio`. `SystemImage` draws more
than eight hundred SF Symbols by name, in CeeUI's own drawings: the [list](./views.md#layers-shapes-and-images) is in Views.

## Not there yet

- A `TextEditor` has no edit menu for a finger, and its text is at most 8 KB: the [editors](./editing.md) you call take
  a longer one.
- A text cut short by a line limit is in its new lines at once in an animation, and a symbol in several colours is in its
  new ones at once.
- SF Symbols beyond CeeUI's more than eight hundred: Apple has thousands. `Image(handle)` or `Ui.path` draws one of your
  own.
- A `DatePicker` in wheels (`.wheel`), and a 12-hour clock.

The views stand on calls you can use directly: `ui.open(style)`, `ui.label(…)`, `Controls.button(…)`. Views and calls
mix freely, so a part that has no view yet can be written in calls. See
[What a view stands for](./views.md#what-a-view-stands-for).
