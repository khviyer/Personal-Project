# Personal-Project — NLP Baseline Evaluation Module

A fully Dockerized evaluation harness for NLP baseline systems. It measures how well regex, NLP, and OpenSearch-based retrieval pipelines perform against a labelled query dataset.

---

## Project Overview

| Component                  | Technology        | Port  | Description                                      |
|----------------------------|-------------------|-------|--------------------------------------------------|
| `evaluation_infra`         | FastAPI (Python)  | 8001  | API for submitting and retrieving evaluations    |
| `dataset_manager`          | FastAPI (Python)  | 8002  | API for managing evaluation datasets             |
| `evaluation_microfrontend` | React + Vite      | 3000  | Dashboard for browsing results                   |
| `evaluation module` (CLI)  | Python            | —     | Local CLI for running the evaluation pipeline    |

The evaluation pipeline:
1. Loads a query dataset (JSON or JSONL)
2. Calls a **Regex service** and an **NLP service** for each query
3. Queries **OpenSearch** for ranked retrieval
4. Selects the best prediction (NLP when confidence ≥ 0.8, else regex)
5. Computes per-record metrics (accuracy, F1, MRR, nDCG, latency)
6. Serializes results to JSONL and reports aggregate KPIs

---

## Local Setup (≤ 15 minutes)

### Prerequisites

- Docker Desktop ≥ 24
- Python ≥ 3.11

### 1. Clone and configure

```bash
git clone https://github.com/khviyer/Personal-Project
cd Personal-Project
cp .env.example .env
```

### 2. Install Python dependencies (for the CLI)

```bash
pip install pyyaml httpx
```

### 3. Start all Docker services

```bash
bash run_local.sh up
```

Services will be available at:

| Service           | URL                                      |
|-------------------|------------------------------------------|
| Evaluation Infra  | http://localhost:8001  (docs: /docs)     |
| Dataset Manager   | http://localhost:8002  (docs: /docs)     |
| Frontend          | http://localhost:3000                    |

### 4. Run the evaluation pipeline (mock mode — no external services needed)

```bash
scripts/eval-module run --mock
```

Results are written to `results.jsonl`. Aggregate metrics are printed to stdout.

---

## Running Docker

| Command                       | Description                            |
|-------------------------------|----------------------------------------|
| `bash run_local.sh up`        | Build and start all services           |
| `bash run_local.sh down`      | Stop all services                      |
| `bash run_local.sh test`      | Run integration tests inside Docker    |
| `bash run_local.sh build`     | Rebuild all containers (no cache)      |
| `bash run_local.sh logs`      | Tail logs from all services            |
| `bash run_local.sh restart`   | Restart all services                   |
| `bash run_local.sh clean`     | Stop and remove all volumes/images     |

---

## Running the Evaluation Pipeline

### Mock mode (no external services required)

```bash
# Use built-in sample dataset
scripts/eval-module run --mock

# Use a custom dataset
scripts/eval-module run --dataset configs/fixtures/sample_dataset.json --mock
```

### Real mode

Configure service URLs in `.env`, then:

```bash
source .env
scripts/eval-module run --dataset path/to/dataset.json --out results.jsonl
```

### Dataset format

The `--dataset` file can be a **JSON array** or **JSONL** file. Each record must contain:

```json
{ "id": "q001", "input_query": "find red shoes", "expected_output": "product_red_shoes" }
```

### Output format

Results are written as JSONL to `--out` (default: `results.jsonl`).
See [docs/result_schema.md](docs/result_schema.md) for the full schema.

---

## Using Mock Mode

Mock mode uses local fixture files in `configs/fixtures/` instead of live services:

| Fixture                     | Description                              |
|-----------------------------|------------------------------------------|
| `regex_mock.json`           | Regex service responses per query        |
| `nlp_mock.json`             | NLP service responses + confidence       |
| `opensearch_mock.json`      | Ranked hit lists per query               |
| `sample_dataset.json`       | 3-record sample dataset                  |

Enable mock mode with either:

```bash
# CLI flag
scripts/eval-module run --mock

# Environment variable
USE_MOCK_SERVICES=true scripts/eval-module run
```

---

## Configuration

### Environment variables (`.env`)

| Variable               | Required (real mode) | Description                                  |
|------------------------|----------------------|----------------------------------------------|
| `REGEX_SERVICE_URL`    | Yes                  | Base URL of the regex prediction service     |
| `NLP_SERVICE_URL`      | Yes                  | Base URL of the NLP prediction service       |
| `OPENSEARCH_URL`       | Yes                  | Base URL of the OpenSearch instance          |
| `SERVICE_AUTH_TOKEN`   | No                   | Bearer token sent to regex and NLP services  |
| `USE_MOCK_SERVICES`    | No                   | Set `true` to use mock clients               |

See [docs/service_connectivity.md](docs/service_connectivity.md) for the expected API contracts.

### Success criteria

Thresholds are defined in `configs/success_criteria.yaml`:

```yaml
metrics:
  f1_min: 0.75
  latency_p95_ms_max: 500
  accuracy_min: 0.80
  coverage_min: 0.85
```

See [docs/kpi_definitions.md](docs/kpi_definitions.md) for full KPI definitions.

---

## Running Unit Tests

```bash
pip install pytest pyyaml httpx
pytest
```

This runs the unit and pipeline tests in `tests/`. All tests use mock clients and require no external services.

---

## Checking Service Connectivity

```bash
bash scripts/connectivity_check.sh
```

Expected output when all services are healthy:

```
=== Service Connectivity Check ===
PASS regex_service
PASS nlp_service
PASS opensearch

Results: 3 passed, 0 failed, 0 skipped
```

---

## Project Structure

```
.
├── configs/
│   ├── fixtures/               # Mock fixture files + sample dataset
│   ├── sample_results.jsonl    # Example result records
│   └── success_criteria.yaml   # KPI pass/fail thresholds
├── dataset_manager/            # FastAPI dataset management service
├── docs/
│   ├── kpi_definitions.md      # KPI definitions and formulas
│   ├── result_schema.md        # Result serialization schema
│   └── service_connectivity.md # Service API contracts and configuration
├── evaluation_infra/           # FastAPI evaluation infrastructure service
├── evaluation_microfrontend/   # React/Vite frontend dashboard
├── integration_testing/        # Docker-based integration test suite
├── scripts/
│   ├── connectivity_check.sh   # Service health verification script
│   └── eval-module             # Evaluation pipeline CLI
├── src/
│   ├── evaluation/
│   │   ├── config/             # Success criteria loader
│   │   ├── metrics/            # Metric computation (F1, MRR, nDCG, …)
│   │   ├── pipeline/           # End-to-end evaluation runner
│   │   └── results/            # JSONL serializer / deserializer
│   └── services/               # Service client interfaces (mock + real)
├── tests/                      # Unit and pipeline tests (pytest)
├── docker-compose.yml
├── requirements.txt            # Runtime dependencies for the CLI
└── run_local.sh                # Helper script for Docker operations
```

---

## Troubleshooting

**`eval-module: command not found`**
Run as `scripts/eval-module` from the repo root, or add `scripts/` to your `PATH`:
```bash
export PATH="$PATH:$(pwd)/scripts"
```

**`ModuleNotFoundError: No module named 'yaml'`**
Install runtime dependencies:
```bash
pip install pyyaml httpx
```

**Real services return errors**
Run the connectivity check to diagnose:
```bash
bash scripts/connectivity_check.sh
```

**Docker build fails on `package.json`**
Ensure `evaluation_microfrontend/package.json` has no leading space in its filename.

**Microfrontend healthcheck fails**
The healthcheck in `docker-compose.yml` must use `127.0.0.1` (not `localhost`) to avoid IPv6 resolution issues on Alpine.

**403 from the microfrontend**
Add your Docker service hostname to `allowedHosts` in `evaluation_microfrontend/vite.config.ts`.
