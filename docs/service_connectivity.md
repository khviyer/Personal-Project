# Service Connectivity

This document describes the external services required by the evaluation module, their expected APIs, and how to configure connectivity.

---

## Services

### Regex Service

A rule-based text-matching service that returns candidate product IDs for a given query.

| Setting  | Environment Variable  | Example                     |
|----------|-----------------------|-----------------------------|
| Base URL | `REGEX_SERVICE_URL`   | `http://regex-service:8080` |
| Auth     | `SERVICE_AUTH_TOKEN`  | Bearer token                |

**Health endpoint:** `GET {REGEX_SERVICE_URL}/health` → `200 OK`

**Prediction endpoint:** `POST {REGEX_SERVICE_URL}/predict`

```json
// Request
{ "query": "find red shoes" }

// Response
{ "predicted_output": "product_red_shoes", "latency_ms": 45.2 }
```

---

### NLP Service

A machine-learning NLP service that returns predictions with confidence scores.

| Setting  | Environment Variable  | Example                    |
|----------|-----------------------|----------------------------|
| Base URL | `NLP_SERVICE_URL`     | `http://nlp-service:8081`  |
| Auth     | `SERVICE_AUTH_TOKEN`  | Bearer token (shared)      |

**Health endpoint:** `GET {NLP_SERVICE_URL}/health` → `200 OK`

**Prediction endpoint:** `POST {NLP_SERVICE_URL}/predict`

```json
// Request
{ "query": "find red shoes" }

// Response
{ "predicted_output": "product_red_shoes", "confidence": 0.95, "latency_ms": 110.0 }
```

The pipeline uses the NLP prediction when `confidence >= 0.8`; otherwise it falls back to the Regex prediction.

---

### OpenSearch

A document search engine used for ranked retrieval and MRR/nDCG measurement.

| Setting  | Environment Variable  | Example                      |
|----------|-----------------------|------------------------------|
| Base URL | `OPENSEARCH_URL`      | `http://opensearch:9200`     |
| Auth     | (none by default)     |                              |

**Health endpoint:** `GET {OPENSEARCH_URL}/health` → `200 OK`

**Search endpoint:** `POST {OPENSEARCH_URL}/_search`

```json
// Request
{ "query": { "match": { "text": "find red shoes" } }, "size": 10 }

// Response
{
  "hits": {
    "hits": [
      { "_id": "product_red_shoes", "_source": { "id": "product_red_shoes" } },
      { "_id": "product_red_sneakers", "_source": { "id": "product_red_sneakers" } }
    ]
  }
}
```

---

## Configuration

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

| Variable              | Required for real mode | Description                                    |
|-----------------------|------------------------|------------------------------------------------|
| `REGEX_SERVICE_URL`   | Yes                    | Base URL of the regex prediction service       |
| `NLP_SERVICE_URL`     | Yes                    | Base URL of the NLP prediction service         |
| `OPENSEARCH_URL`      | Yes                    | Base URL of the OpenSearch instance            |
| `SERVICE_AUTH_TOKEN`  | No                     | Bearer token sent to regex and NLP services    |
| `USE_MOCK_SERVICES`   | No                     | Set `true` to use mock clients locally         |

---

## Mock Mode

No external services are needed in mock mode. Use either:

```bash
# Via environment variable
USE_MOCK_SERVICES=true scripts/eval-module run

# Via CLI flag
scripts/eval-module run --mock
```

Mock fixture files in `configs/fixtures/` provide deterministic responses for the sample dataset queries.

---

## Verifying Connectivity

Run the connectivity check script to verify all services are reachable:

```bash
bash scripts/connectivity_check.sh
```

Expected output when all services are healthy:

```
=== Service Connectivity Check ===
PASS regex_service
PASS nlp_service
PASS opensearch

Results: 3 passed, 0 failed
```

If a service is unreachable, the output shows the failure reason:

```
FAIL opensearch (DNS resolution failed for opensearch)
```

The script exits with code 0 only when all configured services pass.
