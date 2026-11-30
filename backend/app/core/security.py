from dataclasses import dataclass
from functools import lru_cache
from typing import Any

import jwt
from jwt import PyJWKClient
from jwt.exceptions import InvalidTokenError, PyJWKClientConnectionError, PyJWKClientError

from app.core.config import settings
from app.services.errors import AuthError, ForbiddenError, ServiceUnavailableError

ROLE_PRIORITY = ("admin", "teacher", "student")


@dataclass(frozen=True)
class TokenIdentity:
    """Keycloak JWT-токенінен алынған пайдаланушы сәйкестендіргіші."""

    sub: str
    email: str
    full_name: str
    roles: tuple[str, ...]


class KeycloakVerifier:
    """Keycloak JWKS арқылы RS256 JWT-токендерін тексереді."""

    def __init__(self, issuer: str, audience: str, jwks_url: str) -> None:
        self.issuer = issuer
        self.audience = audience
        self.jwks_client = PyJWKClient(
            jwks_url,
            cache_jwk_set=True,
            lifespan=300,
        )

    def verify(self, token: str) -> dict[str, Any]:
        try:
            signing_key = self.jwks_client.get_signing_key_from_jwt(token)
        except PyJWKClientConnectionError as exc:
            raise ServiceUnavailableError("Keycloak JWKS қолжетімсіз") from exc
        except PyJWKClientError as exc:
            raise AuthError("Токен кілті табылмады немесе жарамсыз") from exc

        try:
            claims: dict[str, Any] = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256"],
                issuer=self.issuer,
                audience=self.audience,
                options={"require": ["exp", "iat", "iss", "sub", "aud"]},
            )
        except InvalidTokenError as exc:
            raise AuthError("Токен жарамсыз немесе мерзімі өткен") from exc

        return claims


def identity_from_claims(claims: dict[str, Any]) -> tuple[TokenIdentity, str]:
    """JWT claims ішінен пайдаланушы деректері мен басым рөлді шығарады."""
    sub = claims.get("sub")
    if not isinstance(sub, str) or not sub:
        raise AuthError("Токенде sub өрісі жоқ")

    email = claims.get("email") or claims.get("preferred_username")
    if not isinstance(email, str) or not email:
        raise AuthError("Токенде email өрісі жоқ")

    full_name = claims.get("name") or email
    realm_access = claims.get("realm_access") or {}
    raw_roles = realm_access.get("roles") or []
    roles = tuple(str(r) for r in raw_roles if isinstance(r, str))

    selected_role: str | None = None
    for candidate in ROLE_PRIORITY:
        if candidate in roles:
            selected_role = candidate
            break

    if selected_role is None:
        raise ForbiddenError("Пайдаланушыда қолданба рөлі жоқ")

    return (
        TokenIdentity(
            sub=sub,
            email=email,
            full_name=str(full_name),
            roles=roles,
        ),
        selected_role,
    )


@lru_cache
def get_token_verifier() -> KeycloakVerifier:
    """Кэштелген KeycloakVerifier данасын қайтарады."""
    return KeycloakVerifier(
        issuer=settings.keycloak_issuer,
        audience=settings.keycloak_audience,
        jwks_url=settings.jwks_url,
    )
