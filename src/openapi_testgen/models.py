"""Data models for OpenAPI parsing, PII redaction, and generated API test cases."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class TestCategory(str, Enum):
    HAPPY_PATH = "HAPPY_PATH"
    BOUNDARY_VALUE = "BOUNDARY_VALUE"
    NEGATIVE_SCHEMA = "NEGATIVE_SCHEMA"
    AUTH_SECURITY = "AUTH_SECURITY"
    SECURITY_INJECTION = "SECURITY_INJECTION"
    METHOD_CONTRACT = "METHOD_CONTRACT"


@dataclass(frozen=True)
class ParameterSpec:
    name: str
    location: str  # path | query | header
    required: bool
    schema: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class EndpointSpec:
    path: str
    method: str
    operation_id: str
    summary: str = ""
    tags: list[str] = field(default_factory=list)
    parameters: list[ParameterSpec] = field(default_factory=list)
    request_body_schema: dict[str, Any] | None = None
    request_body_required: bool = False
    success_statuses: list[int] = field(default_factory=lambda: [200])
    requires_auth: bool = False
    auth_header: str = "Authorization"
    auth_prefix: str = "Bearer "


@dataclass
class GeneratedCase:
    case_id: str
    test_name: str
    endpoint_path: str
    http_method: str
    category: TestCategory
    description: str
    headers: dict[str, str] = field(default_factory=dict)
    query_params: dict[str, Any] = field(default_factory=dict)
    path_params: dict[str, Any] = field(default_factory=dict)
    body: Any = None
    expected_statuses: list[int] = field(default_factory=lambda: [200])
    forbid_5xx: bool = True
    source: str = "deterministic"
    rationale: str = ""


@dataclass
class RedactionReport:
    redacted_count: int = 0
    categories_redacted: dict[str, int] = field(default_factory=dict)

    def add(self, category: str, count: int = 1) -> None:
        if count <= 0:
            return
        self.redacted_count += count
        self.categories_redacted[category] = self.categories_redacted.get(category, 0) + count


@dataclass
class GenerationResult:
    spec_title: str
    spec_version: str
    endpoints: list[EndpointSpec]
    cases: list[GeneratedCase]
    deterministic_count: int
    llm_count: int
    rejected_llm_count: int
    redaction: RedactionReport
    provider: str
    model: str
    elapsed_ms: int

    def to_dict(self) -> dict[str, Any]:
        raw = asdict(self)
        for item in raw["cases"]:
            if isinstance(item["category"], Enum):
                item["category"] = item["category"].value
        return raw
