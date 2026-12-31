"""Tests for deterministic BVA, negative, auth, security, and method contract generation."""

from __future__ import annotations

from pathlib import Path
import unittest

from openapi_testgen.bva_engine import generate_deterministic_cases
from openapi_testgen.models import TestCategory
from openapi_testgen.openapi_parser import load_openapi_spec, parse_endpoints


class TestBVAEngine(unittest.TestCase):
    def setUp(self) -> None:
        spec_path = Path(__file__).resolve().parent.parent / "demo_api" / "fintech_openapi.json"
        _, _, self.endpoints = parse_endpoints(load_openapi_spec(spec_path))

    def test_generates_all_six_categories_with_unique_identifiers(self) -> None:
        cases = generate_deterministic_cases(self.endpoints)
        categories = {c.category for c in cases}
        self.assertEqual(categories, set(TestCategory))

        names = [c.test_name for c in cases]
        self.assertEqual(len(names), len(set(names)), "Generated test names must be unique")
        for name in names:
            self.assertTrue(name.startswith("test_"))
            self.assertTrue(name.isidentifier(), f"Invalid Python identifier: {name}")

    def test_exact_numeric_and_string_boundaries(self) -> None:
        cases = generate_deterministic_cases(self.endpoints)
        by_name = {c.test_name: c for c in cases}

        self.assertEqual(by_name["test_create_order_bva_quantity_at_min"].body["quantity"], 1)
        self.assertEqual(by_name["test_create_order_bva_quantity_below_min"].body["quantity"], 0)
        self.assertEqual(by_name["test_create_order_bva_quantity_at_max"].body["quantity"], 50)
        self.assertEqual(by_name["test_create_order_bva_quantity_above_max"].body["quantity"], 51)
        self.assertEqual(len(by_name["test_create_order_bva_item_sku_below_minlen"].body["item_sku"]), 2)
        self.assertEqual(len(by_name["test_create_order_bva_item_sku_above_maxlen"].body["item_sku"]), 33)
        self.assertEqual(by_name["test_create_transfer_bva_amount_above_max"].body["amount"], 100000.01)

    def test_category_filter_restricts_output(self) -> None:
        cases = generate_deterministic_cases(self.endpoints, allowed_categories={TestCategory.AUTH_SECURITY})
        self.assertTrue(cases)
        self.assertEqual({c.category for c in cases}, {TestCategory.AUTH_SECURITY})
        # 3 protected endpoints * 2 auth tests = 6
        self.assertEqual(len(cases), 6)
