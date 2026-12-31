"""Live executor for generated stdlib API test files with JUnit XML export."""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import time
import traceback
import unittest
import xml.etree.ElementTree as ET


class _JUnitResult(unittest.TestResult):
    def __init__(self) -> None:
        super().__init__()
        self.records: list[dict[str, object]] = []
        self._start_times: dict[unittest.TestCase, float] = {}

    def startTest(self, test: unittest.TestCase) -> None:
        super().startTest(test)
        self._start_times[test] = time.perf_counter()

    def _elapsed(self, test: unittest.TestCase) -> float:
        started = self._start_times.pop(test, time.perf_counter())
        return round(time.perf_counter() - started, 4)

    def addSuccess(self, test: unittest.TestCase) -> None:
        super().addSuccess(test)
        self.records.append({"test": test, "status": "passed", "time": self._elapsed(test)})

    def addFailure(self, test: unittest.TestCase, err) -> None:
        super().addFailure(test, err)
        self.records.append(
            {
                "test": test,
                "status": "failure",
                "time": self._elapsed(test),
                "exc_type": err[0].__name__,
                "message": str(err[1]),
                "trace": "".join(traceback.format_exception(*err)),
            }
        )

    def addError(self, test: unittest.TestCase, err) -> None:
        super().addError(test, err)
        self.records.append(
            {
                "test": test,
                "status": "error",
                "time": self._elapsed(test),
                "exc_type": err[0].__name__,
                "message": str(err[1]),
                "trace": "".join(traceback.format_exception(*err)),
            }
        )


def _write_junit_xml(result: _JUnitResult, junit_out: Path) -> None:
    total = len(result.records)
    failures = sum(1 for r in result.records if r["status"] == "failure")
    errors = sum(1 for r in result.records if r["status"] == "error")
    total_time = round(sum(float(r["time"]) for r in result.records), 4)

    testsuites = ET.Element("testsuites", name="openapi-generated-api-suite")
    suite = ET.SubElement(
        testsuites,
        "testsuite",
        name="TestGeneratedAPI",
        tests=str(total),
        failures=str(failures),
        errors=str(errors),
        skipped="0",
        time=str(total_time),
    )

    for rec in result.records:
        test = rec["test"]
        assert isinstance(test, unittest.TestCase)
        classname = f"{test.__class__.__module__}.{test.__class__.__name__}"
        case_el = ET.SubElement(
            suite,
            "testcase",
            classname=classname,
            name=test._testMethodName,
            time=str(rec["time"]),
        )
        if rec["status"] in {"failure", "error"}:
            tag = "failure" if rec["status"] == "failure" else "error"
            detail = ET.SubElement(
                case_el,
                tag,
                type=str(rec["exc_type"]),
                message=str(rec["message"]),
            )
            detail.text = str(rec["trace"])

    ET.indent(testsuites, space="  ")
    junit_out.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(testsuites).write(junit_out, encoding="utf-8", xml_declaration=True)


def run_generated_test_file(
    test_file: Path,
    base_url: str,
    auth_token: str = "valid-demo-token",
    junit_out: Path | None = None,
) -> dict[str, int]:
    """Load and execute a generated stdlib unittest module against base_url."""
    path = Path(test_file).resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Generated test file not found: {path}")

    prev_base = os.environ.get("API_BASE_URL")
    prev_token = os.environ.get("API_AUTH_TOKEN")
    os.environ["API_BASE_URL"] = base_url
    os.environ["API_AUTH_TOKEN"] = auth_token

    try:
        module_name = f"generated_api_suite_{int(time.time() * 1000)}"
        spec = importlib.util.spec_from_file_location(module_name, path)
        if spec is None or spec.loader is None:
            raise RuntimeError(f"Could not import test module from {path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        suite = unittest.defaultTestLoader.loadTestsFromModule(module)
        result = _JUnitResult()
        suite.run(result)
    finally:
        if prev_base is None:
            os.environ.pop("API_BASE_URL", None)
        else:
            os.environ["API_BASE_URL"] = prev_base
        if prev_token is None:
            os.environ.pop("API_AUTH_TOKEN", None)
        else:
            os.environ["API_AUTH_TOKEN"] = prev_token

    if junit_out is not None:
        _write_junit_xml(result, Path(junit_out))

    failed = len(result.failures)
    errors = len(result.errors)
    passed = result.testsRun - failed - errors
    return {
        "total": result.testsRun,
        "passed": passed,
        "failed": failed,
        "errors": errors,
    }
