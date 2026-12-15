import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = BASE_DIR / "config.json"


def load_config() -> dict:
    with CONFIG_PATH.open("r", encoding="utf-8-sig") as file:
        config = json.load(file)

    if not isinstance(config, dict) or not isinstance(config.get("database"), dict):
        raise ValueError("В config.json отсутствует раздел database.")

    database = config["database"]
    for key in ("host", "dbname", "user", "password"):
        value = database.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Проверьте параметр {key} в config.json.")

    port = database.get("port")
    if isinstance(port, str) and port.isdecimal():
        port = int(port)

    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("В config.json укажите порт от 1 до 65535.")

    if database["user"] == "postgres":
        raise ValueError("Для подключения укажите отдельную учётную запись приложения.")

    database["port"] = port
    return config
