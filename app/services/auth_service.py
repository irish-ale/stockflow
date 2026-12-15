from app.database.connection import get_connection
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.utils.security import verify_password


class AuthService:
    def __init__(self, db_config: dict) -> None:
        self.db_config = db_config.copy()

    def login(self, login: str, password: str) -> User:
        if not login.strip() or not password:
            raise ValueError("Введите логин и пароль")

        if len(password.encode("utf-8")) > 72:
            raise ValueError("Пароль не должен превышать 72 байта")

        with get_connection(self.db_config) as conn:
            repository = UserRepository(conn)
            user = repository.get_by_login(login.strip())

        if user is None or not verify_password(password, user.password_hash):
            raise ValueError("Неверный логин или пароль")

        if not user.is_active:
            raise ValueError("Учётная запись отключена. Обратитесь к администратору.")

        return user
