import os
import time
from typing import Any, Dict

import httpx

from .base_client import BaseNLPClient, BaseOpenSearchClient, BaseRegexClient


def _auth_headers() -> Dict[str, str]:
    token = os.environ.get("SERVICE_AUTH_TOKEN", "")
    return {"Authorization": f"Bearer {token}"} if token else {}


class RealRegexClient(BaseRegexClient):
    """Regex client that calls the live regex prediction service."""

    def __init__(self, base_url: str = None):
        self.base_url = (base_url or os.environ["REGEX_SERVICE_URL"]).rstrip("/")

    def predict(self, query: str) -> Dict[str, Any]:
        t = time.monotonic()
        resp = httpx.post(
            f"{self.base_url}/predict",
            json={"query": query},
            headers=_auth_headers(),
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        data.setdefault("latency_ms", round((time.monotonic() - t) * 1000, 2))
        return data


class RealNLPClient(BaseNLPClient):
    """NLP client that calls the live NLP prediction service."""

    def __init__(self, base_url: str = None):
        self.base_url = (base_url or os.environ["NLP_SERVICE_URL"]).rstrip("/")

    def predict(self, query: str) -> Dict[str, Any]:
        t = time.monotonic()
        resp = httpx.post(
            f"{self.base_url}/predict",
            json={"query": query},
            headers=_auth_headers(),
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        data.setdefault("latency_ms", round((time.monotonic() - t) * 1000, 2))
        return data


class RealOpenSearchClient(BaseOpenSearchClient):
    """OpenSearch client that calls a live OpenSearch instance."""

    def __init__(self, base_url: str = None):
        self.base_url = (base_url or os.environ["OPENSEARCH_URL"]).rstrip("/")

    def search(self, query: str) -> Dict[str, Any]:
        t = time.monotonic()
        resp = httpx.post(
            f"{self.base_url}/_search",
            json={"query": {"match": {"text": query}}, "size": 10},
            headers=_auth_headers(),
            timeout=10,
        )
        resp.raise_for_status()
        raw = resp.json()
        hits = [
            h["_source"].get("id", h["_id"])
            for h in raw.get("hits", {}).get("hits", [])
        ]
        return {"hits": hits, "latency_ms": round((time.monotonic() - t) * 1000, 2)}
