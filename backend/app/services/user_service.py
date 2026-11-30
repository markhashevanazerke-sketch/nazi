from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserRead
from app.services.errors import BadRequestError, NotFoundError


class UserService:
    """Пайдаланушыларды басқару бизнес-логикасы (тек admin)."""

    def __init__(self, db: Session, repo: UserRepository | None = None) -> None:
        self.db = db
        self.repo = repo or UserRepository()

    def _get(self, user_id: int) -> User:
        user = self.repo.get(self.db, user_id)
        if user is None:
            raise NotFoundError(f"Пайдаланушы табылмады: id={user_id}")
        return user

    def list_users(self, *, skip: int = 0, limit: int = 100) -> list[UserRead]:
        users = self.repo.list(self.db, skip=skip, limit=limit)
        return [UserRead.model_validate(u) for u in users]

    def get_user(self, user_id: int) -> UserRead:
        return UserRead.model_validate(self._get(user_id))

    def delete_user(self, user_id: int, actor: User) -> None:
        user = self._get(user_id)
        if user.id == actor.id:
            raise BadRequestError("Өзіңізді өшіруге болмайды")
        self.repo.delete(self.db, user)
