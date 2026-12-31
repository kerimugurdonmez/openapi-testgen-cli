"""Tests for PII, secret, token, and internal host redaction."""

from __future__ import annotations

import unittest

from openapi_testgen.redactor import redact_for_llm


class TestRedactor(unittest.TestCase):
    def test_redacts_all_sensitive_categories_and_preserves_schema_keywords(self) -> None:
        payload = {
            "type": "object",
            "properties": {
                "password": {"type": "string"},
            },
            "password": "SuperSecretValue123",
            "email_example": "admin@fintech.corp",
            "upstream": "https://pay-core.internal/v1",
            "ip": "10.24.5.19",
            "auth": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.aaa.bbb",
            "api_token": "sk-1234567890abcdef",
            "iban": "TR330006100519786457841326",
            "card": "4532-1111-2222-3333",
        }
        redacted, report = redact_for_llm(payload)

        # Schema keywords remain intact.
        self.assertEqual(redacted["properties"]["password"]["type"], "string")
        # Concrete sensitive values are replaced.
        self.assertEqual(redacted["password"], "<REDACTED_SECRET>")
        self.assertEqual(redacted["email_example"], "<REDACTED_EMAIL>")
        self.assertIn("<REDACTED_INTERNAL_HOST>", redacted["upstream"])
        self.assertEqual(redacted["ip"], "<REDACTED_INTERNAL_HOST>")
        self.assertIn("<REDACTED_TOKEN>", redacted["auth"])
        self.assertEqual(redacted["api_token"], "<REDACTED_SECRET>")
        self.assertEqual(redacted["iban"], "<REDACTED_PII>")
        self.assertEqual(redacted["card"], "<REDACTED_PII>")
        self.assertGreaterEqual(report.redacted_count, 8)
        self.assertIn("email", report.categories_redacted)
        self.assertIn("pii", report.categories_redacted)
        self.assertIn("token", report.categories_redacted)
        self.assertIn("internal_host", report.categories_redacted)
        self.assertIn("secret", report.categories_redacted)
