from dataclasses import dataclass
from typing import Any, Dict

SUPPORTED_SCHEMA_VERSIONS = {"1.0"}

REQUIRED_FIELDS = [
    "schema_version",
    "evaluation_id",
    "input_query",
    "expected_output",
    "predicted_output",
    "metrics",
    "metadata",
    "timestamp",
]


@dataclass
class ResultModel:
    schema_version: str
    evaluation_id: str
    input_query: str
    expected_output: str
    predicted_output: str
    metrics: Dict[str, Any]
    metadata: Dict[str, Any]
    timestamp: str

    def to_dict(self) -> dict:
        return {
            "schema_version": self.schema_version,
            "evaluation_id": self.evaluation_id,
            "input_query": self.input_query,
            "expected_output": self.expected_output,
            "predicted_output": self.predicted_output,
            "metrics": self.metrics,
            "metadata": self.metadata,
            "timestamp": self.timestamp,
        }
