import httpx

TIMEOUT = 10.0


def get(url: str) -> httpx.Response:
    """Perform a GET request with standard timeout."""
    return httpx.get(url, timeout=TIMEOUT)


def post(url: str, json: dict | None = None) -> httpx.Response:
    """Perform a POST request with standard timeout."""
    return httpx.post(url, json=json, timeout=TIMEOUT)