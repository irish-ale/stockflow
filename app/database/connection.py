import psycopg


def get_connection(db_config: dict) -> psycopg.Connection:
    return psycopg.connect(**db_config, connect_timeout=5)