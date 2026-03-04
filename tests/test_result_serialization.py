"""Tests for result serialization and deserialization (Task 7)."""
import json
import os
import tempfile
from pathlib import Path

import pytest

from evaluation.results.deserializer import read_results, validate_schema
from evaluation.results.serializer import serialize_result, write_results

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

VALID_RESULT = {
    "schema_version": "1.0",
    "evaluation_id": "eval_001",
    "input_query": "find red shoes",
    "expected_output": "product_red_shoes",
    "predicted_output": "product_red_running_shoes",
    "metrics": {"accuracy": 0.9, "latency_ms": 120.5},
    "metadata": {"model": "baseline_regex", "dataset": "search_queries_v1"},
    "timestamp": "2026-03-04T10:00:00+00:00",
}


# ---------------------------------------------------------------------------
# serialize_result
# ---------------------------------------------------------------------------


def test_serialize_result_returns_all_required_fields():
    result = serialize_result(VALID_RESULT)
    for field in [
        "schema_version", "evaluation_id", "input_query",
        "expected_output", "predicted_output", "metrics", "metadata", "timestamp",
    ]:
        assert field in result


def test_serialize_result_preserves_values():
    result = serialize_result(VALID_RESULT)
    assert result["schema_version"] == "1.0"
    assert result["evaluation_id"] == "eval_001"
    assert result["input_query"] == "find red shoes"
    assert result["metrics"]["accuracy"] == 0.9


def test_serialize_result_sorts_metrics_keys():
    result = serialize_result({
        **VALID_RESULT,
        "metrics": {"latency_ms": 120, "accuracy": 0.9, "f1": 0.8},
    })
    assert list(result["metrics"].keys()) == sorted(result["metrics"].keys())


def test_serialize_result_sorts_metadata_keys():
    result = serialize_result({
        **VALID_RESULT,
        "metadata": {"model": "x", "dataset": "y", "record_id": "z"},
    })
    assert list(result["metadata"].keys()) == sorted(result["metadata"].keys())


def test_serialize_result_missing_field_raises():
    for field in ["evaluation_id", "input_query", "metrics", "timestamp"]:
        bad = {k: v for k, v in VALID_RESULT.items() if k != field}
        with pytest.raises(ValueError, match=field):
            serialize_result(bad)


# ---------------------------------------------------------------------------
# write_results / read_results round-trip
# ---------------------------------------------------------------------------


def test_write_and_read_roundtrip_single():
    with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as f:
        path = f.name
    try:
        write_results([VALID_RESULT], path)
        loaded = read_results(path)
        assert len(loaded) == 1
        r = loaded[0]
        assert r.evaluation_id == "eval_001"
        assert r.input_query == "find red shoes"
        assert r.schema_version == "1.0"
    finally:
        os.unlink(path)


def test_write_and_read_roundtrip_multiple():
    records = [
        VALID_RESULT,
        {**VALID_RESULT, "evaluation_id": "eval_002", "predicted_output": "product_red_shoes"},
        {**VALID_RESULT, "evaluation_id": "eval_003", "input_query": "blue jacket"},
    ]
    with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as f:
        path = f.name
    try:
        write_results(records, path)
        loaded = read_results(path)
        assert len(loaded) == 3
        assert loaded[0].evaluation_id == "eval_001"
        assert loaded[1].evaluation_id == "eval_002"
        assert loaded[2].evaluation_id == "eval_003"
    finally:
        os.unlink(path)


def test_write_results_produces_valid_jsonl():
    with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as f:
        path = f.name
    try:
        write_results([VALID_RESULT], path)
        lines = Path(path).read_text(encoding="utf-8").strip().splitlines()
        assert len(lines) == 1
        record = json.loads(lines[0])
        assert record["schema_version"] == "1.0"
    finally:
        os.unlink(path)


def test_write_results_deterministic_ordering():
    """Two writes of the same records should produce identical bytes."""
    with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as f1:
        path1 = f1.name
    with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as f2:
        path2 = f2.name
    try:
        write_results([VALID_RESULT], path1)
        write_results([VALID_RESULT], path2)
        assert Path(path1).read_bytes() == Path(path2).read_bytes()
    finally:
        os.unlink(path1)
        os.unlink(path2)


# ---------------------------------------------------------------------------
# read_results error handling
# ---------------------------------------------------------------------------


def test_read_results_invalid_json_raises():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
        f.write("not valid json\n")
        path = f.name
    try:
        with pytest.raises(ValueError, match="Invalid JSON"):
            read_results(path)
    finally:
        os.unlink(path)


def test_read_results_skips_blank_lines():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
        f.write("\n")
        f.write(json.dumps({**VALID_RESULT, "evaluation_id": "eval_x"}) + "\n")
        f.write("\n")
        path = f.name
    try:
        loaded = read_results(path)
        assert len(loaded) == 1
        assert loaded[0].evaluation_id == "eval_x"
    finally:
        os.unlink(path)


# ---------------------------------------------------------------------------
# validate_schema
# ---------------------------------------------------------------------------


def test_validate_schema_passes_valid_record():
    validate_schema(VALID_RESULT)  # should not raise


def test_validate_schema_missing_field_raises():
    for field in ["schema_version", "evaluation_id", "timestamp", "metrics"]:
        bad = {k: v for k, v in VALID_RESULT.items() if k != field}
        with pytest.raises(ValueError, match=field):
            validate_schema(bad)


def test_validate_schema_unsupported_version_raises():
    bad = {**VALID_RESULT, "schema_version": "99.0"}
    with pytest.raises(ValueError, match="Unsupported schema_version"):
        validate_schema(bad)


def test_validate_schema_unknown_version_message_is_helpful():
    bad = {**VALID_RESULT, "schema_version": "2.0"}
    with pytest.raises(ValueError, match="Supported versions"):
        validate_schema(bad)
