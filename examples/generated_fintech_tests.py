"""Auto-generated API test suite produced by openapi-testgen-cli.

Spec: FinTech Orders & Transfers API v1.2.0
Endpoints: 4 | Total Cases: 50
Deterministic: 50 | LLM: 0 | Rejected LLM: 0
PII/Secrets Redacted Before LLM: 5
"""

from __future__ import annotations

import json
import os
import unittest
import urllib.error
import urllib.parse
import urllib.request

BASE_URL = os.environ.get("API_BASE_URL", 'http://127.0.0.1:8000').rstrip("/")
AUTH_TOKEN = os.environ.get("API_AUTH_TOKEN", 'valid-demo-token')
AUTH_MARKER = "__AUTH_TOKEN__"


def _http_request(method: str, url: str, headers: dict[str, str], body=None) -> tuple[int, str, dict[str, str]]:
    resolved_headers = {
        k: v.replace(AUTH_MARKER, AUTH_TOKEN) if isinstance(v, str) else str(v)
        for k, v in headers.items()
    }
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        resolved_headers.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data, headers=resolved_headers, method=method)
    host = (urllib.parse.urlparse(url).hostname or "").lower()
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({})) if host in {"127.0.0.1", "localhost", "::1"} else urllib.request.build_opener()
    try:
        with opener.open(req, timeout=10) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace"), dict(resp.headers)
    except urllib.error.HTTPError as exc:
        body_text = exc.read().decode("utf-8", errors="replace")
        resp_headers = dict(exc.headers)
        code = exc.code
        exc.close()
        return code, body_text, resp_headers


class TestGeneratedAPI(unittest.TestCase):
    """Generated contract, BVA, negative, auth, and security API tests."""

    def test_get_health_happy_path(self) -> None:
        """[HAPPY_PATH] Valid GET /health request succeeds"""
        path = '/health'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('GET', url, {}, None)
        self.assertLess(status, 500, msg=f'5xx server error on GET {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [200], msg=f'GET {path} returned HTTP {status} (expected [200]): {body_text[:200]}')

    def test_get_health_method_not_allowed_delete(self) -> None:
        """[METHOD_CONTRACT] Unsupported HTTP method DELETE on /health returns 405/404/501"""
        path = '/health'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('DELETE', url, {}, None)
        self.assertLess(status, 500, msg=f'5xx server error on DELETE {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [405, 404, 501], msg=f'DELETE {path} returned HTTP {status} (expected [405, 404, 501]): {body_text[:200]}')

    def test_create_order_happy_path(self) -> None:
        """[HAPPY_PATH] Valid POST /api/v1/orders request succeeds"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 2, 'currency': 'TRY'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [201], msg=f'POST {path} returned HTTP {status} (expected [201]): {body_text[:200]}')

    def test_create_order_auth_missing(self) -> None:
        """[AUTH_SECURITY] POST /api/v1/orders rejects missing auth credentials"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Content-Type': 'application/json'}, {'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 2, 'currency': 'TRY'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [401], msg=f'POST {path} returned HTTP {status} (expected [401]): {body_text[:200]}')

    def test_create_order_auth_invalid_token(self) -> None:
        """[AUTH_SECURITY] POST /api/v1/orders rejects invalid auth token"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer invalid.token.value', 'Content-Type': 'application/json'}, {'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 2, 'currency': 'TRY'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [401, 403], msg=f'POST {path} returned HTTP {status} (expected [401, 403]): {body_text[:200]}')

    def test_create_order_missing_customer_email(self) -> None:
        """[NEGATIVE_SCHEMA] Missing required field 'customer_email' returns 400/422"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'item_sku': 'SKU-PREMIUM-01', 'quantity': 2, 'currency': 'TRY'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_order_missing_item_sku(self) -> None:
        """[NEGATIVE_SCHEMA] Missing required field 'item_sku' returns 400/422"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'customer_email': 'ops@fintech.internal', 'quantity': 2, 'currency': 'TRY'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_order_missing_quantity(self) -> None:
        """[NEGATIVE_SCHEMA] Missing required field 'quantity' returns 400/422"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'currency': 'TRY'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_order_missing_currency(self) -> None:
        """[NEGATIVE_SCHEMA] Missing required field 'currency' returns 400/422"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 2})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_order_bva_customer_email_above_maxlen(self) -> None:
        """[BOUNDARY_VALUE] 'customer_email' longer than maxLength (101) returns 400/422"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'customer_email': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 2, 'currency': 'TRY'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_order_invalid_email_customer_email(self) -> None:
        """[NEGATIVE_SCHEMA] Malformed email in 'customer_email' returns 400/422"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'customer_email': 'not-a-valid-email', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 2, 'currency': 'TRY'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_order_wrong_type_customer_email(self) -> None:
        """[NEGATIVE_SCHEMA] Wrong JSON type for 'customer_email' returns 400/422"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'customer_email': 99999, 'item_sku': 'SKU-PREMIUM-01', 'quantity': 2, 'currency': 'TRY'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_order_bva_item_sku_below_minlen(self) -> None:
        """[BOUNDARY_VALUE] 'item_sku' shorter than minLength (2) returns 400/422"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'customer_email': 'ops@fintech.internal', 'item_sku': 'aa', 'quantity': 2, 'currency': 'TRY'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_order_bva_item_sku_above_maxlen(self) -> None:
        """[BOUNDARY_VALUE] 'item_sku' longer than maxLength (33) returns 400/422"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'customer_email': 'ops@fintech.internal', 'item_sku': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa', 'quantity': 2, 'currency': 'TRY'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_order_wrong_type_item_sku(self) -> None:
        """[NEGATIVE_SCHEMA] Wrong JSON type for 'item_sku' returns 400/422"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'customer_email': 'ops@fintech.internal', 'item_sku': 99999, 'quantity': 2, 'currency': 'TRY'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_order_bva_quantity_at_min(self) -> None:
        """[BOUNDARY_VALUE] 'quantity' at inclusive minimum (1) succeeds"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 1, 'currency': 'TRY'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [201], msg=f'POST {path} returned HTTP {status} (expected [201]): {body_text[:200]}')

    def test_create_order_bva_quantity_below_min(self) -> None:
        """[BOUNDARY_VALUE] 'quantity' below minimum (0) returns 400/422"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 0, 'currency': 'TRY'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_order_bva_quantity_at_max(self) -> None:
        """[BOUNDARY_VALUE] 'quantity' at inclusive maximum (50) succeeds"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 50, 'currency': 'TRY'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [201], msg=f'POST {path} returned HTTP {status} (expected [201]): {body_text[:200]}')

    def test_create_order_bva_quantity_above_max(self) -> None:
        """[BOUNDARY_VALUE] 'quantity' above maximum (51) returns 400/422"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 51, 'currency': 'TRY'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_order_invalid_enum_currency(self) -> None:
        """[NEGATIVE_SCHEMA] Invalid enum value for 'currency' returns 400/422"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 2, 'currency': '__INVALID_ENUM__'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_order_sqli_item_sku(self) -> None:
        """[SECURITY_INJECTION] SQL injection payload in 'item_sku' is safely rejected without 5xx"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'customer_email': 'ops@fintech.internal', 'item_sku': "' OR '1'='1' --", 'quantity': 2, 'currency': 'TRY'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_order_xss_item_sku(self) -> None:
        """[SECURITY_INJECTION] XSS payload in 'item_sku' is safely rejected without 5xx"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'customer_email': 'ops@fintech.internal', 'item_sku': '<script>alert(1)</script>', 'quantity': 2, 'currency': 'TRY'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_order_mass_assignment(self) -> None:
        """[SECURITY_INJECTION] Unexpected privilege fields on POST /api/v1/orders do not cause 5xx"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 2, 'currency': 'TRY', 'role': 'admin', 'is_admin': True})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_order_method_not_allowed_delete(self) -> None:
        """[METHOD_CONTRACT] Unsupported HTTP method DELETE on /api/v1/orders returns 405/404/501"""
        path = '/api/v1/orders'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('DELETE', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, None)
        self.assertLess(status, 500, msg=f'5xx server error on DELETE {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [405, 404, 501], msg=f'DELETE {path} returned HTTP {status} (expected [405, 404, 501]): {body_text[:200]}')

    def test_get_order_by_id_happy_path(self) -> None:
        """[HAPPY_PATH] Valid GET /api/v1/orders/{order_id} request succeeds"""
        path = '/api/v1/orders/{order_id}'.replace('{order_id}', urllib.parse.quote(str('ORD-1001'), safe=''))
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('GET', url, {'Authorization': 'Bearer __AUTH_TOKEN__'}, None)
        self.assertLess(status, 500, msg=f'5xx server error on GET {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [200], msg=f'GET {path} returned HTTP {status} (expected [200]): {body_text[:200]}')

    def test_get_order_by_id_auth_missing(self) -> None:
        """[AUTH_SECURITY] GET /api/v1/orders/{order_id} rejects missing auth credentials"""
        path = '/api/v1/orders/{order_id}'.replace('{order_id}', urllib.parse.quote(str('ORD-1001'), safe=''))
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('GET', url, {}, None)
        self.assertLess(status, 500, msg=f'5xx server error on GET {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [401], msg=f'GET {path} returned HTTP {status} (expected [401]): {body_text[:200]}')

    def test_get_order_by_id_auth_invalid_token(self) -> None:
        """[AUTH_SECURITY] GET /api/v1/orders/{order_id} rejects invalid auth token"""
        path = '/api/v1/orders/{order_id}'.replace('{order_id}', urllib.parse.quote(str('ORD-1001'), safe=''))
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('GET', url, {'Authorization': 'Bearer invalid.token.value'}, None)
        self.assertLess(status, 500, msg=f'5xx server error on GET {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [401, 403], msg=f'GET {path} returned HTTP {status} (expected [401, 403]): {body_text[:200]}')

    def test_get_order_by_id_invalid_query_enum_currency(self) -> None:
        """[NEGATIVE_SCHEMA] Invalid enum for query param 'currency' returns 400/422"""
        path = '/api/v1/orders/{order_id}'.replace('{order_id}', urllib.parse.quote(str('ORD-1001'), safe=''))
        query = {'currency': '__INVALID_ENUM__'}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('GET', url, {'Authorization': 'Bearer __AUTH_TOKEN__'}, None)
        self.assertLess(status, 500, msg=f'5xx server error on GET {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'GET {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_get_order_by_id_sqli_query_currency(self) -> None:
        """[SECURITY_INJECTION] SQLi payload in query param 'currency' is safely rejected"""
        path = '/api/v1/orders/{order_id}'.replace('{order_id}', urllib.parse.quote(str('ORD-1001'), safe=''))
        query = {'currency': "' OR '1'='1' --"}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('GET', url, {'Authorization': 'Bearer __AUTH_TOKEN__'}, None)
        self.assertLess(status, 500, msg=f'5xx server error on GET {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'GET {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_get_order_by_id_method_not_allowed_delete(self) -> None:
        """[METHOD_CONTRACT] Unsupported HTTP method DELETE on /api/v1/orders/{order_id} returns 405/404/501"""
        path = '/api/v1/orders/{order_id}'.replace('{order_id}', urllib.parse.quote(str('ORD-1001'), safe=''))
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('DELETE', url, {'Authorization': 'Bearer __AUTH_TOKEN__'}, None)
        self.assertLess(status, 500, msg=f'5xx server error on DELETE {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [405, 404, 501], msg=f'DELETE {path} returned HTTP {status} (expected [405, 404, 501]): {body_text[:200]}')

    def test_create_transfer_happy_path(self) -> None:
        """[HAPPY_PATH] Valid POST /api/v1/transfers request succeeds"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'iban': 'TR330006100519786457841326', 'amount': 250.5, 'reference': 'Invoice payment'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [201], msg=f'POST {path} returned HTTP {status} (expected [201]): {body_text[:200]}')

    def test_create_transfer_auth_missing(self) -> None:
        """[AUTH_SECURITY] POST /api/v1/transfers rejects missing auth credentials"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Content-Type': 'application/json'}, {'iban': 'TR330006100519786457841326', 'amount': 250.5, 'reference': 'Invoice payment'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [401], msg=f'POST {path} returned HTTP {status} (expected [401]): {body_text[:200]}')

    def test_create_transfer_auth_invalid_token(self) -> None:
        """[AUTH_SECURITY] POST /api/v1/transfers rejects invalid auth token"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer invalid.token.value', 'Content-Type': 'application/json'}, {'iban': 'TR330006100519786457841326', 'amount': 250.5, 'reference': 'Invoice payment'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [401, 403], msg=f'POST {path} returned HTTP {status} (expected [401, 403]): {body_text[:200]}')

    def test_create_transfer_missing_iban(self) -> None:
        """[NEGATIVE_SCHEMA] Missing required field 'iban' returns 400/422"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'amount': 250.5, 'reference': 'Invoice payment'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_transfer_missing_amount(self) -> None:
        """[NEGATIVE_SCHEMA] Missing required field 'amount' returns 400/422"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'iban': 'TR330006100519786457841326', 'reference': 'Invoice payment'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_transfer_missing_reference(self) -> None:
        """[NEGATIVE_SCHEMA] Missing required field 'reference' returns 400/422"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'iban': 'TR330006100519786457841326', 'amount': 250.5})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_transfer_bva_iban_below_minlen(self) -> None:
        """[BOUNDARY_VALUE] 'iban' shorter than minLength (9) returns 400/422"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'iban': 'aaaaaaaaa', 'amount': 250.5, 'reference': 'Invoice payment'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_transfer_bva_iban_above_maxlen(self) -> None:
        """[BOUNDARY_VALUE] 'iban' longer than maxLength (35) returns 400/422"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'iban': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa', 'amount': 250.5, 'reference': 'Invoice payment'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_transfer_wrong_type_iban(self) -> None:
        """[NEGATIVE_SCHEMA] Wrong JSON type for 'iban' returns 400/422"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'iban': 99999, 'amount': 250.5, 'reference': 'Invoice payment'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_transfer_bva_amount_at_min(self) -> None:
        """[BOUNDARY_VALUE] 'amount' at inclusive minimum (1) succeeds"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'iban': 'TR330006100519786457841326', 'amount': 1, 'reference': 'Invoice payment'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [201], msg=f'POST {path} returned HTTP {status} (expected [201]): {body_text[:200]}')

    def test_create_transfer_bva_amount_below_min(self) -> None:
        """[BOUNDARY_VALUE] 'amount' below minimum (0.99) returns 400/422"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'iban': 'TR330006100519786457841326', 'amount': 0.99, 'reference': 'Invoice payment'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_transfer_bva_amount_at_max(self) -> None:
        """[BOUNDARY_VALUE] 'amount' at inclusive maximum (100000) succeeds"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'iban': 'TR330006100519786457841326', 'amount': 100000, 'reference': 'Invoice payment'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [201], msg=f'POST {path} returned HTTP {status} (expected [201]): {body_text[:200]}')

    def test_create_transfer_bva_amount_above_max(self) -> None:
        """[BOUNDARY_VALUE] 'amount' above maximum (100000.01) returns 400/422"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'iban': 'TR330006100519786457841326', 'amount': 100000.01, 'reference': 'Invoice payment'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_transfer_wrong_type_amount(self) -> None:
        """[NEGATIVE_SCHEMA] Wrong JSON type for 'amount' returns 400/422"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'iban': 'TR330006100519786457841326', 'amount': 'invalid_type', 'reference': 'Invoice payment'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_transfer_bva_reference_below_minlen(self) -> None:
        """[BOUNDARY_VALUE] 'reference' shorter than minLength (2) returns 400/422"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'iban': 'TR330006100519786457841326', 'amount': 250.5, 'reference': 'aa'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_transfer_bva_reference_above_maxlen(self) -> None:
        """[BOUNDARY_VALUE] 'reference' longer than maxLength (61) returns 400/422"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'iban': 'TR330006100519786457841326', 'amount': 250.5, 'reference': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_transfer_sqli_iban(self) -> None:
        """[SECURITY_INJECTION] SQL injection payload in 'iban' is safely rejected without 5xx"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'iban': "' OR '1'='1' --", 'amount': 250.5, 'reference': 'Invoice payment'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_transfer_xss_iban(self) -> None:
        """[SECURITY_INJECTION] XSS payload in 'iban' is safely rejected without 5xx"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'iban': '<script>alert(1)</script>', 'amount': 250.5, 'reference': 'Invoice payment'})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_transfer_mass_assignment(self) -> None:
        """[SECURITY_INJECTION] Unexpected privilege fields on POST /api/v1/transfers do not cause 5xx"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('POST', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, {'iban': 'TR330006100519786457841326', 'amount': 250.5, 'reference': 'Invoice payment', 'role': 'admin', 'is_admin': True})
        self.assertLess(status, 500, msg=f'5xx server error on POST {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [400, 422], msg=f'POST {path} returned HTTP {status} (expected [400, 422]): {body_text[:200]}')

    def test_create_transfer_method_not_allowed_delete(self) -> None:
        """[METHOD_CONTRACT] Unsupported HTTP method DELETE on /api/v1/transfers returns 405/404/501"""
        path = '/api/v1/transfers'
        query = {}
        url = f"{BASE_URL}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        status, body_text, _ = _http_request('DELETE', url, {'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, None)
        self.assertLess(status, 500, msg=f'5xx server error on DELETE {path}: HTTP {status} — {body_text[:200]}')
        self.assertIn(status, [405, 404, 501], msg=f'DELETE {path} returned HTTP {status} (expected [405, 404, 501]): {body_text[:200]}')

if __name__ == "__main__":
    unittest.main()
