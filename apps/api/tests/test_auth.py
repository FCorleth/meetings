import uuid
from datetime import timedelta

import jwt
import pytest
from fastapi.testclient import TestClient

from app.core.security import create_access_token, get_jwt_algorithm, get_jwt_secret_key


def test_register_creates_user_without_exposing_password_hash(
    client: TestClient,
) -> None:
    response = client.post(
        "/auth/register",
        json={
            "username": "Fabio",
            "email": "Fabio@Example.com",
            "password": "strongpassword123",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["username"] == "Fabio"
    assert body["email"] == "fabio@example.com"
    assert "id" in body
    assert "created_at" in body
    assert "password_hash" not in body


def test_register_rejects_duplicate_email(client: TestClient) -> None:
    payload = {
        "username": "Fabio",
        "email": "fabio@example.com",
        "password": "strongpassword123",
    }
    first_response = client.post("/auth/register", json=payload)
    assert first_response.status_code == 201

    duplicate_response = client.post(
        "/auth/register",
        json={**payload, "email": "FABIO@EXAMPLE.COM"},
    )
    assert duplicate_response.status_code == 409


def test_login_with_valid_credentials_returns_jwt(client: TestClient) -> None:
    client.post(
        "/auth/register",
        json={
            "username": "Fabio",
            "email": "fabio@example.com",
            "password": "strongpassword123",
        },
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "fabio@example.com",
            "password": "strongpassword123",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str)
    assert len(body["access_token"]) > 0


def test_login_with_wrong_password_returns_401(client: TestClient) -> None:
    client.post(
        "/auth/register",
        json={
            "username": "Fabio",
            "email": "fabio@example.com",
            "password": "strongpassword123",
        },
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "fabio@example.com",
            "password": "wrongpassword",
        },
    )

    assert response.status_code == 401


def test_login_with_unknown_email_returns_401(client: TestClient) -> None:
    response = client.post(
        "/auth/login",
        json={
            "email": "missing@example.com",
            "password": "strongpassword123",
        },
    )

    assert response.status_code == 401


def test_me_with_valid_token_returns_current_user(client: TestClient) -> None:
    register_response = client.post(
        "/auth/register",
        json={
            "username": "Fabio",
            "email": "fabio@example.com",
            "password": "strongpassword123",
        },
    )
    created_user = register_response.json()

    login_response = client.post(
        "/auth/login",
        json={
            "email": "fabio@example.com",
            "password": "strongpassword123",
        },
    )
    token = login_response.json()["access_token"]

    me_response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert me_response.status_code == 200
    body = me_response.json()
    assert body["id"] == created_user["id"]
    assert body["username"] == "Fabio"
    assert body["email"] == "fabio@example.com"
    assert "password_hash" not in body


def test_me_without_token_returns_401(client: TestClient) -> None:
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_me_with_invalid_token_returns_401(client: TestClient) -> None:
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid.jwt.token"},
    )
    assert response.status_code == 401


def test_me_with_expired_token_returns_401(client: TestClient) -> None:
    register_response = client.post(
        "/auth/register",
        json={
            "username": "Fabio",
            "email": "fabio@example.com",
            "password": "strongpassword123",
        },
    )
    user_id = register_response.json()["id"]
    expired_token = create_access_token(
        subject=user_id,
        expires_delta=timedelta(minutes=-1),
    )

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {expired_token}"},
    )
    assert response.status_code == 401


def test_register_rejects_blank_or_too_short_trimmed_username(
    client: TestClient,
) -> None:
    for invalid_username in ("   ", " a "):
        response = client.post(
            "/auth/register",
            json={
                "username": invalid_username,
                "email": "fabio@example.com",
                "password": "strongpassword123",
            },
        )
        assert response.status_code == 422


def test_login_uses_jwt_access_token_expire_minutes_env(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "45")
    client.post(
        "/auth/register",
        json={
            "username": "Fabio",
            "email": "fabio@example.com",
            "password": "strongpassword123",
        },
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "fabio@example.com",
            "password": "strongpassword123",
        },
    )

    assert response.status_code == 200
    token = response.json()["access_token"]
    payload = jwt.decode(
        token,
        get_jwt_secret_key(),
        algorithms=[get_jwt_algorithm()],
    )
    assert payload["exp"] - payload["iat"] == 45 * 60


def test_me_with_nonexistent_user_token_returns_401(client: TestClient) -> None:
    token = create_access_token(subject=str(uuid.uuid4()))

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 401


def test_me_with_non_uuid_subject_token_returns_401(client: TestClient) -> None:
    token = create_access_token(subject="not-a-valid-uuid")

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 401
