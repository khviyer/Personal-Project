import math
from typing import Any, Dict, List


def _tokenize(text: str) -> List[str]:
    return text.lower().split()


def token_precision(predicted: str, expected: str) -> float:
    """Fraction of predicted tokens that appear in expected tokens."""
    pred = set(_tokenize(predicted))
    exp = set(_tokenize(expected))
    if not pred:
        return 0.0
    return len(pred & exp) / len(pred)


def token_recall(predicted: str, expected: str) -> float:
    """Fraction of expected tokens that appear in predicted tokens."""
    pred = set(_tokenize(predicted))
    exp = set(_tokenize(expected))
    if not exp:
        return 0.0
    return len(pred & exp) / len(exp)


def token_f1(predicted: str, expected: str) -> float:
    """Harmonic mean of token precision and recall."""
    p = token_precision(predicted, expected)
    r = token_recall(predicted, expected)
    if p + r == 0:
        return 0.0
    return 2 * p * r / (p + r)


def exact_match(predicted: str, expected: str) -> float:
    """1.0 if stripped strings are equal, else 0.0."""
    return 1.0 if predicted.strip() == expected.strip() else 0.0


def reciprocal_rank(hits: List[str], expected: str) -> float:
    """1/rank of first hit matching expected; 0.0 if not found."""
    for i, hit in enumerate(hits, 1):
        if hit == expected:
            return 1.0 / i
    return 0.0


def ndcg(hits: List[str], expected: str, k: int = 5) -> float:
    """Binary relevance nDCG@k. Relevant = hit matches expected."""
    dcg = 0.0
    for i, hit in enumerate(hits[:k], 1):
        if hit == expected:
            dcg += 1.0 / math.log2(i + 1)
    idcg = 1.0 / math.log2(2)  # ideal: relevant doc at rank 1
    return dcg / idcg if idcg > 0 else 0.0


def percentile(values: List[float], p: float) -> float:
    """p-th percentile using linear interpolation."""
    if not values:
        return 0.0
    sv = sorted(values)
    idx = (p / 100.0) * (len(sv) - 1)
    lo = int(idx)
    hi = min(lo + 1, len(sv) - 1)
    return sv[lo] + (idx - lo) * (sv[hi] - sv[lo])


def compute_aggregate_metrics(records: List[Dict[str, Any]]) -> Dict[str, float]:
    """Compute aggregate metrics from per-record metric dicts.

    Each record must contain: accuracy, precision, recall, f1, mrr, ndcg,
    latency_ms, predicted_output.
    """
    if not records:
        return {}

    n = len(records)
    latencies = [r["latency_ms"] for r in records]
    coverage = sum(1.0 for r in records if r.get("predicted_output", "")) / n

    return {
        "accuracy": sum(r["accuracy"] for r in records) / n,
        "coverage": coverage,
        "f1": sum(r["f1"] for r in records) / n,
        "latency_p95_ms": percentile(latencies, 95),
        "mrr": sum(r["mrr"] for r in records) / n,
        "ndcg": sum(r["ndcg"] for r in records) / n,
        "precision": sum(r["precision"] for r in records) / n,
        "recall": sum(r["recall"] for r in records) / n,
    }
