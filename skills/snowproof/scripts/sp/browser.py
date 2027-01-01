"""Take pictures of a page with an installed Chrome, Edge or Chromium. Nothing to install."""

import base64
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from .store import Stop

NAMES = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge", "microsoft-edge")
PLACES = ("{PROGRAMFILES}/Google/Chrome/Application/chrome.exe", "{PROGRAMFILES(X86)}/Google/Chrome/Application/chrome.exe",
          "{LOCALAPPDATA}/Google/Chrome/Application/chrome.exe", "{PROGRAMFILES(X86)}/Microsoft/Edge/Application/msedge.exe",
          "{PROGRAMFILES}/Microsoft/Edge/Application/msedge.exe", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
          "/Applications/Chromium.app/Contents/MacOS/Chromium", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge")


def program():
    chosen = os.environ.get("SNOWPROOF_BROWSER")
    if chosen:
        return chosen
    for name in NAMES:
        if shutil.which(name):
            return shutil.which(name)
    for place in PLACES:
        try:
            path = Path(place.format(**os.environ))
        except (KeyError, ValueError):
            continue
        if path.exists():
            return str(path)
    raise Stop("Mockups need Chrome, Edge or Chromium. Install one, or point SNOWPROOF_BROWSER to its program.")


class Browser:
    def __enter__(self):
        self.profile = tempfile.mkdtemp(prefix="snowproof-")
        self.process = subprocess.Popen(
            [program(), "--headless=new", "--remote-debugging-port=0", f"--user-data-dir={self.profile}", "--no-first-run",
             "--no-default-browser-check", "--disable-extensions", "--hide-scrollbars", "--force-device-scale-factor=1",
             "--force-color-profile=srgb", "--allow-file-access-from-files", "--mute-audio",
             *(["--no-sandbox"] if sys.platform == "linux" and os.environ.get("CI") else []), "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        port = None
        for _ in range(200):
            try:
                port = int((Path(self.profile) / "DevToolsActivePort").read_text().split()[0])
                pages = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=5))
                target = next(p for p in pages if p["type"] == "page")
                break
            except (OSError, ValueError, IndexError, StopIteration):
                time.sleep(0.1)
        else:
            self.__exit__()
            raise Stop("The browser didn't start. Close it if it hangs, and try again.")
        self.connect(port, target["webSocketDebuggerUrl"].split("/", 3)[3])
        self.count, self.seen, self.lost = 0, [], []
        for domain in ("Page", "Runtime", "Log"):
            self.call(f"{domain}.enable")
        self.call("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": "reduce"}])
        return self

    def __exit__(self, *_):
        try:
            self.call("Browser.close")
        except Exception:
            pass
        if hasattr(self, "socket"):
            self.stream.close()
            self.socket.close()
        try:
            self.process.wait(8)
        except subprocess.TimeoutExpired:
            self.process.kill()
        shutil.rmtree(self.profile, ignore_errors=True)

    # A WebSocket client, just enough for the browser's own protocol.

    def connect(self, port, path):
        self.socket = socket.create_connection(("127.0.0.1", port), timeout=60)
        key = base64.b64encode(os.urandom(16)).decode()
        self.socket.sendall((f"GET /{path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                             f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        self.stream = self.socket.makefile("rb")
        if b"101" not in self.stream.readline():
            raise Stop("The browser refused the connection.")
        while self.stream.readline().strip():
            pass

    def send(self, text):
        data, mask = text.encode("utf-8"), os.urandom(4)
        size = len(data)
        head = bytes([0x81]) + (bytes([0x80 | size]) if size < 126 else bytes([0xFE]) + struct.pack(">H", size) if size < 65536
                                else bytes([0xFF]) + struct.pack(">Q", size))
        long_mask = (mask * (size // 4 + 1))[:size]
        masked = (int.from_bytes(data, "big") ^ int.from_bytes(long_mask, "big")).to_bytes(size, "big")
        self.socket.sendall(head + mask + masked)

    def receive(self):
        message = b""
        while True:
            first, second = self.stream.read(2)
            size = second & 0x7F
            if size == 126:
                size = struct.unpack(">H", self.stream.read(2))[0]
            elif size == 127:
                size = struct.unpack(">Q", self.stream.read(8))[0]
            data = self.stream.read(size)
            if first & 0x0F in (0, 1):
                message += data
                if first & 0x80:
                    return json.loads(message)
            elif first & 0x0F == 8:
                raise Stop("The browser closed the page.")

    def call(self, method, **params):
        self.count += 1
        self.send(json.dumps({"id": self.count, "method": method, "params": params}))
        while True:
            answer = self.receive()
            if answer.get("id") == self.count:
                if "error" in answer:
                    raise Stop(f"{method}: {answer['error'].get('message')}")
                return answer.get("result", {})
            if "method" in answer:
                self.note(answer)

    def note(self, answer):
        self.seen.append(answer)
        entry = answer.get("params", {}).get("entry", {})
        if entry.get("source") == "network" and "net::ERR_" in entry.get("text", "") and "ERR_ABORTED" not in entry["text"]:  # Aborted: by the page itself.
            self.lost.append(entry.get("url", ""))

    def wait_for(self, event):
        while True:
            for index, answer in enumerate(self.seen):
                if answer["method"] == event:
                    del self.seen[: index + 1]
                    return
            answer = self.receive()
            if "method" in answer:
                self.note(answer)

    # What the tool needs of a page.

    def size(self, width, height):
        self.call("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=1, mobile=False)

    def open(self, url):
        self.seen.clear()
        self.lost.clear()
        answer = self.call("Page.navigate", url=url)
        if answer.get("errorText"):
            raise Stop(f"{url}: {answer['errorText']}")
        self.wait_for("Page.loadEventFired")

    def run(self, script):
        answer = self.call("Runtime.evaluate", expression=script, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in answer:
            details = answer["exceptionDetails"]
            text = (details.get("exception") or {}).get("description") or details.get("text")
            raise Stop(f"The page failed: {text}")
        return answer["result"].get("value")

    def picture(self):
        return base64.b64decode(self.call("Page.captureScreenshot", format="png")["data"])
