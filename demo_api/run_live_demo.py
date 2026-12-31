"""Generates API tests from fintech_openapi.json and executes them live against demo_api."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(_ROOT / "src"))
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from demo_api.server import start_demo_server  # noqa: E402
from openapi_testgen.emitter import (  # noqa: E402
    emit_pytest_tests,
    emit_stdlib_tests,
    render_coverage_markdown,
)
from openapi_testgen.generator import generate_from_spec  # noqa: E402
from openapi_testgen.runner import run_generated_test_file  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run end-to-end live OpenAPI test generation demo.")
    parser.add_argument("--allow-failures", action="store_true", help="Exit 0 even when intentional bugs are caught.")
    parser.add_argument("--strict", action="store_true", help="Run demo server with strict validations (0 failures).")
    args = parser.parse_args(argv)

    spec_path = _ROOT / "demo_api" / "fintech_openapi.json"
    examples_dir = _ROOT / "examples"
    examples_dir.mkdir(parents=True, exist_ok=True)

    result = generate_from_spec(spec_path)

    stdlib_path = examples_dir / "generated_fintech_tests.py"
    pytest_path = examples_dir / "generated_fintech_pytest.py"
    cov_en_path = examples_dir / "coverage_report.md"
    cov_tr_path = examples_dir / "coverage_report_tr.md"
    junit_path = examples_dir / "live_api_junit.xml"

    stdlib_path.write_text(emit_stdlib_tests(result), encoding="utf-8")
    pytest_path.write_text(emit_pytest_tests(result), encoding="utf-8")
    cov_en_path.write_text(render_coverage_markdown(result, language="en"), encoding="utf-8")
    cov_tr_path.write_text(render_coverage_markdown(result, language="tr"), encoding="utf-8")

    server, base_url, thread = start_demo_server(strict_mode=args.strict)
    try:
        stats = run_generated_test_file(
            stdlib_path,
            base_url=base_url,
            auth_token="valid-demo-token",
            junit_out=junit_path,
        )
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)

    print(
        f"Generated {len(result.cases)} tests from {len(result.endpoints)} endpoints "
        f"(redacted {result.redaction.redacted_count} sensitive values: {result.redaction.categories_redacted})"
    )
    print(
        f"Live API run ({base_url}, strict={args.strict}): "
        f"{stats['total']} tests -> {stats['passed']} passed, {stats['failed']} failed, {stats['errors']} errors"
    )
    print(f"Exported JUnit XML -> {junit_path}")

    if (stats["failed"] + stats["errors"]) > 0 and not args.allow_failures:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
