# Packing, hot reload, the inspector

This page covers the tools around an app: `ceeui-pack`, which makes a new app and packs one for a system;
`ceeui-dev`, which reloads an app when its source changes; the layout inspector; the headless host, which writes
frames to files; and the benchmark.

## Packing

`ceeui-pack` is a program of the repository. Build it once:

```sh
cd ceeui-pack && ceesafec build      # out/ceeui_pack
```

### A new app

```sh
ceeui-pack/out/ceeui_pack new tasks
cd tasks && ceesafec fetch && ceesafec build && out/tasks
```

`new NAME` makes the directory NAME, an app that builds and runs as it is: a window with a list of tasks to add
to, tick off and delete. Its state and frame are in `src/app.cee`, its window and memory in `src/main.cee`. The app
takes CeeUI's packages from GitHub. With `--ceeui PATH` it takes them from the checkout at PATH.
[Getting started](./getting-started.md) goes through the app.

### Packing an app

Run `ceeui-pack` in the app's package directory with a target. It writes under `out/pack`:

```sh
cd ceeui-hosts/gpu
../../ceeui-pack/out/ceeui_pack macos         --name "CeeUI GPU" --id com.example.gpu
../../ceeui-pack/out/ceeui_pack linux         --name "CeeUI GPU" --id com.example.gpu
../../ceeui-pack/out/ceeui_pack windows       --name "CeeUI GPU" --id com.example.gpu
../../ceeui-pack/out/ceeui_pack ios-simulator --name "CeeUI GPU" --id com.example.gpu
../../ceeui-pack/out/ceeui_pack ios           --name "CeeUI GPU" --id com.example.gpu
../../ceeui-pack/out/ceeui_pack android       --name "CeeUI GPU" --id com.example.gpu
```

| Target | What it makes | Install it with |
|---|---|---|
| `macos` | `out/pack/NAME.app`, signed ad hoc, for this Mac only | Open it |
| `linux` | `out/pack/PACKAGE_VERSION_ARCH.deb`, and `out/pack/PACKAGE-VERSION-linux-ARCH.tar.gz` with the same files. From 0.13.0 | `sudo apt install ./FILE.deb`, or `tar -xzf FILE.tar.gz -C ~/.local --strip-components=1` |
| `windows` | `out/pack/PACKAGE-VERSION-windows-ARCH.zip` with `NAME.exe` in a folder. From 0.13.0 | Extract it, and open the program |
| `ios-simulator` | `out/pack/ios-simulator/NAME.app` | `xcrun simctl install` |
| `ios` | `out/pack/ios/NAME.app`, signed for a device | `xcrun devicectl device install app` |
| `android` | `out/pack/NAME.apk`, a `NativeActivity` app signed with the debug key | `adb install` |
| `web` | `out/pack/web`, a page and a WebAssembly module | Serve it: see [The web](./web.md) |

For each but `web` it runs `ceesafec build --windowed` for the target. For the Apple targets and Android it then writes
the `Info.plist` or the `AndroidManifest.xml`, and runs the system's own tools. `linux` and `windows` need no tool but
`ceesafec` and its C compiler.

| Option | What it sets | Default |
|---|---|---|
| `--name NAME` | The app's name on the system | The package's name |
| `--id ID` | The bundle identifier or Android package; on Linux the name of the menu entry and the icon | `com.example.<name>` |
| `--version VERSION` | The app's version | The package's version |
| `--abi LIST` | Android: the ABIs to build a library for, comma separated | `arm64-v8a` |
| `--identity NAME` | iOS device: the signing identity | The first "Apple Development" identity in the keychain |
| `--profile FILE` | iOS device: the provisioning profile | The newest one on the Mac that fits the identifier and has not expired, an exact one before a wildcard |
| `--keystore FILE`, `--keystore-pass PASS` | Android: the keystore to sign with | `~/.android/debug.keystore` |
| `--keystore-pass-env NAME`, `--key-alias NAME` | Android: the environment variable with the keystore's password, which a list of running programs does not show; the key in a keystore with several | The password `android`; the only key |
| `--build N` | The number that orders the builds of an app: `CFBundleVersion`, `versionCode`. A store wants a higher one each time | `1` |
| `--icon PNG` | iOS, Android: the app's icon, 1024 by 1024 pixels without transparency. Android 8 and later show it on the launch colour. From 0.13.0 also macOS, Linux and Windows: a square PNG of 256 to 4096 pixels, put in as it is; for macOS see below | The system's own |
| `--description TEXT` | Linux: a line on what the app does, for menus and package lists | The app's name |
| `--maintainer "NAME <MAIL>"` | Linux: who answers for the `.deb` | An unknown one |
| `--depends LIST` | Linux: the Debian packages that the app needs beside those of a window, comma separated, as `libssl3, ffmpeg` | None |
| `--store` | iOS, Android: a build for the App Store or Google Play (below) | A build for a developer's devices |
| `--iphone-only` | iOS: the app is not made for the iPad | iPhone and iPad |
| `--privacy FILE` | iOS: the app's `PrivacyInfo.xcprivacy`, copied beside it and its extension | None |
| `--exempt-encryption` | iOS: says that the app uses no encryption but what US export rules exempt (`ITSAppUsesNonExemptEncryption`); the store asks at each build otherwise. The answer is yours to judge | Not said |
| `--network WHY` | The app uses the network: Android's `INTERNET` permission, and on iOS and macOS the sentence shown when the app first reaches a device on the local network | No network |
| `--bluetooth WHY` | The app prints to Bluetooth printers: Android's Bluetooth permissions, and on iOS and macOS the sentence shown when the app first uses Bluetooth | No Bluetooth |
| `--notifications` | The app shows notifications (CeeSafe's `Notifications`): Android's `POST_NOTIFICATIONS`, which Android 13 and later ask the user for | No notifications |
| `--launch-color #RRGGBB`, `--launch-image PNG` | iOS, Android: the launch screen, the colour with the mark centred (drawn at 3x: 960 pixels for 320 points); an asset catalog compiled by `actool` and named by `UILaunchScreen`, or the activity's theme (Android 12's splash screen, the window's background before) | The system's background |
| `--location WHY` | iOS, macOS, Android: the app finds where the device is with CeeSafe's `Locator`; `WHY` is the sentence that iOS and macOS show when they ask. From 0.12.0 | It may not |
| `--location-background` | iOS, Android, with `--location`: it goes on in the background, to share the place (`LocateFor.Sharing`, from ceesafec 0.95.139). Android shows a notification meanwhile, and Google Play asks what it is for. From 0.13.0 | Only in front |
| `--firebase FILE` | Android: the app's `google-services.json`; the APK is built with Gradle (a generated project in `out/pack/android-gradle`, a wrapper pinned to Gradle 9.6.0) with Firebase Messaging and a messaging service that shows a push while the app is not running (CeeSafe's `Push.register` then gives an FCM token, ADR 0249) | No Firebase: no Gradle |
| `--extension DIR` | iOS: the package in DIR built as the app's notification service extension (CeeSafe's `NotificationExtension`), `PlugIns/<name>Notifications.appex`, identifier `<id>.NotificationService`, signed with its own profile | No extension |
| `--group ID` | iOS: an App Group the app and its extension share, in both entitlements (CeeSafe's `AppGroup`, `Secrets.readIn`) | No group |
| `--keychain-group NAME` | iOS: the keychain access group `<team>.NAME` besides the app's own, for keys another app of the team kept there (an app it replaces); the profile must allow it | The app's own group |
| `--icloud ID` | iOS device: an iCloud container the app keeps files in (`iCloud.com.example.app`); its App ID must have iCloud with that container, and a profile made after | No iCloud |
| `--push` | The app receives push notifications (CeeSafe's `Push`): on an iOS device it is signed with the profile's `aps-environment`; the profile must be an explicit App ID's with Push Notifications | No push |
| `--identity NAME`, `--notary-profile NAME` | `macos` (from 0.14.0): sign with a Developer ID (`--identity` or the first `Developer ID Application` in the keychain), submit to Apple's notarization service using `xcrun notarytool` keychain profile `NAME`, and staple the ticket | Ad hoc |
| `--font FILE`, `--fallback FILE` | `web`: the app's fonts and its fallback fonts | None |

What to know of each system:

- **macOS.** The program is built for macOS 12 and later, as its `Info.plist` says. The app is signed for this Mac only:
  one for others is signed again with a Developer ID and notarized.
- **Linux.** It packs for the machine it runs on, x86_64 or arm64. The program needs the C library of that system or a
  newer one, and the `.deb` says so: pack on the oldest system that you want it to run on. The menu entry is
  `share/applications/ID.desktop`, and the program goes into `bin`. For the `.tar.gz`, `~/.local/bin` has to be on the
  user's `PATH`. There is no `.rpm`, Flatpak or AppImage.
- **Windows.** The icon, the name and the version are put into the program itself, where Explorer reads them. There is no
  installer, and the program is not signed: Windows warns who downloads it until you sign it with a certificate of your own.
- **A package has the program alone**, and the licence when the app's directory has a `LICENSE` or a `COPYING`. On Linux and
  Windows a file that the app reads as it runs is not packed. A text can go into the program with CeeSafe's `embedText`.
- **iOS.** The app is linked with a 16 MiB main thread stack, where iOS gives 1 MiB. It allows every orientation.
- **An iOS device.** Xcode makes the identity and the profile the first time it builds an app for the device.
  `ceeui-pack` does not make a profile.
- **Android.** From Android 7.1 (API level 25). The NDK, build-tools and platform are the newest under
  `ANDROID_HOME`. `--abi arm64-v8a,x86_64` builds a library for each; the 32-bit `armeabi-v7a` and `x86` need
  ceesafec 0.84.0 or later. The app stays open through a rotation, the keyboard, and
  a change of the phone's theme, font size or language. The debug key makes an app that installs but is not a store
  build.
- **macOS.** Signed ad hoc, for this Mac, or (from 0.14.0) signed with Developer ID and notarized with
  `--notary-profile`. Before 0.13.0 there is no icon.
  macOS 27 puts every icon into its own rounded square, and one with clear margins comes out small on a grey plate. Draw a
  rounded square on Apple's grid, 824 of 1024 pixels wide with corners of about 185, or fill the picture to its edges.
  Older versions of macOS were not tried.

### A build for a store

`--store` makes the file a store takes, and signs it with the store's keys. `ceeui-pack` uploads nothing.

- **`ios`** makes `out/pack/ios/NAME.ipa`. It needs an "Apple Distribution" identity in the keychain and an App Store
  profile for the identifier (and one for the extension's), made at developer.apple.com. Upload it with Transporter.
- **`android`** makes `out/pack/NAME.aab`, which Google Play makes its APKs from. It needs `--firebase`, since Gradle
  builds it, and `--keystore` and `--key-alias`, the app's upload key.

```sh
ceeui_pack ios     --store --id com.example.app --version 1.2.0 --build 14 --icon icon.png
ceeui_pack android --store --id com.example.app --version 1.2.0 --build 14 --icon icon.png \
    --firebase google-services.json --keystore release.keystore --keystore-pass-env STORE_PASS --key-alias app
```

`ceeui-pack` needs a Mac for the Apple targets, Linux for `linux`, Windows for `windows`, and a Unix for `android` and `web`.
`new` runs on all of them. Before 0.13.0 nothing of it runs on Windows.

[Phones](./phones.md) says what changes in an app on iOS and Android.

## Hot reload

`ceeui-dev`, run in an app's package directory, builds the app, runs it, and watches its sources:

```sh
cd ceeui-dev && ceesafec build && cd ..
cd ceeui-hosts/desktop && ../../ceeui-dev/out/ceeui_dev
```

It watches the package's `src` and the sources of every package it depends on by path. When a source changes it
builds again.

- A build that fails prints its errors, and the app keeps running.
- A build that succeeds asks the app to save its state and end, then starts the new build from that state.

So a code change shows in the app where it was: on the same page, with the same text.

The app has a part in this. `ceeui-dev` starts it with `--hot out/hot`. The app reads the state its previous
build saved, watches for the request to reload, and then writes its state and ends. `ceeui-desktop` has that
part (`HotWatch`), and the state is written with `SnapshotWriter`:

```ceesafe
import ceeui;

public struct Notes {
    public count: u64;
    public dark: bool;
}

/// Writes the app's state into `buffer`; the bytes written.
public fn saveNotes(app: borrow Notes, buffer: SliceMut<u8>) -> usize {
    var w = SnapshotWriter.over(buffer, 1);
    w.u64(app.count);
    w.bool(app.dark);
    return w.written().length;
}
```

The second argument of `SnapshotWriter.over` is the app's version of its state. A snapshot of another version reads
as defaults.

## The inspector

The layout inspector is in every app. Secondary-Alt-I turns it on and off: Command-Option-I on macOS, Control-Alt-I
elsewhere. `ui.setInspecting(true)` does the same from code, and `ui.unbind("secondary-alt-i", "")` takes the key away.

While it is on:

- The element under the pointer is outlined, with its padding.
- A card beside it gives the element's id, box, sizing, padding and gap, background, corners and children. For a
  text element it gives the size and the words.

It reads the last frame's layout, so it never changes what the app lays out. It costs nothing while off, and it
lets the pointer through to the app.

```ceesafe frame
ui.setInspecting(true);
ui.open(Style.column().id("page").p(space(4.0)));
ui.label("Point at me", TextStyle.of());
ui.close();
```

## A picture of an app

`tools/window_png.py` runs an app without a screen and writes the last frame it drew as a PNG. It needs Python 3 and
nothing else, and the app needs no change. `--step` gives it input:

```sh
python3 tools/window_png.py --size 390x620 --step click:200,90 --step type:Milk out/tasks tasks.png
```

[CeeUI for AI agents](./for-agents.md#look-at-the-window) says how an agent uses it. The app runs for real while its
picture is taken: what it writes or sends, it writes or sends then too.

## The headless host

`ceeui-hosts/headless` runs the demo with a scripted platform and the software renderer, and writes frames to
files. It has no window. The repository uses it for screenshots, golden tests and benchmarks.

```sh
cd ceeui-hosts/headless && ceesafec build
CEEUI_SCREENSHOT=dashboard.bmp ./out/headless
```

The frame is 1024 by 640 points. Environment variables say what to do:

| Variable | What it does |
|---|---|
| `CEEUI_SCREENSHOT=PATH` | The file to write. `.bmp` is a 32-bit BMP; anything else is raw RGBA bytes |
| `CEEUI_SCREENSHOT_TAB=N` | The tab of the demo to open |
| `CEEUI_SHOT_EVENTS=...` | Scripted input: see below |
| `CEEUI_SHOT_FRAME=N` | The frame to write (default 28) |
| `CEEUI_LIGHT=1` | Start in light mode |
| `CEEUI_INSPECT=1` | The layout inspector on |
| `CEEUI_FONT_DIR=DIR` | Where `Arial.ttf`, `Arial Bold.ttf` and `Courier New.ttf` are (default `/System/Library/Fonts/Supplemental`) |
| `CEEUI_PIXEL_RATIO=N` | Draw N device pixels per point. 2 is a Retina frame, twice the size each way |
| `CEEUI_INCREMENTAL=1` | Redraw every frame, but only what changed. The result must not differ |
| `CEEUI_BENCH=N` | Run N frames and report the time per frame instead |

### Scripted events

`CEEUI_SHOT_EVENTS` is a list of events, each on a frame, separated by semicolons. `ceeui-demo`'s
`ScriptPlatform` reads it.

| Event | What it does |
|---|---|
| `FRAME:click:X,Y` | Presses the button at (X, Y) on FRAME and releases it on the next frame |
| `FRAME:right:X,Y` | A secondary press at (X, Y) |
| `FRAME:move:X,Y` | Moves the pointer to (X, Y) |
| `FRAME:key:NAME` | Presses a key: `tab`, `enter`, `up`, `down`, `left`, `right`, `backspace`, or one letter |
| `FRAME:type:TEXT` | Types TEXT |

Every frame is 1/60 of a second, so a script gives the same frames each time it runs.

```sh
CEEUI_SHOT_EVENTS="5:click:300,200;8:type:hello" CEEUI_SCREENSHOT=typed.bmp ./out/headless
```

[Testing an app](./testing.md) shows how to drive a `Ui` of your own without a window.

## The benchmark

`tools/bench.py` measures the demo on this machine and checks each number against its budget for this system in
`bench/budgets.json`. It measures through the headless host and the desktop host's binary.

```sh
python3 tools/bench.py
python3 tools/bench.py --json numbers.json --markdown numbers.md --skip-build
```

| Number | What it is |
|---|---|
| `build_s` | A clean build of the headless host, in seconds |
| `headless_mb` | The headless host's binary, stripped, in MB |
| `desktop_mb` | The desktop host's binary, stripped, in MB |
| `frame_ms_dashboard_1x`, `frame_ms_dashboard_2x`, `frame_ms_effects_1x` | A frame of a demo tab laid out and drawn whole, in ms: the median of three runs of 200 frames |
| `first_frame_ms` | The process started, fonts loaded, the first frame laid out, drawn and written, in ms: the median of five starts |
| `peak_mb` | The most memory the headless host held while running the dashboard at 2x, in MB (not on Windows) |
| `idle_redraws` | Frames that redrew anything, of 60, on the controls tab with no input. It is 1, the first frame, when nothing moves |
| `incremental_differs` | Tabs whose frame drawn through `Damage` is not the frame drawn whole, byte for byte. It is 0 |

A budget is the most a number may be. A number over its budget fails the run with exit code 1. A system with no
budgets only records its numbers. `bench/budgets.json` has budgets for `macos`, `linux` and `windows`; CI runs the
benchmark on all three.

| Option | What it does |
|---|---|
| `--budgets FILE` | The budgets to check against (default `bench/budgets.json`) |
| `--json OUT` | Write the numbers to OUT |
| `--markdown OUT` | Append a table of the numbers to OUT |
| `--skip-build` | Use the hosts as built; `build_s` is not measured |
| `--fonts DIR` | Only put the three fonts in DIR, for the other hosts' checks |

The fonts are Arial, Arial Bold and Courier New: the system's on macOS and Windows, and Liberation Sans and Mono on
Linux, which have the same metrics.

Lower a budget when the code gets faster. Raise one only with the reason in the commit.
