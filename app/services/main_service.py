from datetime import date

from app.database.connection import get_connection
from app.models.user import User
from app.repositories.main_repository import MainRepository


DOCUMENTS = ("purchase_order", "receipt", "order", "shipment", "transfer", "write_off", "inventory", "surplus")

REPORTS = ("balance", "turnover", "sales", "reorder")

SECTIONS = {
    "admin": ("users", "warehouses", "units", "products", "categories", "suppliers",
              "customers", "stock", "audit_log", *DOCUMENTS, *REPORTS),
    "director": ("stock", *REPORTS, *DOCUMENTS),
    "purchase_manager": ("products", "categories", "suppliers", "purchase_order", "receipt"),
    "sales_manager": ("customers", "order", "shipment"),
    "warehouse_keeper": ("stock", "receipt", "shipment", "transfer", "write_off", "inventory")
}


class MainService:
    def __init__(self, db_config: dict, user: User) -> None:
        self.db_config = db_config.copy()
        self.user = user
        self.sections = SECTIONS.get(user.role_code, ())

    def check_access(self, section: str) -> None:
        if not self.user.is_active or section not in self.sections:
            raise PermissionError("У вас нет прав на просмотр этого раздела.")

    def check_session(self, section: str) -> None:
        self.check_access(section)
        with get_connection(self.db_config) as conn:
            repository = MainRepository(conn)
            repository.check_user(self.user.id, self.user.role_code)

    def get_invoice(self, section: str, number: str) -> list:
        self.check_access(section)
        if section not in ("receipt", "shipment"):
            raise PermissionError("Для печати выберите накладную.")

        with get_connection(self.db_config) as conn:
            repository = MainRepository(conn)
            repository.check_user(self.user.id, self.user.role_code)
            return repository.get_invoice(section, number)

    def get_filters(self, section: str) -> tuple:
        self.check_access(section)
        if section not in ("stock", *REPORTS):
            raise PermissionError("Фильтры склада недоступны для этого раздела.")

        with get_connection(self.db_config) as conn:
            repository = MainRepository(conn)
            repository.check_user(self.user.id, self.user.role_code)
            return repository.get_warehouses(), repository.get_categories()
