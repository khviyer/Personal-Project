from utils.http import get


def test_microfrontend_serves_html(microfrontend_url):
    resp = get(microfrontend_url)
    assert resp.status_code == 200
    assert "text/html" in resp.headers.get("content-type", "")