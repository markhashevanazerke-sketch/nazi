from collections.abc import Callable, Generator
from datetime import UTC, datetime, timedelta
from typing import Any

import app.models  # noqa: F401
import jwt
import pytest
from app.core.config import settings
from app.core.database import Base, get_db
from app.core.security import get_token_verifier
from app.main import app
from app.services.errors import AuthError
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey
from fastapi.testclient import TestClient
from jwt.exceptions import InvalidTokenError
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

TEST_DATABASE_URL = "sqlite+pysqlite:///:memory:"


class FakeKeycloakVerifier:
    """Тесттерге арналған RSA ашық кілтімен RS256 тексеруші."""

    def __init__(self, public_key: Any, issuer: str, audience: str) -> None:
        self.public_key = public_key
        self.issuer = issuer
        self.audience = audience

    def verify(self, token: str) -> dict[str, Any]:
        try:
            return jwt.decode(
                token,
                self.public_key,
                algorithms=["RS256"],
                issuer=self.issuer,
                audience=self.audience,
                options={"require": ["exp", "iat", "iss", "sub", "aud"]},
            )
        except InvalidTokenError as exc:
            raise AuthError("Токен жарамсыз немесе мерзімі өткен") from exc


@pytest.fixture(scope="session")
def rsa_keys() -> tuple[RSAPrivateKey, Any]:
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return private_key, private_key.public_key()


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def client(
    db_session: Session,
    rsa_keys: tuple[RSAPrivateKey, Any],
) -> Generator[TestClient, None, None]:
    _, public_key = rsa_keys
    verifier = FakeKeycloakVerifier(
        public_key=public_key,
        issuer=settings.keycloak_issuer,
        audience=settings.keycloak_audience,
    )

    def _override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    app.dependency_overrides[get_token_verifier] = lambda: verifier
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def make_auth_headers(
    rsa_keys: tuple[RSAPrivateKey, Any],
) -> Callable[..., dict[str, str]]:
    private_key, _ = rsa_keys

    def _make(
        *,
        sub: str = "kc-user-1",
        email: str = "student@demo.kz",
        name: str = "Demo User",
        roles: list[str] | None = None,
        exp_delta_seconds: int = 300,
        issuer: str | None = None,
        audience: str | None = None,
        signing_key: RSAPrivateKey | None = None,
    ) -> dict[str, str]:
        now = datetime.now(UTC)
        payload = {
            "sub": sub,
            "email": email,
            "name": name,
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(seconds=exp_delta_seconds)).timestamp()),
            "iss": issuer or settings.keycloak_issuer,
            "aud": audience or settings.keycloak_audience,
            "realm_access": {"roles": ["student"] if roles is None else roles},
        }
        token = jwt.encode(payload, signing_key or private_key, algorithm="RS256")
        return {"Authorization": f"Bearer {token}"}

    return _make
