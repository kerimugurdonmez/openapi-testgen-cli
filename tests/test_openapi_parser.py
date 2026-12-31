"""Tests for OpenAPI loading, local $ref resolution, and endpoint parsing."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from openapi_testgen.openapi_parser import load_openapi_spec, parse_endpoints, resolve_refs


class TestOpenAPIParser(unittest.TestCase):
    def test_parses_fintech_spec_refs_and_security_override(self) -> None:
        spec_path = Path(__file__).resolve().parent.parent / "demo_api" / "fintech_openapi.json"
        spec = load_openapi_spec(spec_path)
        title, version, endpoints = parse_endpoints(spec)

        self.assertEqual(title, "FinTech Orders & Transfers API")
        self.assertEqual(version, "1.2.0")
        self.assertEqual(len(endpoints), 4)

        by_op = {ep.operation_id: ep for ep in endpoints}
        self.assertFalse(by_op["get_health"].requires_auth)
        self.assertTrue(by_op["create_order"].requires_auth)
        self.assertEqual(by_op["create_order"].success_statuses, [201])
        self.assertIn("customer_email", by_op["create_order"].request_body_schema["properties"])
        self.assertEqual(len(by_op["get_order_by_id"].parameters), 3)

    def test_circular_ref_is_handled_safely(self) -> None:
        doc = {
            "openapi": "3.0.3",
            "components": {
                "schemas": {
                    "Node": {
                        "type": "object",
                        "properties": {"next": {"$ref": "#/components/schemas/Node"}},
                    }
                }
            },
            "paths": {},
        }
        resolved = resolve_refs({"$ref": "#/components/schemas/Node"}, doc)
        self.assertEqual(resolved["properties"]["next"]["x-circular-ref"], "#/components/schemas/Node")

    def test_invalid_spec_and_missing_file_raise(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text(json.dumps({"hello": "world"}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_openapi_spec(bad)

            yaml_file = Path(tmp) / "spec.yaml"
            yaml_file.write_text("openapi: 3.0.3\npaths: {}\n", encoding="utf-8")
            try:
                import yaml  # noqa: F401
            except ImportError:
                with self.assertRaises(ValueError):
                    load_openapi_spec(yaml_file)

            with self.assertRaises(FileNotFoundError):
                load_openapi_spec(Path(tmp) / "missing.json")
