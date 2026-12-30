# Web pages in a window

This page explains `ceeui-webview`, which shows web pages in a CeeUI window: sites, as a browser does, or pages of the app's
own. The system's web view draws them, so nothing is shipped with the app.

| System | Web view | Status |
|---|---|---|
| macOS | WebKit | Works |
| Linux with X11 | WebKitGTK, `libwebkit2gtk-4.1` | Works where it is installed |
| Linux with Wayland, Windows, iOS, Android | | None yet: `start` gives false |

## A small browser

```ceesafe program
import ceeui;
import ceeui_desktop;
import ceeui_webview;

struct Browser {
    pages: WebPages;
    page: u32;
    failure: String;
}

impl WindowApp for Browser {
    fn start(borrow mut this, ui: borrow mut Ui, window: borrow mut Window, _raster: borrow mut Raster) {
        if (!this.pages.start(window)) {
            this.failure = String.from("This system has no web view.")!;
            return;
        }
        this.page = this.pages.open(WebKind.Site, window);
        let _ = this.pages.go(this.page, "https://ceesafe.github.io/CeeUI/");
        let _ = ui.bind("secondary-r", "reload", "");
    }

    fn frame(borrow mut this, ui: borrow mut Ui, _metrics: borrow Raster) {
        if (ui.action("reload")) {
            this.pages.reload(this.page);
        }
        ui.open(Style.column().w(Size.grow()).h(Size.grow()).bg(Color.page));
        ui.open(Style.row().w(Size.grow()).p(space(2.0)).gap(space(2.0)));
        if (Controls.button(mut ui, "back", "Back") && this.pages.canGoBack(this.page)) {
            this.pages.back(this.page);
        }
        ui.text(this.pages.title(this.page));
        ui.text(this.failure.view());
        ui.close();
        this.pages.show(mut ui, this.page); // fills the rest of the window
        ui.close();
    }

    fn after(borrow mut this, ui: borrow mut Ui, window: borrow mut Window, _raster: borrow mut Raster) {
        this.pages.tend(mut ui, window);
        loop {
            let heard = this.pages.next() ?? { break; };
            match (heard.news) {
                WebNews.Failed(_, why) => { this.failure = why; }
                WebNews.Window(address) => { let _ = this.pages.go(heard.page, address.view()); }
                _ => {}
            }
        }
    }

    fn stop(borrow mut this) {
        this.pages.end(); // while the window is still there
    }
}

fn main() -> i32 {
    var app = Browser { pages: WebPages.create(), page: 0, failure: String.create() };
    return runApp("Browser", 1024, 720, mut app);
}
```

The manifest names the package beside the others, from the same commit:

```toml
ceeui_webview = { git = "https://github.com/CeeSafe/CeeUI.git", branch = "main", dir = "ceeui-webview" }
```

A `WebPages` holds all the pages of one window. A page is a number, as `open` gives it. One that no frame shows is hidden
and goes on running, so a tab is a page that is shown while its tab is chosen.

| Call | What it does |
|---|---|
| `start(window)` | Gets the web view ready. False when the system has none |
| `open(kind, window)`, `close(page)` | Opens a page, hidden, and closes one |
| `go(page, address)` | Loads an address. False for one that is not for this kind of page |
| `back`, `forward`, `reload`, `stop` | What a browser's buttons do |
| `title`, `address`, `loading`, `progress`, `canGoBack`, `canGoForward` | What a toolbar shows, of a site's page |
| `show(ui, page)` | In a frame: the page's place. It fills what is around it |
| `tend(ui, window)` | After each frame: puts the pages there, and hears what they tell |
| `setZoom(zoom)` | Before `tend`, with `pane.zoom()`: the pages are drawn as much larger as the window ([A desktop host](./desktop.md)) |
| `next()` | What they told, one at a time. Take all of it after each `tend` |
| `end()` | Closes all pages, while the window is still there |
| `run(page, script)` | Runs JavaScript in the document |
| `keepIn(folder)` | Keeps cookies and the like of the `Site` pages opened after it |

`go` takes `https://`, `http://` and `about:blank` for a site's page, and nothing else: a script or a file of the disk would
run or show with the wrong rights. What a user types may need `https://` put before it, or a search made of it.

## Two kinds of page

`WebKind.Site` is for the web. It cannot talk with the app at all, and `WebKind.PrivateSite` is one that keeps nothing.

`WebKind.Own(script)` is for documents of the app: a help page, a preview, a chart in HTML. Its addresses begin with
`ceeui-page://`, and each comes to the app as a `WebNews.Request`, which `answer` answers with bytes. The script runs before
anything else in each document, and `window.webkit.messageHandlers.ceeui.postMessage(text)` sends the app a
`WebNews.Message`. A link to the web is told as `WebNews.Link`, and not followed.

Do not show a site in an own page. Frames in it can send messages too.

## What a page tells

| News | When | What to do |
|---|---|---|
| `Changed` | Title, address, progress or history changed | Nothing: the next frame reads them |
| `Failed(address, why)` | It did not load, also for a wrong certificate | Show it. The page has no error page of its own |
| `Window(address)` | A link or a press would open a window | Open a page for it, as a new tab |
| `File(address)` | It would save a file, or cannot show one | Nothing is saved. Fetch it another way, or say so |
| `Link(address)` | An address for another program, as `mailto:` | Ask the user before opening it: the page chose it |
| `Keys(on)` | It got the keys, or lost them | Mostly nothing |
| `Key(stroke)` | A shortcut that the page did not use and no action has | Mostly nothing |
| `Gone` | Its process ended | `reload` |

## Keys and focus

A press on a page gives it the keys. `focus(page)` does so from code. It has them until something in the window is pressed or
takes the focus, as an address field does with `ui.setFocus`.

While a page has them it is asked first. What it leaves unused, of keys with Control, Alt or Command, function keys and
Escape, runs the action that is [bound](./app.md#actions-and-key-bindings) to it everywhere. So `secondary-l` works while a
site is being typed in. Bindings of a key context are not looked at.

On macOS a page uses Control with L, whether or not a field is typed in, and an action bound to `ctrl-l` does not run. It is
one of the system's keys for editing text, as are Control with A, B, D, E, F, H, K, N, O, P, T, V and Y. Bind `secondary-`
instead, which is Command there and Control elsewhere.

## What lies over a page

The page is a window of the system's over CeeUI's, so it covers whatever the frame draws there. Name what is to be seen above
it, by the id of its element, in each frame that shows it:

```ceesafe skip
this.pages.cover("menu");
```

The element's box is cut out of the page. Under round corners and shadows, the page is cut too.

## Only parts of a page

One page can hold many parts of a document that the app draws itself, as the outputs of a notebook. Give the page the whole
place with `show`, and tell after the layout which boxes of it are to be seen. With `runApp`, that is in `after`, before
`tend`:

```ceesafe skip
let first = ui.boxOf("output-1") ?? Rect.zero();
let second = ui.boxOf("output-2") ?? Rect.zero();
this.pages.showOnly(this.page, [first, second][..]);
this.pages.tend(mut ui, window);
```

Around the boxes the window is seen, and gets the pointer. Call `showOnly` in each frame: without it, all of the page is seen.
With none of the boxes in the page's place, the page is hidden. What `cover` names is cut out of the boxes too.

## Traps

- **A packed Mac app shows no `http://` site.** macOS refuses them to an app whose `Info.plist` does not allow them, with
  `NSAppTransportSecurity` and `NSAllowsArbitraryLoadsInWebContent` in it. `ceeui-pack` does not write that. Sites with
  `https://` are not concerned.
- **WebKit keeps folders in the user's Library on macOS**, also without `keepIn`: one with the program's name in
  `~/Library/WebKit` and one in `~/Library/Caches`.
- **`address` is what is loading**, also before anything of it shows.
- **On Linux the web view's process has the rights of the app.** WebKitGTK's sandbox is off, as it is by default.
- **On Linux a port that browsers refuse**, as 1, gives no news at all, not even `Failed`.
- **The page moves a moment after the frame.** Scrolling or animating a page's place trails; a page that stands still does not.
- **Call `end` before the window closes.** With `runApp` the app's state outlives the window, so do it in `stop`.

## Not there yet

- Windows (WebView2), Wayland, iOS and Android.
- Saving files, finding text, zoom, printing, the web inspector, and a user agent of the app's own.
- What sites ask: `alert` and `confirm`, choosing a file to send, a password for a server, the camera, the place. macOS and
  WebKitGTK answer by themselves or not at all.
- Going on in spite of a wrong certificate, and saying what a certificate is.
- Content of the page for a screen reader has not been tried.
