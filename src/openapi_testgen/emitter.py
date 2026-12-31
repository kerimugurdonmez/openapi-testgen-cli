"""Code emitters for stdlib unittest and pytest+requests API suites, plus Markdown/JSON reports."""

from __future__ import annotations

from collections import Counter
import json

from .models import GenerationResult, TestCategory

_CATEGORY_ORDER = [
    TestCategory.HAPPY_PATH,
    TestCategory.BOUNDARY_VALUE,
    TestCategory.NEGATIVE_SCHEMA,
    TestCategory.AUTH_SECURITY,
    TestCategory.SECURITY_INJECTION,
    TestCategory.METHOD_CONTRACT,
]


def _render_path_expr(path: str, path_params: dict) -> str:
    expr = repr(path)
    if not path_params:
        return expr
    parts = [expr]
    for key, val in path_params.items():
        parts.append(f".replace({repr('{' + key + '}')}, urllib.parse.quote(str({repr(val)}), safe=''))")
    return "".join(parts)


def emit_stdlib_tests(
    result: GenerationResult,
    default_base_url: str = "http://127.0.0.1:8000",
    default_auth_token: str = "valid-demo-token",
) -> str:
    """Emit a self-contained zero-dependency unittest API test module."""
    lines: list[str] = [
        '"""Auto-generated API test suite produced by openapi-testgen-cli.',
        "",
        f"Spec: {result.spec_title} v{result.spec_version}",
        f"Endpoints: {len(result.endpoints)} | Total Cases: {len(result.cases)}",
        f"Deterministic: {result.deterministic_count} | LLM: {result.llm_count} | Rejected LLM: {result.rejected_llm_count}",
        f"PII/Secrets Redacted Before LLM: {result.redaction.redacted_count}",
        '"""',
        "",
        "from __future__ import annotations",
        "",
        "import json",
        "import os",
        "import unittest",
        "import urllib.error",
        "import urllib.parse",
        "import urllib.request",
        "",
        f'BASE_URL = os.environ.get("API_BASE_URL", {default_base_url!r}).rstrip("/")',
        f'AUTH_TOKEN = os.environ.get("API_AUTH_TOKEN", {default_auth_token!r})',
        'AUTH_MARKER = "__AUTH_TOKEN__"',
        "",
        "",
        "def _http_request(method: str, url: str, headers: dict[str, str], body=None) -> tuple[int, str, dict[str, str]]:",
        "    resolved_headers = {",
        "        k: v.replace(AUTH_MARKER, AUTH_TOKEN) if isinstance(v, str) else str(v)",
        "        for k, v in headers.items()",
        "    }",
        "    data = None",
        "    if body is not None:",
        '        data = json.dumps(body).encode("utf-8")',
        '        resolved_headers.setdefault("Content-Type", "application/json")',
        "    req = urllib.request.Request(url, data=data, headers=resolved_headers, method=method)",
        '    host = (urllib.parse.urlparse(url).hostname or "").lower()',
        '    opener = urllib.request.build_opener(urllib.request.ProxyHandler({})) if host in {"127.0.0.1", "localhost", "::1"} else urllib.request.build_opener()',
        "    try:",
        "        with opener.open(req, timeout=10) as resp:",
        '            return resp.status, resp.read().decode("utf-8", errors="replace"), dict(resp.headers)',
        "    except urllib.error.HTTPError as exc:",
        '        body_text = exc.read().decode("utf-8", errors="replace")',
        "        resp_headers = dict(exc.headers)",
        "        code = exc.code",
        "        exc.close()",
        "        return code, body_text, resp_headers",
        "",
        "",
        "class TestGeneratedAPI(unittest.TestCase):",
        '    """Generated contract, BVA, negative, auth, and security API tests."""',
        "",
    ]

    for case in result.cases:
        path_expr = _render_path_expr(case.endpoint_path, case.path_params)
        lines.extend(
            [
                f"    def {case.test_name}(self) -> None:",
                f'        """[{case.category.value}] {case.description}"""',
                f"        path = {path_expr}",
                f"        query = {case.query_params!r}",
                '        url = f"{BASE_URL}{path}"',
                "        if query:",
                '            url = f"{url}?{urllib.parse.urlencode(query)}"',
                f"        status, body_text, _ = _http_request({case.http_method!r}, url, {case.headers!r}, {case.body!r})",
            ]
        )
        if case.forbid_5xx:
            lines.append(
                f"        self.assertLess(status, 500, msg=f'5xx server error on {case.http_method} {{path}}: HTTP {{status}} — {{body_text[:200]}}')"
            )
        lines.append(
            f"        self.assertIn(status, {case.expected_statuses!r}, msg=f'{case.http_method} {{path}} returned HTTP {{status}} (expected {case.expected_statuses}): {{body_text[:200]}}')"
        )
        lines.append("")

    lines.extend(
        [
            'if __name__ == "__main__":',
            "    unittest.main()",
            "",
        ]
    )
    return "\n".join(lines)


def emit_pytest_tests(
    result: GenerationResult,
    default_base_url: str = "http://127.0.0.1:8000",
    default_auth_token: str = "valid-demo-token",
) -> str:
    """Emit an idiomatic pytest + requests API test module."""
    lines: list[str] = [
        '"""Auto-generated pytest + requests API test suite produced by openapi-testgen-cli.',
        "",
        f"Spec: {result.spec_title} v{result.spec_version}",
        f"Endpoints: {len(result.endpoints)} | Total Cases: {len(result.cases)}",
        '"""',
        "",
        "import os",
        "import urllib.parse",
        "import pytest",
        "import requests",
        "",
        'AUTH_MARKER = "__AUTH_TOKEN__"',
        "",
        "",
        "@pytest.fixture(scope='session')",
        "def api_base_url() -> str:",
        f'    return os.environ.get("API_BASE_URL", {default_base_url!r}).rstrip("/")',
        "",
        "",
        "@pytest.fixture(scope='session')",
        "def auth_token() -> str:",
        f'    return os.environ.get("API_AUTH_TOKEN", {default_auth_token!r})',
        "",
        "",
        "def _resolve_headers(headers: dict[str, str], token: str) -> dict[str, str]:",
        "    return {k: v.replace(AUTH_MARKER, token) for k, v in headers.items()}",
        "",
    ]

    for case in result.cases:
        mark = case.category.value.lower()
        path_expr = _render_path_expr(case.endpoint_path, case.path_params)
        lines.extend(
            [
                f"@pytest.mark.{mark}",
                f"def {case.test_name}(api_base_url: str, auth_token: str) -> None:",
                f'    """[{case.category.value}] {case.description}"""',
                f"    path = {path_expr}",
                '    url = f"{api_base_url}{path}"',
                f"    headers = _resolve_headers({case.headers!r}, auth_token)",
                f"    resp = requests.request({case.http_method!r}, url, headers=headers, params={case.query_params!r}, json={case.body!r}, timeout=10)",
            ]
        )
        if case.forbid_5xx:
            lines.append("    assert resp.status_code < 500, f'Unexpected 5xx: {resp.status_code} {resp.text[:200]}'")
        lines.append(
            f"    assert resp.status_code in {case.expected_statuses!r}, f'Expected {case.expected_statuses}, got {{resp.status_code}}: {{resp.text[:200]}}'"
        )
        lines.append("")

    return "\n".join(lines)


def render_coverage_markdown(result: GenerationResult, language: str = "en") -> str:
    """Render an English or Turkish Markdown coverage and privacy redaction report."""
    is_tr = language == "tr"
    title = "OpenAPI Test Üretim ve Kapsam Raporu" if is_tr else "OpenAPI Test Generation & Coverage Report"
    summary_h = "Özet Metrikler" if is_tr else "Executive Summary"
    metric_col = "Metrik" if is_tr else "Metric"
    value_col = "Değer" if is_tr else "Value"
    cat_h = "Kategori Dağılımı" if is_tr else "Category Breakdown"
    matrix_h = "Endpoint Kapsam Matrisi" if is_tr else "Endpoint Coverage Matrix"
    redact_h = "Veri Gizliliği (LLM Öncesi Maskeleme)" if is_tr else "Privacy Guardrail (Pre-LLM Redaction)"

    cat_counts = Counter(c.category for c in result.cases)
    lines = [
        f"## {title}",
        "",
        f"**API:** `{result.spec_title}` (`v{result.spec_version}`)",
        "",
        f"### {summary_h}",
        "",
        f"| {metric_col} | {value_col} |",
        "| --- | ---: |",
        f"| {'Taranan Endpoint' if is_tr else 'Endpoints Parsed'} | {len(result.endpoints)} |",
        f"| {'Üretilen Toplam Test' if is_tr else 'Total Generated Cases'} | {len(result.cases)} |",
        f"| {'Deterministik Testler' if is_tr else 'Deterministic Cases'} | {result.deterministic_count} |",
        f"| {'LLM Ek Testleri' if is_tr else 'LLM Enriched Cases'} | {result.llm_count} |",
        f"| {'Reddedilen Geçersiz LLM Çıktısı' if is_tr else 'Rejected Invalid LLM Suggestions'} | {result.rejected_llm_count} |",
        f"| {'Maskelenen Hassas Veri (PII/Secret)' if is_tr else 'Sensitive Values Redacted'} | {result.redaction.redacted_count} |",
        f"| {'Sağlayıcı / Model' if is_tr else 'Provider / Model'} | `{result.provider} / {result.model}` |",
        f"| {'Üretim Süresi' if is_tr else 'Generation Time'} | {result.elapsed_ms} ms |",
        "",
        f"### {cat_h}",
        "",
        f"| {'Kategori' if is_tr else 'Category'} | {'Test Sayısı' if is_tr else 'Cases'} |",
        "| --- | ---: |",
    ]
    for cat in _CATEGORY_ORDER:
        lines.append(f"| `{cat.value}` | {cat_counts.get(cat, 0)} |")

    lines.extend(
        [
            "",
            f"### {matrix_h}",
            "",
            "| Method | Path | Auth | Happy | BVA | Negative | AuthSec | Security | Method | Total |",
            "| --- | --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )

    for ep in result.endpoints:
        ep_cases = [c for c in result.cases if c.endpoint_path == ep.path and c.test_name.startswith(f"test_{_op_slug(ep.operation_id)}_")]
        c_map = Counter(c.category for c in ep_cases)
        auth_icon = "Yes" if ep.requires_auth else "No"
        if is_tr:
            auth_icon = "Evet" if ep.requires_auth else "Hayır"
        lines.append(
            f"| `{ep.method}` | `{ep.path}` | {auth_icon} | "
            f"{c_map[TestCategory.HAPPY_PATH]} | {c_map[TestCategory.BOUNDARY_VALUE]} | "
            f"{c_map[TestCategory.NEGATIVE_SCHEMA]} | {c_map[TestCategory.AUTH_SECURITY]} | "
            f"{c_map[TestCategory.SECURITY_INJECTION]} | {c_map[TestCategory.METHOD_CONTRACT]} | "
            f"**{len(ep_cases)}** |"
        )

    lines.extend(["", f"### {redact_h}", ""])
    if result.redaction.redacted_count == 0:
        lines.append(
            "- " + ("Spec içinde maskelenmesi gereken hassas veri tespit edilmedi." if is_tr else "No sensitive values detected in the spec.")
        )
    else:
        for r_cat, r_count in sorted(result.redaction.categories_redacted.items()):
            lines.append(f"- `{r_cat}`: **{r_count}**")

    return "\n".join(lines) + "\n"


def _op_slug(operation_id: str) -> str:
    import re

    return re.sub(r"[^a-zA-Z0-9]+", "_", operation_id).strip("_").lower() or "item"


def render_manifest_json(result: GenerationResult) -> str:
    """Serialize GenerationResult into formatted JSON."""
    return json.dumps(result.to_dict(), indent=2, ensure_ascii=False) + "\n"
