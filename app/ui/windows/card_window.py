import psycopg
from PySide6.QtWidgets import QDialog, QMessageBox, QComboBox, QLineEdit, QDoubleSpinBox, QCheckBox

from app.services.operations import FIELDS, LOOKUPS
from app.ui.generated.ui_card_window import Ui_CardWindow
from app.ui.sections import TITLES


LABELS = {
    "login": "Логин", "full_name": "ФИО", "role_id": "Роль", "is_active": "Активен",
    "password": "Пароль", "name": "Наименование", "address": "Адрес", "responsible_id": "Кладовщик",
    "short_name": "Сокращение", "parent_id": "Родительская категория", "article": "Артикул",
    "category_id": "Категория", "unit_id": "Единица измерения", "barcode": "Штрихкод",
    "purchase_price": "Закупочная цена", "wholesale_price": "Оптовая цена", "vat_rate": "НДС, %",
    "min_stock": "Минимальный остаток", "is_archived": "В архиве", "inn": "ИНН", "kpp": "КПП",
    "phone": "Телефон", "email": "Электронная почта"
}


def show_error(parent, error):
    if isinstance(error, psycopg.errors.InsufficientPrivilege):
        message = "Недостаточно прав PostgreSQL. Проверьте разрешения приложения."
    elif isinstance(error, psycopg.errors.UniqueViolation):
        message = "Запись с таким уникальным значением уже существует."
    elif isinstance(error, psycopg.errors.StringDataRightTruncation):
        message = "Превышена допустимая длина поля."
    elif isinstance(error, psycopg.OperationalError):
        message = "Соединение прервано. Проверьте сервер и обновите данные."
    elif isinstance(error, psycopg.Error):
        message = "Проверьте обязательные поля, числовые значения и связанные записи."
    else:
        message = str(error)

    QMessageBox.warning(parent, "Ошибка", message)


def combo_box(rows, value=None):
    combo = QComboBox()
    combo.addItem("Не выбрано", None)
    for row in rows:
        combo.addItem(row["name"], row["id"])
    if value is not None:
        combo.setCurrentIndex(combo.findData(value))
    return combo
