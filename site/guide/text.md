# Text

This page covers showing text: labels and their look, writing numbers into text, rich labels, fonts and fallbacks,
wrapping and truncation, and which scripts CeeUI shapes. Editing text is on [Editing text](./editing.md).

## Labels

`ui.label` shows a string. Its second argument, a `TextStyle`, is the label's look. In [views](./views.md) the same label
is `Text("Saved")`, with the look in its modifiers.

```ceesafe frame
ui.label("Saved", TextStyle.of());
ui.label("3 files changed", TextStyle.of().size(14.0).color(SLATE_400));
```

A label is a leaf: it has no `ui.close()`. It is as wide as its text, or as its container when the text wraps.

`ui.labelBytes` takes UTF-8 bytes (`Slice<u8>`) where `ui.label` takes a `StringView`. Use it for text the app
builds or keeps in a buffer.

```ceesafe frame
let name = "report.pdf".bytes();
ui.labelBytes(name, TextStyle.of().bold());
```

## The look of a label

`TextStyle.of()` is the default look: the regular font at 18 points, in a light grey, wrapping at words. Each method
returns a changed copy, so a look can be kept and varied.

```ceesafe frame
let body = TextStyle.of().size(15.0).color(SLATE_300);
ui.label("Total", body);
ui.label("42.00", body.bold().color(WHITE));
ui.label("id 7f3a", body.mono());
```

| Method | What it sets |
|---|---|
| `size(points)` | The font size. `0.0`, the default, is the font preset's size |
| `xs()`, `sm()`, `base()`, `lg()`, `xl()`, `xl2()`, `xl3()` | Tailwind's text sizes: 12, 14, 16, 18, 20, 24 and 30 points |
| `color(rgba)` | The colour, as `0xRRGGBBAA` or a palette constant such as `SLATE_100` |
| `bold()` | The bold face (`FONT_BOLD`) |
| `regular()` | Not bold, in a container whose look is bold |
| `italic()` | The slanted face. `italic(false)` is upright, in a container whose look is slanted |
| `mono()` | The monospaced face (`FONT_MONO`) |
| `strikethrough()`, `underline()` | A line through the text, or under it, in its colour. With `false` there is none, in a container whose look has one |
| `font(id)` | A font id (`FONT_18`, `FONT_MONO`, ...) or a size preset (`TEXT_LG`, ...) |
| `tracking(points)` | Space added between letters |
| `leading(points)` | The line height. `0.0`, the default, is the font's own |
| `align(TextAlign)` | Where the lines sit in the label's box |
| `wrap(TextWrap)` | How lines break |
| `clamp(lines)` | The most lines shown; the last ends in `...` when text is left out |

`bold()`, `italic()` and `mono()` go together: `mono().bold().italic()` is the monospaced font's bold slanted face.
`bold()` and `mono()` win over `font(id)`. Letters that the slanted face lacks, such as the Arabic ones in macOS's
Arial, are drawn upright, as they are in plain text.

`TextStyle.inherit()` begins a look that takes what it leaves unset from its containers: see
[Looks that containers give](#looks-that-containers-give).

### Looks that containers give

A container can give the text inside it a look, with `Style.text(look)`. A label whose look is `TextStyle.inherit()…`,
at any depth inside, takes what that look sets wherever its own sets nothing, as text inherits its font and colour
in CSS. `ui.text(s)` is a label with nothing of its own, all its look from its containers. A container inside whose
look is `TextStyle.inherit()…` adds to the one around it; its look ends with it.

When neither the label nor a container sets a colour, a look that inherits has the theme's ink: light in dark mode, and
`SLATE_900` otherwise. So has a view's `Text`. An app that draws a dark page says so with `ui.setDarkMode(true)`.

`TextStyle.of()` is a whole look of its own: what it leaves unset is the default (light grey in both themes), whatever
the containers give. CeeUI's
controls draw their text that way, so a container's look never changes a button's or a text field's text.

```ceesafe frame
ui.open(Style.column().p(space(4.0)).gap(space(1.0)).text(TextStyle.of().sm().color(SLATE_300)));
ui.text("Ada Lovelace");                          // 14 points, SLATE_300
ui.label("+44 20 7946 0000", TextStyle.inherit().xs()); // 12 points, still SLATE_300
ui.open(Style.row().text(TextStyle.inherit().bold().color(WHITE)));
ui.text("Online");                                // bold, white, 14 points
ui.close();
ui.close();
```

### Alignment

```ceesafe frame
ui.open(Style.column().w(Size.fixed(240.0)));
ui.label("Centered over the column", TextStyle.of().align(TextAlign.Center));
ui.close();
```

| `TextAlign` | Where the lines sit |
|---|---|
| `Start` | The side the paragraph starts from: left, or right for a right-to-left paragraph. The default |
| `Left` | The left |
| `Center` | The middle |
| `Right` | The right |

### Tracking and line height

```ceesafe frame
ui.label("PRO", TextStyle.of().size(12.0).tracking(2.0));
ui.label("Two lines of text set a little further apart than the font would.", TextStyle.of().size(16.0).leading(26.0));
```

## Numbers in text

`ui.labelFormat` takes an interpolated string, and writes it into the frame's own text: it needs no buffer and allocates
nothing. The view is `FormatText($"{unread} unread")`.

```ceesafe frame
let unread: u64 = 12;
ui.labelFormat($"{unread} unread", TextStyle.of());
```

A text put together in steps goes into an array on the stack, with a `TextWriter`, and what was written to
`ui.labelBytes`. What does not fit in the array is left out.

| Call | What it writes |
|---|---|
| `w.text("...")` | A string |
| `w.byte('%')` | One byte |
| `w.decimal(n)` | A `u64` in decimal |
| `w.signed(n)` | An `i64` in decimal, with its sign |
| `w.format($"{n} unread")` | An interpolated string: each `{name}` or `{name.field}` as its value, `{price:.2}` with two decimals |
| `Format.fixed(mut w, value, decimals)` | An `f32` with that many digits after the point (0 to 6) |
| `Format.padded(mut w, value, width, fill)` | An `i64` padded on the left to at least `width` characters |

```ceesafe frame
let seconds: i64 = 7;
let ratio: f32 = 0.8125;
var buffer = [0u8; 32];
var w = TextWriter.create(mut buffer[..]);
w.text("0:");
Format.padded(mut w, seconds, 2, '0');
w.text("  ");
Format.fixed(mut w, ratio * 100.0, 1);
w.byte('%');
ui.labelBytes(w.written(), TextStyle.of().mono());
```

This label reads `0:07  81.3%`. Other integer types are converted first: `w.decimal(count as u64)`.

## Rich labels

`ui.richLabel` shows one paragraph in several looks. Each `RichRun` is a run: a number of bytes and their look.
The runs follow one another from the start of the text.

```ceesafe frame
let text = "Press Ctrl-S to save.";
let plain = TextStyle.of().color(SLATE_300);
let styles = [
    RichRun.of(6, plain),
    RichRun.of(6, plain.mono().color(AMBER_400)),
    RichRun.of(9, plain),
];
ui.richLabel(text.bytes(), plain, styles[..]);
```

- A run gives its bytes their font, size, colour, letter spacing, and a line through or under them.
- Alignment, wrapping, line height and line clamp come from the second argument, the paragraph's look.
- Bytes past the last run are drawn in the paragraph's look. A rich label has at most 64 runs.
- The runs wrap together as one paragraph and share a baseline on each line.

A run's length is in bytes of UTF-8, not characters.

### Links

A run whose look has `.link(id)` is pressed where it is drawn, like an element named `id`: `ui.clicked(id)` says so.
A link that wraps is pressed on each of its lines. A screen reader finds it as a button named by its text, and
activating it presses it. The look is yours: give a link its colour.

```ceesafe frame
let text = "Read our Privacy Policy.";
let plain = TextStyle.of().size(14.0).color(SLATE_400);
let styles = [
    RichRun.of(9, plain),
    RichRun.of(14, plain.color(BLUE_400).link("privacy")),
];
if (ui.clicked("privacy")) {
    // open the policy
}
ui.richLabel(text.bytes(), plain, styles[..]);
```

`.link(id)` on a plain label's look makes the whole label one.

## Wrapping

A label wraps at words by default: when its container is narrower than the text, lines break to fit.

```ceesafe frame
ui.open(Style.column().w(Size.fixed(200.0)));
ui.label("A long sentence breaks into as many lines as the column's width needs.", TextStyle.of());
ui.label("This one stays on one line and runs past the column.", TextStyle.of().wrap(TextWrap.None));
ui.close();
```

| `TextWrap` | How lines break |
|---|---|
| `Words` | Where a line may break (UAX #14), to fit the label's width. The default |
| `Newlines` | Only at the text's own newlines |
| `None` | The text keeps its own width and is not broken to fit |

Lines break at the opportunities of Unicode's line breaking algorithm. CJK text breaks between ideographs, and a
line may break after a hyphen.

## Truncation

`clamp(n)` keeps at most `n` lines. When text is left out, the last line is cut to fit and ends in `...`.
`clamp(1)` truncates to one line.

```ceesafe frame
ui.open(Style.column().w(Size.fixed(200.0)));
ui.label("A file name that is far too long for its column.txt", TextStyle.of().clamp(1));
ui.label("A description that may run on for several lines but shows two of them at most.", TextStyle.of().clamp(2));
ui.close();
```

The cut falls between grapheme clusters, never inside a character. It may fall inside a word, so a file name or a link with no spaces
is cut too, and a clamped text never holds its row wider than the room there is. Clamping applies to text that wraps, so leave
`wrap` at `TextWrap.Words`.

## Fonts

CeeUI reads and draws TrueType and OpenType (CFF) fonts itself, from single fonts and collections (`.ttc`). The
host loads fonts into the `Raster` before the first frame, each under a font id. A label names a font by that id.

| Font id | What a host loads there | Size when `size` is not set |
|---|---|---|
| `FONT_18` | The regular face. Also `TEXT_SM` and `TEXT_BASE` | 18 |
| `FONT_20` | Also `TEXT_LG` | 20 |
| `FONT_22` | Also `TEXT_XL` | 22 |
| `FONT_24` | Also `TEXT_2XL` | 24 |
| `FONT_BOLD` | The bold face, which `bold()` uses | 18 |
| `FONT_MONO` | The monospaced face, which `mono()` uses | 18 |
| `FONT_ITALIC` | The slanted face, which `italic()` uses | The preset's |
| `FONT_BOLD_ITALIC` | The bold slanted face | 18 |
| `FONT_MONO_BOLD`, `FONT_MONO_ITALIC`, `FONT_MONO_BOLD_ITALIC` | The monospaced font's other faces | 18 |

A font id with nothing loaded uses the font under id 0, `FONT_18`. The slanted faces and the monospaced font's take the
nearest one loaded first: `FONT_BOLD` for `FONT_BOLD_ITALIC`, and `FONT_MONO` for its bold and slanted faces. So a host that loads three faces (regular, bold
and monospaced) serves every id, and `TextStyle.of().font(TEXT_XL)` is the regular face at 22 points.

```ceesafe frame
ui.label("Heading", TextStyle.of().font(TEXT_2XL));
ui.label("let x = 1;", TextStyle.of().font(FONT_MONO).size(14.0));
```

### Loading fonts

`Raster.loadFont` takes a font id and the bytes of a font file, and copies them. It returns false when the font
does not parse or does not fit the Raster's font memory.

```ceesafe
import ceeui;

public fn loadFaces(raster: borrow mut Raster, regular: Slice<u8>, bold: Slice<u8>, mono: Slice<u8>) -> bool {
    return raster.loadFont(FONT_18, regular) && raster.loadFont(FONT_BOLD, bold) &&
        raster.loadFont(FONT_MONO, mono);
}
```

`raster.loadFontFace(id, bytes, face)` loads one face of a collection. It copies the whole file, as the faces share
tables. `raster.shareFont(id, from, face)` loads another face of the file loaded as `from` without a second copy, and
`raster.shareFont(id, from)` the same face again.

`raster.setFontSlant(id, slant)` leans the font loaded as `id` to the right, by `slant` for each unit of height. With
`shareFont` it makes a slanted face for a font that has none:

```ceesafe
import ceeui;

public fn leanRegular(raster: borrow mut Raster) -> bool {
    return raster.shareFont(FONT_ITALIC, FONT_18) && raster.setFontSlant(FONT_ITALIC, 0.21);
}
```

From 0.12.0, `raster.setFontBold(id, ems)` thickens the strokes of the font loaded as `id` by `ems` of the text's size,
for a font that has no bold face. Letters stay as far apart as they were, so a monospaced font keeps its columns,
and block elements (`U+2580` to `U+259F`) stay as they are:

```ceesafe
import ceeui;

public fn thickenMono(raster: borrow mut Raster) -> bool {
    return raster.shareFont(FONT_MONO_BOLD, FONT_MONO) && raster.setFontBold(FONT_MONO_BOLD, 0.04);
}
```

From 0.12.0, `raster.unloadFont(id)` lets go of a font between two frames, as when the user chose another: its place, one
of 32, and its bytes are free again.

A variable font holds every weight in one file, along a weight axis. `raster.setFontWeight(id, weight)` draws the
font loaded as `id` at that weight (400 regular, 700 bold): its glyphs' outlines and advances follow the font's
variations. It returns false when the font has no weight axis, and leaves the font as it was.

```ceesafe
import ceeui;

public fn loadVariable(raster: borrow mut Raster, font: Slice<u8>) -> bool {
    return raster.loadFont(FONT_18, font) && raster.loadFont(FONT_BOLD, font) && raster.setFontWeight(FONT_BOLD, 700);
}
```

A desktop app does not call these itself. `ceeui-desktop`'s `loadSystemFonts` finds a
regular, a bold and a monospaced face among the system's fonts and loads them:

```ceesafe skip
    if (!loadSystemFonts(mut raster)) {
        return 1; // no fonts to draw text with
    }
```

The slanted faces and the bold monospaced one are loaded by `SystemStyles`, when a frame first has text in them: see
[A desktop host](./desktop.md#fonts). `runApp` does both.

[A desktop host](./desktop.md) and [The web](./web.md) say how each host gets its fonts.

### Fallback fonts

A character the run's font lacks is taken from a fallback chain: a list of font ids, tried in order. With a CJK
font in the chain, Chinese, Japanese and Korean draw inside a Latin run.

```ceesafe
import ceeui;

const FONT_CJK: u32 = 6;
const FONT_EMOJI: u32 = 7;

public fn loadFallbacks(raster: borrow mut Raster, cjk: Slice<u8>, emoji: Slice<u8>) -> bool {
    if (!raster.loadFont(FONT_CJK, cjk) || !raster.loadFont(FONT_EMOJI, emoji)) {
        return false;
    }
    let chain = [FONT_CJK, FONT_EMOJI];
    raster.setFallbacks(chain[..]);
    return true;
}
```

The chain holds up to 24 fonts. A character no font has is drawn as the missing-glyph box of the run's font.

A font that is there for one script only is added with `raster.addFallbackFor(id, cp)`, where `cp` is any character of it.
Text in another script comes from it only when no other font in the chain has the character. Signs, emoji and Latin letters
belong to no script here, and come from the first font that has them.

### System fonts as fallbacks

The `ceeui-fonts` package finds fallbacks among the operating system's own fonts, so a host need not ship
them. After a frame is laid out, `SystemFonts.supplyFrame` looks at the frame's text, loads a system face for each
character the loaded fonts lack, and adds it to the fallback chain. It returns how many faces it loaded; when that
is not zero, the host lays the frame out again.

Each face serves the script it was found for: Greek, Cyrillic, Hebrew, Arabic, each script of India, Korean, Chinese and
Japanese together, and so on. When a face that was found for a rare sign has Arabic letters too, Arabic text still gets the
face that is best for Arabic. From 0.12.0 that is one that joins the letters, where the system has one.

```ceesafe skip
    var systemFonts = SystemFonts.create();
    loop {
        // ...events, the frame, layout...
        if (systemFonts.supplyFrame(mut raster, pane.ui) > 0) {
            // a font was loaded: lay the frame out again with it
        }
        // ...draw...
    }
```

The catalog of system fonts is built the first time a character is missing, not at startup.
`SystemFonts.supply(mut raster, utf8, fontId)` does the same for one text. `ceeui-fonts` reads files, which
the `ceeui` package itself does not, so it is for hosts with a file system.

Characters for private use (`U+E000` to `U+F8FF`, and from `U+F0000`) mean something else in every font, so none is looked for
and they are boxes. A terminal, whose shell may draw icons with them, names the fonts to take them from, before its first
frame. A name is a part of the font's file name. A character comes from the first font that has it, and no other text takes
anything from these fonts:

```ceesafe skip
    systemFonts.privateUseFrom(["SymbolsNerdFontMono", "NerdFontMono", "NerdFont"][..])!;
```

`runApp` keeps its `SystemFonts` to itself, so an app that needs this has [its own loop](./desktop.md#before-the-loop). It can
also load such a font itself in `start`, with `raster.loadFont` and `raster.addPrivateFallback`.

### A font by its name

From 0.12.0, `SystemFonts.loadFamily` loads an installed font by the name that people know it by, for a setting such as an
editor's. It takes four font ids, for the regular, bold, slanted, and bold slanted faces:

```ceesafe skip
const FONT_CODE: u32 = 10;

    var fonts = SystemFonts.create();
    if (!fonts.loadFamily(mut raster, "JetBrains Mono", [FONT_CODE, FONT_CODE + 1, FONT_CODE + 2, FONT_CODE + 3])) {
        // no font of this name is installed, or it does not fit
    }
```

Large and small ASCII letters are the same in a name, and a face's whole name works too, as "Menlo Bold". Where the family
has no slanted face, the upright one leans. Where it has no bold one, the nearest has its strokes thickened. A last
argument gives the regular text another weight than 400. Use ids from 6 to 63: `SystemFonts` gives those from 64 on to the
fallback fonts that it loads. A family takes four of the Raster's 32 places for fonts: before another takes its ids, let
go of each with `raster.unloadFont`.

`fonts.findFamily(name, weight, italic)` only tells which file has the family's nearest face, and which face of the file it
is, for a program that loads it itself with `raster.loadFontFace`. The names are read from the files at each call, so ask
when a setting changes and not in every frame.

### Icons beside letters

Icons of a font often stand on the baseline and are as high as the text's size, so they look too high beside letters.
`raster.setFontRise(id, ems)` moves the glyphs that other text takes from the font. With `raster.setFontRise(FONT_ICONS, -0.12)`
they stand 0.12 of the text's size lower, about 1.5 points beside letters of 13 points.

## What text CeeUI handles

CeeUI shapes, breaks and draws text itself, on every platform alike. It does not call the system's text
engine.

| Area | What is handled |
|---|---|
| Fonts | TrueType and OpenType (CFF), single fonts and collections (`.ttc`), CID-keyed CJK fonts included |
| OpenType shaping | The font's GSUB and GPOS lookups for the run's script: ligatures, contextual alternates, kerning, combining marks placed by the font's anchors |
| Arabic | Joining forms (isolated, final, medial, initial), ZWJ and ZWNJ honoured, also where the look changes inside a word, and cursive attachment as Nastaliq uses |
| Indic scripts | Devanagari, Bengali, Gurmukhi, Gujarati, Oriya, Tamil, Telugu, Kannada and Malayalam: syllables, reordering, half, below and post-base forms, conjuncts, two-part vowels |
| Bidirectional text | The Unicode Bidirectional Algorithm (UAX #9) on each line: right-to-left text inside a left-to-right line, mirrored brackets. A line reads in the same order whichever of its words have a look of their own, up to 512 characters and 96 pieces |
| Colour emoji | Bitmap emoji fonts (sbix, with a Mac's PNG pictures or an iPhone's emjc ones; CBDT) and COLR fonts, versions 0 and 1; emoji sequences (ZWJ families, skin tones, flags, keycaps) |
| Line breaking | UAX #14 break opportunities |
| Grapheme clusters | UAX #29: the caret, Backspace and line clamping move a whole cluster (an accented letter, a flag, an emoji sequence) |
| Words | UAX #29 word boundaries, used by word selection and word movement |

The Indic shaper is ported from HarfBuzz's, and the tests compare its glyphs and positions with HarfBuzz's own.
Line breaking, grapheme clusters, words and bidirectional text pass Unicode 16's test files.

A paragraph whose first strong character is right to left starts at the right, with `TextAlign.Start`:

```ceesafe frame
ui.open(Style.column().w(Size.fixed(240.0)));
ui.label("שלום עולם", TextStyle.of());
ui.label("Hello, world", TextStyle.of());
ui.close();
```

The first label sits at the column's right edge and the second at its left. Drawing these scripts needs a font
that has them, loaded or in the fallback chain.
