import re
from contextlib import contextmanager

from psycopg import sql
from psycopg.rows import dict_row

from app.database.connection import get_connection
from app.services.main_service import MainService, DOCUMENTS
from app.utils.security import hash_password


FIELDS = {
    "users": ("login", "full_name", "role_id", "is_active", "password"),
    "warehouses": ("name", "address", "responsible_id"),
    "units": ("short_name", "full_name"),
    "categories": ("name", "parent_id"),
    "products": ("article", "name", "category_id", "unit_id", "barcode", "purchase_price",
                 "wholesale_price", "vat_rate", "min_stock", "is_archived"),
    "suppliers": ("name", "inn", "kpp", "address", "phone", "email"),
    "customers": ("name", "inn", "kpp", "address", "phone", "email")
}

EDIT = {
    "admin": (*FIELDS, *DOCUMENTS),
    "purchase_manager": ("categories", "products", "suppliers", "purchase_order", "receipt"),
    "sales_manager": ("customers", "order", "shipment"),
    "warehouse_keeper": ("transfer", "inventory", "write_off")
}

LOOKUPS = {
    "role_id": "SELECT id, name FROM roles ORDER BY name",
    "responsible_id": """SELECT u.id, u.full_name AS name FROM users u JOIN roles r ON u.role_id = r.id
                         WHERE r.code = 'warehouse_keeper' AND u.is_active ORDER BY u.full_name""",
    "category_id": "SELECT id, name FROM categories ORDER BY name",
    "parent_id": "SELECT id, name FROM categories ORDER BY name",
    "unit_id": "SELECT id, full_name AS name FROM units ORDER BY full_name",
    "warehouse": "SELECT id, name FROM warehouses ORDER BY name",
    "supplier": "SELECT id, name FROM counterparties WHERE is_supplier ORDER BY name",
    "customer": "SELECT id, name FROM counterparties WHERE is_customer ORDER BY name"
}


class Operations:
    def __init__(self, service: MainService, section: str) -> None:
        self.service = service
        self.section = section
        self.user = service.user
        self.table = section
        if section in ("customers", "suppliers"):
            self.table = "counterparties"
        elif section in DOCUMENTS:
            self.table = "documents"

    def can_edit(self) -> bool:
        return self.section in EDIT.get(self.user.role_code, ())

    def can_post(self) -> bool:
        if self.user.role_code == "admin":
            return self.section in DOCUMENTS
        if self.section in ("inventory", "write_off"):
            return self.user.role_code == "director"
        if self.section == "order":
            return self.user.role_code == "sales_manager"
        if self.section == "purchase_order":
            return self.user.role_code == "purchase_manager"
        return self.user.role_code == "warehouse_keeper" and self.section in ("receipt", "shipment", "transfer")

    @contextmanager
    def session(self, write=False):
        self.service.check_access(self.section)
        with get_connection(self.service.db_config) as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute("SET LOCAL search_path TO public")
                if write:
                    cur.execute("SELECT pg_advisory_xact_lock(778)")
                cur.execute("""SELECT u.id FROM users u JOIN roles r ON u.role_id=r.id
                    WHERE u.id=%s AND u.is_active AND r.code=%s""", (self.user.id, self.user.role_code))
                if not cur.fetchone():
                    raise PermissionError("Учетная запись или права изменились. Войдите заново.")
                yield cur

    def log(self, cur, action, key, description):
        cur.execute("""INSERT INTO audit_log(user_id, action, entity_type, entity_id, description)
            VALUES (%s,%s,%s,%s,%s)""", (self.user.id, action, self.table, key, description))

    def record(self, cur, key):
        query = sql.SQL("SELECT *, xmin::text AS version FROM {} WHERE id=%s").format(sql.Identifier(self.table))
        cur.execute(query, (key,))
        data = cur.fetchone()
        if not data:
            raise ValueError("Запись больше не существует.")
        if self.table == "documents" and data["type"] != self.section:
            raise PermissionError("Недоступный тип документа.")
        if self.section == "suppliers" and not data["is_supplier"]:
            raise PermissionError("Это не поставщик.")
        if self.section == "customers" and not data["is_customer"]:
            raise PermissionError("Это не покупатель.")
        data.pop("password_hash", None)
        return data

    def save(self, cur, data, key=None):
        table = sql.Identifier(self.table)
        columns = []
        params = []
        for name in data:
            columns.append(sql.Identifier(name))
            params.append(data[name])

        if key is None:
            values = sql.SQL(", ").join(sql.Placeholder() * len(columns))
            query = sql.SQL("INSERT INTO {} ({}) VALUES ({}) RETURNING id").format(
                table, sql.SQL(", ").join(columns), values)
        else:
            updates = []
            for column in columns:
                updates.append(sql.SQL("{}=%s").format(column))
            query = sql.SQL("UPDATE {} SET {} WHERE id=%s RETURNING id").format(table, sql.SQL(", ").join(updates))
            params.append(key)

        cur.execute(query, params)
        return cur.fetchone()["id"]

    def save_card(self, data, key=None, version=None):
        if not self.can_edit() or self.section not in FIELDS:
            raise PermissionError("Нет прав на изменение справочника.")

        values = {}
        for field in FIELDS[self.section]:
            value = data.get(field)
            if isinstance(value, str) and field != "password":
                value = value.strip() or None
            if value is None and field not in ("barcode", "parent_id", "responsible_id", "phone", "email", "address", "kpp", "password"):
                raise ValueError("Заполните обязательные поля.")
            values[field] = value

        if self.section == "warehouses" and not values["address"]:
            raise ValueError("Введите адрес склада.")

        if self.table == "counterparties":
            if not re.fullmatch(r"[0-9]{10}([0-9]{2})?", values["inn"]):
                raise ValueError("ИНН должен содержать 10 или 12 цифр.")
            if values["kpp"] and not re.fullmatch(r"[0-9]{9}", values["kpp"]):
                raise ValueError("КПП должен содержать 9 цифр.")
            if values["email"] and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", values["email"]):
                raise ValueError("Проверьте электронную почту.")
            if values["phone"] and not re.fullmatch(r"[+()0-9 -]{5,25}", values["phone"]):
                raise ValueError("Проверьте номер телефона.")
            flag = "is_supplier" if self.section == "suppliers" else "is_customer"
            values[flag] = True

        if self.section == "users":
            password = values.pop("password")
            if not key and not password:
                raise ValueError("Введите пароль.")
            if password:
                if len(password.encode("utf-8")) > 72:
                    raise ValueError("Пароль превышает 72 байта.")
                values["password_hash"] = hash_password(password)

        with self.session(True) as cur:
            if key:
                old = self.record(cur, key)
                if old["version"] != version:
                    raise ValueError("Запись уже изменена. Откройте её заново.")
                if self.section == "users" and key == self.user.id:
                    if not values["is_active"] or old["role_id"] != values["role_id"]:
                        raise ValueError("Нельзя отключить себя или поменять собственную роль.")
                if self.section == "categories":
                    parent = values["parent_id"]
                    seen = {key}
                    while parent:
                        if parent in seen:
                            raise ValueError("Циклическая вложенность категорий.")
                        seen.add(parent)
                        cur.execute("SELECT parent_id FROM categories WHERE id=%s", (parent,))
                        category = cur.fetchone()
                        if not category:
                            raise ValueError("Категория больше не существует.")
                        parent = category["parent_id"]

            result = self.save(cur, values, key)
            self.log(cur, "Изменение" if key else "Создание", result, values.get("name") or values.get("login") or values.get("full_name"))
            return result
