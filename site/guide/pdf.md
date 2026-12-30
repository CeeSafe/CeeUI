# PDF files in a window

This page explains `ceeui-pdf`, which shows a PDF file in a CeeUI window: its pages in a column, scrolled and zoomed, under a bar
to print, share and save it. The system draws the pages, so nothing is shipped with the app.

| System | Pages | Print | Share | Save |
|---|---|---|---|---|
| macOS, iOS, Android | Yes | Yes | Yes | Yes |
| Windows | Yes | Yes | No | Yes |
| Linux | No: `failure()` is `PdfError.Unsupported` | | | |

## A report

```ceesafe program
import ceeui;
import ceeui_desktop;
import ceeui_pdf;

struct Reader {
    pdf: PdfViewer;
}

impl WindowApp for Reader {
    fn start(borrow mut this, _ui: borrow mut Ui, _window: borrow mut Window, _raster: borrow mut Raster) {
        this.pdf.open("report.pdf");
    }

    fn frame(borrow mut this, ui: borrow mut Ui, _metrics: borrow Raster) {
        ui.open(Style.column().w(Size.grow()).h(Size.grow()).p(12.0).gap(12.0).safe(ui.safeArea()));
        if (this.pdf.failure().isSome()) {
            Text("The report cannot be shown.");
        }
        this.pdf.bar(mut ui, "report-bar", PdfBarText { print: "Print", share: "Share", save: "Save" });
        this.pdf.show(mut ui, "report");
        ui.close();
    }

    fn after(borrow mut this, ui: borrow mut Ui, window: borrow mut Window, raster: borrow mut Raster) {
        this.pdf.after(mut ui, mut window, mut raster, "Save the report", "report.pdf");
    }

    /// Room for the pictures of a few pages.
    fn room(borrow this) -> AppRoom => AppRoom { elements: 4096, commands: 16384, imagePixels: 24000000 };
}

fn main() -> i32 {
    var app = Reader { pdf: PdfViewer.create(1000) };
    return runApp("Report", 720, 800, mut app);
}
```

Name the package beside the others in `ceesafe.toml`:

```toml
ceeui_pdf = { git = "https://github.com/CeeSafe/CeeUI.git", tag = "v0.12.0", dir = "ceeui-pdf" }
```

- **`PdfViewer.create(1000)`** takes the first of the image handles that the pages are drawn under, one a page. Keep
  `PDF_MOST_PAGES` of them, 500, free from there. Of a longer file the first 500 pages show.
- **`open(path)`** shows a file, and the same path again reads it again. `close()` lets it go.
- **`show`** fills what holds it. It is `ui.pageView`: two fingers zoom, and a double tap or a double click zooms in and out.
- **`after`** does the work, one page a frame. Without it nothing is read, drawn or printed.

## What to say

The package has no words of its own. The bar shows symbols, and a screen reader says the names that you give it.

- `reading()` is true until the file is read, and `failure()` says why it is not shown: `NotPdf` for a file that is missing, is
  something else or has a password.
- `outcome()` says what came of the last button: `Done`, `Cancelled`, `Unsupported` or `Failed`, each with its `PdfAction`.
  `clearOutcome()` forgets it.
- A share button that the system has no sheet for goes after its first press.
- `press(PdfAction.Print)` does what the button does, for a menu or a key.

For a button of your own beside the bar, `Controls.symbolButton(mut ui, "close", "xmark", "Close")` looks the same.

## Room for the pages

Each page near the screen is a picture as wide as the window, in the screen's pixels: up to 6 million pixels. A new app has room for
one screen's pixels of pictures, so give it more in `room`, as above. Pages that do not fit are drawn from fewer pixels, and look
blurred until there is room; with next to none they stay white.

## On Linux

The system draws no PDF there, and `systemDrawsPdf()` is false. An app that can draw its own pages gives them with `takePages`: a
`PageImage` for each, its size and the handle of a picture that the app has put into the raster. The bar works for the file
as before.

An app with a loop of its own, not `runApp`, calls `update` and `run` itself, which are what `after` does.
