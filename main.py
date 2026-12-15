import psycopg
from app.config import load_config
from app.database.connection import get_connection

def main() -> None:
    try:
        with get_connection(load_config()["database"]) as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT current_database(), current_user")
                result = cursor.fetchone()

                if result is None:
                    print("Проблема с БД. Запрос ничего не вернул")
                    return

                db, user = result

                print("Подлючение установлено")
                print(f"База данных: {db}")
                print(f"Пользователь: {user}")
    except psycopg.Error as e:
        print(f"Ошибка подключения к БД: {e}")

if __name__ == "__main__":
    main()