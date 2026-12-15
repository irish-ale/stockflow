from datetime import date

import psycopg


class MainRepository:
    def __init__(self, conn: psycopg.Connection) -> None:
        self.conn = conn

    def check_user(self, user_id: int, role_code: str) -> None:
        with self.conn.cursor() as cursor:
            cursor.execute("""SELECT 1 FROM public.users u
                JOIN public.roles r ON r.id = u.role_id
                WHERE u.id = %s AND r.code = %s AND u.is_active""", (user_id, role_code))

            if cursor.fetchone() is None:
                raise PermissionError("Права пользователя изменились. Войдите в систему заново.")

    def get_warehouses(self) -> list:
        with self.conn.cursor() as cursor:
            cursor.execute("SELECT id, name FROM public.warehouses ORDER BY name")
            return cursor.fetchall()

    def get_categories(self) -> list:
        with self.conn.cursor() as cursor:
            cursor.execute("SELECT id, name FROM public.categories ORDER BY name")
            return cursor.fetchall()
