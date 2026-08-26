#!/usr/bin/env python3
"""Open a generated YouTube caption archive through a local HTTP server."""

import argparse
import functools
import http.server
import socket
import socketserver
import threading
import time
import urllib.parse
import webbrowser
from pathlib import Path


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        return


def free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def open_archive(root, relative_page):
    root = Path(root).expanduser().resolve()
    page = relative_page.replace("\\", "/").lstrip("/")
    target = root / urllib.parse.unquote(page.split("?", 1)[0])
    if not target.exists():
        raise SystemExit(f"找不到页面：{target}")

    port = free_port()
    handler = functools.partial(QuietHandler, directory=str(root))
    with socketserver.TCPServer(("127.0.0.1", port), handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        url = f"http://127.0.0.1:{port}/{urllib.parse.quote(page, safe='/?=&%')}"
        separator = "&" if "?" in url else "?"
        url = f"{url}{separator}t={int(time.time())}"
        print(f"正在打开：{url}")
        print("观看期间请保留此窗口；结束时按 Control + C。")
        webbrowser.open(url)
        try:
            while True:
                time.sleep(3600)
        except KeyboardInterrupt:
            print("\n已关闭。")


def main():
    parser = argparse.ArgumentParser(description="打开本地 YouTube 字幕档案")
    parser.add_argument("--root", default=".", help="档案根目录，默认当前目录")
    parser.add_argument("--page", default="index.html", help="相对根目录的 HTML 页面")
    args = parser.parse_args()
    open_archive(args.root, args.page)


if __name__ == "__main__":
    main()
