# Drawing: paths, images, effects

This page covers what an element can draw besides a background and text: vector paths, icons, images, gradients,
shadows, filters, opacity, blend modes and transforms. It ends with how frames reach the screen: the pixel ratio,
incremental rendering, and the GPU backends.

Everything here is an option of `Style`, or one call on the `Ui`. [Styles](./styles.md) covers colors, borders, corners
and the state variants.

## Vector paths

`PathBuilder` writes a path into a byte buffer that you own. `ui.path` draws those bytes in an element's box,
clipped to it.

```ceesafe frame
var bytes = [0u8; 128];
var p = PathBuilder.over(mut bytes[..]);
p.moveTo(24.0, 4.0);
p.lineTo(44.0, 44.0);
p.lineTo(4.0, 44.0);
p.close();
ui.path(
    Style.box().w(Size.fixed(48.0)).h(Size.fixed(48.0)),
    p.bytes(),
    PathLook.fill(Color.hex(AMBER_500)),
);
```

Coordinates are in points from the top-left corner of the element. The element is laid out like any other, so the
style gives it its size.

| `PathBuilder` call | What it adds |
|---|---|
| `moveTo(x, y)` | Starts a subpath |
| `lineTo(x, y)` | A straight line |
| `quadTo(cx, cy, x, y)` | A quadratic Bézier curve |
| `cubicTo(c1x, c1y, c2x, c2y, x, y)` | A cubic Bézier curve |
| `close()` | A line back to the start of the subpath |
| `rect(x, y, w, h)` | A rectangle, as a closed subpath |
| `circle(cx, cy, radius)` | A circle, as a closed subpath |
| `svg(data)` | The subpaths of SVG path data (a `<path>`'s `d`); false when it is not path data |
| `clear()` | Empties the path, to build another in the same buffer |

A verb takes 1 byte and each coordinate 4. When the buffer is too small the path is cut short at the last whole
verb, and `p.overflowed` is true.

### Icons from SVG path data

`svg` reads SVG path data: every command, absolute and relative (`M L H V C S Q T A Z`), with arcs made into cubic
curves. An icon set's paths (Feather's, Lucide's, Material's) draw as they are, in the icon's own coordinates: give
the look the icon's view box.

```ceesafe frame
var bytes = [0u8; 1024];
var p = PathBuilder.over(mut bytes[..]);
// Feather's "phone".
let ok = p.svg("M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z");
ui.path(
    Style.box().w(Size.fixed(48.0)).h(Size.fixed(48.0)),
    p.bytes(),
    PathLook.stroke(Color.hex(SKY_500), 2.0).viewBox(24.0, 24.0),
);
```

### Icons from SVG files

The package `ceeui-svg` reads whole SVG files: an icon with several shapes, in colours of their own. `SvgIcon.read` makes an
icon of the file's text, once, and the view `Svg(icon)` draws it, sharp at any size.

```ceesafe program
import ceeui;
import ceeui_desktop;
import ceeui_svg;

struct App {
    disc: SvgIcon?;
}

impl WindowApp for App {
    fn frame(borrow mut this, ui: borrow mut Ui, _metrics: borrow Raster) {
        match (borrow this.disc) {
            Some(disc) => { discs(disc, mut ui); }
            null => {}
        }
    }
}

@builder fn discs(disc: borrow SvgIcon, ui: borrow mut Ui) {
    HStack {
        Svg(disc);
        Svg(disc).size(48.0).foregroundColor(Color.orange);
        Svg(disc).size(48.0).template().accessibilityLabel("A disc");
    }
        .padding(16.0);
}

fn main() -> i32 {
    let file = """
        <svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" fill="#0ea5e9"/>
        <path d="M8 12l3 3 5-6" fill="none" stroke="currentColor" stroke-width="2"/></svg>
        """;
    var app = App { disc: SvgIcon.read(file) };
    return runApp("Icons", 320, 200, mut app);
}
```

```toml
ceeui_svg = { git = "https://github.com/CeeSafe/CeeUI.git", branch = "main", dir = "ceeui-svg" }
```

| Modifier | What it does |
|---|---|
| None | The size the file gives: its `width` and `height`, else its view box's |
| `size(points)`, `frame(width, height)` | As large as fits there, its shape kept, in the middle |
| `foregroundColor(color)` | What the file draws in `currentColor`. Without it, the text's colour |
| `template()` | All of the icon in that one colour |
| `accessibilityLabel(name)` | What a screen reader calls it. Without it, it is passed over |

For the modifiers that every view has, put the icon in a stack. `icon.width` and `icon.height` are the size the file gives.

It reads `path`, `rect`, `circle`, `ellipse`, `line`, `polyline` and `polygon`, `g`, `use`, `symbol` and nested `svg`,
`text`, transforms, view boxes, `fill`, `stroke` and their opacity, the colours CSS names, and style sheets by class.

- **Gradients** are drawn as the file has them, linear and radial, with their units, transforms, spread and links. Two things
  differ: a radial one spreads from its centre, whatever `fx` and `fy` say, and of more than 32 stops the first 31 and the
  last are drawn. `template()` keeps only how see-through each stop is.
- **Lines have round ends and joins**, whatever the file says, as every CeeUI path has. Dashes are drawn as a whole line.
- **Text** is drawn in the app's own fonts, whatever `font-family` says but for a monospaced one, so it may be wider or
  narrower than in a browser. Its size, weight, slant, colour, `text-anchor` and `dominant-baseline` are read. A `<tspan>`
  with an `x` or `y` is a text of its own; another one looks like the text before it.
- **What a text does not have:** an outline, more than the first colour of a gradient, and letters stretched by a transform
  that stretches the picture one way. One that a transform turns or slants is left out, as is one along a path.
- **Left out:** pictures, clips, masks, patterns, markers and filters, and what `mix-blend-mode` blends with the rest.
  A blurred shadow is drawn with a hard edge.
- **A view box is always shown whole, in the middle**: `preserveAspectRatio` is not read.

`read` gives null for a file that is no SVG or draws nothing, and for one with more than 96 shapes, 32 KiB of paths and
gradients or 4096 elements. Of its texts an icon has the first 32, as far as those 32 KiB have room for them; the others are left
out. In a frame each shape takes one element, and each text four. Its paths share the room for the frame's texts, 32 bytes for each
of `AppRoom.elements`: 128 KiB in a new app. Many detailed icons at once need more.
`icon.shapeCount()`, `icon.textCount()` and `icon.byteCount()` say what one icon takes of both. An icon of only text has no shape,
so ask before `shapeAt(0)`. `SvgIcon.readWithin(text, most)` gives null for
one that takes more than `most` bytes, for files you did not make.

To draw an icon yourself, go through its shapes: `icon.shapeAt(k)` has the path's bytes, its `PathLook`, whether it is in
`currentColor` (`ink`), and its gradient. They go to `ui.path` and `ui.pathInGradient` as they are, in a box of any size.
`icon.textAt(k)`, for `icon.textCount()` texts, has the words, where their baseline is, their size and look, and how many shapes
are drawn before them (`over`). All of it is in the units of a box `icon.boxWidth` by `icon.boxHeight`, from 0, 0; `width` and
`height` are the size in points that the file asks for.

### Fill and stroke

A `PathLook` says how the path is drawn, in one solid color. For a gradient, see [Gradients](#gradients).

| `PathLook` | What it draws |
|---|---|
| `PathLook.fill(color)` | The inside, by the nonzero rule |
| `PathLook.fill(color).withEvenOdd()` | The inside, by the even-odd rule |
| `PathLook.stroke(color, width)` | The outline, `width` wide, with round joins and caps |

The two fill rules differ where subpaths overlap. Under even-odd, a shape inside another is a hole:

```ceesafe frame
var bytes = [0u8; 256];
var p = PathBuilder.over(mut bytes[..]);
p.circle(32.0, 32.0, 28.0);
p.circle(32.0, 32.0, 12.0);
ui.path(
    Style.box().w(Size.fixed(64.0)).h(Size.fixed(64.0)),
    p.bytes(),
    PathLook.fill(Color.hex(SKY_500)).withEvenOdd(),
);
```

A stroke's width is in the path's units:

```ceesafe frame
var bytes = [0u8; 128];
var p = PathBuilder.over(mut bytes[..]);
p.moveTo(4.0, 28.0);
p.cubicTo(20.0, 0.0, 44.0, 56.0, 60.0, 28.0);
ui.path(
    Style.box().w(Size.fixed(64.0)).h(Size.fixed(56.0)),
    p.bytes(),
    PathLook.stroke(Color.hex(EMERALD_500), 3.0),
);
```

### The view box

`viewBox(w, h)` stretches a `w` by `h` area, from 0, 0, over the element's box, as SVG's `viewBox` does. The path
is then written once in its own units and drawn at any size.

```ceesafe frame
var bytes = [0u8; 128];
var p = PathBuilder.over(mut bytes[..]);
p.moveTo(5.0, 12.0);
p.lineTo(10.0, 17.0);
p.lineTo(19.0, 7.0);
let look = PathLook.stroke(Color.hex(SLATE_100), 2.0).viewBox(24.0, 24.0);
ui.path(Style.box().w(Size.fixed(16.0)).h(Size.fixed(16.0)), p.bytes(), look);
ui.path(Style.box().w(Size.fixed(48.0)).h(Size.fixed(48.0)), p.bytes(), look);
```

The stroke scales with the view box, since its width is in the path's units.

## Icons

`Style.icon(id, color, stroke)` draws one of the built-in vector icons, centered in the element. A color of 0 is
the default ink, and a stroke of 0 is the default width of 2 points.

```ceesafe frame
ui.open(Style.box().size(Size.fixed(16.0)).icon(ICON_CHECK, EMERALD_500, 0.0));
ui.close();
ui.open(Style.box().size(Size.fixed(24.0)).icon(ICON_CLOSE, 0, 3.0));
ui.close();
```

| Constant | Icon |
|---|---|
| `ICON_CHECK` | A check mark |
| `ICON_CHEVRON_DOWN` | A chevron pointing down |
| `ICON_CHEVRON_RIGHT` | A chevron pointing right |
| `ICON_CLOSE` | A cross |
| `ICON_PLUS` | A plus sign |
| `ICON_MINUS` | A minus sign |
| `ICON_DOT` | A dot |

These are the icons the built-in controls use. For any other icon, draw a path with a view box.

## Images

An image lives in the `Raster`, under a handle: a `u32` that you choose, not 0. `Style.image(handle)` draws it
stretched over the element's box.

```ceesafe frame
ui.open(Style.box().w(Size.fixed(160.0)).h(Size.fixed(90.0)).rounded(Radius.Lg).clip().image(7));
ui.close();
```

`loadImage` decodes a PNG, a JPEG, a GIF or a BMP into the raster. It runs once, in the host or at startup, not in the frame.
CeeUI reads no files itself: the caller gives it the file's bytes.

```ceesafe
import ceeui;

const PHOTO: u32 = 7;

public fn loadPhoto(raster: borrow mut Raster, file: Slice<u8>, scratch: SliceMut<u8>) -> bool {
    return match (loadImage(mut raster, PHOTO, file, mut scratch)) {
        Ok(info) => info.w > 0 && info.h > 0,
        Err(_) => false,
    };
}
```

Decoding allocates nothing. A PNG needs scratch bytes for its inflated rows, a JPEG for its coefficients and
samples, and a GIF for its code tables, and `imageInfo` says how many before you decode:

```ceesafe
import ceeui;

public fn scratchFor(file: Slice<u8>) -> usize {
    return match (imageInfo(file)) {
        Ok(info) => info.scratchBytes,
        Err(_) => 0,
    };
}
```

`ImageInfo` holds the `kind` (`ImageKind.Png`, `Jpeg`, `Gif` or `Bmp`), the size `w` and `h`, and `scratchBytes` (0 for a
BMP). A JPEG is baseline or progressive, with any chroma sampling; a camera's EXIF orientation is applied, so its
`w` and `h` are those of the photo as it is meant to be seen, and its pixels come out upright. Of a GIF, the
first frame is decoded, with its transparent color; an animation does not play. A failure is an `ImageError`:

| `ImageError` | Meaning |
|---|---|
| `NotAnImage` | Not a PNG, a JPEG, a GIF or a BMP |
| `Truncated` | The file ends early |
| `Unsupported` | A valid file using something not supported: BMP RLE, or a JPEG that is CMYK, 12-bit, arithmetic-coded, lossless or hierarchical, or a GIF with no color table |
| `Corrupt` | Malformed data |
| `TooSmall` | The scratch is too small, or the raster has no room for the image |

The raster's room for images is set when it is created: `RasterCapacity.images` (32 by default) and
`RasterCapacity.imagePixels` (262,144 by default, a 512 by 512 image).

### WebP files and icons of Windows

From 0.12.0 the package `ceeui-images` reads WebP files, and the icons (ICO) and cursors (CUR) of Windows. Its functions
take PNG, JPEG, GIF and BMP files too, so a program that opens any image needs only them. They allocate the memory
they need, and like `loadImage` they are not for a frame.

```ceesafe program
import ceeui;
import ceeui_desktop;
import ceeui_images;

const LOGO: u32 = 7;

struct App {
    /// The bytes of a file.
    logo: Vector<u8>;
}

impl WindowApp for App {
    fn frame(borrow mut this, ui: borrow mut Ui, _metrics: borrow Raster) {
        ui.open(Style.box().w(Size.fixed(160.0)).h(Size.fixed(90.0)).image(LOGO));
        ui.close();
    }

    fn start(borrow mut this, _ui: borrow mut Ui, _window: borrow mut Window, raster: borrow mut Raster) {
        if (loadImageFile(mut raster, LOGO, this.logo.view()).isErr()) { Console.writeLine("No logo"); }
    }
}

fn main() -> i32 {
    var app = App { logo: Vector<u8>.create() };
    return runApp("Logo", 320, 200, mut app);
}
```

| Function | What it does |
|---|---|
| `imageFileSize(bytes)` | The size, `w` and `h`, without decoding |
| `readImageFile(bytes)` | The image as `w`, `h` and `pixels`, a `Vector<u32>` |
| `loadImageFile(mut raster, handle, bytes)` | Reads the image into the raster under `handle` |

A WebP is read with loss or without, and with its transparency. Of one that moves, the first frame is read, and colour
profiles are left alone. Of an ICO or a CUR, the largest image is read. A small file can say that it is huge:
`readImageFile` reads no image of more than 67,108,864 pixels, or of more than its second argument says, and gives
`TooSmall`. A WebP that is damaged or ends early is `Corrupt`, but one with loss that ends early may give an image whose
rest is wrong.

```toml
ceeui_images = { git = "https://github.com/CeeSafe/CeeUI.git", branch = "main", dir = "ceeui-images" }
```

An app that makes its own pixels registers an image and fills it:

```ceesafe
import ceeui;

/// A 16 by 16 checkerboard under handle 3.
public fn makeChecker(raster: borrow mut Raster) -> bool {
    if (!raster.addImage(3, 16, 16)) {
        return false;
    }
    for (y in 0usize..16) {
        for (x in 0usize..16) {
            let light = (x / 4 + y / 4) % 2 == 0;
            raster.setImagePixel(3, x, y, if (light) 0xFFE2E8F0 else 0xFF475569);
        }
    }
    return true;
}
```

A pixel is `0xAABBGGRR` with straight alpha. `raster.removeImage(handle)` frees a handle, so a picture that changes
can be replaced. An image whose pixels changed is redrawn on the next frame.

An image is drawn fastest at its own size: as many pixels wide and high as its element is in points times the pixel ratio,
and on whole pixels. Its pixels are then copied. At another size each one is mixed from several.

## Gradients

A path is filled or outlined with a gradient by `ui.pathInGradient`, or as a view by `PathOf(bytes).fillGradient`. The gradient is a
`PathGradient`, of up to 32 stops. It runs over the element's box. With `placedBy` it lies where you put it in the path's
units: a linear one runs from (0, 0) to (1, 0) and a radial one from (0, 0) to 1 around it, before the transform moves them.

```ceesafe frame
var bytes = [0u8; 256];
var p = PathBuilder.over(mut bytes[..]);
p.circle(12.0, 12.0, 10.0);
let stops = [
    GradientStop { color: Color.hex(WHITE), position: 0.0 },
    GradientStop { color: Color.hex(SKY_500), position: 1.0 },
];
// A light from the upper left: around (8, 8), out to 14.
let light = Affine2.translation(8.0, 8.0).after(Affine2.scaling(14.0, 14.0));
match (PathGradient.through(stops[..], GradientDir.Radial)) {
    Some(gradient) => {
        ui.pathInGradient(
            Style.box().w(Size.fixed(48.0)).h(Size.fixed(48.0)),
            p.bytes(),
            PathLook.fill(Color.hex(SKY_500)).viewBox(24.0, 24.0),
            gradient.placedBy(light),
        );
    }
    null => {} // no stops
}
```

`Style.gradient(dir, from, to)` fills the element with a gradient between two colors.

```ceesafe frame
ui.open(Style.box().w(Size.fixed(160.0)).h(Size.fixed(48.0)).rounded(Radius.Lg)
    .gradient(GradientDir.ToRight, SKY_500, AMBER_500));
ui.close();
```

| `GradientDir` | Direction |
|---|---|
| `ToTop`, `ToRight`, `ToBottom`, `ToLeft` | Toward a side |
| `ToTopRight`, `ToBottomRight`, `ToBottomLeft`, `ToTopLeft` | Toward a corner |
| `Horizontal`, `Vertical` | Left to right, top to bottom |
| `Radial` | From the center outward |

Three more calls refine a gradient. Each needs `gradient` before it.

| Call | What it does |
|---|---|
| `via(color)` | A color between the two; up to six, evenly spaced in the order given |
| `stops(fromPct, viaPct, toPct)` | Where each color sits, in percent. 0 keeps the default: 0, the midpoint, 100 |
| `gradientAngle(degrees)` | A CSS angle instead of a direction: 0 is to the top, 90 to the right |

```ceesafe frame
ui.open(Style.box().w(Size.fixed(160.0)).h(Size.fixed(48.0)).rounded(Radius.Lg)
    .gradient(GradientDir.ToRight, EMERALD_500, EMERALD_500).via(SLATE_950).stops(20.0, 50.0, 80.0));
ui.close();
ui.open(Style.box().w(Size.fixed(96.0)).h(Size.fixed(96.0)).rounded(Radius.Full)
    .gradient(GradientDir.Radial, AMBER_500, ROSE_500));
ui.close();
ui.open(Style.box().w(Size.fixed(160.0)).h(Size.fixed(48.0))
    .gradient(GradientDir.ToRight, VIOLET_500, CYAN_500).gradientAngle(135.0));
ui.close();
```

## Shadows and rings

`Style.shadow(size)` draws a drop shadow under the element.

```ceesafe frame
ui.open(Style.box().p(space(4.0)).bg(SLATE_800).rounded(Radius.Lg).shadow(ShadowSize.Lg));
ui.label("A raised card", TextStyle.of().color(SLATE_100));
ui.close();
```

| `ShadowSize` | Offset down | Blur |
|---|---|---|
| `Sm` | 1 | 3 |
| `Md` | 4 | 8 |
| `Lg` | 10 | 16 |
| `Xl` | 20 | 28 |

The shadow is black at about 27% opacity. `shadowColor(color)` changes it:

```ceesafe frame
ui.open(Style.box().p(space(4.0)).bg(BLUE_600).rounded(Radius.Lg).shadow(ShadowSize.Xl)
    .shadowColor(withAlpha(BLUE_500, 120)));
ui.label("A glow", TextStyle.of().color(WHITE));
ui.close();
```

`Style.ring(width, color, offset)` draws an outline outside the element, `offset` points away from its edge. It
takes no room in the layout. The built-in button shows its focus with one.

```ceesafe frame
ui.open(Style.box().p(space(3.0)).bg(SLATE_700).rounded(Radius.Md).ring(2.0, BLUE_400, 2.0));
ui.label("Focused", TextStyle.of().color(SLATE_100));
ui.close();
```

## Blur and filters

A filter applies to an element and everything inside it. An element has one filter: the last one set.

| Call | What it does |
|---|---|
| `blur(radius)` | Blurs by `radius` |
| `grayscale()` | Removes the color |
| `brightness(factor)` | Multiplies the brightness: below 1 darkens, above 1 brightens |

```ceesafe frame
ui.open(Style.row().gap(space(3.0)));
ui.open(Style.box().p(space(3.0)).bg(ROSE_500).rounded(Radius.Md).blur(4.0));
ui.label("Blurred", TextStyle.of().color(WHITE));
ui.close();
ui.open(Style.box().p(space(3.0)).bg(ROSE_500).rounded(Radius.Md).grayscale());
ui.label("Gray", TextStyle.of().color(WHITE));
ui.close();
ui.open(Style.box().p(space(3.0)).bg(ROSE_500).rounded(Radius.Md).brightness(0.6));
ui.label("Dimmed", TextStyle.of().color(WHITE));
ui.close();
ui.close();
```

To combine two filters, nest two elements and give each one.

## Opacity

`Style.opacity(o)` draws the element and its children as one layer at opacity `o`, between 0 and 1.

```ceesafe frame
ui.open(Style.box().p(space(3.0)).bg(BLUE_600).rounded(Radius.Md).opacity(0.5));
ui.label("Half there", TextStyle.of().color(WHITE));
ui.close();
```

A value of 0, or of 1 and above, leaves the element fully opaque: 0 means "not set". To hide an element, do not
declare it.

For one translucent color, give the color an alpha instead: `withAlpha(AMBER_500, 128)`. That costs no layer.

## Blend modes

`Style.blend(mode)` blends the element with what is drawn under it, as CSS `mix-blend-mode` does.

```ceesafe frame
ui.open(Style.box().w(Size.fixed(88.0)).h(Size.fixed(56.0)).rounded(Radius.Md)
    .gradient(GradientDir.ToBottomRight, SKY_500, AMBER_500).clip());
ui.open(Style.box().blend(BlendMode.Multiply).w(Size.fixed(40.0)).h(Size.fixed(40.0)).mt(8.0).ml(24.0)
    .bg(ROSE_500).rounded(Radius.Full));
ui.close();
ui.close();
```

| Group | `BlendMode` |
|---|---|
| Darkening | `Multiply`, `Darken`, `ColorBurn` |
| Lightening | `Screen`, `Lighten`, `ColorDodge`, `Add` |
| Contrast | `Overlay`, `HardLight`, `SoftLight` |
| Difference | `Difference`, `Exclusion`, `Subtract` |
| Color components | `Hue`, `Saturation`, `Color`, `Luminosity` |

`BlendMode.None` is the normal drawing.

## Transforms

A transform changes how an element and its children are drawn. It does not change the layout: the element keeps its
place and size among its siblings.

| Call | What it does |
|---|---|
| `translate(x, y)` | Moves by `x` and `y` points |
| `scale(factor)` | Scales, about the element's center |
| `rotate(degrees)` | Rotates, about the element's center |
| `skew(xDegrees, yDegrees)` | Skews, about the element's center |

```ceesafe frame
ui.open(Style.box().px(space(3.0)).py(space(1.0)).bg(AMBER_500).rounded(Radius.Md).rotate(-6.0));
ui.label("NEW", TextStyle.of().color(SLATE_950));
ui.close();
```

A transform set from the app's state animates when the state changes each frame. Ask for the next frame with
`ui.requestFrame()` while it moves:

```ceesafe
import ceeui;

public struct Spinner {
    public angle: f32;
}

public fn spinnerFrame(ui: borrow mut Ui, app: borrow mut Spinner) {
    app.angle += ui.frameTime() * 180.0;
    ui.requestFrame();
    ui.open(Style.box().size(Size.fixed(24.0)).border(3.0, BLUE_500).rounded(Radius.Md).rotate(app.angle));
    ui.close();
}
```

A transform inside a `hover` or `active` variant, with a `transition`, eases by itself. See [Styles](./styles.md).

```ceesafe frame
ui.open(Style.box().id("lift").p(space(3.0)).bg(SLATE_800).rounded(Radius.Md)
    .transition(TransitionSpec.transformOnly().durationMs(150.0))
    .hover(Style.of().scale(1.05).translate(0.0, -2.0)));
ui.label("Hover me", TextStyle.of().color(SLATE_100));
ui.close();
```

## The pixel ratio

Layout is in points. `Raster.setPixelRatio(ratio)` makes the raster draw `ratio` device pixels for each point, so a
Retina display gets one pixel per pixel. Paths, clips, images, blurs and text are all scaled.

The frame's size is in pixels, so a host sets it to the layout size times the ratio:

```ceesafe
import ceeui;

/// Prepares `raster` for a window of `w` by `h` points on a display of `ratio` pixels per point.
public fn sizeFrame(raster: borrow mut Raster, w: f32, h: f32, ratio: f32) -> bool {
    raster.setPixelRatio(ratio);
    return raster.resize(saturatingTruncate<usize>(w * ratio), saturatingTruncate<usize>(h * ratio));
}
```

`resize` is false when the frame is larger than the capacity the raster was created with. `ceeui-desktop`'s
`Pane` does both for you on every frame; see [A desktop host](./desktop.md).

## Incremental rendering

A `Damage` compares each frame's render commands with those of the frame before, and the raster redraws only the
boxes that changed. The result is that of a full redraw; where a box cuts a slanted or a soft edge, a pixel's color can
differ by 1 of 255.

```ceesafe
import ceeui;

/// Draws `ui`'s frame. False when nothing changed, and the raster still holds the frame.
public fn drawChanged(damage: borrow mut Damage, raster: borrow mut Raster, ui: borrow Ui) -> bool {
    return damage.render(mut raster, ui, Color.hex(SLATE_950));
}
```

| What changed | What is redrawn |
|---|---|
| Nothing | Nothing |
| Some commands: they come, go, move or look different | Their old and new areas, cut by the clips around them, as up to four boxes |
| Most of a panel moves up or down by whole pixels, as when it scrolls | Its pixels are moved. Drawn are the rows that come in, and what does not move along |
| The clear color, the size or the ratio | The whole frame |

`damage.invalidate()` forgets the previous frame, so the next one is drawn whole. Call it when the pixels were
lost, or when fonts were loaded and the same commands now draw other glyphs. An app does nothing else for this: it
declares the whole window every frame, and the damage finds what differs.

A panel is moved when it has a clip around it, and nothing in it is turned, scaled or blurred. A scroll by a part of a
pixel draws the panel anew, so an app that keeps its own place in a list rounds it to whole points. So does a panel with
a gradient from top to bottom behind it. `damage.movedPixels()` tells how many pixels the last frame moved. A window has
to show them again, and `redrawn` counts them in.

Before 0.12.0 a command more or less is a full redraw, so one new row, or a hint that opens, draws the whole window.

## The GPU backends

The `Raster` is a software renderer. `ceeui-gpu` (`GpuBackend`, `gpuInit`, `gpuAttach`) draws the same render
commands with the GPU instead, and `ceeui-hosts/gpu` runs the demo with it:

| System | Backend |
|---|---|
| macOS, iOS | Metal |
| Linux, Android | Vulkan |
| Windows | Direct3D 12, or Vulkan with `CEEUI_GPU=vulkan` or when Direct3D 12 cannot start |

A GPU frame also redraws only what `Damage` finds changed; `CEEUI_WHOLE=1` redraws it whole. The frame function
is the same for both renderers, so an app does not choose one in its frame. The GPU host is a demo host, with a
side-by-side check against `Raster`. [Status](./status.md) says what has run where.
