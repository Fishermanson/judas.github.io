"""
Karaoke Nongalex — Desktop EXE Launcher (Latest GitHub Pages Version)
By Fisherman's Son

Bundles and serves the exact latest GitHub Pages static web app (`index.html`,
`logo.png`, `logo.ico`) on a local port and opens it in a clean maximized
Edge/Chrome App Window with autoplay enabled. The QR Code automatically points
to https://fishermanson.github.io/judas.github.io/?remote=... so any phone on
Wi-Fi or 4G/5G can control this desktop player in real time via MQTT over WSS.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

APP_NAME = "Karaoke Nongalex"
BUILD_DATE = "2026-12-27"
FIXED_PORT = 18090


def get_bundle_dir() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


BUNDLE_DIR = get_bundle_dir()
PROFILE_DIR = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Karaoke_Nongalex" / "browser_profile"


class QuietStaticHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BUNDLE_DIR), **kwargs)

    def log_message(self, format, *args):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def start_server(preferred_port: int = FIXED_PORT) -> tuple[ThreadingHTTPServer, int]:
    try:
        server = ThreadingHTTPServer(("127.0.0.1", preferred_port), QuietStaticHandler)
    except OSError:
        server = ThreadingHTTPServer(("127.0.0.1", 0), QuietStaticHandler)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    return server, port


def find_browser() -> str | None:
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        shutil.which("msedge"),
        shutil.which("chrome"),
    ]
    return next((c for c in candidates if c and Path(c).exists()), None)


def show_control_window(url: str):
    """Tiny sleek fallback controller window so the local HTTP server stays alive."""
    import tkinter as tk

    root = tk.Tk()
    root.title(f"{APP_NAME} — By Fisherman's Son")
    root.geometry("380x190")
    root.resizable(False, False)
    root.configure(bg="#0b0d17")

    ico = BUNDLE_DIR / "logo.ico"
    if ico.exists():
        try:
            root.iconbitmap(str(ico))
        except Exception:
            pass

    tk.Label(root, text="🎤  Karaoke Nongalex", bg="#0b0d17", fg="#ff3b7f", font=("Segoe UI", 15, "bold")).pack(
        pady=(18, 4)
    )
    tk.Label(root, text=f"เปิดใช้งานแล้วที่ {url}", bg="#0b0d17", fg="#9aa4c2", font=("Segoe UI", 9)).pack(pady=(0, 12))
    tk.Label(root, text="ปิดหน้าต่างนี้เมื่อร้องเพลงเสร็จ", bg="#0b0d17", fg="#64748b", font=("Segoe UI", 9)).pack(
        pady=(0, 12)
    )

    btn_row = tk.Frame(root, bg="#0b0d17")
    btn_row.pack()

    def reopen():
        browser = find_browser()
        if browser:
            subprocess.Popen([browser, f"--app={url}", "--start-maximized", "--autoplay-policy=no-user-gesture-required"])
        else:
            webbrowser.open(url)

    tk.Button(
        btn_row, text="เปิดหน้าต่าง Karaoke", command=reopen, bg="#ff3b7f", fg="white", relief="flat", padx=14, pady=6,
        font=("Segoe UI", 9, "bold"), cursor="hand2"
    ).pack(side=tk.LEFT, padx=6)
    tk.Button(
        btn_row, text="ปิดโปรแกรม", command=root.destroy, bg="#1c2238", fg="#f5f6fa", relief="flat", padx=14, pady=6,
        font=("Segoe UI", 9), cursor="hand2"
    ).pack(side=tk.LEFT, padx=6)

    root.mainloop()


def main():
    if "--self-test" in sys.argv:
        import urllib.request

        server, port = start_server(0)
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            for path in ("/", "/index.html", "/logo.png"):
                with opener.open(f"http://127.0.0.1:{port}{path}", timeout=5) as r:
                    data = r.read()
                    assert r.status == 200 and len(data) > 0, f"Bad response for {path}: {r.status}"
                    if path == "/index.html":
                        html = data.decode("utf-8")
                        assert "fishermanson.github.io/judas.github.io" in html
                        assert "broker.emqx.io" in html
                        assert "replayCurrent" in html
                        assert "เพื่อชีวิต" in html
            print(f"SELF_TEST_OK port={port}")
        finally:
            server.shutdown()
            server.server_close()
        return

    server, port = start_server(FIXED_PORT)
    url = f"http://127.0.0.1:{port}/"
    browser = find_browser()

    try:
        if browser:
            PROFILE_DIR.mkdir(parents=True, exist_ok=True)
            args = [
                browser,
                f"--user-data-dir={PROFILE_DIR}",
                f"--app={url}",
                "--start-maximized",
                "--autoplay-policy=no-user-gesture-required",
                "--no-first-run",
                "--no-default-browser-check",
            ]
            t0 = time.time()
            proc = subprocess.Popen(args)
            rc = proc.wait()
            elapsed = time.time() - t0
            # If the browser handed off to an existing process and returned immediately, keep server alive with a small controller window.
            if elapsed < 3.0 and rc == 0:
                show_control_window(url)
        else:
            webbrowser.open(url)
            show_control_window(url)
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
