# Accessibility

This page says what a CeeUI app tells a screen reader, how a control of your own reports itself, how lists and
tables are reported, what a reader's actions do, and what each system's reader gets.

## What a screen reader is told

CeeUI draws its own pixels, so a screen reader cannot see the window's controls. Each frame, the `Ui` builds a
list of the frame's elements in reading order. The host gives the list to the system. Each element has:

| Part | What it is |
|---|---|
| A role | What the element is: an `AccessRole` |
| A name | Its label, as UTF-8 text |
| A value | A field's text or a dropdown's choice; a slider's range and where it is |
| A state | Flags: checked, selected, focused, disabled, expanded, secure |
| A place | Its box in the window, from the frame's layout |
| A caret | A text field's caret and the other end of its selection |

The roles:

| `AccessRole` | What it is |
|---|---|
| `Text` | Text that is read and nothing else |
| `Button` | A button |
| `Checkbox` | A checkbox |
| `Radio` | One of a set of which one is chosen |
| `TextField` | A text field |
| `Slider` | A slider or a spin field |
| `Tab` | A tab |
| `ListItem` | A row of a list |
| `MenuItem` | An item of a menu |
| `Dropdown` | A button that opens a list of choices and shows the chosen one |
| `Image` | An image |
| `Group`, `List`, `Menu`, `MenuBar`, `TabList`, `Table`, `Row`, `Cell` | Containers: see [Containers](#containers) |
| `ColumnHeader` | The title of a table's column |
| `Dialog` | A sheet's, an alert's or a dialog's card: a container |

The state flags:

| Flag | The element |
|---|---|
| `ACCESS_CHECKED` | is checked (a checkbox, a radio) |
| `ACCESS_SELECTED` | is selected (a row, a tab) |
| `ACCESS_FOCUSED` | has the keyboard focus |
| `ACCESS_DISABLED` | cannot be used |
| `ACCESS_EXPANDED` | is open (a dropdown, a menu's title) |
| `ACCESS_SECURE` | hides its text as it is typed |

## The built-in controls

The controls report themselves. A button is a `Button` named by its label, a checkbox a `Checkbox` that says whether
it is checked, a text field a `TextField` with its text and caret. Lists, menus, the menu bar, tabs and the data
grid are containers. A chart is an `Image`: a reader hears its name and size.

A text label outside a control is an element of its own, with the role `Text`. A label inside a control is the
control's and is not reported apart.

A control with no label of its own, such as a text field, a slider or a dropdown, is called by its id. Name it
with `ui.accessName` after the control:

```ceesafe
import ceeui;

public struct Settings {
    public server: [u8; 64];
    public serverLength: usize;
    public volume: f32;
}

public fn settingsFrame(ui: borrow mut Ui, app: borrow mut Settings) {
    ui.open(Style.column().p(space(4.0)).gap(space(3.0)));
    Controls.textInput(mut ui, "server", mut app.server[..], mut app.serverLength);
    ui.accessName("server", "Server address");
    Controls.slider(mut ui, "volume", mut app.volume, 0.0, 1.0, 200.0);
    ui.accessName("volume", "Volume");
    ui.close();
}
```

## A control of your own

A control you build from elements reports itself with one call after its `open`:
`ui.access(id, role, label)`. The id is the element's own, so the element needs one. Text inside the element is
then the control's.

`ui.access` returns the node's index. The setters take it:

| Call | What it sets |
|---|---|
| `ui.accessFlag(node, flag, on)` | A state flag, on or off |
| `ui.accessValue(node, bytes)` | The value as text |
| `ui.accessRange(node, min, max, now)` | A slider's range and where it is |
| `ui.accessCaret(node, caret, anchor)` | A text field's caret and its selection's other end, as byte offsets into the value. Call it after `accessValue` |
| `ui.accessName(name, label)` | The label of the element with the id `name` |

Two calls save you a label. Both come after the element's `open`, before what it holds:

| Call | What it does |
|---|---|
| `ui.accessCombined(id, role)` | Reports the element as `ui.access` does, named by the texts inside it, joined with a comma |
| `ui.accessHide()` | A reader passes over the element and what it holds: decoration, or what its neighbours already say |

This is a toggle that a pointer, the keyboard and a screen reader can all work:

```ceesafe
import ceeui;

public fn starToggle(ui: borrow mut Ui, starred: borrow mut bool) {
    let id = hashId("star");
    ui.registerFocusable(id); // Tab reaches it
    ui.open(Style.box().idHash(id).px(space(3.0)).py(space(2.0)).bg(SLATE_700).cursor(Cursor.Pointer));
    if (ui.pressedOn(id) || ui.activatedByKey(id)) {
        starred = !starred;
    }
    let node = ui.access(id, AccessRole.Checkbox, "Starred".bytes());
    ui.accessFlag(node, ACCESS_CHECKED, starred);
    ui.label("Star", TextStyle.of().color(SLATE_100));
    ui.close();
}
```

Change the state before you report it, so the frame says the new state.

## Views

[Views](./views.md) report themselves. `Button` and `Toggle` are controls. A stack with `focusable()` and `onTapGesture` is
a button named by its texts, so the row below is "Last seen, My contacts":

```ceesafe
import ceeui;

@builder public fn lastSeenRow(ui: borrow mut Ui, picking: borrow mut bool) {
    HStack {
        HStack { Text("👁"); }.accessibilityHidden();
        VStack {
            Text("Last seen");
            Text("My contacts").caption();
        }
            .leading();
    }
        .focusable()
        .onTapGesture { picking = !picking; };
}
```

| Modifier | What it does |
|---|---|
| `accessibilityLabel(name)` | Names the stack, in place of its texts: an icon's button, "Close". Without a press it is a `Group` |
| `accessibilityRole(role)` | What the stack is: `AccessRole.Radio` for one of a set of choices. It needs a label or a press |
| `accessibilitySelected(on)` | Whether the stack is the selected one: the showing tab, with `AccessRole.Tab`. It needs a label or a press |
| `accessibilityHidden()` | A reader passes over the stack and what it holds: an icon, an avatar's initials |

A stack with none of these is not reported, and its texts are elements of their own. So is a stack with `onTapGesture`
but no `focusable()`: give it both, or a label, so that a reader can press it.

## Containers

A container holds other elements. What is reported between a container's `open` and its `close` is its child, and a
reader says where the child is: "3 of 40".

| Role | What it holds |
|---|---|
| `Group` | Elements that belong together under a name: a toolbar, a form's section |
| `List` | A list's rows (`ListItem`s) |
| `Menu` | An open menu's items (`MenuItem`s) |
| `MenuBar` | A menu bar's menus |
| `TabList` | A row of `Tab`s |
| `Table` | A table's `Row`s |
| `Row` | A table row's `Cell`s and `ColumnHeader`s |
| `Cell` | What is drawn in the cell |
| `Dialog` | What a sheet, an alert or a dialog shows, over the rest of the window |

A `ColumnHeader` is not a container: it holds its text, as a control does. Containers nest up to 16 deep.

This is a list of your own:

```ceesafe frame
let names = ["Alpha", "Beta", "Gamma"];
ui.open(Style.column().id("servers").gap(space(1.0)));
let _ = ui.access(hashId("servers"), AccessRole.List, "Servers".bytes());
for (i in 0..names.length) {
    ui.open(Style.box().id(names[i]).p(space(2.0)));
    let row = ui.access(hashId(names[i]), AccessRole.ListItem, names[i].bytes());
    ui.accessFlag(row, ACCESS_SELECTED, i == 0);
    ui.label(names[i], TextStyle.of());
    ui.close();
}
ui.close();
```

The rows are counted, so a reader says "Beta, 2 of 3".

### Virtual lists

A virtual list draws only the rows in view, so counting them gives the wrong numbers. Say the numbers yourself:

| Call | What it says |
|---|---|
| `ui.accessSize(node, rows, columns)` | A container has `rows` items or rows and `columns` columns, the ones not drawn too |
| `ui.accessPlace(node, row, column)` | An element's place in its container, from 1: an item's `row`, a cell's `row` and `column` |

A 0 leaves a number to be counted. `Controls.virtualList` and `Controls.dataGrid` make these calls for their rows
and cells: see [Lists, grids and charts](./lists-grids-charts.md).

```ceesafe frame
ui.open(Style.column().id("log"));
let list = ui.access(hashId("log"), AccessRole.List, "Log".bytes());
ui.accessSize(list, 100000, 0);
ui.open(Style.box().id("log-row"));
let row = ui.access(hashId("log-row"), AccessRole.ListItem, "Started".bytes());
ui.accessPlace(row, 41, 0);
ui.label("Started", TextStyle.of());
ui.close();
ui.close();
```

`ui.accessContainer()` is the id of the container open around the element being built, or 0 for none. A control
that is part of a container can name itself after it, as a grid's cell does after its row.

## A reader's actions

A screen reader may ask four things of an element (`AccessAction`). The host passes each on with `ui.accessAct`,
and the next frame's controls see it.

| `AccessAction` | What the frame sees |
|---|---|
| `Press` | A press of the element: `ui.pressedOn(id)` is true, and so are `ui.clicked` and `ui.clickedHash` |
| `Focus` | The element has the keyboard focus |
| `Increment` | `ui.accessStep(id)` is 1 more: one step up of a slider or a spin field |
| `Decrement` | `ui.accessStep(id)` is 1 less |

A control of your own that tests `ui.pressedOn` or `ui.clicked` takes a reader's press with no more code. One with a
range adds `ui.accessStep(id)` steps to its value:

```ceesafe
import ceeui;

public fn levelMeter(ui: borrow mut Ui, level: borrow mut f32) {
    let id = hashId("level");
    let steps = ui.accessStep(id);
    if (steps > 0 && level < 10.0) {
        level += 1.0;
    }
    if (steps < 0 && level > 0.0) {
        level -= 1.0;
    }
    ui.open(Style.box().idHash(id).w(Size.fixed(200.0)).h(Size.fixed(16.0)).bg(SLATE_700));
    let node = ui.access(id, AccessRole.Slider, "Level".bytes());
    ui.accessRange(node, 0.0, 10.0, level);
    ui.close();
}
```

An action is input: the frame after it runs at once, so the list the reader is given says what the action did.

## When a reader writes into a text field

A voice control, a password manager and an automation tool write into a field without keys. Three calls take such a
write, and the next frame's field does it as an edit by the user: `.onEdit` runs, and a `FieldBinding` sees the text.

| Call | What the field does |
|---|---|
| `ui.accessSetValue(id, utf8)` | Its whole text is `utf8`. The focus stays where it is |
| `ui.accessSelect(id, caret, anchor)` | It gets the focus, its caret at byte `caret` and the selection's other end at `anchor` |
| `ui.accessInsert(id, utf8)` | `utf8` replaces the selection, or goes in at the caret. An empty text deletes the selection |

- The offsets are bytes of the value the reader was told (`ui.accessValueOf`): of the dots, for a `SecureField`. One
  past the end is the end, and one inside a character is that character's start.
- A field of one line leaves out what cannot be typed into it, a line break too, and what its text has no room for.
- A field without the focus takes an inserted text at its end.
- The same text again is no edit.
- `TextField`, `SecureField`, `TextEditor`, and `Controls.textField`, `textInput` and `textInputEx` take them.
  `textInputEx` keeps a caret and no selection, and `textInput` edits at its end.
- A `SearchPicker`'s field takes them too. A whole text chooses the item it means (its code, its text, or the only item
  that it finds). One that means none, or many, changes nothing while the field has no focus. While it has the focus,
  that text is as typed, and the list opens. Windows gives a field the focus before it writes, when the window is in
  front.
- Each cell of an `EditableTable` that can be edited is told as a text field in its cell, named by its column,
  except a check box. An item's code is a text of its own beside it. A whole text is given to the app at once, as if the user typed and
  kept it, also while the cell is edited, whose edit ends with it. The cell stays as it was when its column does not take
  the text, or the app refuses it. A selection or an
  inserted text begins to edit the cell, and the app gets the text when the edit is kept.
- A `TextEditor` undoes a write as it undoes typing when it had the focus. What was written while it had none is not
  in its history.
- A frame does the writes of one field, in their order, and those of the next field wait for the frame after it. A
  tool that selects in one field, writes there and goes on to another before a frame finds each field with the
  focus and its selection while its text is written.
- Eight writes wait at most, and their texts together are at most 4096 bytes. A call that finds no room returns
  false. `ui.accessWriteRoom()` is how many more may wait: what passes a reader's writes on asks it first.
- A write into a field that the next frame does not draw is dropped.
- From 0.14.0, a text control of your own reads this frame's writes with `ui.accessWriteCount()`,
  `ui.accessWriteAt(i)` (whose `id`, `kind`, `caret` and `anchor` are public on `PendingWrite`), and
  `ui.accessWriteText(w)`.

```ceesafe skip
    ui.accessSelect(hashId("remark"), 0, 5);          // the first five bytes, and the focus
    ui.accessInsert(hashId("remark"), "Dear".bytes()); // in their place
```

`runApp` passes a window's writes on (`takeAccessActions` of `ceeui_desktop`, for a loop of your own). What arrives
from another program depends on the system and on the ceesafec that built the app:

| System | A client can write | Needs ceesafec |
|---|---|---|
| macOS | The whole text, the selection, a text in its place | 0.95.127 |
| Windows | The whole text. Not a selection: UI Automation takes one through a text pattern, which the window does not have | 0.95.131 |
| Linux, FreeBSD | The whole text, the caret and the selection, a text put in or taken out at a place | 0.95.131 |
| Android | The whole text, the selection | 0.95.131 |
| iOS | Nothing: it gives an element no way to be written | |

This was tried in a CeeUI window with each system's own accessibility calls, but not on FreeBSD. No screen reader and no
voice control was tried writing by itself yet.

## Keyboard access

A screen reader's user works an app with the keys, and so do many others.

- Tab and Shift-Tab move the focus through the frame's controls. A control of your own joins them with
  `ui.registerFocusable(id)`.
- Enter or Space presses the focused button, checkbox or radio (`ui.activatedByKey(id)`).
- Up and Down move a list's selection. In a virtual list and a data grid the page keys, Home and End move it too.
- Left and Right open the tab before or after. The open tab is the Tab stop.
- The keys reach menus and the menu bar.

[Input](./input.md) has the keys and the focus in full.

## What each system's reader gets

The host turns the list into what the system asks for. The demo is read and worked by all five readers of this
table, with CeeSafe 0.94.3.

| System | Reader | Through | Known limits |
|---|---|---|---|
| macOS | VoiceOver | NSAccessibility | Only those common to every system, below |
| iOS | VoiceOver | UIAccessibility | A list's row has no place ("3 of 40"): iOS has none to give. A grid's row is read whole |
| Windows | NVDA | UI Automation | NVDA's table keys do not yet step from a grid's row into its cells |
| Linux | Orca | AT-SPI | Orca's table keys do not yet step from a grid's row into its cells |
| Android | TalkBack | Android's accessibility nodes | No focus rectangle: the window's surface is the app's. A grid's row is read whole |
| The web | The browser's | ARIA elements over the canvas | See [The web](./web.md#screen-readers) |

On every system:

- A reader hears a container and the place in it: "list, 6 items", "tab, 2 of 5", a table of 10,001 rows and 4
  columns with its column headers.
- A data grid's rows hold a cell for each column. UI Automation, AT-SPI, AppKit and a web page have each cell at its
  row and column under the column's title. A reader's focus is the row, which says its name.
- Dragging is not there.
- Reading by character in a field works on macOS, and on the web, where a field is a text input of the page. It is
  not there on the other systems.
