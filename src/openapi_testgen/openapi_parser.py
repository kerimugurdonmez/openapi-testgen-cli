"""OpenAPI 3.0 specification loader, local $ref resolver, and endpoint parser."""

from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any

from .models import EndpointSpec, ParameterSpec

_HTTP_METHODS = ("get", "post", "put", "patch", "delete")
_CLEAN_ID_RE = re.compile(r"[^a-zA-Z0-9]+")


def load_openapi_spec(path: Path) -> dict[str, Any]:
    """Load an OpenAPI 3.x document from JSON (stdlib) or YAML (optional PyYAML)."""
    spec_path = Path(path)
    if not spec_path.is_file():
        raise FileNotFoundError(f"OpenAPI spec file not found: {spec_path}")

    raw = spec_path.read_text(encoding="utf-8")
    suffix = spec_path.suffix.lower()

    if suffix == ".json":
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON OpenAPI spec '{spec_path}': {exc.msg}") from exc
    elif suffix in {".yaml", ".yml"}:
        try:
            import yaml  # type: ignore[import-not-found]
        except ImportError as exc:
            raise ValueError(
                f"YAML spec '{spec_path}' requires PyYAML. Install with: "
                "pip install 'openapi-testgen-cli[yaml]' or convert the spec to JSON."
            ) from exc
        data = yaml.safe_load(raw)
    else:
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Unsupported or invalid OpenAPI spec format '{spec_path}': {exc.msg}") from exc

    if not isinstance(data, dict) or "paths" not in data or not isinstance(data["paths"], dict):
        raise ValueError(f"Invalid OpenAPI spec '{spec_path}': expected top-level object with 'paths'.")
    if "openapi" not in data and "swagger" not in data:
        raise ValueError(f"Invalid OpenAPI spec '{spec_path}': missing 'openapi' version field.")
    return data


def _lookup_json_pointer(root: dict[str, Any], ref: str) -> Any:
    if not ref.startswith("#/"):
        raise ValueError(f"Only local JSON pointer $ref values are supported, got: {ref}")
    parts = ref[2:].split("/")
    current: Any = root
    for raw_part in parts:
        part = raw_part.replace("~1", "/").replace("~0", "~")
        if not isinstance(current, dict) or part not in current:
            raise ValueError(f"Unresolvable $ref pointer: {ref}")
        current = current[part]
    return current


def resolve_refs(node: Any, root: dict[str, Any], _seen: frozenset[str] = frozenset()) -> Any:
    """Recursively resolve local JSON Pointer $ref entries with circular reference protection."""
    if isinstance(node, list):
        return [resolve_refs(item, root, _seen) for item in node]

    if not isinstance(node, dict):
        return node

    if "$ref" in node and isinstance(node["$ref"], str):
        ref = node["$ref"]
        if ref in _seen:
            # Break cycles safely without infinite recursion.
            return {"type": "object", "x-circular-ref": ref}
        target = _lookup_json_pointer(root, ref)
        resolved = resolve_refs(target, root, _seen | {ref})
        siblings = {k: resolve_refs(v, root, _seen) for k, v in node.items() if k != "$ref"}
        if isinstance(resolved, dict) and siblings:
            merged = dict(resolved)
            merged.update(siblings)
            return merged
        return resolved

    return {k: resolve_refs(v, root, _seen) for k, v in node.items()}


def _detect_primary_auth_scheme(spec: dict[str, Any]) -> tuple[str, str]:
    schemes = spec.get("components", {}).get("securitySchemes", {})
    if isinstance(schemes, dict):
        for scheme in schemes.values():
            if not isinstance(scheme, dict):
                continue
            scheme_type = str(scheme.get("type", "")).lower()
            if scheme_type == "http" and str(scheme.get("scheme", "")).lower() == "bearer":
                return "Authorization", "Bearer "
            if scheme_type == "apikey" and str(scheme.get("in", "")).lower() == "header":
                header_name = str(scheme.get("name", "X-API-Key"))
                return header_name, ""
    return "Authorization", "Bearer "


def _make_operation_id(method: str, path: str) -> str:
    cleaned = _CLEAN_ID_RE.sub("_", path.strip("/")).strip("_").lower() or "root"
    return f"{method.lower()}_{cleaned}"


def _extract_success_statuses(responses: dict[str, Any]) -> list[int]:
    statuses: list[int] = []
    for code_str in responses:
        if isinstance(code_str, str) and code_str.isdigit():
            code = int(code_str)
            if 200 <= code < 300:
                statuses.append(code)
    return sorted(statuses) if statuses else [200]


def parse_endpoints(spec: dict[str, Any]) -> tuple[str, str, list[EndpointSpec]]:
    """Parse an OpenAPI 3.x dict into normalized EndpointSpec instances."""
    info = spec.get("info", {}) if isinstance(spec.get("info"), dict) else {}
    title = str(info.get("title", "Untitled API"))
    version = str(info.get("version", "0.0.0"))

    global_security = spec.get("security")
    global_requires_auth = isinstance(global_security, list) and len(global_security) > 0
    auth_header, auth_prefix = _detect_primary_auth_scheme(spec)

    endpoints: list[EndpointSpec] = []
    for path, path_item in spec.get("paths", {}).items():
        if not isinstance(path_item, dict):
            continue

        raw_path_params = path_item.get("parameters", [])
        path_params_resolved = [
            resolve_refs(p, spec) for p in raw_path_params if isinstance(p, dict)
        ]

        for method in _HTTP_METHODS:
            op = path_item.get(method)
            if not isinstance(op, dict):
                continue

            # Operation-level security explicitly overrides global security (e.g. security: []).
            if "security" in op:
                op_sec = op["security"]
                requires_auth = isinstance(op_sec, list) and len(op_sec) > 0
            else:
                requires_auth = global_requires_auth

            merged_params: dict[tuple[str, str], ParameterSpec] = {}
            op_params_resolved = [
                resolve_refs(p, spec) for p in op.get("parameters", []) if isinstance(p, dict)
            ]
            for param in (*path_params_resolved, *op_params_resolved):
                if not isinstance(param, dict):
                    continue
                name = str(param.get("name", "")).strip()
                loc = str(param.get("in", "")).strip().lower()
                if not name or loc not in {"path", "query", "header"}:
                    continue
                schema = param.get("schema", {})
                if not isinstance(schema, dict):
                    schema = {}
                required = bool(param.get("required", False)) or loc == "path"
                merged_params[(name, loc)] = ParameterSpec(
                    name=name,
                    location=loc,
                    required=required,
                    schema=resolve_refs(schema, spec),
                )

            req_body_schema: dict[str, Any] | None = None
            req_body_required = False
            raw_body = op.get("requestBody")
            if isinstance(raw_body, dict):
                resolved_body = resolve_refs(raw_body, spec)
                req_body_required = bool(resolved_body.get("required", False))
                content = resolved_body.get("content", {})
                if isinstance(content, dict):
                    json_content = content.get("application/json")
                    if isinstance(json_content, dict) and isinstance(json_content.get("schema"), dict):
                        req_body_schema = resolve_refs(json_content["schema"], spec)

            responses = op.get("responses", {}) if isinstance(op.get("responses"), dict) else {}
            operation_id = str(op.get("operationId") or _make_operation_id(method, path))
            tags = [str(t) for t in op.get("tags", []) if isinstance(t, str)]

            endpoints.append(
                EndpointSpec(
                    path=path,
                    method=method.upper(),
                    operation_id=operation_id,
                    summary=str(op.get("summary", "")).strip(),
                    tags=tags,
                    parameters=list(merged_params.values()),
                    request_body_schema=req_body_schema,
                    request_body_required=req_body_required,
                    success_statuses=_extract_success_statuses(responses),
                    requires_auth=requires_auth,
                    auth_header=auth_header,
                    auth_prefix=auth_prefix,
                )
            )

    return title, version, endpoints
