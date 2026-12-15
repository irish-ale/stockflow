import psycopg

from app.config import DB_CONFIG

def get_connection() -> psycopg.Connection:
    return psycopg.connect(**DB_CONFIG)