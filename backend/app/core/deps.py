from collections.abc import Callable
from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2AuthorizationCodeBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.security import KeycloakVerifier, get_token_verifier, identity_from_claims
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.services.errors import AuthError, ForbiddenError

oauth2_scheme = OAuth2AuthorizationCodeBearer(
    authorizationUrl=f"{settings.keycloak_issuer.rstrip('/')}/protocol/openid-connect/auth",
    tokenUrl=f"{settings.keycloak_issuer.rstrip('/')}/protocol/openid-connect/token",
    auto_error=False,
)


def get_current_user(
    token: Annotated[str | None, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)],
    verifier: Annotated[KeycloakVerifier, Depends(get_token_verifier)],
) -> User:
    """Bearer JWT-токенін тексеріп, пайдаланушыны ДҚ-мен синхрондайды."""
    if not token:
        raise AuthError("Аутентификация токені берілмеген")

    claims = verifier.verify(token)
    identity, role = identity_from_claims(claims)
    return UserRepository().sync(db, identity, role)


def require_role(*roles: str) -> Callable[[User], User]:
    """Рұқсат етілген рөлдерді тексеретін FastAPI тәуелділігін қайтарады."""

    def _checker(current_user: Annotated[User, Depends(get_current_user)]) -> User:
        if current_user.role not in roles:
            raise ForbiddenError("Бұл әрекетке сіздің рөліңізге рұқсат жоқ")
        return current_user

    return _checker
