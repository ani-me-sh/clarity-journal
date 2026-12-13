"""End-to-end auth flow against your Atlas cluster (database 'clarity_test', see conftest.py)."""
import uuid

import pytest
from fastapi.testclient import TestClient

from app.auth.sessions import hash_jti
from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:  # runs the lifespan: connects to Mongo
        yield test_client


def login(client, email, password="test-password-1"):
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return response


def refresh(client, cookie):
    # Send the cookie explicitly so the test controls exactly which token is presented.
    client.cookies.clear()
    return client.post("/api/auth/refresh", headers={"Cookie": f"refresh_token={cookie}"})


@pytest.fixture
def email(client):
    address = f"test-{uuid.uuid4().hex[:8]}@example.com"
    body = {"email": address, "password": "test-password-1", "display_name": "Test", "timezone": "UTC"}
    assert client.post("/api/auth/register", json=body).status_code == 201
    return address


def test_jti_is_stored_hashed():
    assert hash_jti("abc") != "abc"
    assert hash_jti("abc") == hash_jti("abc")


def test_login_sets_a_locked_down_cookie(client, email):
    set_cookie = login(client, email).headers["set-cookie"].lower()
    assert "httponly" in set_cookie
    assert "samesite=strict" in set_cookie
    assert "path=/api/auth" in set_cookie


def test_refresh_rotates_and_reuse_kills_the_session(client, email):
    first = login(client, email).cookies["refresh_token"]

    response = refresh(client, first)
    assert response.status_code == 200
    second = response.cookies["refresh_token"]
    assert second != first

    # Replaying the old token = someone copied it. The whole session dies...
    assert refresh(client, first).status_code == 401
    # ...so even the newest token no longer works.
    assert refresh(client, second).status_code == 401


def test_logout_all_ends_every_session(client, email):
    laptop = login(client, email)
    phone_cookie = login(client, email).cookies["refresh_token"]

    access = laptop.json()["access_token"]
    client.cookies.clear()
    response = client.post("/api/auth/logout-all", headers={"Authorization": f"Bearer {access}"})
    assert response.status_code == 204
    assert refresh(client, phone_cookie).status_code == 401


def test_foreign_origin_is_rejected(client, email):
    cookie = login(client, email).cookies["refresh_token"]
    client.cookies.clear()
    response = client.post(
        "/api/auth/refresh",
        headers={"Cookie": f"refresh_token={cookie}", "Origin": "https://evil.example"},
    )
    assert response.status_code == 403
