#!/usr/bin/env python3
"""End-to-end check of the browser host without a browser: fetches the page, opens the WebSocket (checking the
RFC 6455 accept key, and that a page from another origin is refused), assembles the frame rectangles into a full
1024x640 frame, sends input, and checks the frame reacts. Writes the assembled frames as PPM images.

Usage: test_client.py [PORT] [OUT_DIR]   (the host must be running: ./out/browser PORT)
"""
import base64, hashlib, os, socket, struct, sys, time

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
OUT = sys.argv[2] if len(sys.argv) > 2 else "."
W, H = 1024, 640


def ws_status(origin):
    """The status line the host answers a WebSocket request from `origin` with (the connection then closed)."""
    s = socket.create_connection(("127.0.0.1", PORT))
    key = base64.b64encode(os.urandom(16)).decode()
    s.sendall((f"GET /ws HTTP/1.1\r\nHost: 127.0.0.1:{PORT}\r\nOrigin: {origin}\r\nUpgrade: websocket\r\n"
               f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
    head = b""
    while b"\r\n" not in head:
        chunk = s.recv(1)
        if not chunk:
            break
        head += chunk
    s.close()
    return head.split(b"\r\n")[0].decode()


def http_get(path):
    s = socket.create_connection(("127.0.0.1", PORT))
    s.sendall(f"GET {path} HTTP/1.1\r\nHost: x\r\n\r\n".encode())
    data = b""
    while True:
        chunk = s.recv(65536)
        if not chunk:
            break
        data += chunk
    s.close()
    head, _, body = data.partition(b"\r\n\r\n")
    return head.decode(), body


class Ws:
    def __init__(self):
        self.s = socket.create_connection(("127.0.0.1", PORT))
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall((f"GET /ws HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                        f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        head = b""
        while b"\r\n\r\n" not in head:
            head += self.s.recv(1)
        want = base64.b64encode(hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()
        assert b"101" in head.split(b"\r\n")[0], head
        assert f"Sec-WebSocket-Accept: {want}".encode() in head, (head, want)
        self.buf = b""
        self.frame = bytearray(W * H * 4)
        self.cursor = None

    def send(self, text):
        payload = text.encode()
        mask = os.urandom(4)
        header = bytes([0x81, 0x80 | len(payload)]) + mask
        self.s.sendall(header + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))

    def send_all(self, texts):
        """Several messages in one write, so that the host reads them within one frame."""
        whole = b""
        for text in texts:
            payload = text.encode()
            mask = os.urandom(4)
            whole += bytes([0x81, 0x80 | len(payload)]) + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.s.sendall(whole)

    def _fill(self, n):
        """Reads until `n` bytes are buffered. A timeout leaves what came in the buffer."""
        while len(self.buf) < n:
            chunk = self.s.recv(1 << 20)
            if not chunk:
                raise EOFError
            self.buf += chunk

    def message(self):
        # Taken from the buffer only when whole: a timeout may come in the middle of one.
        self._fill(2)
        n, start = self.buf[1] & 0x7F, 2
        if n == 126:
            self._fill(4)
            n, start = struct.unpack(">H", self.buf[2:4])[0], 4
        elif n == 127:
            self._fill(10)
            n, start = struct.unpack(">Q", self.buf[2:10])[0], 10
        self._fill(start + n)
        op, data = self.buf[0] & 0x0F, self.buf[start:start + n]
        self.buf = self.buf[start + n:]
        return op, data

    def pump(self, seconds):
        """Applies every message for `seconds`; returns how many rectangles came."""
        self.s.settimeout(0.05)
        end = time.time() + seconds
        rects = 0
        while time.time() < end:
            try:
                op, data = self.message()
            except socket.timeout:
                continue
            if op == 1:
                self.cursor = data.decode().split()[1]
            elif op == 2:
                x, y, w, h = struct.unpack("<HHHH", data[:8])
                for row in range(h):
                    start = ((y + row) * W + x) * 4
                    self.frame[start:start + w * 4] = data[8 + row * w * 4:8 + (row + 1) * w * 4]
                rects += 1
        return rects

    def pump_until(self, done, seconds=3.0):
        """Applies messages until `done()` holds, for at most `seconds` (a slow machine draws fewer frames a
        second); whether it held."""
        end = time.time() + seconds
        while time.time() < end:
            if done():
                return True
            self.pump(0.05)
        return done()

    def pixel(self, x, y):
        i = (y * W + x) * 4
        return tuple(self.frame[i:i + 3])

    def save(self, name):
        """The frame as a PPM image (any viewer reads it; no Pillow needed)."""
        rgb = bytearray()
        for i in range(0, len(self.frame), 4):
            rgb += self.frame[i:i + 3]
        with open(os.path.join(OUT, name.replace(".png", ".ppm")), "wb") as f:
            f.write(b"P6 %d %d 255\n" % (W, H) + bytes(rgb))


def main():
    head, body = http_get("/")
    assert head.startswith("HTTP/1.1 200") and b"<canvas" in body, head
    assert http_get("/nope")[0].startswith("HTTP/1.1 404")
    # Only the host's own page may open the WebSocket: another site's page is refused (a program sends no Origin).
    for origin in ("http://evil.example", f"http://evil.example:{PORT}", f"http://127.0.0.1:{PORT + 1}", "null"):
        status = ws_status(origin)
        assert status.startswith("HTTP/1.1 403"), (origin, status)
    for origin in (f"http://127.0.0.1:{PORT}", f"http://localhost:{PORT}"):
        status = ws_status(origin)
        assert status.startswith("HTTP/1.1 101"), (origin, status)
    ws = Ws()
    first = ws.pump(0.6)
    assert first >= 1, "no frame arrived"
    ws.save("browser-0-initial.png")
    idle = ws.pump(0.5)
    # The page is animated (the PRO badge rocks, the uptime counts), so frames keep coming, but only small rectangles.
    print(f"initial: {first} rectangle(s); idle 0.5s: {idle}")
    # Hover the counter button: the cursor becomes a pointer.
    ws.send("m 855 46")
    if not ws.pump_until(lambda: ws.cursor == "pointer"):
        ws.save("browser-1-hover.png")
        raise AssertionError(f"the cursor over the counter button is {ws.cursor}, not pointer")
    # Click it twice: the label reads "Clicked 2".
    for _ in range(2):
        ws.send("d 855 46 0")
        ws.pump(0.1)
        ws.send("u 855 46 0")
        ws.pump(0.1)
    ws.pump(0.4)
    ws.save("browser-1-clicked.png")
    # Open the Controls tab and type into the name field.
    # The click and the move after it come at once: the click is still where the button went down.
    ws.send_all(["m 100 124", "d 100 124 0", "u 100 124 0", "m 480 170"])
    if not ws.pump_until(lambda: ws.pixel(190, 124)[2] > 200):  # the chosen tab is blue
        ws.save("browser-2-tab.png")
        raise AssertionError("the click did not open the Controls tab")
    ws.pump(0.3)
    ws.send("m 480 170")
    ws.pump(0.1)
    ws.send("d 480 170 0")
    ws.pump(0.1)
    ws.send("u 480 170 0")
    ws.pump(0.1)
    for ch in "CeeSafe":
        ws.send(f"c {ord(ch)}")
        ws.pump(0.03)
    # A correction typed at once: the host keeps the order of keys and letters that come within one frame.
    # (The page shows the name at the right, too, where no caret blinks.)
    shown = lambda: [ws.pixel(x, y) for y in range(172, 192) for x in range(890, 990)]
    ws.pump(0.3)
    name = shown()
    ws.send_all(["c 120", "k Backspace", "K Backspace", "k Backspace", "K Backspace", "c 101"])
    ws.pump(0.6)
    ws.save("browser-2-corrected.png")
    assert shown() == name, "the letters and Backspaces typed at once did not keep their order"
    ws.send("k Tab")
    ws.send("K Tab")
    # The next field's edge is blue while it has the focus.
    focused = lambda: ws.pixel(480, 223)[2] > 200
    assert ws.pump_until(focused), "Tab did not give the next field the focus"
    ws.pump(0.5)
    ws.save("browser-2-typed.png")
    # Enter leaves the field; then T (no field focused) switches to light mode: the background turns light.
    ws.send("k Enter")
    ws.send("K Enter")
    # Seen to have left it: on a slow machine a T sent too soon comes in the same frame, and is typed in the field.
    assert ws.pump_until(lambda: not focused()), "Enter did not leave the field"
    ws.send("c 84")
    ws.pump_until(lambda: sum(ws.pixel(1000, 630)) > 600)
    bg = ws.pixel(1000, 630)
    ws.save("browser-3-light.png")
    print("light-mode background", bg)
    assert sum(bg) > 600, bg
    ws.s.close()
    print("ok")


if __name__ == "__main__":
    main()
