from abc import ABC, abstractmethod
from typing import Any, Dict, List


class BaseRegexClient(ABC):
    """Abstract interface for the regex prediction service."""

    @abstractmethod
    def predict(self, query: str) -> Dict[str, Any]:
        """Return a prediction dict.

        Expected keys:
          predicted_output (str): candidate product ID
          latency_ms (float):     service-reported latency
        """


class BaseNLPClient(ABC):
    """Abstract interface for the NLP prediction service."""

    @abstractmethod
    def predict(self, query: str) -> Dict[str, Any]:
        """Return a prediction dict.

        Expected keys:
          predicted_output (str):  candidate product ID
          confidence (float):      model confidence in [0, 1]
          latency_ms (float):      service-reported latency
        """


class BaseOpenSearchClient(ABC):
    """Abstract interface for the OpenSearch ranked retrieval service."""

    @abstractmethod
    def search(self, query: str) -> Dict[str, Any]:
        """Return a search result dict.

        Expected keys:
          hits (List[str]):   ranked list of document/product IDs
          latency_ms (float): service-reported latency
        """
