from collections.abc import Callable

from app.models.user import User
from app.repositories.user_repository import UserRepository
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session


def test_auth_me_requires_token_401(client: TestClient) -> None:
    assert client.get("/api/auth/me").status_code == 401


def test_auth_me_rejects_malformed_token_401(client: TestClient) -> None:
    resp = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer not-a-jwt"},
    )
    assert resp.status_code == 401


def test_auth_me_rejects_expired_token_401(
    client: TestClient,
    make_auth_headers: Callable[..., dict[str, str]],
) -> None:
    headers = make_auth_headers(exp_delta_seconds=-60)
    assert client.get("/api/auth/me", headers=headers).status_code == 401


def test_auth_me_rejects_wrong_issuer_401(
    client: TestClient,
    make_auth_headers: Callable[..., dict[str, str]],
) -> None:
    headers = make_auth_headers(issuer="http://evil.local/realms/other")
    assert client.get("/api/auth/me", headers=headers).status_code == 401


def test_auth_me_rejects_wrong_audience_401(
    client: TestClient,
    make_auth_headers: Callable[..., dict[str, str]],
) -> None:
    headers = make_auth_headers(audience="wrong-api")
    assert client.get("/api/auth/me", headers=headers).status_code == 401


def test_auth_me_rejects_wrong_signature_401(
    client: TestClient,
    make_auth_headers: Callable[..., dict[str, str]],
) -> None:
    other_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    headers = make_auth_headers(signing_key=other_key)
    assert client.get("/api/auth/me", headers=headers).status_code == 401


def test_auth_me_rejects_missing_app_role_403(
    client: TestClient,
    make_auth_headers: Callable[..., dict[str, str]],
) -> None:
    headers = make_auth_headers(roles=["offline_access", "uma_authorization"])
    assert client.get("/api/auth/me", headers=headers).status_code == 403


def test_auth_me_auto_creates_user_and_picks_highest_role(
    client: TestClient,
    db_session: Session,
    make_auth_headers: Callable[..., dict[str, str]],
) -> None:
    headers = make_auth_headers(
        sub="kc-multi-1",
        email="multi@demo.kz",
        name="Multi Role",
        roles=["student", "teacher", "admin"],
    )
    resp = client.get("/api/auth/me", headers=headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["keycloak_id"] == "kc-multi-1"
    assert body["email"] == "multi@demo.kz"
    assert body["role"] == "admin"

    db_user = UserRepository().get_by_keycloak_id(db_session, "kc-multi-1")
    assert db_user is not None
    assert db_user.role == "admin"


def test_auth_me_links_legacy_user_by_email(
    client: TestClient,
    db_session: Session,
    make_auth_headers: Callable[..., dict[str, str]],
) -> None:
    legacy = UserRepository().create(
        db_session,
        User(
            keycloak_id="legacy-old-sub",
            email="legacy@demo.kz",
            full_name="Old Name",
            role="student",
        ),
    )
    headers = make_auth_headers(
        sub="kc-new-sub",
        email="legacy@demo.kz",
        name="Updated Name",
        roles=["teacher"],
    )
    resp = client.get("/api/auth/me", headers=headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["id"] == legacy.id
    assert body["keycloak_id"] == "kc-new-sub"
    assert body["role"] == "teacher"
