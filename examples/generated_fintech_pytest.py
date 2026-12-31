"""Auto-generated pytest + requests API test suite produced by openapi-testgen-cli.

Spec: FinTech Orders & Transfers API v1.2.0
Endpoints: 4 | Total Cases: 50
"""

import os
import urllib.parse
import pytest
import requests

AUTH_MARKER = "__AUTH_TOKEN__"


@pytest.fixture(scope='session')
def api_base_url() -> str:
    return os.environ.get("API_BASE_URL", 'http://127.0.0.1:8000').rstrip("/")


@pytest.fixture(scope='session')
def auth_token() -> str:
    return os.environ.get("API_AUTH_TOKEN", 'valid-demo-token')


def _resolve_headers(headers: dict[str, str], token: str) -> dict[str, str]:
    return {k: v.replace(AUTH_MARKER, token) for k, v in headers.items()}

@pytest.mark.happy_path
def test_get_health_happy_path(api_base_url: str, auth_token: str) -> None:
    """[HAPPY_PATH] Valid GET /health request succeeds"""
    path = '/health'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({}, auth_token)
    resp = requests.request('GET', url, headers=headers, params={}, json=None, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [200], f'Expected [200], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.method_contract
def test_get_health_method_not_allowed_delete(api_base_url: str, auth_token: str) -> None:
    """[METHOD_CONTRACT] Unsupported HTTP method DELETE on /health returns 405/404/501"""
    path = '/health'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({}, auth_token)
    resp = requests.request('DELETE', url, headers=headers, params={}, json=None, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [405, 404, 501], f'Expected [405, 404, 501], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.happy_path
def test_create_order_happy_path(api_base_url: str, auth_token: str) -> None:
    """[HAPPY_PATH] Valid POST /api/v1/orders request succeeds"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 2, 'currency': 'TRY'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [201], f'Expected [201], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.auth_security
def test_create_order_auth_missing(api_base_url: str, auth_token: str) -> None:
    """[AUTH_SECURITY] POST /api/v1/orders rejects missing auth credentials"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 2, 'currency': 'TRY'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [401], f'Expected [401], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.auth_security
def test_create_order_auth_invalid_token(api_base_url: str, auth_token: str) -> None:
    """[AUTH_SECURITY] POST /api/v1/orders rejects invalid auth token"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer invalid.token.value', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 2, 'currency': 'TRY'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [401, 403], f'Expected [401, 403], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.negative_schema
def test_create_order_missing_customer_email(api_base_url: str, auth_token: str) -> None:
    """[NEGATIVE_SCHEMA] Missing required field 'customer_email' returns 400/422"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'item_sku': 'SKU-PREMIUM-01', 'quantity': 2, 'currency': 'TRY'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.negative_schema
def test_create_order_missing_item_sku(api_base_url: str, auth_token: str) -> None:
    """[NEGATIVE_SCHEMA] Missing required field 'item_sku' returns 400/422"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'ops@fintech.internal', 'quantity': 2, 'currency': 'TRY'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.negative_schema
def test_create_order_missing_quantity(api_base_url: str, auth_token: str) -> None:
    """[NEGATIVE_SCHEMA] Missing required field 'quantity' returns 400/422"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'currency': 'TRY'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.negative_schema
def test_create_order_missing_currency(api_base_url: str, auth_token: str) -> None:
    """[NEGATIVE_SCHEMA] Missing required field 'currency' returns 400/422"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 2}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.boundary_value
def test_create_order_bva_customer_email_above_maxlen(api_base_url: str, auth_token: str) -> None:
    """[BOUNDARY_VALUE] 'customer_email' longer than maxLength (101) returns 400/422"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 2, 'currency': 'TRY'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.negative_schema
def test_create_order_invalid_email_customer_email(api_base_url: str, auth_token: str) -> None:
    """[NEGATIVE_SCHEMA] Malformed email in 'customer_email' returns 400/422"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'not-a-valid-email', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 2, 'currency': 'TRY'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.negative_schema
def test_create_order_wrong_type_customer_email(api_base_url: str, auth_token: str) -> None:
    """[NEGATIVE_SCHEMA] Wrong JSON type for 'customer_email' returns 400/422"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 99999, 'item_sku': 'SKU-PREMIUM-01', 'quantity': 2, 'currency': 'TRY'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.boundary_value
def test_create_order_bva_item_sku_below_minlen(api_base_url: str, auth_token: str) -> None:
    """[BOUNDARY_VALUE] 'item_sku' shorter than minLength (2) returns 400/422"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'ops@fintech.internal', 'item_sku': 'aa', 'quantity': 2, 'currency': 'TRY'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.boundary_value
def test_create_order_bva_item_sku_above_maxlen(api_base_url: str, auth_token: str) -> None:
    """[BOUNDARY_VALUE] 'item_sku' longer than maxLength (33) returns 400/422"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'ops@fintech.internal', 'item_sku': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa', 'quantity': 2, 'currency': 'TRY'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.negative_schema
def test_create_order_wrong_type_item_sku(api_base_url: str, auth_token: str) -> None:
    """[NEGATIVE_SCHEMA] Wrong JSON type for 'item_sku' returns 400/422"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'ops@fintech.internal', 'item_sku': 99999, 'quantity': 2, 'currency': 'TRY'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.boundary_value
def test_create_order_bva_quantity_at_min(api_base_url: str, auth_token: str) -> None:
    """[BOUNDARY_VALUE] 'quantity' at inclusive minimum (1) succeeds"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 1, 'currency': 'TRY'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [201], f'Expected [201], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.boundary_value
def test_create_order_bva_quantity_below_min(api_base_url: str, auth_token: str) -> None:
    """[BOUNDARY_VALUE] 'quantity' below minimum (0) returns 400/422"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 0, 'currency': 'TRY'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.boundary_value
def test_create_order_bva_quantity_at_max(api_base_url: str, auth_token: str) -> None:
    """[BOUNDARY_VALUE] 'quantity' at inclusive maximum (50) succeeds"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 50, 'currency': 'TRY'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [201], f'Expected [201], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.boundary_value
def test_create_order_bva_quantity_above_max(api_base_url: str, auth_token: str) -> None:
    """[BOUNDARY_VALUE] 'quantity' above maximum (51) returns 400/422"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 51, 'currency': 'TRY'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.negative_schema
def test_create_order_invalid_enum_currency(api_base_url: str, auth_token: str) -> None:
    """[NEGATIVE_SCHEMA] Invalid enum value for 'currency' returns 400/422"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 2, 'currency': '__INVALID_ENUM__'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.security_injection
def test_create_order_sqli_item_sku(api_base_url: str, auth_token: str) -> None:
    """[SECURITY_INJECTION] SQL injection payload in 'item_sku' is safely rejected without 5xx"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'ops@fintech.internal', 'item_sku': "' OR '1'='1' --", 'quantity': 2, 'currency': 'TRY'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.security_injection
def test_create_order_xss_item_sku(api_base_url: str, auth_token: str) -> None:
    """[SECURITY_INJECTION] XSS payload in 'item_sku' is safely rejected without 5xx"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'ops@fintech.internal', 'item_sku': '<script>alert(1)</script>', 'quantity': 2, 'currency': 'TRY'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.security_injection
def test_create_order_mass_assignment(api_base_url: str, auth_token: str) -> None:
    """[SECURITY_INJECTION] Unexpected privilege fields on POST /api/v1/orders do not cause 5xx"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'customer_email': 'ops@fintech.internal', 'item_sku': 'SKU-PREMIUM-01', 'quantity': 2, 'currency': 'TRY', 'role': 'admin', 'is_admin': True}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.method_contract
def test_create_order_method_not_allowed_delete(api_base_url: str, auth_token: str) -> None:
    """[METHOD_CONTRACT] Unsupported HTTP method DELETE on /api/v1/orders returns 405/404/501"""
    path = '/api/v1/orders'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('DELETE', url, headers=headers, params={}, json=None, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [405, 404, 501], f'Expected [405, 404, 501], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.happy_path
def test_get_order_by_id_happy_path(api_base_url: str, auth_token: str) -> None:
    """[HAPPY_PATH] Valid GET /api/v1/orders/{order_id} request succeeds"""
    path = '/api/v1/orders/{order_id}'.replace('{order_id}', urllib.parse.quote(str('ORD-1001'), safe=''))
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__'}, auth_token)
    resp = requests.request('GET', url, headers=headers, params={}, json=None, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [200], f'Expected [200], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.auth_security
def test_get_order_by_id_auth_missing(api_base_url: str, auth_token: str) -> None:
    """[AUTH_SECURITY] GET /api/v1/orders/{order_id} rejects missing auth credentials"""
    path = '/api/v1/orders/{order_id}'.replace('{order_id}', urllib.parse.quote(str('ORD-1001'), safe=''))
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({}, auth_token)
    resp = requests.request('GET', url, headers=headers, params={}, json=None, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [401], f'Expected [401], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.auth_security
def test_get_order_by_id_auth_invalid_token(api_base_url: str, auth_token: str) -> None:
    """[AUTH_SECURITY] GET /api/v1/orders/{order_id} rejects invalid auth token"""
    path = '/api/v1/orders/{order_id}'.replace('{order_id}', urllib.parse.quote(str('ORD-1001'), safe=''))
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer invalid.token.value'}, auth_token)
    resp = requests.request('GET', url, headers=headers, params={}, json=None, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [401, 403], f'Expected [401, 403], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.negative_schema
def test_get_order_by_id_invalid_query_enum_currency(api_base_url: str, auth_token: str) -> None:
    """[NEGATIVE_SCHEMA] Invalid enum for query param 'currency' returns 400/422"""
    path = '/api/v1/orders/{order_id}'.replace('{order_id}', urllib.parse.quote(str('ORD-1001'), safe=''))
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__'}, auth_token)
    resp = requests.request('GET', url, headers=headers, params={'currency': '__INVALID_ENUM__'}, json=None, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.security_injection
def test_get_order_by_id_sqli_query_currency(api_base_url: str, auth_token: str) -> None:
    """[SECURITY_INJECTION] SQLi payload in query param 'currency' is safely rejected"""
    path = '/api/v1/orders/{order_id}'.replace('{order_id}', urllib.parse.quote(str('ORD-1001'), safe=''))
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__'}, auth_token)
    resp = requests.request('GET', url, headers=headers, params={'currency': "' OR '1'='1' --"}, json=None, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.method_contract
def test_get_order_by_id_method_not_allowed_delete(api_base_url: str, auth_token: str) -> None:
    """[METHOD_CONTRACT] Unsupported HTTP method DELETE on /api/v1/orders/{order_id} returns 405/404/501"""
    path = '/api/v1/orders/{order_id}'.replace('{order_id}', urllib.parse.quote(str('ORD-1001'), safe=''))
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__'}, auth_token)
    resp = requests.request('DELETE', url, headers=headers, params={}, json=None, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [405, 404, 501], f'Expected [405, 404, 501], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.happy_path
def test_create_transfer_happy_path(api_base_url: str, auth_token: str) -> None:
    """[HAPPY_PATH] Valid POST /api/v1/transfers request succeeds"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'iban': 'TR330006100519786457841326', 'amount': 250.5, 'reference': 'Invoice payment'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [201], f'Expected [201], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.auth_security
def test_create_transfer_auth_missing(api_base_url: str, auth_token: str) -> None:
    """[AUTH_SECURITY] POST /api/v1/transfers rejects missing auth credentials"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'iban': 'TR330006100519786457841326', 'amount': 250.5, 'reference': 'Invoice payment'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [401], f'Expected [401], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.auth_security
def test_create_transfer_auth_invalid_token(api_base_url: str, auth_token: str) -> None:
    """[AUTH_SECURITY] POST /api/v1/transfers rejects invalid auth token"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer invalid.token.value', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'iban': 'TR330006100519786457841326', 'amount': 250.5, 'reference': 'Invoice payment'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [401, 403], f'Expected [401, 403], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.negative_schema
def test_create_transfer_missing_iban(api_base_url: str, auth_token: str) -> None:
    """[NEGATIVE_SCHEMA] Missing required field 'iban' returns 400/422"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'amount': 250.5, 'reference': 'Invoice payment'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.negative_schema
def test_create_transfer_missing_amount(api_base_url: str, auth_token: str) -> None:
    """[NEGATIVE_SCHEMA] Missing required field 'amount' returns 400/422"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'iban': 'TR330006100519786457841326', 'reference': 'Invoice payment'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.negative_schema
def test_create_transfer_missing_reference(api_base_url: str, auth_token: str) -> None:
    """[NEGATIVE_SCHEMA] Missing required field 'reference' returns 400/422"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'iban': 'TR330006100519786457841326', 'amount': 250.5}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.boundary_value
def test_create_transfer_bva_iban_below_minlen(api_base_url: str, auth_token: str) -> None:
    """[BOUNDARY_VALUE] 'iban' shorter than minLength (9) returns 400/422"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'iban': 'aaaaaaaaa', 'amount': 250.5, 'reference': 'Invoice payment'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.boundary_value
def test_create_transfer_bva_iban_above_maxlen(api_base_url: str, auth_token: str) -> None:
    """[BOUNDARY_VALUE] 'iban' longer than maxLength (35) returns 400/422"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'iban': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa', 'amount': 250.5, 'reference': 'Invoice payment'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.negative_schema
def test_create_transfer_wrong_type_iban(api_base_url: str, auth_token: str) -> None:
    """[NEGATIVE_SCHEMA] Wrong JSON type for 'iban' returns 400/422"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'iban': 99999, 'amount': 250.5, 'reference': 'Invoice payment'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.boundary_value
def test_create_transfer_bva_amount_at_min(api_base_url: str, auth_token: str) -> None:
    """[BOUNDARY_VALUE] 'amount' at inclusive minimum (1) succeeds"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'iban': 'TR330006100519786457841326', 'amount': 1, 'reference': 'Invoice payment'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [201], f'Expected [201], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.boundary_value
def test_create_transfer_bva_amount_below_min(api_base_url: str, auth_token: str) -> None:
    """[BOUNDARY_VALUE] 'amount' below minimum (0.99) returns 400/422"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'iban': 'TR330006100519786457841326', 'amount': 0.99, 'reference': 'Invoice payment'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.boundary_value
def test_create_transfer_bva_amount_at_max(api_base_url: str, auth_token: str) -> None:
    """[BOUNDARY_VALUE] 'amount' at inclusive maximum (100000) succeeds"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'iban': 'TR330006100519786457841326', 'amount': 100000, 'reference': 'Invoice payment'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [201], f'Expected [201], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.boundary_value
def test_create_transfer_bva_amount_above_max(api_base_url: str, auth_token: str) -> None:
    """[BOUNDARY_VALUE] 'amount' above maximum (100000.01) returns 400/422"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'iban': 'TR330006100519786457841326', 'amount': 100000.01, 'reference': 'Invoice payment'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.negative_schema
def test_create_transfer_wrong_type_amount(api_base_url: str, auth_token: str) -> None:
    """[NEGATIVE_SCHEMA] Wrong JSON type for 'amount' returns 400/422"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'iban': 'TR330006100519786457841326', 'amount': 'invalid_type', 'reference': 'Invoice payment'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.boundary_value
def test_create_transfer_bva_reference_below_minlen(api_base_url: str, auth_token: str) -> None:
    """[BOUNDARY_VALUE] 'reference' shorter than minLength (2) returns 400/422"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'iban': 'TR330006100519786457841326', 'amount': 250.5, 'reference': 'aa'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.boundary_value
def test_create_transfer_bva_reference_above_maxlen(api_base_url: str, auth_token: str) -> None:
    """[BOUNDARY_VALUE] 'reference' longer than maxLength (61) returns 400/422"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'iban': 'TR330006100519786457841326', 'amount': 250.5, 'reference': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.security_injection
def test_create_transfer_sqli_iban(api_base_url: str, auth_token: str) -> None:
    """[SECURITY_INJECTION] SQL injection payload in 'iban' is safely rejected without 5xx"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'iban': "' OR '1'='1' --", 'amount': 250.5, 'reference': 'Invoice payment'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.security_injection
def test_create_transfer_xss_iban(api_base_url: str, auth_token: str) -> None:
    """[SECURITY_INJECTION] XSS payload in 'iban' is safely rejected without 5xx"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'iban': '<script>alert(1)</script>', 'amount': 250.5, 'reference': 'Invoice payment'}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.security_injection
def test_create_transfer_mass_assignment(api_base_url: str, auth_token: str) -> None:
    """[SECURITY_INJECTION] Unexpected privilege fields on POST /api/v1/transfers do not cause 5xx"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('POST', url, headers=headers, params={}, json={'iban': 'TR330006100519786457841326', 'amount': 250.5, 'reference': 'Invoice payment', 'role': 'admin', 'is_admin': True}, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [400, 422], f'Expected [400, 422], got {resp.status_code}: {resp.text[:200]}'

@pytest.mark.method_contract
def test_create_transfer_method_not_allowed_delete(api_base_url: str, auth_token: str) -> None:
    """[METHOD_CONTRACT] Unsupported HTTP method DELETE on /api/v1/transfers returns 405/404/501"""
    path = '/api/v1/transfers'
    url = f"{api_base_url}{path}"
    headers = _resolve_headers({'Authorization': 'Bearer __AUTH_TOKEN__', 'Content-Type': 'application/json'}, auth_token)
    resp = requests.request('DELETE', url, headers=headers, params={}, json=None, timeout=10)
    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'
    assert resp.status_code in [405, 404, 501], f'Expected [405, 404, 501], got {resp.status_code}: {resp.text[:200]}'
