"""Мини-магазин для совместной проверки UI и HTTP. Один сервер на один тест."""

from contextlib import contextmanager
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock, Thread
from urllib.parse import unquote, urlsplit

import simplejson

PRODUCTS = {
    "Sauce Labs Backpack": Decimal("29.99"),
    "Sauce Labs Bike Light": Decimal("9.99"),
    "Sauce Labs Bolt T-Shirt": Decimal("15.99"),
}
HTML = Path(__file__).with_name("shop.html").read_bytes()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, payload):
        html = isinstance(payload, bytes)
        data = payload if html else simplejson.dumps(payload, use_decimal=True).encode()
        if self.path.startswith("/api/"):
            client = "UI" if self.headers.get("User-Agent", "").startswith("Mozilla") else "API"
            self.server.history.append(
                f"{client:3} {self.command:4} {unquote(self.path)} -> {status} {data.decode()}"
            )
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8" if html else "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = unquote(urlsplit(self.path).path)
        if path in ("/", "/cart"):
            return self.reply(200, HTML)
        if path == "/api/cart":
            with self.server.lock:
                items = self.server.items.copy()
            return self.reply(200, {"items": items})
        if path == "/api/products":
            return self.reply(200, PRODUCTS)
        if path.startswith("/api/products/"):
            name = path.removeprefix("/api/products/")
            if name in PRODUCTS:
                return self.reply(200, {"name": name, "price": PRODUCTS[name]})
        self.reply(404, {"error": "Not found"})

    def do_POST(self):
        if self.path != "/api/cart":
            return self.reply(404, {"error": "Not found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 4096:
                raise ValueError
            body = simplejson.loads(self.rfile.read(length))
            if not isinstance(body, dict) or not isinstance(body.get("name"), str):
                raise ValueError
            name = body["name"]
        except ValueError:
            return self.reply(400, {"error": "Expected product name"})
        if name not in PRODUCTS:
            return self.reply(404, {"error": "Unknown product"})
        with self.server.lock:
            if name in self.server.items:
                return self.reply(409, {"error": "Already in cart"})
            self.server.items.append(name)
            items = self.server.items.copy()
        self.reply(201, {"items": items})


@contextmanager
def shop_server():
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        server.items = []
        server.history = []
        server.lock = Lock()
        server.url = f"http://127.0.0.1:{server.server_port}/"
        worker = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
        worker.start()
        try:
            yield server
        finally:
            server.shutdown()
            worker.join()


if __name__ == "__main__":
    with shop_server() as shop:
        print(shop.url, flush=True)
        try:
            input("Для остановки нажмите Enter.\n")
        except (KeyboardInterrupt, EOFError):
            pass
