"""Stdlib ThreadingHTTPServer implementing the FinTech Orders & Transfers demo API.

Supports two modes:
- strict_mode=True:  enforces every OpenAPI contract rule (100% pass target).
- strict_mode=False: embeds 2 realistic defects caught by generated tests:
    1. Boundary bug on POST /api/v1/transfers (accepts amount > 100000 with HTTP 201).
    2. Input handling bug on POST /api/v1/orders (HTTP 500 on SQL injection payload).
"""

from __future__ import annotations

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
import threading
import urllib.parse
from typing import Any

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_VALID_CURRENCIES = {"TRY", "USD", "EUR"}
_VALID_TOKEN = "valid-demo-token"
_ORDER_DETAIL_RE = re.compile(r"^/api/v1/orders/([^/]+)$")


def _make_handler(strict_mode: bool) -> type[BaseHTTPRequestHandler]:
    class DemoFinTechHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            # Keep CLI and test output clean.
            return

        def _send_json(self, status: int, payload: dict[str, Any]) -> None:
            encoded = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def _check_auth(self) -> bool:
            header = self.headers.get("Authorization", "")
            if header != f"Bearer {_VALID_TOKEN}":
                self._send_json(401, {"error": "Unauthorized: valid Bearer token required"})
                return False
            return True

        def _read_json(self) -> tuple[dict[str, Any] | None, bool]:
            length = int(self.headers.get("Content-Length", "0") or "0")
            if length == 0:
                return None, False
            raw = self.rfile.read(length).decode("utf-8", errors="replace")
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError:
                return None, False
            if not isinstance(parsed, dict):
                return None, False
            return parsed, True

        def _dispatch(self, method: str) -> None:
            parsed_url = urllib.parse.urlparse(self.path)
            path = parsed_url.path
            query = urllib.parse.parse_qs(parsed_url.query)

            if path == "/health":
                if method != "GET":
                    self._send_json(405, {"error": f"Method {method} not allowed on /health"})
                    return
                self._send_json(200, {"status": "ok", "service": "fintech-demo-api"})
                return

            if path == "/api/v1/orders":
                if method != "POST":
                    self._send_json(405, {"error": f"Method {method} not allowed on /api/v1/orders"})
                    return
                if not self._check_auth():
                    return
                self._handle_create_order()
                return

            order_match = _ORDER_DETAIL_RE.match(path)
            if order_match:
                if method != "GET":
                    self._send_json(405, {"error": f"Method {method} not allowed on {path}"})
                    return
                if not self._check_auth():
                    return
                order_id = urllib.parse.unquote(order_match.group(1))
                currency = query.get("currency", [None])[0]
                if currency is not None and currency not in _VALID_CURRENCIES:
                    self._send_json(422, {"error": f"Invalid currency '{currency}'"})
                    return
                self._send_json(
                    200,
                    {"order_id": order_id, "status": "confirmed", "currency": currency or "TRY"},
                )
                return

            if path == "/api/v1/transfers":
                if method != "POST":
                    self._send_json(405, {"error": f"Method {method} not allowed on /api/v1/transfers"})
                    return
                if not self._check_auth():
                    return
                self._handle_create_transfer()
                return

            self._send_json(404, {"error": f"Not found: {path}"})

        def _handle_create_order(self) -> None:
            data, ok = self._read_json()
            if not ok or data is None:
                self._send_json(422, {"error": "Invalid JSON object body"})
                return

            allowed = {"customer_email", "item_sku", "quantity", "currency"}
            extra = set(data.keys()) - allowed
            if extra:
                self._send_json(422, {"error": f"Unexpected fields: {sorted(extra)}"})
                return

            missing = allowed - set(data.keys())
            if missing:
                self._send_json(422, {"error": f"Missing required fields: {sorted(missing)}"})
                return

            email = data["customer_email"]
            sku = data["item_sku"]
            qty = data["quantity"]
            currency = data["currency"]

            if not isinstance(email, str) or len(email) > 100 or not _EMAIL_RE.match(email):
                self._send_json(422, {"error": "Invalid customer_email"})
                return
            if not isinstance(sku, str):
                self._send_json(422, {"error": "item_sku must be a string"})
                return

            # Intentional defect in demo mode (strict_mode=False): unhandled SQL injection crashes with 500.
            if ("' OR '1'='1" in sku or "'" in sku) and not strict_mode:
                self._send_json(
                    500,
                    {"error": "Internal Server Error: SQL syntax error near unescaped quote in item_sku"},
                )
                return

            if "<script" in sku.lower() or "'" in sku:
                self._send_json(422, {"error": "Rejected unsafe characters in item_sku"})
                return
            if len(sku) < 3 or len(sku) > 32:
                self._send_json(422, {"error": "item_sku length must be between 3 and 32"})
                return
            if isinstance(qty, bool) or not isinstance(qty, int) or qty < 1 or qty > 50:
                self._send_json(422, {"error": "quantity must be an integer between 1 and 50"})
                return
            if not isinstance(currency, str) or currency not in _VALID_CURRENCIES:
                self._send_json(422, {"error": "currency must be one of TRY, USD, EUR"})
                return

            self._send_json(201, {"order_id": "ORD-1001", "status": "created", "currency": currency})

        def _handle_create_transfer(self) -> None:
            data, ok = self._read_json()
            if not ok or data is None:
                self._send_json(422, {"error": "Invalid JSON object body"})
                return

            allowed = {"iban", "amount", "reference"}
            extra = set(data.keys()) - allowed
            if extra:
                self._send_json(422, {"error": f"Unexpected fields: {sorted(extra)}"})
                return

            missing = allowed - set(data.keys())
            if missing:
                self._send_json(422, {"error": f"Missing required fields: {sorted(missing)}"})
                return

            iban = data["iban"]
            amount = data["amount"]
            reference = data["reference"]

            if not isinstance(iban, str) or len(iban) < 10 or len(iban) > 34:
                self._send_json(422, {"error": "iban length must be between 10 and 34"})
                return
            if "<script" in iban.lower() or "'" in iban:
                self._send_json(422, {"error": "Rejected unsafe characters in iban"})
                return
            if isinstance(amount, bool) or not isinstance(amount, (int, float)):
                self._send_json(422, {"error": "amount must be a number"})
                return
            if amount < 1:
                self._send_json(422, {"error": "amount must be >= 1"})
                return
            # Intentional defect in demo mode (strict_mode=False): forgets upper boundary check!
            if amount > 100000 and strict_mode:
                self._send_json(422, {"error": "amount must be <= 100000"})
                return
            if not isinstance(reference, str) or len(reference) < 3 or len(reference) > 60:
                self._send_json(422, {"error": "reference length must be between 3 and 60"})
                return
            if "<script" in reference.lower() or "'" in reference:
                self._send_json(422, {"error": "Rejected unsafe characters in reference"})
                return

            self._send_json(201, {"transfer_id": "TRF-5001", "status": "queued", "amount": amount})

        def do_GET(self) -> None:
            self._dispatch("GET")

        def do_POST(self) -> None:
            self._dispatch("POST")

        def do_PUT(self) -> None:
            self._dispatch("PUT")

        def do_PATCH(self) -> None:
            self._dispatch("PATCH")

        def do_DELETE(self) -> None:
            self._dispatch("DELETE")

    return DemoFinTechHandler


def start_demo_server(
    host: str = "127.0.0.1",
    port: int = 0,
    strict_mode: bool = False,
) -> tuple[ThreadingHTTPServer, str, threading.Thread]:
    """Start the demo FinTech API in a background daemon thread."""
    server = ThreadingHTTPServer((host, port), _make_handler(strict_mode=strict_mode))
    actual_port = server.server_address[1]
    base_url = f"http://{host}:{actual_port}"
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, base_url, thread


def main() -> int:
    parser = argparse.ArgumentParser(description="Run embedded FinTech demo API server.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--strict", action="store_true", help="Fix intentional demo bugs.")
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), _make_handler(strict_mode=args.strict))
    print(f"FinTech demo API listening on http://{args.host}:{args.port} (strict={args.strict})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
