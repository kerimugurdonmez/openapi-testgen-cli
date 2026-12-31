# openapi-testgen-cli

**Privacy-first local OpenAPI 3.0 → executable API test generator** — combining deterministic ISTQB Boundary Value Analysis (BVA), negative schema, auth, injection, and HTTP method contract testing with an enterprise pre-LLM PII/secret redaction guardrail and optional local **Ollama** enrichment.

> Zero external runtime dependencies for the core CLI, generated `stdlib` test suite, live FinTech demo API, and test runner.

## Why This Exists

Most enterprises prohibit pasting internal OpenAPI/Swagger documents into cloud LLM chats because specs contain internal hostnames, corporate emails, sample JWTs, IBANs, and business secrets. Meanwhile, hand-writing repetitive boundary, negative schema, auth, and security regression tests for every endpoint slows QA teams down.

`openapi-testgen-cli` addresses both problems with a deterministic-first, privacy-first pipeline:

1. **Deterministic core first**: resolves local `$ref` pointers (with circular reference safety) and generates reproducible tests across **6 QA categories** (`HAPPY_PATH`, `BOUNDARY_VALUE`, `NEGATIVE_SCHEMA`, `AUTH_SECURITY`, `SECURITY_INJECTION`, `METHOD_CONTRACT`).
2. **Pre-LLM privacy guardrail (`redactor.py`)**: masks corporate emails, `.internal`/`.corp`/`.local` hostnames, private IPv4s, Bearer/JWT tokens, API keys, credit cards, and TR IBANs *before* any endpoint metadata ever leaves the machine.
3. **Optional local or cloud LLM enrichment**: plug in **Ollama** (`qwen2.5-coder:7b`), **OpenAI-compatible**, or **Gemini** endpoints for domain-specific edge cases — strictly validated and counted (`rejected_llm_count`) instead of trusted blindly.
4. **Dual code emitters + live runner**: generates either zero-dependency `unittest` suites (`--style stdlib`) or idiomatic `pytest` + `requests` suites (`--style pytest`), plus JUnit XML compatible directly with **[`qa-triage-cli`](https://github.com/kerimugurdonmez/qa-triage-cli)**.

## Architecture

```mermaid
flowchart LR
    A["OpenAPI 3.0 Spec (JSON/YAML)"] --> B["openapi_parser.py ($ref & Security Resolver)"]
    B --> C["bva_engine.py (Deterministic 6-Category Suite)"]
    B --> D["redactor.py (Pre-LLM PII / Secret Masking)"]
    D --> E{"Optional LLM Enricher"}
    E -->|"Default"| F["none (Offline Deterministic)"]
    E -->|"Local Privacy-First"| G["Ollama (/api/chat)"]
    E -->|"Cloud Optional"| H["OpenAI-Compatible / Gemini"]
    F & G & H --> I["llm_enricher.py (Strict Validator)"]
    C & I --> J["emitter.py (stdlib / pytest / Markdown / JSON)"]
    J --> K["runner.py (Live API Exec -> JUnit XML)"]
    K --> L["qa-triage-cli (Root-Cause & Jira Draft)"]
```

## Verified Benchmark Results (`demo_api/fintech_openapi.json`)

Generated from the embedded 4-endpoint **FinTech Orders & Transfers API (`v1.2.0`)**:

| Metric | Verified Result |
| --- | ---: |
| Endpoints Parsed | 4 (`GET /health`, `POST /api/v1/orders`, `GET /api/v1/orders/{order_id}`, `POST /api/v1/transfers`) |
| Total Generated API Tests | **50** (`HAPPY_PATH`: 4, `BOUNDARY_VALUE`: 15, `NEGATIVE_SCHEMA`: 14, `AUTH_SECURITY`: 6, `SECURITY_INJECTION`: 7, `METHOD_CONTRACT`: 4) |
| Sensitive Values Redacted Pre-LLM | **5** (`email`: 2, `internal_host`: 1, `token`: 1, `pii`: 1) |
| Strict Server Mode (`strict=True`) | **50 / 50 passed** (0 failed, 0 errors) |
| Buggy Demo Server Mode (`strict=False`) | **48 passed, 2 failed** — caught both real defects below |
| Unit & Live Integration Tests | **12 / 12 passed** |

### Real API Defects Caught Live

1. **`test_create_order_sqli_item_sku`** (`SECURITY_INJECTION`): Caught unhandled **HTTP 500** crash on SQL injection input in `POST /api/v1/orders`.
2. **`test_create_transfer_bva_amount_above_max`** (`BOUNDARY_VALUE`): Caught missing upper-bound validation (`amount = 100000.01 > maximum 100000`) returning HTTP 201 instead of 422 on `POST /api/v1/transfers`.

## Quickstart

```bash
# Option A: Editable install
pip install -e .

# Option B: Run directly with zero dependencies (Python 3.10+)
PYTHONPATH=src python3 -m openapi_testgen generate demo_api/fintech_openapi.json \
  --out examples/generated_fintech_tests.py \
  --report-out examples/coverage_report_tr.md \
  --lang tr
```

### Run the Complete Live FinTech Demo

```bash
python3 demo_api/run_live_demo.py --allow-failures
```

### End-to-End Portfolio Pipeline (`openapi-testgen-cli` → `qa-triage-cli`)

Generated JUnit XML plugs straight into [`qa-triage-cli`](https://github.com/kerimugurdonmez/qa-triage-cli) for automated triage and Jira ticket drafting:

```bash
# 1. Generate & run API tests against live server -> exports examples/live_api_junit.xml
python3 demo_api/run_live_demo.py --allow-failures

# 2. Triage the caught API defects in Turkish
PYTHONPATH=../qa-triage-cli/src python3 -m qa_triage analyze examples/live_api_junit.xml --lang tr
```

Verified output:

```text
Test Hata Analiz ve Kök Neden Raporu — heuristic/rule-engine-v1
Toplam Test: 50 | 48 başarılı | 2 başarısız / hata | 0 atlanan
Tekil Kök Neden: 2 | Gruplama ile Tasarruf Edilen Çağrı: 0 (0.0%)

1. [APP_BUG] Muhtemel Uygulama Mantığı Hatası (Assertion Başarısız) (HIGH, 1x, id=c45f7dad89)
   -> Hatanın oluştuğu katmanı (generated_fintech_tests.py::test_create_order_sqli_item_sku) ve son ilgili commit'i kontrol edin.
2. [APP_BUG] Muhtemel Uygulama Mantığı Hatası (Assertion Başarısız) (HIGH, 1x, id=f72a05dd70)
   -> Hatanın oluştuğu katmanı (generated_fintech_tests.py::test_create_transfer_bva_amount_above_max) ve son ilgili commit'i kontrol edin.
```

### Generate `pytest` Style or Enrich with Local Ollama

```bash
# Emit pytest + requests test suite
PYTHONPATH=src python3 -m openapi_testgen generate demo_api/fintech_openapi.json \
  --style pytest \
  --out examples/generated_fintech_pytest.py

# Privacy-first local LLM edge-case enrichment (all PII/tokens redacted first)
ollama pull qwen2.5-coder:7b
openapi-testgen generate demo_api/fintech_openapi.json \
  --provider ollama \
  --model qwen2.5-coder:7b \
  --out generated_tests/test_fintech_enriched.py
```

## Checked-In Examples

- English coverage & privacy report: [`examples/coverage_report.md`](examples/coverage_report.md)
- Turkish coverage & privacy report: [`examples/coverage_report_tr.md`](examples/coverage_report_tr.md)
- Generated zero-dependency `unittest` suite: [`examples/generated_fintech_tests.py`](examples/generated_fintech_tests.py)
- Generated `pytest` + `requests` suite: [`examples/generated_fintech_pytest.py`](examples/generated_fintech_pytest.py)
- Live JUnit XML result: [`examples/live_api_junit.xml`](examples/live_api_junit.xml)

## Running Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

*(Note: `test_emitter_and_live_run.py` starts a local `127.0.0.1` server on an ephemeral port to verify generated tests end-to-end.)*

## Project Layout

```text
openapi-testgen-cli/
├── .github/workflows/ci-openapi-testgen.yml   # CI tests + live API demo workflow
├── demo_api/
│   ├── fintech_openapi.json                   # OpenAPI 3.0.3 spec with PII/token fixtures
│   ├── server.py                              # Embedded FinTech REST server (strict & buggy modes)
│   └── run_live_demo.py                       # End-to-end generate + live run + JUnit export
├── examples/                                  # Verified generated suites, reports & XML
├── src/openapi_testgen/
│   ├── bva_engine.py                          # Deterministic 6-category test generator
│   ├── cli.py                                 # generate / run / version CLI
│   ├── emitter.py                             # stdlib unittest, pytest, Markdown & JSON emitters
│   ├── generator.py                           # Pipeline orchestrator
│   ├── llm_enricher.py                        # Redacted Ollama / OpenAI / Gemini enrichers
│   ├── models.py                              # Dataclasses & TestCategory enum
│   ├── openapi_parser.py                      # OpenAPI loader, $ref & security resolver
│   ├── redactor.py                            # Pre-LLM PII/secret/host masking guardrail
│   └── runner.py                              # Live executor with JUnit XML writer
├── tests/                                     # 12 stdlib unittest + live server + CLI tests
└── pyproject.toml
```

## Related AI + QA Portfolio Projects

- [`qa-triage-cli`](https://github.com/kerimugurdonmez/qa-triage-cli) — JUnit XML failure triage, deterministic deduplication, and Jira drafts.
- [`self-healing-ui`](https://github.com/kerimugurdonmez/self-healing-ui) — Self-healing UI locator wrapper for Playwright/Selenium with unified-diff auto-patching.
- [`llm-eval-gate`](https://github.com/kerimugurdonmez/llm-eval-gate) — Automated CI/CD quality gate for LLM & RAG systems (faithfulness, injection, latency).
