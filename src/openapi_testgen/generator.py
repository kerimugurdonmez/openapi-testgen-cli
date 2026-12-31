"""High-level orchestration: load OpenAPI -> parse -> BVA/negative/security -> redact -> LLM enrich."""

from __future__ import annotations

from pathlib import Path
import time

from .bva_engine import generate_deterministic_cases
from .llm_enricher import BaseEnricher, NoOpEnricher
from .models import GenerationResult, RedactionReport, TestCategory
from .openapi_parser import load_openapi_spec, parse_endpoints


def generate_from_spec(
    spec_path: Path,
    enricher: BaseEnricher | None = None,
    allowed_categories: set[TestCategory] | None = None,
) -> GenerationResult:
    """Generate deterministic + optional privacy-redacted LLM API test cases from an OpenAPI spec."""
    started = time.perf_counter()
    active_enricher = enricher or NoOpEnricher()

    spec = load_openapi_spec(Path(spec_path))
    title, version, endpoints = parse_endpoints(spec)
    cases = generate_deterministic_cases(endpoints, allowed_categories=allowed_categories)
    deterministic_count = len(cases)

    existing_names = {c.test_name for c in cases}
    total_redaction = RedactionReport()
    llm_count = 0
    rejected_llm_count = 0

    for ep in endpoints:
        extra_cases, rejected, ep_redaction = active_enricher.enrich_endpoint(ep, existing_names)
        for cat, count in ep_redaction.categories_redacted.items():
            total_redaction.add(cat, count)
        rejected_llm_count += rejected
        if allowed_categories is not None:
            extra_cases = [c for c in extra_cases if c.category in allowed_categories]
        for idx, extra in enumerate(extra_cases, start=1):
            extra.case_id = f"TC-{len(cases) + idx:03d}"
        cases.extend(extra_cases)
        llm_count += len(extra_cases)

    elapsed_ms = int((time.perf_counter() - started) * 1000)
    return GenerationResult(
        spec_title=title,
        spec_version=version,
        endpoints=endpoints,
        cases=cases,
        deterministic_count=deterministic_count,
        llm_count=llm_count,
        rejected_llm_count=rejected_llm_count,
        redaction=total_redaction,
        provider=active_enricher.name,
        model=active_enricher.model,
        elapsed_ms=elapsed_ms,
    )
