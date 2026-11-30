from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

import main


@pytest.fixture
def test_engine(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")
    main.Base.metadata.drop_all(engine)
    main.Base.metadata.create_all(engine)
    yield engine
    main.Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def client(test_engine, monkeypatch):
    monkeypatch.setattr(main, "db_engine", test_engine)
    main.create_superadmin()
    return TestClient(main.app)


@pytest.fixture
def auth_headers(client):
    response = client.post("/login", json={"username": "superadmin", "password": "admin"})
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_login_success(client):
    response = client.post("/login", json={"username": "superadmin", "password": "admin"})

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"

    payload = jwt.decode(body["access_token"], main.SECRET_KEY, algorithms=[main.ALGORITHM])
    assert payload["sub"] == "superadmin"
    assert payload["exp"] - payload["iat"] == 3600


@pytest.mark.parametrize(
    ("username", "password"),
    [
        ("superadmin", "wrong_password"),
        ("nonexistent", "admin"),
    ],
)
def test_login_invalid_credentials(client, username, password):
    response = client.post("/login", json={"username": username, "password": password})

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid credentials"}


def test_create_user_authorized(client, auth_headers):
    response = client.post(
        "/users",
        json={"username": "alice", "password": "secret"},
        headers=auth_headers,
    )

    assert response.status_code == 201
    body = response.json()
    assert body["username"] == "alice"
    assert isinstance(body["id"], int)
    assert "password" not in body

    login_response = client.post("/login", json={"username": "alice", "password": "secret"})
    assert login_response.status_code == 200


def test_create_user_duplicate_username(client, auth_headers):
    response = client.post(
        "/users",
        json={"username": "superadmin", "password": "other"},
        headers=auth_headers,
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Username already taken"}


def test_create_user_without_token(client):
    response = client.post("/users", json={"username": "alice", "password": "secret"})

    assert response.status_code == 401


def test_create_user_invalid_token(client):
    response = client.post(
        "/users",
        json={"username": "alice", "password": "secret"},
        headers={"Authorization": "Bearer invalid.jwt.token"},
    )

    assert response.status_code == 401


def test_user_details_authorized(client, auth_headers):
    response = client.get("/user_details", headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["sub"] == "superadmin"
    assert "iat" in body
    assert "exp" in body


def test_user_details_without_token(client):
    response = client.get("/user_details")

    assert response.status_code == 401


def test_user_details_expired_token(client):
    expired_token = jwt.encode(
        {"sub": "superadmin", "exp": datetime.now(timezone.utc) - timedelta(minutes=5)},
        main.SECRET_KEY,
        algorithm=main.ALGORITHM,
    )
    response = client.get(
        "/user_details",
        headers={"Authorization": f"Bearer {expired_token}"},
    )

    assert response.status_code == 401
