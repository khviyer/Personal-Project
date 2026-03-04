import json
from pathlib import Path
from typing import List

from .models import ResultModel, REQUIRED_FIELDS, SUPPORTED_SCHEMA_VERSIONS


def validate_schema(result: dict) -> None:
    """Raise ValueError if result is missing required fields or has an unsupported schema_version.

    This is called before constructing a ResultModel so errors are reported
    with clear field-level messages rather than generic TypeError.
    """
    missing = [f for f in REQUIRED_FIELDS if f not in result]
    if missing:
        raise ValueError(f"Missing required fields: {missing}")

    version = result.get("schema_version")
    if version not in SUPPORTED_SCHEMA_VERSIONS:
        raise ValueError(
            f"Unsupported schema_version {version!r}. "
            f"Supported versions: {sorted(SUPPORTED_SCHEMA_VERSIONS)}"
        )


def read_results(file_path: str) -> List[ResultModel]:
    """Read and validate a JSONL results file.

    Returns a list of ResultModel instances (one per non-empty line).
    Raises ValueError on malformed JSON or schema violations.
    """
    results = []
    path = Path(file_path)
    with path.open("r", encoding="utf-8") as fh:
        for line_no, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON on line {line_no} of {file_path}: {exc}"
                ) from exc
            validate_schema(record)
            results.append(ResultModel(**record))
    return results
