# Result Serialization Schema

## Schema Version: `1.0`

Every evaluation result record is serialized as a single JSON object on one line (JSONL format — one record per line, UTF-8 encoded).

---

## Fields

| Field              | Type    | Required | Description                                                      |
|--------------------|---------|----------|------------------------------------------------------------------|
| `schema_version`   | string  | yes      | Schema version; currently `"1.0"`                                |
| `evaluation_id`    | string  | yes      | Unique identifier for this evaluation record                     |
| `input_query`      | string  | yes      | Raw input query sent to the system under evaluation              |
| `expected_output`  | string  | yes      | Ground-truth / reference output                                  |
| `predicted_output` | string  | yes      | Output produced by the evaluation pipeline                       |
| `metrics`          | object  | yes      | Per-record metric values (see sub-fields below)                  |
| `metadata`         | object  | yes      | Contextual information (model, dataset name, record ID)          |
| `timestamp`        | string  | yes      | ISO 8601 UTC timestamp when the record was created               |

---

### `metrics` sub-fields

| Field         | Type          | Description                                                     |
|---------------|---------------|-----------------------------------------------------------------|
| `accuracy`    | float [0, 1]  | Exact-match score (1.0 if predicted == expected, else 0.0)      |
| `precision`   | float [0, 1]  | Token-level precision                                           |
| `recall`      | float [0, 1]  | Token-level recall                                              |
| `f1`          | float [0, 1]  | Harmonic mean of precision and recall                           |
| `mrr`         | float [0, 1]  | Reciprocal rank of expected output in OpenSearch hits           |
| `ndcg`        | float [0, 1]  | Normalized Discounted Cumulative Gain (k=5)                     |
| `latency_ms`  | float ≥ 0     | End-to-end pipeline latency in milliseconds                     |

---

### `metadata` sub-fields

| Field       | Type   | Description                                                |
|-------------|--------|------------------------------------------------------------|
| `dataset`   | string | Name of the evaluation dataset file                        |
| `model`     | string | Which model produced the prediction (`"nlp"` or `"regex"`) |
| `record_id` | string | Source record identifier from the input dataset            |

---

## Serialization Rules

1. Fields are always written in canonical order:
   `schema_version` → `evaluation_id` → `input_query` → `expected_output` → `predicted_output` → `metrics` → `metadata` → `timestamp`
2. Keys within `metrics` and `metadata` are written in **lexicographic order**.
3. Output is **UTF-8 encoded JSONL** — one JSON object per line, no trailing whitespace.
4. All float values are IEEE 754 double precision.
5. `timestamp` is ISO 8601 UTC (e.g., `"2026-03-04T10:00:00+00:00"`).

---

## Schema Versioning

| Change type                                | Version bump       |
|--------------------------------------------|--------------------|
| Add optional fields                        | Minor (e.g., 1.1)  |
| Remove or rename existing required fields  | Major (e.g., 2.0)  |

The deserializer rejects records with unsupported `schema_version` values and raises a clear `ValueError`.

---

## Example Record

```json
{
  "schema_version": "1.0",
  "evaluation_id": "eval_001",
  "input_query": "find red shoes",
  "expected_output": "product_red_shoes",
  "predicted_output": "product_red_running_shoes",
  "metrics": {
    "accuracy": 0.0,
    "f1": 0.857,
    "latency_ms": 120.5,
    "mrr": 1.0,
    "ndcg": 1.0,
    "precision": 0.75,
    "recall": 1.0
  },
  "metadata": {
    "dataset": "search_queries_v1",
    "model": "baseline_regex",
    "record_id": "q001"
  },
  "timestamp": "2026-03-04T10:00:00+00:00"
}
```
