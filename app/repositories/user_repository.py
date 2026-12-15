import psycopg
from psycopg.rows import class_row

from app.models.user import User


class UserRepository:
    def __init__(self, conn: psycopg.Connection) -> None:
        self.conn = conn

    def get_by_login(self, login: str) -> User | None:
        with self.conn.cursor(row_factory=class_row(User)) as cursor:
            cursor.execute("""SELECT u.id, u.login, u.password_hash, u.full_name, u.is_active,
                r.code AS role_code, r.name AS role_name
                FROM public.users u JOIN public.roles r ON r.id = u.role_id
                WHERE u.login = %s""", (login,))

            return cursor.fetchone()
