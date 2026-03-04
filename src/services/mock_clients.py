import json
from pathlib import Path
from typing import Any, Dict

from .base_client import BaseNLPClient, BaseOpenSearchClient, BaseRegexClient

_FIXTURES_DIR = Path(__file__).resolve().parent.parent.parent / "configs" / "fixtures"


class MockRegexClient(BaseRegexClient):
    """Regex client backed by a local JSON fixture file.

    Fixture format::

        {
          "responses": { "<query>": { "predicted_output": "...", "latency_ms": 45 } },
          "default":   { "predicted_output": "", "latency_ms": 50 }
        }
    """

    def __init__(self, fixture_path: str = None):
        path = Path(fixture_path) if fixture_path else _FIXTURES_DIR / "regex_mock.json"
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        self._responses: Dict[str, Any] = data.get("responses", {})
        self._default: Dict[str, Any] = data.get(
            "default", {"predicted_output": "", "latency_ms": 50.0}
        )

    def predict(self, query: str) -> Dict[str, Any]:
        return self._responses.get(query, self._default)


class MockNLPClient(BaseNLPClient):
    """NLP client backed by a local JSON fixture file.

    Fixture format::

        {
          "responses": { "<query>": { "predicted_output": "...", "confidence": 0.95, "latency_ms": 110 } },
          "default":   { "predicted_output": "", "confidence": 0.0, "latency_ms": 100 }
        }
    """

    def __init__(self, fixture_path: str = None):
        path = Path(fixture_path) if fixture_path else _FIXTURES_DIR / "nlp_mock.json"
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        self._responses: Dict[str, Any] = data.get("responses", {})
        self._default: Dict[str, Any] = data.get(
            "default", {"predicted_output": "", "confidence": 0.0, "latency_ms": 100.0}
        )

    def predict(self, query: str) -> Dict[str, Any]:
        return self._responses.get(query, self._default)


class MockOpenSearchClient(BaseOpenSearchClient):
    """OpenSearch client backed by a local JSON fixture file.

    Fixture format::

        {
          "responses": { "<query>": { "hits": ["id1", "id2"], "latency_ms": 25 } },
          "default":   { "hits": [], "latency_ms": 30 }
        }
    """

    def __init__(self, fixture_path: str = None):
        path = Path(fixture_path) if fixture_path else _FIXTURES_DIR / "opensearch_mock.json"
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        self._responses: Dict[str, Any] = data.get("responses", {})
        self._default: Dict[str, Any] = data.get(
            "default", {"hits": [], "latency_ms": 30.0}
        )

    def search(self, query: str) -> Dict[str, Any]:
        return self._responses.get(query, self._default)
