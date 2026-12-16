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


class CardWindow(QDialog):
    def __init__(self, operation, key=None, parent=None):
        super().__init__(parent)
        self.ui = Ui_CardWindow()
        self.ui.setupUi(self)
        self.operation = operation
        self.key = key
        self.fields = {}
        self.confirm = QLineEdit()
        self.confirm.setEchoMode(QLineEdit.EchoMode.Password)
        section = operation.section
        self.setWindowTitle(TITLES[section] + (" - изменение" if key else " - создание"))

        with operation.session() as cur:
            data = operation.record(cur, key) if key else {}
            self.version = data.get("version")
            for field in FIELDS[section]:
                label = LABELS[field]
                value = data.get(field)
                if section == "units" and field == "full_name":
                    label = "Полное наименование"

                if field in LOOKUPS:
                    cur.execute(LOOKUPS[field])
                    widget = combo_box(cur.fetchall(), value)
                elif field in ("is_active", "is_archived"):
                    widget = QCheckBox()
                    widget.setChecked(data.get(field, field == "is_active"))
                elif field in ("purchase_price", "wholesale_price", "min_stock", "vat_rate"):
                    widget = QDoubleSpinBox()
                    widget.setDecimals(3 if field == "min_stock" else 2)
                    widget.setMaximum(100 if field == "vat_rate" else 99999999999)
                    widget.setValue(float(value or 0))
                else:
                    widget = QLineEdit(value or "")
                    if field == "password":
                        widget.setEchoMode(QLineEdit.EchoMode.Password)
                        if key:
                            widget.setPlaceholderText("Оставьте пустым, чтобы сохранить пароль")

                self.fields[field] = widget
                self.ui.fields.addRow(label + ":", widget)

        if section == "users":
            self.ui.fields.addRow("Повторите пароль:", self.confirm)

        self.ui.cancel.clicked.connect(self.reject)
        self.ui.save.clicked.connect(self.save)
        self.ui.save.setDefault(True)

    def save(self):
        data = {}
        for field, widget in self.fields.items():
            if isinstance(widget, QComboBox):
                data[field] = widget.currentData()
            elif isinstance(widget, QCheckBox):
                data[field] = widget.isChecked()
            elif isinstance(widget, QDoubleSpinBox):
                data[field] = widget.value()
            else:
                data[field] = widget.text()

        if "password" in data and data["password"] != self.confirm.text():
            QMessageBox.warning(self, "Пользователь", "Пароли не совпадают.")
            return

        try:
            self.operation.save_card(data, self.key, self.version)
            self.accept()
        except (ValueError, PermissionError, psycopg.Error) as e:
            show_error(self, e)
