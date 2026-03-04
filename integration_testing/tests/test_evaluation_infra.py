from utils.http import get, post


def test_evaluation_infra_health(evaluation_infra_url):
    resp = get(f"{evaluation_infra_url}/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "healthy"


def test_list_evaluations(evaluation_infra_url):
    resp = get(f"{evaluation_infra_url}/api/v1/evaluations")
    assert resp.status_code == 200
    assert "evaluations" in resp.json()


def test_create_evaluation(evaluation_infra_url):
    resp = post(f"{evaluation_infra_url}/api/v1/evaluations")
    assert resp.status_code == 200
    assert resp.json()["status"] == "created"