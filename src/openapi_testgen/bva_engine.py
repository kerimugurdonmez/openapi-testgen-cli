"""Deterministic ISTQB-style BVA, negative schema, auth, injection, and method contract generator."""

from __future__ import annotations

import copy
import re
from typing import Any

from .models import EndpointSpec, GeneratedCase, ParameterSpec, TestCategory

_AUTH_PLACEHOLDER = "__AUTH_TOKEN__"
_SLUG_RE = re.compile(r"[^a-zA-Z0-9]+")
_CANDIDATE_METHODS = ("DELETE", "PATCH", "PUT", "POST", "GET")


def _slug(text: str) -> str:
    return _SLUG_RE.sub("_", text).strip("_").lower() or "item"


def _example_is_valid(value: Any, schema: dict[str, Any]) -> bool:
    schema_type = schema.get("type")
    if "enum" in schema and value not in schema["enum"]:
        return False
    if schema_type == "integer":
        if isinstance(value, bool) or not isinstance(value, int):
            return False
    elif schema_type == "number":
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return False
    elif schema_type == "string":
        if not isinstance(value, str):
            return False
        if "minLength" in schema and len(value) < int(schema["minLength"]):
            return False
        if "maxLength" in schema and len(value) > int(schema["maxLength"]):
            return False
        if schema.get("format") == "email" and "@" not in value:
            return False
    elif schema_type == "boolean":
        return isinstance(value, bool)

    if schema_type in {"integer", "number"}:
        if "minimum" in schema and value < schema["minimum"]:
            return False
        if "maximum" in schema and value > schema["maximum"]:
            return False
    return True


def build_valid_value(schema: dict[str, Any], field_name: str = "value") -> Any:
    """Synthesize a deterministic schema-compliant value for a field or parameter."""
    if not isinstance(schema, dict):
        return "sample"

    if "enum" in schema and isinstance(schema["enum"], list) and schema["enum"]:
        return copy.deepcopy(schema["enum"][0])

    if "example" in schema and _example_is_valid(schema["example"], schema):
        return copy.deepcopy(schema["example"])

    schema_type = schema.get("type")
    if schema_type == "integer":
        minimum = int(schema["minimum"]) if "minimum" in schema else 1
        maximum = int(schema["maximum"]) if "maximum" in schema else max(minimum, 10)
        return minimum if minimum == maximum else min(maximum, max(minimum, 1 if minimum <= 1 <= maximum else minimum))

    if schema_type == "number":
        minimum = float(schema["minimum"]) if "minimum" in schema else 1.0
        maximum = float(schema["maximum"]) if "maximum" in schema else max(minimum, 100.0)
        mid = round((minimum + maximum) / 2.0, 2) if maximum > minimum else minimum
        return min(maximum, max(minimum, mid))

    if schema_type == "boolean":
        return True

    if schema_type == "array":
        min_items = int(schema.get("minItems", 1))
        item_schema = schema.get("items", {"type": "string"})
        count = max(1, min_items)
        return [build_valid_value(item_schema, f"{field_name}_{i}") for i in range(count)]

    if schema_type == "object" or "properties" in schema:
        properties = schema.get("properties", {})
        result: dict[str, Any] = {}
        for prop_name, prop_schema in properties.items():
            result[prop_name] = build_valid_value(prop_schema, prop_name)
        return result

    # Default string handling with format and length awareness.
    fmt = str(schema.get("format", "")).lower()
    min_len = int(schema.get("minLength", 1))
    max_len = int(schema.get("maxLength", max(min_len, 64)))
    if fmt == "email":
        return "qa.user@example.com"
    if fmt == "uuid":
        return "550e8400-e29b-41d4-a716-446655440000"
    if fmt == "date-time":
        return "2026-12-31T10:00:00Z"
    if fmt == "date":
        return "2026-12-31"
    if fmt == "uri":
        return "https://example.com/resource"

    if "iban" in field_name.lower():
        base = "TR330006100519786457841326"
    elif "sku" in field_name.lower():
        base = "SKU-100"
    elif "order" in field_name.lower():
        base = "ORD-1001"
    else:
        base = f"sample_{_slug(field_name)}"

    if len(base) < min_len:
        base = base + ("x" * (min_len - len(base)))
    if len(base) > max_len:
        base = base[:max_len]
    return base


def _base_headers(endpoint: EndpointSpec) -> dict[str, str]:
    headers: dict[str, str] = {}
    if endpoint.requires_auth:
        headers[endpoint.auth_header] = f"{endpoint.auth_prefix}{_AUTH_PLACEHOLDER}"
    if endpoint.request_body_schema is not None:
        headers["Content-Type"] = "application/json"
    return headers


def _base_params(endpoint: EndpointSpec) -> tuple[dict[str, Any], dict[str, Any]]:
    path_params: dict[str, Any] = {}
    query_params: dict[str, Any] = {}
    for param in endpoint.parameters:
        if param.location == "path":
            path_params[param.name] = build_valid_value(param.schema, param.name)
        elif param.location == "query" and param.required:
            query_params[param.name] = build_valid_value(param.schema, param.name)
    return path_params, query_params


def generate_deterministic_cases(
    endpoints: list[EndpointSpec],
    allowed_categories: set[TestCategory] | None = None,
) -> list[GeneratedCase]:
    """Generate unique deterministic test cases across all 6 ISTQB/API categories."""
    cases: list[GeneratedCase] = []
    used_names: set[str] = set()
    methods_by_path: dict[str, set[str]] = {}
    for ep in endpoints:
        methods_by_path.setdefault(ep.path, set()).add(ep.method)
    method_contract_emitted: set[str] = set()

    def _register(
        endpoint: EndpointSpec,
        category: TestCategory,
        suffix: str,
        description: str,
        *,
        headers: dict[str, str] | None = None,
        query_params: dict[str, Any] | None = None,
        path_params: dict[str, Any] | None = None,
        body: Any = None,
        expected_statuses: list[int] | None = None,
        http_method_override: str | None = None,
        forbid_5xx: bool = True,
        rationale: str = "",
    ) -> None:
        if allowed_categories is not None and category not in allowed_categories:
            return
        base_name = f"test_{_slug(endpoint.operation_id)}_{_slug(suffix)}"
        candidate = base_name
        counter = 2
        while candidate in used_names:
            candidate = f"{base_name}_{counter}"
            counter += 1
        used_names.add(candidate)

        cases.append(
            GeneratedCase(
                case_id=f"TC-{len(cases) + 1:03d}",
                test_name=candidate,
                endpoint_path=endpoint.path,
                http_method=http_method_override or endpoint.method,
                category=category,
                description=description,
                headers=copy.deepcopy(headers) if headers is not None else _base_headers(endpoint),
                query_params=copy.deepcopy(query_params) if query_params is not None else {},
                path_params=copy.deepcopy(path_params) if path_params is not None else {},
                body=copy.deepcopy(body),
                expected_statuses=expected_statuses or list(endpoint.success_statuses),
                forbid_5xx=forbid_5xx,
                source="deterministic",
                rationale=rationale,
            )
        )

    for ep in endpoints:
        base_path, base_query = _base_params(ep)
        base_body = build_valid_value(ep.request_body_schema, ep.operation_id) if ep.request_body_schema else None

        # 1. HAPPY_PATH
        _register(
            ep,
            TestCategory.HAPPY_PATH,
            "happy_path",
            f"Valid {ep.method} {ep.path} request succeeds",
            query_params=base_query,
            path_params=base_path,
            body=base_body,
            expected_statuses=list(ep.success_statuses),
            rationale="Baseline contract verification with schema-valid inputs.",
        )

        # 2. AUTH_SECURITY
        if ep.requires_auth:
            no_auth_headers = {k: v for k, v in _base_headers(ep).items() if k.lower() != ep.auth_header.lower()}
            _register(
                ep,
                TestCategory.AUTH_SECURITY,
                "auth_missing",
                f"{ep.method} {ep.path} rejects missing auth credentials",
                headers=no_auth_headers,
                query_params=base_query,
                path_params=base_path,
                body=base_body,
                expected_statuses=[401],
                rationale="Protected endpoint must return 401 when auth header is omitted.",
            )
            bad_auth_headers = _base_headers(ep)
            bad_auth_headers[ep.auth_header] = f"{ep.auth_prefix}invalid.token.value"
            _register(
                ep,
                TestCategory.AUTH_SECURITY,
                "auth_invalid_token",
                f"{ep.method} {ep.path} rejects invalid auth token",
                headers=bad_auth_headers,
                query_params=base_query,
                path_params=base_path,
                body=base_body,
                expected_statuses=[401, 403],
                rationale="Protected endpoint must reject forged or expired tokens.",
            )

        # 3 & 4. BOUNDARY_VALUE + NEGATIVE_SCHEMA on query params
        for param in ep.parameters:
            if param.location != "query":
                continue
            if param.required:
                missing_q = {k: v for k, v in base_query.items() if k != param.name}
                _register(
                    ep,
                    TestCategory.NEGATIVE_SCHEMA,
                    f"missing_query_{param.name}",
                    f"Missing required query param '{param.name}' returns 400/422",
                    query_params=missing_q,
                    path_params=base_path,
                    body=base_body,
                    expected_statuses=[400, 422],
                    rationale="Required query parameters must be enforced.",
                )
            _emit_param_boundary_and_enum(ep, param, base_path, base_query, base_body, _register)

        # 3 & 4. BOUNDARY_VALUE + NEGATIVE_SCHEMA on JSON body
        if isinstance(ep.request_body_schema, dict) and isinstance(base_body, dict):
            props = ep.request_body_schema.get("properties", {})
            required_fields = list(ep.request_body_schema.get("required", []))

            # Missing required fields
            for req_field in required_fields:
                if req_field in base_body:
                    mutated = copy.deepcopy(base_body)
                    del mutated[req_field]
                    _register(
                        ep,
                        TestCategory.NEGATIVE_SCHEMA,
                        f"missing_{req_field}",
                        f"Missing required field '{req_field}' returns 400/422",
                        query_params=base_query,
                        path_params=base_path,
                        body=mutated,
                        expected_statuses=[400, 422],
                        rationale=f"Field '{req_field}' is marked required in OpenAPI schema.",
                    )

            wrong_type_emitted = 0
            for field_name, fschema in props.items():
                if not isinstance(fschema, dict):
                    continue
                ftype = fschema.get("type")

                # Numeric BVA
                if ftype in {"integer", "number"}:
                    if "minimum" in fschema:
                        min_val = fschema["minimum"]
                        below_val = min_val - 1 if ftype == "integer" else round(float(min_val) - 0.01, 4)
                        at_min = copy.deepcopy(base_body)
                        at_min[field_name] = min_val
                        _register(
                            ep,
                            TestCategory.BOUNDARY_VALUE,
                            f"bva_{field_name}_at_min",
                            f"'{field_name}' at inclusive minimum ({min_val}) succeeds",
                            query_params=base_query,
                            path_params=base_path,
                            body=at_min,
                            expected_statuses=list(ep.success_statuses),
                            rationale="Exact inclusive lower boundary check (ISTQB BVA).",
                        )
                        below_min = copy.deepcopy(base_body)
                        below_min[field_name] = below_val
                        _register(
                            ep,
                            TestCategory.BOUNDARY_VALUE,
                            f"bva_{field_name}_below_min",
                            f"'{field_name}' below minimum ({below_val}) returns 400/422",
                            query_params=base_query,
                            path_params=base_path,
                            body=below_min,
                            expected_statuses=[400, 422],
                            rationale="Lower boundary violation (min - 1) must be rejected.",
                        )

                    if "maximum" in fschema:
                        max_val = fschema["maximum"]
                        above_val = max_val + 1 if ftype == "integer" else round(float(max_val) + 0.01, 4)
                        at_max = copy.deepcopy(base_body)
                        at_max[field_name] = max_val
                        _register(
                            ep,
                            TestCategory.BOUNDARY_VALUE,
                            f"bva_{field_name}_at_max",
                            f"'{field_name}' at inclusive maximum ({max_val}) succeeds",
                            query_params=base_query,
                            path_params=base_path,
                            body=at_max,
                            expected_statuses=list(ep.success_statuses),
                            rationale="Exact inclusive upper boundary check (ISTQB BVA).",
                        )
                        above_max = copy.deepcopy(base_body)
                        above_max[field_name] = above_val
                        _register(
                            ep,
                            TestCategory.BOUNDARY_VALUE,
                            f"bva_{field_name}_above_max",
                            f"'{field_name}' above maximum ({above_val}) returns 400/422",
                            query_params=base_query,
                            path_params=base_path,
                            body=above_max,
                            expected_statuses=[400, 422],
                            rationale="Upper boundary violation (max + 1) must be rejected.",
                        )

                # String length BVA
                if ftype == "string":
                    if "minLength" in fschema and int(fschema["minLength"]) > 0:
                        min_len = int(fschema["minLength"])
                        short_body = copy.deepcopy(base_body)
                        short_body[field_name] = "a" * (min_len - 1)
                        _register(
                            ep,
                            TestCategory.BOUNDARY_VALUE,
                            f"bva_{field_name}_below_minlen",
                            f"'{field_name}' shorter than minLength ({min_len - 1}) returns 400/422",
                            query_params=base_query,
                            path_params=base_path,
                            body=short_body,
                            expected_statuses=[400, 422],
                            rationale="String minLength - 1 boundary must fail validation.",
                        )
                    if "maxLength" in fschema:
                        max_len = int(fschema["maxLength"])
                        long_body = copy.deepcopy(base_body)
                        long_body[field_name] = "a" * (max_len + 1)
                        _register(
                            ep,
                            TestCategory.BOUNDARY_VALUE,
                            f"bva_{field_name}_above_maxlen",
                            f"'{field_name}' longer than maxLength ({max_len + 1}) returns 400/422",
                            query_params=base_query,
                            path_params=base_path,
                            body=long_body,
                            expected_statuses=[400, 422],
                            rationale="String maxLength + 1 boundary must fail validation.",
                        )
                    if str(fschema.get("format", "")).lower() == "email":
                        bad_email = copy.deepcopy(base_body)
                        bad_email[field_name] = "not-a-valid-email"
                        _register(
                            ep,
                            TestCategory.NEGATIVE_SCHEMA,
                            f"invalid_email_{field_name}",
                            f"Malformed email in '{field_name}' returns 400/422",
                            query_params=base_query,
                            path_params=base_path,
                            body=bad_email,
                            expected_statuses=[400, 422],
                            rationale="Format 'email' constraint must reject malformed addresses.",
                        )

                # Array item BVA
                if ftype == "array":
                    if "minItems" in fschema and int(fschema["minItems"]) > 0:
                        min_items = int(fschema["minItems"])
                        item_schema = fschema.get("items", {"type": "string"})
                        short_arr = copy.deepcopy(base_body)
                        short_arr[field_name] = [
                            build_valid_value(item_schema, f"{field_name}_{i}") for i in range(min_items - 1)
                        ]
                        _register(
                            ep,
                            TestCategory.BOUNDARY_VALUE,
                            f"bva_{field_name}_below_minitems",
                            f"'{field_name}' below minItems ({min_items - 1}) returns 400/422",
                            query_params=base_query,
                            path_params=base_path,
                            body=short_arr,
                            expected_statuses=[400, 422],
                            rationale="Array minItems - 1 boundary must fail validation.",
                        )
                    if "maxItems" in fschema:
                        max_items = int(fschema["maxItems"])
                        item_schema = fschema.get("items", {"type": "string"})
                        long_arr = copy.deepcopy(base_body)
                        long_arr[field_name] = [
                            build_valid_value(item_schema, f"{field_name}_{i}") for i in range(max_items + 1)
                        ]
                        _register(
                            ep,
                            TestCategory.BOUNDARY_VALUE,
                            f"bva_{field_name}_above_maxitems",
                            f"'{field_name}' above maxItems ({max_items + 1}) returns 400/422",
                            query_params=base_query,
                            path_params=base_path,
                            body=long_arr,
                            expected_statuses=[400, 422],
                            rationale="Array maxItems + 1 boundary must fail validation.",
                        )

                # Enum negative check
                if "enum" in fschema and isinstance(fschema["enum"], list) and fschema["enum"]:
                    bad_enum = copy.deepcopy(base_body)
                    bad_enum[field_name] = "__INVALID_ENUM__"
                    _register(
                        ep,
                        TestCategory.NEGATIVE_SCHEMA,
                        f"invalid_enum_{field_name}",
                        f"Invalid enum value for '{field_name}' returns 400/422",
                        query_params=base_query,
                        path_params=base_path,
                        body=bad_enum,
                        expected_statuses=[400, 422],
                        rationale="Only enumerated values defined in the schema are allowed.",
                    )

                # Wrong type check (up to 2 fields per endpoint to keep suites focused)
                if wrong_type_emitted < 2 and ftype in {"integer", "number", "string", "boolean"}:
                    wrong_body = copy.deepcopy(base_body)
                    wrong_body[field_name] = "invalid_type" if ftype in {"integer", "number", "boolean"} else 99999
                    _register(
                        ep,
                        TestCategory.NEGATIVE_SCHEMA,
                        f"wrong_type_{field_name}",
                        f"Wrong JSON type for '{field_name}' returns 400/422",
                        query_params=base_query,
                        path_params=base_path,
                        body=wrong_body,
                        expected_statuses=[400, 422],
                        rationale="Schema type safety must reject incompatible JSON types.",
                    )
                    wrong_type_emitted += 1

            # 5. SECURITY_INJECTION on JSON body
            str_fields = [
                k for k, v in props.items() if isinstance(v, dict) and v.get("type") == "string"
            ]
            # Prefer a general text field over an email field when available.
            target_str = next(
                (k for k in str_fields if str(props[k].get("format", "")).lower() != "email"),
                str_fields[0] if str_fields else None,
            )
            if target_str:
                sqli_body = copy.deepcopy(base_body)
                sqli_body[target_str] = "' OR '1'='1' --"
                _register(
                    ep,
                    TestCategory.SECURITY_INJECTION,
                    f"sqli_{target_str}",
                    f"SQL injection payload in '{target_str}' is safely rejected without 5xx",
                    query_params=base_query,
                    path_params=base_path,
                    body=sqli_body,
                    expected_statuses=[400, 422],
                    forbid_5xx=True,
                    rationale="Untrusted string input must never trigger unhandled server errors.",
                )
                xss_body = copy.deepcopy(base_body)
                xss_body[target_str] = "<script>alert(1)</script>"
                _register(
                    ep,
                    TestCategory.SECURITY_INJECTION,
                    f"xss_{target_str}",
                    f"XSS payload in '{target_str}' is safely rejected without 5xx",
                    query_params=base_query,
                    path_params=base_path,
                    body=xss_body,
                    expected_statuses=[400, 422],
                    forbid_5xx=True,
                    rationale="Script payloads must be sanitized or rejected cleanly.",
                )

            if ep.method in {"POST", "PUT", "PATCH"}:
                mass_assign = copy.deepcopy(base_body)
                mass_assign["role"] = "admin"
                mass_assign["is_admin"] = True
                strict_props = ep.request_body_schema.get("additionalProperties") is False
                expected = [400, 422] if strict_props else list(dict.fromkeys([*ep.success_statuses, 400, 422]))
                _register(
                    ep,
                    TestCategory.SECURITY_INJECTION,
                    "mass_assignment",
                    f"Unexpected privilege fields on {ep.method} {ep.path} do not cause 5xx",
                    query_params=base_query,
                    path_params=base_path,
                    body=mass_assign,
                    expected_statuses=expected,
                    forbid_5xx=True,
                    rationale="OWASP API3: mass-assignment properties must be rejected when additionalProperties is false.",
                )
        else:
            # Query-based SQLi/XSS if endpoint has string query param and no JSON body
            str_q = next(
                (p for p in ep.parameters if p.location == "query" and p.schema.get("type") == "string"),
                None,
            )
            if str_q:
                q_sqli = dict(base_query)
                q_sqli[str_q.name] = "' OR '1'='1' --"
                _register(
                    ep,
                    TestCategory.SECURITY_INJECTION,
                    f"sqli_query_{str_q.name}",
                    f"SQLi payload in query param '{str_q.name}' is safely rejected",
                    query_params=q_sqli,
                    path_params=base_path,
                    expected_statuses=[400, 422],
                    forbid_5xx=True,
                )

        # 6. METHOD_CONTRACT (once per unique path)
        if ep.path not in method_contract_emitted:
            registered = methods_by_path.get(ep.path, set())
            unsupported = next((m for m in _CANDIDATE_METHODS if m not in registered), None)
            if unsupported:
                _register(
                    ep,
                    TestCategory.METHOD_CONTRACT,
                    f"method_not_allowed_{unsupported.lower()}",
                    f"Unsupported HTTP method {unsupported} on {ep.path} returns 405/404/501",
                    query_params=base_query,
                    path_params=base_path,
                    body=None,
                    expected_statuses=[405, 404, 501],
                    http_method_override=unsupported,
                    forbid_5xx=True,
                    rationale="Endpoints must reject undocumented HTTP verbs gracefully.",
                )
                method_contract_emitted.add(ep.path)

    return cases


def _emit_param_boundary_and_enum(
    endpoint: EndpointSpec,
    param: ParameterSpec,
    base_path: dict[str, Any],
    base_query: dict[str, Any],
    base_body: Any,
    register_fn,
) -> None:
    schema = param.schema
    if "enum" in schema and isinstance(schema["enum"], list) and schema["enum"]:
        bad_q = dict(base_query)
        bad_q[param.name] = "__INVALID_ENUM__"
        register_fn(
            endpoint,
            TestCategory.NEGATIVE_SCHEMA,
            f"invalid_query_enum_{param.name}",
            f"Invalid enum for query param '{param.name}' returns 400/422",
            query_params=bad_q,
            path_params=base_path,
            body=base_body,
            expected_statuses=[400, 422],
        )
    if schema.get("type") in {"integer", "number"} and "minimum" in schema:
        bad_q = dict(base_query)
        bad_q[param.name] = schema["minimum"] - 1
        register_fn(
            endpoint,
            TestCategory.BOUNDARY_VALUE,
            f"bva_query_{param.name}_below_min",
            f"Query param '{param.name}' below minimum returns 400/422",
            query_params=bad_q,
            path_params=base_path,
            body=base_body,
            expected_statuses=[400, 422],
        )
