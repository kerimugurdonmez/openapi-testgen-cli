"""Tests for privacy redaction before LLM calls and strict suggestion validation."""

from __future__ import annotations

import json
from pathlib import Path
import unittest

from openapi_testgen.generator import generate_from_spec
from openapi_testgen.llm_enricher import BaseEnricher


class _RecordingMockEnricher(BaseEnricher):
    name = "mock-ollama"
    model = "mock-coder"

    def __init__(self) -> None:
        self.captured_prompts: list[str] = []

    def suggest_raw(self, system_prompt: str, user_prompt: str) -> str:
        self.captured_prompts.append(user_prompt)
        if '"create_transfer"' not in user_prompt:
            return '{"cases": []}'
        return json.dumps(
            {
                "cases": [
                    {
                        "name": "zero_amount_negative",
                        "category": "BOUNDARY_VALUE",
                        "description": "Zero transfer amount should be rejected",
                        "body": {"iban": "TR330006100519786457841326", "amount": 0, "reference": "Zero test"},
                        "expected_statuses": [400, 422],
                        "rationale": "Financial transfers cannot have zero value.",
                    },
                    {
                        "name": "bad_category_entry",
                        "category": "MADE_UP_CATEGORY",
                        "description": "Should be rejected",
                        "expected_statuses": [400],
                    },
                    {
                        "name": "bad_status_entry",
                        "category": "NEGATIVE_SCHEMA",
                        "description": "Invalid status code",
                        "expected_statuses": [999],
                    },
                ]
            }
        )


class TestLLMEnricher(unittest.TestCase):
    def test_prompts_are_redacted_and_invalid_suggestions_rejected(self) -> None:
        spec_path = Path(__file__).resolve().parent.parent / "demo_api" / "fintech_openapi.json"
        mock = _RecordingMockEnricher()
        result = generate_from_spec(spec_path, enricher=mock)

        combined_prompts = "\n".join(mock.captured_prompts)
        # No raw corporate emails, IBANs, internal hosts, or Bearer JWTs may leak to LLM prompts.
        self.assertNotIn("ops@fintech.internal", combined_prompts)
        self.assertNotIn("billing@corp-demo.com", combined_prompts)
        self.assertNotIn("pay-core.internal", combined_prompts)
        self.assertNotIn("TR330006100519786457841326", combined_prompts)
        self.assertNotIn("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9", combined_prompts)

        self.assertGreaterEqual(result.redaction.redacted_count, 4)
        self.assertEqual(result.llm_count, 1)
        self.assertEqual(result.rejected_llm_count, 2)
