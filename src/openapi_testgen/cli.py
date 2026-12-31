"""Command-line interface for openapi-testgen-cli."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys

from . import __version__
from .emitter import emit_pytest_tests, emit_stdlib_tests, render_coverage_markdown, render_manifest_json
from .generator import generate_from_spec
from .llm_enricher import LLMCaseValidationError, ProviderError, create_enricher
from .models import TestCategory
from .runner import run_generated_test_file


def _parse_categories(raw: str) -> set[TestCategory] | None:
    if not raw.strip():
        return None
    allowed: set[TestCategory] = set()
    for token in raw.split(","):
        cleaned = token.strip().upper()
        if not cleaned:
            continue
        try:
            allowed.add(TestCategory(cleaned))
        except ValueError as exc:
            valid = ", ".join(c.value for c in TestCategory)
            raise ValueError(f"Unknown category '{token.strip()}'. Allowed: {valid}") from exc
    return allowed or None


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="openapi-testgen",
        description="Privacy-first local OpenAPI 3.0 to executable API test generator.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="Generate executable API tests from an OpenAPI 3.x spec.")
    gen.add_argument("spec_path", help="Path to OpenAPI JSON (or YAML with PyYAML) specification.")
    gen.add_argument(
        "--out",
        "-o",
        default="generated_tests/test_api_generated.py",
        help="Output Python test file path.",
    )
    gen.add_argument(
        "--style",
        choices=["stdlib", "pytest"],
        default="stdlib",
        help="Generated test style (default: stdlib unittest with zero external deps).",
    )
    gen.add_argument(
        "--provider",
        choices=["none", "ollama", "openai", "gemini"],
        default="none",
        help="Optional LLM edge-case enricher (default: none / deterministic only).",
    )
    gen.add_argument("--model", default=None, help="Override LLM model name.")
    gen.add_argument("--base-url", default=None, help="Override LLM endpoint base URL (e.g. Ollama).")
    gen.add_argument(
        "--default-api-url",
        default="http://127.0.0.1:8000",
        help="Default API_BASE_URL embedded in the generated test suite.",
    )
    gen.add_argument("--report-out", default=None, help="Write Markdown coverage & redaction report.")
    gen.add_argument("--json-out", default=None, help="Write JSON manifest of generated test cases.")
    gen.add_argument(
        "--github-summary",
        action="store_true",
        help="Append Markdown coverage report to $GITHUB_STEP_SUMMARY when set.",
    )
    gen.add_argument("--lang", choices=["en", "tr"], default="en", help="Coverage report language.")
    gen.add_argument("--categories", default="", help="Comma-separated TestCategory filter.")

    run_cmd = sub.add_parser("run", help="Run a generated stdlib test file against a live API URL.")
    run_cmd.add_argument("test_file", help="Path to generated stdlib unittest module.")
    run_cmd.add_argument("--base-url", required=True, help="Running target API base URL.")
    run_cmd.add_argument("--auth-token", default="valid-demo-token", help="Bearer/API auth token.")
    run_cmd.add_argument("--junit-out", default=None, help="Export JUnit XML results (compatible with qa-triage-cli).")
    run_cmd.add_argument(
        "--allow-failures",
        action="store_true",
        help="Exit 0 even when generated tests catch API failures.",
    )

    sub.add_parser("version", help="Show version and exit.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "version":
        print(f"openapi-testgen-cli {__version__}")
        return 0

    if args.command == "generate":
        try:
            categories = _parse_categories(args.categories)
            enricher = create_enricher(args.provider, model=args.model, base_url=args.base_url)
            result = generate_from_spec(
                Path(args.spec_path),
                enricher=enricher,
                allowed_categories=categories,
            )
        except (FileNotFoundError, ValueError, ProviderError, LLMCaseValidationError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1

        code = (
            emit_pytest_tests(result, default_base_url=args.default_api_url)
            if args.style == "pytest"
            else emit_stdlib_tests(result, default_base_url=args.default_api_url)
        )
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(code, encoding="utf-8")

        markdown = render_coverage_markdown(result, language=args.lang)
        if args.report_out:
            report_path = Path(args.report_out)
            report_path.parent.mkdir(parents=True, exist_ok=True)
            report_path.write_text(markdown, encoding="utf-8")

        if args.json_out:
            json_path = Path(args.json_out)
            json_path.parent.mkdir(parents=True, exist_ok=True)
            json_path.write_text(render_manifest_json(result), encoding="utf-8")

        if args.github_summary:
            summary_file = os.environ.get("GITHUB_STEP_SUMMARY")
            if summary_file:
                summary_path = Path(summary_file)
                summary_path.parent.mkdir(parents=True, exist_ok=True)
                with summary_path.open("a", encoding="utf-8") as handle:
                    handle.write(markdown)
                    handle.write("\n")

        print(
            f"Generated {len(result.cases)} API tests ({result.deterministic_count} deterministic, "
            f"{result.llm_count} LLM, {result.rejected_llm_count} rejected) from {len(result.endpoints)} endpoints | "
            f"Redacted {result.redaction.redacted_count} sensitive values -> {out_path}"
        )
        return 0

    if args.command == "run":
        try:
            stats = run_generated_test_file(
                Path(args.test_file),
                base_url=args.base_url,
                auth_token=args.auth_token,
                junit_out=Path(args.junit_out) if args.junit_out else None,
            )
        except (FileNotFoundError, RuntimeError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1

        print(
            f"API run finished: {stats['total']} tests "
            f"({stats['passed']} passed, {stats['failed']} failed, {stats['errors']} errors)"
        )
        if (stats["failed"] + stats["errors"]) > 0 and not args.allow_failures:
            return 1
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
