import json
from typing import List

from .models import REQUIRED_FIELDS

SCHEMA_VERSION = "1.0"


def serialize_result(result: dict) -> dict:
    """Validate and normalize a result dict into canonical field order.

    Raises ValueError if any required field is missing.
    Returns a new dict with:
    - top-level keys in canonical order
    - metrics and metadata keys in lexicographic order (deterministic output)
    """
    missing = [f for f in REQUIRED_FIELDS if f not in result]
    if missing:
        raise ValueError(f"Result is missing required fields: {missing}")

    return {
        "schema_version": result["schema_version"],
        "evaluation_id": result["evaluation_id"],
        "input_query": result["input_query"],
        "expected_output": result["expected_output"],
        "predicted_output": result["predicted_output"],
        "metrics": dict(sorted(result["metrics"].items())),
        "metadata": dict(sorted(result["metadata"].items())),
        "timestamp": result["timestamp"],
    }


def write_results(results: List[dict], file_path: str) -> None:
    """Serialize a list of result dicts to a JSONL file.

    Each record is written as one JSON object per line (UTF-8).
    Field order is deterministic via serialize_result.
    """
    with open(file_path, "w", encoding="utf-8") as fh:
        for result in results:
            record = serialize_result(result)
            fh.write(json.dumps(record) + "\n")
