## OpenAPI Test Üretim ve Kapsam Raporu

**API:** `FinTech Orders & Transfers API` (`v1.2.0`)

### Özet Metrikler

| Metrik | Değer |
| --- | ---: |
| Taranan Endpoint | 4 |
| Üretilen Toplam Test | 50 |
| Deterministik Testler | 50 |
| LLM Ek Testleri | 0 |
| Reddedilen Geçersiz LLM Çıktısı | 0 |
| Maskelenen Hassas Veri (PII/Secret) | 5 |
| Sağlayıcı / Model | `none / deterministic-only` |
| Üretim Süresi | 0 ms |

### Kategori Dağılımı

| Kategori | Test Sayısı |
| --- | ---: |
| `HAPPY_PATH` | 4 |
| `BOUNDARY_VALUE` | 15 |
| `NEGATIVE_SCHEMA` | 14 |
| `AUTH_SECURITY` | 6 |
| `SECURITY_INJECTION` | 7 |
| `METHOD_CONTRACT` | 4 |

### Endpoint Kapsam Matrisi

| Method | Path | Auth | Happy | BVA | Negative | AuthSec | Security | Method | Total |
| --- | --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `GET` | `/health` | Hayır | 1 | 0 | 0 | 0 | 0 | 1 | **2** |
| `POST` | `/api/v1/orders` | Evet | 1 | 7 | 8 | 2 | 3 | 1 | **22** |
| `GET` | `/api/v1/orders/{order_id}` | Evet | 1 | 0 | 1 | 2 | 1 | 1 | **6** |
| `POST` | `/api/v1/transfers` | Evet | 1 | 8 | 5 | 2 | 3 | 1 | **20** |

### Veri Gizliliği (LLM Öncesi Maskeleme)

- `email`: **2**
- `internal_host`: **1**
- `pii`: **1**
- `token`: **1**
