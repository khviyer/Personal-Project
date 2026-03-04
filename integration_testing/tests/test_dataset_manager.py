from utils.http import get, post


def test_dataset_manager_health(dataset_manager_url):
    resp = get(f"{dataset_manager_url}/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "healthy"


def test_list_datasets(dataset_manager_url):
    resp = get(f"{dataset_manager_url}/api/v1/datasets")
    assert resp.status_code == 200
    assert "datasets" in resp.json()


def test_create_dataset(dataset_manager_url):
    resp = post(f"{dataset_manager_url}/api/v1/datasets")
    assert resp.status_code == 200
    assert resp.json()["status"] == "created"