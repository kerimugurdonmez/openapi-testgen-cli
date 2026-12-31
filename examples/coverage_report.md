## OpenAPI Test Generation & Coverage Report

**API:** `FinTech Orders & Transfers API` (`v1.2.0`)

### Executive Summary

| Metric | Value |
| --- | ---: |
| Endpoints Parsed | 4 |
| Total Generated Cases | 50 |
| Deterministic Cases | 50 |
| LLM Enriched Cases | 0 |
| Rejected Invalid LLM Suggestions | 0 |
| Sensitive Values Redacted | 5 |
| Provider / Model | `none / deterministic-only` |
| Generation Time | 0 ms |

### Category Breakdown

| Category | Cases |
| --- | ---: |
| `HAPPY_PATH` | 4 |
| `BOUNDARY_VALUE` | 15 |
| `NEGATIVE_SCHEMA` | 14 |
| `AUTH_SECURITY` | 6 |
| `SECURITY_INJECTION` | 7 |
| `METHOD_CONTRACT` | 4 |

### Endpoint Coverage Matrix

| Method | Path | Auth | Happy | BVA | Negative | AuthSec | Security | Method | Total |
| --- | --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `GET` | `/health` | No | 1 | 0 | 0 | 0 | 0 | 1 | **2** |
| `POST` | `/api/v1/orders` | Yes | 1 | 7 | 8 | 2 | 3 | 1 | **22** |
| `GET` | `/api/v1/orders/{order_id}` | Yes | 1 | 0 | 1 | 2 | 1 | 1 | **6** |
| `POST` | `/api/v1/transfers` | Yes | 1 | 8 | 5 | 2 | 3 | 1 | **20** |

### Privacy Guardrail (Pre-LLM Redaction)

- `email`: **2**
- `internal_host`: **1**
- `pii`: **1**
- `token`: **1**
