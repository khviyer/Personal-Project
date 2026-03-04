import os

import pytest


@pytest.fixture
def evaluation_infra_url():
    return os.getenv("EVALUATION_INFRA_URL", "http://evaluation_infra:8001")


@pytest.fixture
def dataset_manager_url():
    return os.getenv("DATASET_MANAGER_URL", "http://dataset_manager:8002")


@pytest.fixture
def microfrontend_url():
    return os.getenv("MICROFRONTEND_URL", "http://evaluation_microfrontend:3000")