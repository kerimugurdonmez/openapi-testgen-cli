"""Optional privacy-first LLM enricher (Ollama, OpenAI-compatible, Gemini) with strict validation."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import asdict
import json
import os
import re
import urllib.error
import urllib.request
from typing import Any

from .models import EndpointSpec, GeneratedCase, RedactionReport, TestCategory
from .redactor import redact_for_llm

_VALID_CATEGORIES = {member.value for member in TestCategory}
_FENCE_RE = re.compile(r"^\s*```(?:json)?\s*(.*?)\s*```\s*$", re.DOTALL | re.IGNORECASE)
_SLUG_RE = re.compile(r"[^a-zA-Z0-9]+")


class LLMCaseValidationError(ValueError):
    """Raised when an LLM payload cannot be parsed into case suggestions."""


class ProviderError(RuntimeError):
    """Raised when an HTTP request to an LLM provider fails."""


def _slug(text: str) -> str:
    return _SLUG_RE.sub("_", text).strip("_").lower()[:40] or "edge_case"


def _strip_fences(raw_text: str) -> str:
    match = _FENCE_RE.match(raw_text)
    return match.group(1) if match else raw_text.strip()


def build_redacted_prompt(endpoint: EndpointSpec) -> tuple[str, str, RedactionReport]:
    """Redact endpoint metadata/examples before building LLM prompts."""
    redacted_endpoint, report = redact_for_llm(asdict(endpoint))
    system_prompt = (
        "You are a senior API QA engineer. Given a REDACTED OpenAPI endpoint definition, "
        "suggest up to 3 high-value domain edge-case API tests not already covered by basic BVA. "
        "Return ONLY JSON matching: "
        '{"cases": [{"name": "short_snake_name", "category": "BOUNDARY_VALUE|NEGATIVE_SCHEMA|AUTH_SECURITY|SECURITY_INJECTION|HAPPY_PATH|METHOD_CONTRACT", '
        '"description": "...", "headers": {}, "query_params": {}, "path_params": {}, "body": null, '
        '"expected_statuses": [400, 422], "rationale": "..."}]}.'
    )
    user_prompt = json.dumps(redacted_endpoint, ensure_ascii=False, indent=2)
    return system_prompt, user_prompt, report


def validate_llm_cases(
    raw_text: str,
    endpoint: EndpointSpec,
    existing_names: set[str],
    provider_name: str,
) -> tuple[list[GeneratedCase], int]:
    """Validate LLM-proposed API cases and count rejected malformed entries."""
    try:
        parsed = json.loads(_strip_fences(raw_text))
    except json.JSONDecodeError as exc:
        raise LLMCaseValidationError(f"LLM returned invalid JSON: {exc.msg}") from exc

    if isinstance(parsed, dict):
        items = parsed.get("cases")
    elif isinstance(parsed, list):
        items = parsed
    else:
        raise LLMCaseValidationError("LLM JSON must be an object with 'cases' or a JSON array.")

    if not isinstance(items, list):
        raise LLMCaseValidationError("Field 'cases' must be a list.")

    accepted: list[GeneratedCase] = []
    rejected = 0
    for idx, entry in enumerate(items, start=1):
        if not isinstance(entry, dict):
            rejected += 1
            continue

        raw_cat = entry.get("category")
        desc = entry.get("description")
        statuses = entry.get("expected_statuses")
        headers = entry.get("headers", {})
        query_params = entry.get("query_params", {})
        path_params = entry.get("path_params", {})

        if not isinstance(raw_cat, str) or raw_cat.strip().upper() not in _VALID_CATEGORIES:
            rejected += 1
            continue
        if not isinstance(desc, str) or not desc.strip():
            rejected += 1
            continue
        if (
            not isinstance(statuses, list)
            or not statuses
            or not all(isinstance(s, int) and not isinstance(s, bool) and 100 <= s <= 599 for s in statuses)
        ):
            rejected += 1
            continue
        if not (isinstance(headers, dict) and isinstance(query_params, dict) and isinstance(path_params, dict)):
            rejected += 1
            continue

        raw_name = str(entry.get("name") or f"llm_edge_{idx}")
        test_name = f"test_{_slug(endpoint.operation_id)}_llm_{_slug(raw_name)}"
        if test_name in existing_names:
            rejected += 1
            continue
        existing_names.add(test_name)

        accepted.append(
            GeneratedCase(
                case_id=f"LLM-{idx:03d}",
                test_name=test_name,
                endpoint_path=endpoint.path,
                http_method=endpoint.method,
                category=TestCategory(raw_cat.strip().upper()),
                description=desc.strip(),
                headers={str(k): str(v) for k, v in headers.items()},
                query_params=query_params,
                path_params=path_params,
                body=entry.get("body"),
                expected_statuses=list(statuses),
                forbid_5xx=True,
                source=f"llm:{provider_name}",
                rationale=str(entry.get("rationale", "")).strip(),
            )
        )

    return accepted, rejected


def _post_json(url: str, payload: dict[str, Any], headers: dict[str, str], timeout_sec: float) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:300]
        raise ProviderError(f"HTTP {exc.code} from {url}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise ProviderError(f"Network error calling {url}: {exc.reason}") from exc
    except TimeoutError as exc:
        raise ProviderError(f"Timeout calling {url}") from exc
    return json.loads(raw)


class BaseEnricher(ABC):
    name: str = "base"
    model: str = "none"

    @abstractmethod
    def suggest_raw(self, system_prompt: str, user_prompt: str) -> str:
        """Return raw JSON string of suggested test cases."""

    def enrich_endpoint(
        self,
        endpoint: EndpointSpec,
        existing_names: set[str],
    ) -> tuple[list[GeneratedCase], int, RedactionReport]:
        system_prompt, user_prompt, redaction = build_redacted_prompt(endpoint)
        raw_text = self.suggest_raw(system_prompt, user_prompt)
        cases, rejected = validate_llm_cases(raw_text, endpoint, existing_names, self.name)
        return cases, rejected, redaction


class NoOpEnricher(BaseEnricher):
    name = "none"
    model = "deterministic-only"

    def suggest_raw(self, system_prompt: str, user_prompt: str) -> str:
        return '{"cases": []}'

    def enrich_endpoint(
        self,
        endpoint: EndpointSpec,
        existing_names: set[str],
    ) -> tuple[list[GeneratedCase], int, RedactionReport]:
        _, _, redaction = build_redacted_prompt(endpoint)
        return [], 0, redaction


class OllamaEnricher(BaseEnricher):
    name = "ollama"

    def __init__(
        self,
        model: str = "qwen2.5-coder:7b",
        base_url: str = "http://localhost:11434",
        timeout_sec: float = 45.0,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout_sec = timeout_sec

    def suggest_raw(self, system_prompt: str, user_prompt: str) -> str:
        data = _post_json(
            f"{self.base_url}/api/chat",
            {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "format": "json",
                "stream": False,
                "options": {"temperature": 0.1},
            },
            headers={},
            timeout_sec=self.timeout_sec,
        )
        return str(data.get("message", {}).get("content", '{"cases": []}'))


class OpenAICompatibleEnricher(BaseEnricher):
    name = "openai"

    def __init__(
        self,
        model: str = "gpt-4o-mini",
        base_url: str = "https://api.openai.com/v1",
        api_key: str | None = None,
        timeout_sec: float = 45.0,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.timeout_sec = timeout_sec

    def suggest_raw(self, system_prompt: str, user_prompt: str) -> str:
        if not self.api_key and "api.openai.com" in self.base_url:
            raise ProviderError("OPENAI_API_KEY environment variable is not set")
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        data = _post_json(
            f"{self.base_url}/chat/completions",
            {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "response_format": {"type": "json_object"},
                "temperature": 0.1,
            },
            headers=headers,
            timeout_sec=self.timeout_sec,
        )
        choices = data.get("choices", [])
        if not choices:
            raise ProviderError("OpenAI-compatible response missing 'choices'")
        return str(choices[0].get("message", {}).get("content", '{"cases": []}'))


class GeminiEnricher(BaseEnricher):
    name = "gemini"

    def __init__(
        self,
        model: str = "gemini-2.5-flash",
        api_key: str | None = None,
        timeout_sec: float = 45.0,
    ) -> None:
        self.model = model
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY", "")
        self.timeout_sec = timeout_sec

    def suggest_raw(self, system_prompt: str, user_prompt: str) -> str:
        if not self.api_key:
            raise ProviderError("GEMINI_API_KEY environment variable is not set")
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent?key={self.api_key}"
        )
        data = _post_json(
            url,
            {
                "systemInstruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                "generationConfig": {"responseMimeType": "application/json", "temperature": 0.1},
            },
            headers={},
            timeout_sec=self.timeout_sec,
        )
        parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
        if not parts:
            raise ProviderError("Gemini response missing text part")
        return str(parts[0].get("text", '{"cases": []}'))


def create_enricher(
    provider_name: str,
    model: str | None = None,
    base_url: str | None = None,
    api_key: str | None = None,
    timeout_sec: float = 45.0,
) -> BaseEnricher:
    key = provider_name.strip().lower()
    if key == "none":
        return NoOpEnricher()
    if key == "ollama":
        return OllamaEnricher(
            model=model or "qwen2.5-coder:7b",
            base_url=base_url or "http://localhost:11434",
            timeout_sec=timeout_sec,
        )
    if key == "openai":
        return OpenAICompatibleEnricher(
            model=model or "gpt-4o-mini",
            base_url=base_url or "https://api.openai.com/v1",
            api_key=api_key,
            timeout_sec=timeout_sec,
        )
    if key == "gemini":
        return GeminiEnricher(
            model=model or "gemini-2.5-flash",
            api_key=api_key,
            timeout_sec=timeout_sec,
        )
    raise ValueError(f"Unsupported provider '{provider_name}'. Choose from: none, ollama, openai, gemini.")
