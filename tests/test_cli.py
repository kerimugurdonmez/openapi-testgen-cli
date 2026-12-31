"""End-to-end subprocess tests for the openapi-testgen CLI."""

from __future__ import annotations

import ast
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

_REPO_ROOT = Path(__file__).resolve().parent.parent
_SPEC_PATH = _REPO_ROOT / "demo_api" / "fintech_openapi.json"


def _run_cli(*args: str, extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(_REPO_ROOT / "src")
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        [sys.executable, "-m", "openapi_testgen", *args],
        cwd=str(_REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


class TestCLI(unittest.TestCase):
    def test_version_command(self) -> None:
        proc = _run_cli("version")
        self.assertEqual(proc.returncode, 0)
        self.assertIn("openapi-testgen-cli 0.1.0", proc.stdout)

    def test_generate_stdlib_pytest_report_json_and_github_summary(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            out_py = t / "gen_std.py"
            out_pytest = t / "gen_pytest.py"
            report_tr = t / "cov_tr.md"
            manifest = t / "manifest.json"
            gh_summary = t / "summary.md"

            p1 = _run_cli(
                "generate",
                str(_SPEC_PATH),
                "--out",
                str(out_py),
                "--style",
                "stdlib",
                "--report-out",
                str(report_tr),
                "--json-out",
                str(manifest),
                "--github-summary",
                "--lang",
                "tr",
                extra_env={"GITHUB_STEP_SUMMARY": str(gh_summary)},
            )
            self.assertEqual(p1.returncode, 0, msg=p1.stderr)
            ast.parse(out_py.read_text(encoding="utf-8"))
            self.assertIn("OpenAPI Test Üretim ve Kapsam Raporu", report_tr.read_text(encoding="utf-8"))
            self.assertIn("OpenAPI Test Üretim ve Kapsam Raporu", gh_summary.read_text(encoding="utf-8"))
            data = json.loads(manifest.read_text(encoding="utf-8"))
            self.assertGreater(len(data["cases"]), 20)

            p2 = _run_cli("generate", str(_SPEC_PATH), "--out", str(out_pytest), "--style", "pytest")
            self.assertEqual(p2.returncode, 0, msg=p2.stderr)
            ast.parse(out_pytest.read_text(encoding="utf-8"))

    def test_generate_missing_spec_fails_cleanly(self) -> None:
        proc = _run_cli("generate", "/nonexistent/spec.json")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Error:", proc.stderr)
