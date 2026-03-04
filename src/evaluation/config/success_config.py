from pathlib import Path

import yaml

_REQUIRED_TOP_KEYS = {"metrics"}
_REQUIRED_METRIC_KEYS = {"f1_min", "latency_p95_ms_max", "accuracy_min", "coverage_min"}


def load_success_criteria(path: str) -> dict:
    """Load and validate a success criteria YAML file.

    Expected structure::

        schema_version: 1
        metrics:
          f1_min: 0.75
          latency_p95_ms_max: 500
          accuracy_min: 0.80
          coverage_min: 0.85

    Raises ValueError if required keys are absent.
    Returns the full parsed dict.
    """
    p = Path(path)
    with p.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)

    if not data:
        raise ValueError(f"success_criteria file is empty: {path}")

    missing_top = _REQUIRED_TOP_KEYS - set(data)
    if missing_top:
        raise ValueError(
            f"success_criteria YAML is missing top-level keys: {missing_top}"
        )

    missing_metrics = _REQUIRED_METRIC_KEYS - set(data.get("metrics") or {})
    if missing_metrics:
        raise ValueError(
            f"success_criteria.metrics is missing keys: {missing_metrics}"
        )

    return data
