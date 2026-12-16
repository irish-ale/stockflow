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
