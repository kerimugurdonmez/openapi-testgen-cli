"""Tests verifying generated code syntax and live execution against demo_api/server.py."""

from __future__ import annotations

import ast
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from demo_api.server import start_demo_server
from openapi_testgen.emitter import emit_pytest_tests, emit_stdlib_tests, render_coverage_markdown
from openapi_testgen.generator import generate_from_spec
from openapi_testgen.runner import run_generated_test_file


class TestEmitterAndLiveRun(unittest.TestCase):
    def test_emits_valid_python_and_catches_real_demo_bugs(self) -> None:
        spec_path = Path(__file__).resolve().parent.parent / "demo_api" / "fintech_openapi.json"
        result = generate_from_spec(spec_path)

        stdlib_code = emit_stdlib_tests(result)
        pytest_code = emit_pytest_tests(result)
        ast.parse(stdlib_code)
        ast.parse(pytest_code)

        md_en = render_coverage_markdown(result, language="en")
        md_tr = render_coverage_markdown(result, language="tr")
        self.assertIn("Endpoint Coverage Matrix", md_en)
        self.assertIn("Endpoint Kapsam Matrisi", md_tr)

        with tempfile.TemporaryDirectory() as tmp:
            test_file = Path(tmp) / "test_gen.py"
            junit_file = Path(tmp) / "api_junit.xml"
            test_file.write_text(stdlib_code, encoding="utf-8")

            # Strict mode: 100% of generated tests must pass.
            strict_srv, strict_url, strict_thr = start_demo_server(strict_mode=True)
            try:
                strict_stats = run_generated_test_file(test_file, base_url=strict_url)
            finally:
                strict_srv.shutdown()
                strict_srv.server_close()
                strict_thr.join(timeout=5)

            self.assertEqual(strict_stats["failed"], 0)
            self.assertEqual(strict_stats["errors"], 0)
            self.assertEqual(strict_stats["passed"], len(result.cases))

            # Buggy demo mode: generated tests catch the upper-boundary and SQLi 500 bugs.
            demo_srv, demo_url, demo_thr = start_demo_server(strict_mode=False)
            try:
                demo_stats = run_generated_test_file(test_file, base_url=demo_url, junit_out=junit_file)
            finally:
                demo_srv.shutdown()
                demo_srv.server_close()
                demo_thr.join(timeout=5)

            self.assertEqual(demo_stats["failed"], 2)
            self.assertEqual(demo_stats["errors"], 0)
            self.assertTrue(junit_file.is_file())
            root = ET.parse(junit_file).getroot()
            self.assertEqual(root.tag, "testsuites")
