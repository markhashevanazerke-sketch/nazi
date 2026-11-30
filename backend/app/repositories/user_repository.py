from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import TokenIdentity
from app.models.user import User


class UserRepository:
    """Пайдаланушылар кестесімен (users) жұмыс істейтін SQLAlchemy репозиторийі."""

    def list(self, db: Session, *, skip: int = 0, limit: int = 100) -> list[User]:
        stmt = select(User).order_by(User.id).offset(skip).limit(limit)
        return list(db.scalars(stmt).all())

    def get(self, db: Session, user_id: int) -> User | None:
        return db.get(User, user_id)

    def get_by_email(self, db: Session, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        return db.scalars(stmt).first()

    def get_by_keycloak_id(self, db: Session, keycloak_id: str) -> User | None:
        stmt = select(User).where(User.keycloak_id == keycloak_id)
        return db.scalars(stmt).first()

    def create(self, db: Session, user: User) -> User:
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def save(self, db: Session, user: User) -> User:
        db.commit()
        db.refresh(user)
        return user

    def delete(self, db: Session, user: User) -> None:
        db.delete(user)
        db.commit()

    def sync(self, db: Session, identity: TokenIdentity, role: str) -> User:
        """Keycloak токенінен келген пайдаланушыны ДҚ-мен синхрондайды."""
        user = self.get_by_keycloak_id(db, identity.sub)
        if user is None:
            user = self.get_by_email(db, identity.email)
            if user is not None:
                user.keycloak_id = identity.sub

        if user is None:
            user = User(
                keycloak_id=identity.sub,
                email=identity.email,
                full_name=identity.full_name,
                role=role,
            )
            return self.create(db, user)

        changed = False
        if user.email != identity.email:
            user.email = identity.email
            changed = True
        if user.full_name != identity.full_name:
            user.full_name = identity.full_name
            changed = True
        if user.role != role:
            user.role = role
            changed = True
        return self.save(db, user) if changed else user
