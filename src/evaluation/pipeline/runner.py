import json
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..metrics.compute import (
    compute_aggregate_metrics,
    exact_match,
    ndcg,
    reciprocal_rank,
    token_f1,
    token_precision,
    token_recall,
)
from ..results.serializer import write_results

# NLP confidence threshold: prefer NLP prediction when confidence >= this value
_NLP_CONFIDENCE_THRESHOLD = 0.8


def _load_dataset(path: str) -> List[Dict[str, Any]]:
    """Load a dataset from a JSON array file or JSONL file."""
    text = Path(path).read_text(encoding="utf-8").strip()
    if text.startswith("["):
        return json.loads(text)
    records = []
    for line in text.splitlines():
        line = line.strip()
        if line:
            records.append(json.loads(line))
    return records


def run_evaluation(
    dataset_path: str,
    output_path: str,
    regex_client,
    nlp_client,
    opensearch_client,
    metadata_overrides: Optional[Dict[str, Any]] = None,
) -> Dict[str, float]:
    """Run the full evaluation pipeline.

    For each record in the dataset:
    1. Call regex service
    2. Call NLP service
    3. Query OpenSearch
    4. Select prediction (NLP if confidence >= threshold, else regex)
    5. Compute per-record metrics

    Writes all result records to output_path as JSONL.
    Returns a dict of aggregate metrics.
    """
    dataset = _load_dataset(dataset_path)
    results = []
    per_record = []

    for record in dataset:
        query = record["input_query"]
        expected = record["expected_output"]
        record_id = record.get("id", str(uuid.uuid4()))

        t_start = time.monotonic()

        regex_resp = regex_client.predict(query)
        nlp_resp = nlp_client.predict(query)
        os_resp = opensearch_client.search(query)

        latency_ms = round((time.monotonic() - t_start) * 1000, 2)

        nlp_confidence = nlp_resp.get("confidence", 0.0)
        if nlp_confidence >= _NLP_CONFIDENCE_THRESHOLD:
            predicted = nlp_resp.get("predicted_output", "")
            model_used = "nlp"
        else:
            predicted = regex_resp.get("predicted_output", "")
            model_used = "regex"

        hits = os_resp.get("hits", [])

        rec_metrics = {
            "accuracy": exact_match(predicted, expected),
            "f1": token_f1(predicted, expected),
            "latency_ms": latency_ms,
            "mrr": reciprocal_rank(hits, expected),
            "ndcg": ndcg(hits, expected),
            "precision": token_precision(predicted, expected),
            "recall": token_recall(predicted, expected),
            "predicted_output": predicted,
        }
        per_record.append(rec_metrics)

        meta = {
            "dataset": Path(dataset_path).name,
            "model": model_used,
            "record_id": record_id,
        }
        if metadata_overrides:
            meta.update(metadata_overrides)

        results.append(
            {
                "schema_version": "1.0",
                "evaluation_id": f"eval_{record_id}",
                "input_query": query,
                "expected_output": expected,
                "predicted_output": predicted,
                "metrics": {
                    "accuracy": rec_metrics["accuracy"],
                    "f1": rec_metrics["f1"],
                    "latency_ms": rec_metrics["latency_ms"],
                    "mrr": rec_metrics["mrr"],
                    "ndcg": rec_metrics["ndcg"],
                    "precision": rec_metrics["precision"],
                    "recall": rec_metrics["recall"],
                },
                "metadata": meta,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        )

    write_results(results, output_path)
    return compute_aggregate_metrics(per_record)
