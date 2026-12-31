"""Enterprise PII and secret redaction guardrail run before any LLM prompt."""

from __future__ import annotations

import re
from typing import Any

from .models import RedactionReport

_SENSITIVE_KEY_RE = re.compile(
    r"(?:password|passwd|secret|api[_-]?key|access[_-]?token|refresh[_-]?token|private[_-]?key|authorization|ssn|tckn)",
    re.IGNORECASE,
)
_SCHEMA_KEYWORDS = frozenset({"string", "integer", "number", "boolean", "object", "array", "null"})

_TOKEN_PATTERNS = [
    ("token", re.compile(r"\bBearer\s+[A-Za-z0-9._\-]{8,}\b", re.IGNORECASE), "Bearer <REDACTED_TOKEN>"),
    ("token", re.compile(r"\beyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\b"), "<REDACTED_TOKEN>"),
    ("secret", re.compile(r"\bsk-[A-Za-z0-9_\-]{8,}\b"), "<REDACTED_SECRET>"),
    ("secret", re.compile(r"\bAIza[A-Za-z0-9_\-]{12,}\b"), "<REDACTED_SECRET>"),
    ("pii", re.compile(r"\bTR\d{24}\b"), "<REDACTED_PII>"),
    ("pii", re.compile(r"\b(?:\d{4}[-\s]?){3}\d{4}\b"), "<REDACTED_PII>"),
    ("email", re.compile(r"\b[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}\b"), "<REDACTED_EMAIL>"),
    (
        "internal_host",
        re.compile(r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b"),
        "<REDACTED_INTERNAL_HOST>",
    ),
    (
        "internal_host",
        re.compile(r"\b[a-zA-Z0-9.\-]+\.(?:internal|corp|local)\b", re.IGNORECASE),
        "<REDACTED_INTERNAL_HOST>",
    ),
]


def _redact_string(value: str, report: RedactionReport) -> str:
    if value.startswith("<REDACTED_") and value.endswith(">"):
        return value
    result = value
    for category, pattern, replacement in _TOKEN_PATTERNS:
        result, count = pattern.subn(replacement, result)
        if count:
            report.add(category, count)
    return result


def _redact_node(node: Any, report: RedactionReport, parent_key: str = "") -> Any:
    if isinstance(node, dict):
        cleaned: dict[str, Any] = {}
        for k, v in node.items():
            if (
                isinstance(k, str)
                and _SENSITIVE_KEY_RE.search(k)
                and isinstance(v, str)
                and v.strip()
                and v.strip().lower() not in _SCHEMA_KEYWORDS
                and not v.startswith("<REDACTED_")
            ):
                cleaned[k] = "<REDACTED_SECRET>"
                report.add("secret", 1)
            else:
                cleaned[k] = _redact_node(v, report, parent_key=str(k))
        return cleaned

    if isinstance(node, list):
        return [_redact_node(item, report, parent_key=parent_key) for item in node]

    if isinstance(node, str):
        return _redact_string(node, report)

    return node


def redact_for_llm(data: Any) -> tuple[Any, RedactionReport]:
    """Deep-copy and mask PII, tokens, secrets, and internal hosts before LLM transmission."""
    report = RedactionReport()
    redacted = _redact_node(data, report)
    return redacted, report
