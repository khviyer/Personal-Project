"""End-to-end evaluation pipeline tests (Task 16)."""
import json
import os
import tempfile
from pathlib import Path

import pytest

from evaluation.config.success_config import load_success_criteria
from evaluation.pipeline.runner import run_evaluation
from evaluation.results.deserializer import read_results
from services.mock_clients import MockNLPClient, MockOpenSearchClient, MockRegexClient

_REPO_ROOT = Path(__file__).resolve().parent.parent
_SAMPLE_DATASET = _REPO_ROOT / "configs" / "fixtures" / "sample_dataset.json"
_SUCCESS_CRITERIA = _REPO_ROOT / "configs" / "success_criteria.yaml"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _mock_clients():
    return MockRegexClient(), MockNLPClient(), MockOpenSearchClient()


def _run_mock(dataset_path=None, **kwargs):
    rc, nc, oc = _mock_clients()
    ds = str(dataset_path or _SAMPLE_DATASET)
    with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as f:
        out = f.name
    try:
        metrics = run_evaluation(
            dataset_path=ds,
            output_path=out,
            regex_client=rc,
            nlp_client=nc,
            opensearch_client=oc,
            **kwargs,
        )
        results = read_results(out)
    finally:
        os.unlink(out)
    return metrics, results


# ---------------------------------------------------------------------------
# eval-module run --mock
# ---------------------------------------------------------------------------


def test_mock_pipeline_produces_correct_record_count():
    metrics, results = _run_mock()
    assert len(results) == 3  # sample_dataset.json has 3 records


def test_mock_pipeline_results_have_valid_schema():
    _, results = _run_mock()
    for r in results:
        assert r.schema_version == "1.0"
        assert r.evaluation_id.startswith("eval_")
        assert r.input_query
        assert r.expected_output
        assert isinstance(r.metrics, dict)
        assert isinstance(r.metadata, dict)
        assert r.timestamp


def test_mock_pipeline_metrics_keys_are_present():
    _, results = _run_mock()
    expected_metric_keys = {"accuracy", "f1", "latency_ms", "mrr", "ndcg", "precision", "recall"}
    for r in results:
        assert expected_metric_keys == set(r.metrics.keys())


def test_mock_pipeline_returns_aggregate_metrics():
    metrics, _ = _run_mock()
    for key in ["accuracy", "coverage", "f1", "latency_p95_ms", "mrr", "ndcg", "precision", "recall"]:
        assert key in metrics, f"Missing aggregate metric: {key}"


def test_mock_pipeline_metric_values_in_valid_range():
    metrics, _ = _run_mock()
    for key in ["accuracy", "coverage", "f1", "mrr", "ndcg", "precision", "recall"]:
        assert 0.0 <= metrics[key] <= 1.0, f"{key} out of range: {metrics[key]}"
    assert metrics["latency_p95_ms"] >= 0.0


def test_mock_pipeline_output_is_valid_jsonl():
    rc, nc, oc = _mock_clients()
    with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as f:
        out = f.name
    try:
        run_evaluation(
            dataset_path=str(_SAMPLE_DATASET),
            output_path=out,
            regex_client=rc,
            nlp_client=nc,
            opensearch_client=oc,
        )
        lines = Path(out).read_text(encoding="utf-8").strip().splitlines()
        assert len(lines) == 3
        for line in lines:
            record = json.loads(line)
            assert "schema_version" in record
            assert "evaluation_id" in record
            assert "metrics" in record
            assert "timestamp" in record
    finally:
        os.unlink(out)


# ---------------------------------------------------------------------------
# Success criteria
# ---------------------------------------------------------------------------


def test_mock_pipeline_meets_success_criteria():
    """Mock data is designed to produce perfect scores; all thresholds must pass."""
    criteria = load_success_criteria(str(_SUCCESS_CRITERIA))
    thresholds = criteria["metrics"]
    metrics, _ = _run_mock()

    assert metrics["f1"] >= thresholds["f1_min"], (
        f"F1 {metrics['f1']:.3f} < minimum {thresholds['f1_min']}"
    )
    assert metrics["accuracy"] >= thresholds["accuracy_min"], (
        f"Accuracy {metrics['accuracy']:.3f} < minimum {thresholds['accuracy_min']}"
    )
    assert metrics["coverage"] >= thresholds["coverage_min"], (
        f"Coverage {metrics['coverage']:.3f} < minimum {thresholds['coverage_min']}"
    )
    assert metrics["latency_p95_ms"] <= thresholds["latency_p95_ms_max"], (
        f"Latency P95 {metrics['latency_p95_ms']:.1f}ms > max {thresholds['latency_p95_ms_max']}ms"
    )


# ---------------------------------------------------------------------------
# eval-module run --dataset <path>
# ---------------------------------------------------------------------------


def test_dataset_mode_with_custom_json_array():
    dataset = [
        {"id": "t001", "input_query": "find red shoes", "expected_output": "product_red_shoes"},
        {"id": "t002", "input_query": "blue denim jacket", "expected_output": "product_blue_denim_jacket"},
    ]
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as df:
        json.dump(dataset, df)
        ds_path = df.name
    try:
        metrics, results = _run_mock(dataset_path=ds_path)
        assert len(results) == 2
        assert results[0].input_query == "find red shoes"
        assert results[1].input_query == "blue denim jacket"
    finally:
        os.unlink(ds_path)


def test_dataset_mode_with_jsonl():
    records = [
        {"id": "j001", "input_query": "wireless headphones", "expected_output": "product_wireless_headphones"},
    ]
    with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as df:
        for r in records:
            df.write(json.dumps(r) + "\n")
        ds_path = df.name
    try:
        metrics, results = _run_mock(dataset_path=ds_path)
        assert len(results) == 1
        assert results[0].input_query == "wireless headphones"
    finally:
        os.unlink(ds_path)


def test_dataset_mode_results_match_schema():
    metrics, results = _run_mock()
    for r in results:
        # Every result must be round-trippable through the schema
        d = r.to_dict()
        assert d["schema_version"] == "1.0"
        assert all(k in d for k in ["evaluation_id", "input_query", "expected_output",
                                     "predicted_output", "metrics", "metadata", "timestamp"])


# ---------------------------------------------------------------------------
# Mock client determinism
# ---------------------------------------------------------------------------


def test_mock_pipeline_is_deterministic():
    """Two runs with the same dataset should produce identical aggregate metrics."""
    metrics1, _ = _run_mock()
    metrics2, _ = _run_mock()
    for key in metrics1:
        assert metrics1[key] == metrics2[key], f"Non-deterministic metric: {key}"
