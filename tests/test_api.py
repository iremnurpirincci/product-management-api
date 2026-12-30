from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app import auth as auth_module

NEW = {"id": 6, "name": "Mouse", "price": 450.0}


def bearer(payload, secret=auth_module.JWT_SECRET):
    return {"Authorization": "Bearer " + jwt.encode(payload, secret, algorithm="HS256")}


def in_minutes(n):
    return datetime.now(timezone.utc) + timedelta(minutes=n)


@pytest.mark.parametrize("user,password", [("test-user", "yanlis"), ("baska", "test-password")])
def test_wrong_credentials_are_rejected(client, user, password):
    assert client.post("/token", data={"username": user, "password": password}).status_code == 401


@pytest.mark.parametrize("method,path", [
    ("GET", "/products"), ("POST", "/products"), ("PUT", "/products/1"),
    ("DELETE", "/products/1"), ("GET", "/cache-test"),
])
def test_endpoints_require_a_valid_token(client, method, path):
    assert client.request(method, path, json=NEW).status_code == 401
    fake = {"Authorization": "Bearer test-user123"}
    assert client.request(method, path, json=NEW, headers=fake).status_code == 401


def test_expired_wrongly_signed_and_incomplete_tokens_are_rejected(client):
    for headers in (
        bearer({"sub": "test-user", "exp": in_minutes(-1)}),
        bearer({"sub": "test-user", "exp": in_minutes(5)}, secret="x" * 32),
        bearer({"sub": "test-user"}),
    ):
        assert client.get("/products", headers=headers).status_code == 401


def test_crud(client, auth):
    assert len(client.get("/products", headers=auth).json()) == 5
    assert client.post("/products", json=NEW, headers=auth).status_code == 201
    changed = {**NEW, "price": 500.0}
    assert client.put("/products/6", json=changed, headers=auth).json()["new_data"] == changed
    assert client.delete("/products/6", headers=auth).status_code == 200
    assert client.delete("/products/6", headers=auth).status_code == 404


def test_cache_endpoint_reports_missing_redis(client, auth):
    assert "hata" in client.get("/cache-test", headers=auth).json()


def test_root_is_public(client):
    assert client.get("/").status_code == 200
