import copy
import os

os.environ["APP_USERNAME"] = "test-user"
os.environ["APP_PASSWORD"] = "test-password"
os.environ["JWT_SECRET"] = "test-secret-only-for-automated-tests"

import pytest
from fastapi.testclient import TestClient

from app import main


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(main, "products_db", copy.deepcopy(main.products_db))
    monkeypatch.setattr(main, "cache", None)
    return TestClient(main.app)


@pytest.fixture
def auth(client):
    response = client.post("/token", data={"username": "test-user", "password": "test-password"})
    return {"Authorization": f"Bearer {response.json()['access_token']}"}
