#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Checks ceeui-webview with the system's own web view: builds ceeui-tests/web-pages, serves it a few sites, and compares
what it writes down. It needs a screen, and on Linux X11 and libwebkit2gtk-4.1:

    xvfb-run -a python3 tools/web_pages_check.py     # Linux
    python3 tools/web_pages_check.py                 # macOS

    python3 tools/web_pages_check.py --stay          # keeps the window open on the first site, for a look
"""
import http.server
import os
import subprocess
import sys
import tempfile
import threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(ROOT, "ceeui-tests", "web-pages")
ONE = """<!doctype html><title>One</title><body style="background:#fff"><h1>The first site</h1>
<p><a href="/two">On to the second</a> <a href="/two" target="_blank">In a new window</a></p>
<p><input placeholder="Type here"></p>
<script>window.open('/two')</script>"""  # nobody pressed for this window: the page is not to tell it
SITES = {
    "/one": ("text/html", ONE, {}),
    "/two": ("text/html", "<!doctype html><title>Two</title><h1>The second site</h1>", {}),
    "/file": ("application/octet-stream", "bytes", {}),
    "/attached": ("text/html", "<title>Attached</title>", {"Content-Disposition": "attachment; filename=a.html"}),
}
EXPECTED = ["a site's page has a title, and nothing to go back to", "a second one can go back", "back, it can go forward",
            "a site has no way to talk with the app", "loaded again, it has its own title", "a mail address is only told",
            "a file is only told", "so is a document to be saved", "a new window is only told",
            "a failure is told with its address", "addresses that are not for a page are refused",
            "an own page got its document and talks", "an own page's link is only told", "closed"]


class Server(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        kind, text, more = SITES.get(self.path, (None, "", {}))
        self.send_response(200 if kind else 404)
        self.send_header("Content-Type", kind or "text/plain")
        self.send_header("Content-Length", str(len(text)))
        for name, value in more.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(text.encode())

    def log_message(self, *_):
        pass


def main():
    built = subprocess.run(["ceesafec", "build", "--split"], cwd=APP, capture_output=True, text=True)
    if built.returncode != 0:
        sys.exit("web_pages_check: it does not build:\n" + built.stdout + built.stderr)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % server.server_address[1]
    program = os.path.join(APP, "out", "web_pages")
    # The sites are on this computer: a proxy is not to be asked for them.
    env = dict(os.environ, no_proxy="127.0.0.1", NO_PROXY="127.0.0.1")
    env.pop("WAYLAND_DISPLAY", None)  # there is no web view under Wayland yet
    if "--stay" in sys.argv[1:]:
        return subprocess.run([program, base, "stay"], env=env).returncode
    failed = False
    # Once with nothing kept, and once with a folder for it.
    with tempfile.TemporaryDirectory() as folder:
        for more in ([], ["walk", folder]):
            try:
                done = subprocess.run([program, base] + more, env=env, capture_output=True, text=True, timeout=120)
            except subprocess.TimeoutExpired as late:
                print("web_pages_check: it did not end:\n%s\n%s" % (late.stdout, late.stderr))
                return 1
            if done.returncode != 0 or done.stdout.splitlines() != EXPECTED:
                failed = True
                print("web_pages_check: code %d, and this:\n%s\nnot this:\n%s\n%s" % (
                    done.returncode, done.stdout, "\n".join(EXPECTED), done.stderr))
        if sys.platform != "darwin" and not os.listdir(folder):
            failed = True
            print("web_pages_check: nothing was kept in the folder")
    if failed:
        return 1
    print("web_pages_check: %d things in order, twice" % len(EXPECTED))
    return 0


if __name__ == "__main__":
    sys.exit(main())
