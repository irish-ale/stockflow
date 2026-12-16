from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

import psycopg
from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import QDateEdit, QDialog, QHeaderView, QInputDialog, QLabel, QLineEdit, QMessageBox, QTableWidgetItem

from app.services.operations import LOOKUPS
from app.ui.generated.ui_document_window import Ui_DocumentWindow
from app.ui.windows.card_window import combo_box, show_error
from app.ui.table_model import format_value


TITLES = {
    "receipt": "Приходная накладная", "shipment": "Расходная накладная", "order": "Заказ покупателя",
    "purchase_order": "Заказ поставщику", "transfer": "Перемещение", "write_off": "Акт списания",
    "inventory": "Инвентаризационная опись", "surplus": "Оприходование излишков"
}

STATUS = {"draft": "Черновик", "posted": "Проведён", "approved": "Утверждён", "cancelled": "Отменён"}


class DocumentWindow(QDialog):
    def __init__(self, operation, key=None, parent=None):
        super().__init__(parent)
        self.ui = Ui_DocumentWindow()
        self.ui.setupUi(self)
        self.operation = operation
        self.key = key
        self.kind = operation.section
        self.inventory = self.kind == "inventory"
        self.fields = {}
        self.products = {}
        self.order_id = None
        self.table = self.ui.items
        self.table.verticalHeader().setDefaultSectionSize(42)

        with operation.session() as cur:
            data = operation.record(cur, key) if key else {}
            self.version = data.get("version")
            status = data.get("status", "draft")
            self.editable = operation.can_edit() and status == "draft"
            self.setWindowTitle(TITLES[self.kind] + (" № " + data["number"] if key else " (новый документ)"))
            self.setup_fields(cur, data, status)

            cur.execute("""SELECT id, article, name, purchase_price, wholesale_price, vat_rate, is_archived
                FROM products ORDER BY name""")
            for product in cur.fetchall():
                self.products[product["id"]] = product

            if key:
                self.order_id = data.get("related_document_id")
                rows = operation.items(cur, key)
                if self.order_id and self.kind in ("receipt", "shipment"):
                    cur.execute("SELECT number FROM documents WHERE id=%s", (self.order_id,))
                    order = cur.fetchone()
                    if order:
                        self.ui.order.setText("Заказ № " + order["number"])
            else:
                rows = []

        headers = ["Артикул", "Товар", "Кол-во", "Цена", "НДС, %", "Сумма"]
        if self.inventory:
            headers = ["Артикул", "Товар", "По учёту", "Фактически", "Разница", "Себестоимость"]
        self.headers = headers
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        for column in (0, 2, 3, 4, 5):
            self.table.setColumnWidth(column, 158 if column == 5 else 124)

        self.ui.comment.setText(data.get("comment") or "")
        self.ui.comment.setReadOnly(not self.editable)
        self.ui.add.setVisible(self.editable and not self.inventory)
        self.ui.pick.setVisible(self.editable and not self.inventory)
        self.ui.remove.setVisible(self.editable and not self.inventory)
        self.ui.fill.setVisible(self.editable and self.inventory)
        self.ui.order.setVisible(self.editable and self.kind in ("receipt", "shipment"))
        self.ui.save.setVisible(self.editable)
        self.ui.post.setVisible(operation.can_post() and status == "draft")
        self.ui.undo.setVisible(operation.user.role_code in ("director", "admin") and status == "posted")
        if self.kind in ("inventory", "write_off"):
            self.ui.post.setText("Утвердить и провести")
        if not self.editable:
            self.ui.cancel.setText("Закрыть")

        self.ui.cancel.clicked.connect(self.reject)
        self.ui.add.clicked.connect(self.select_product)
        self.ui.pick.clicked.connect(self.search_product)
        self.ui.remove.clicked.connect(self.remove_row)
        self.ui.fill.clicked.connect(self.fill_inventory)
        self.ui.order.clicked.connect(self.from_order)
        self.ui.save.clicked.connect(self.save)
        self.ui.post.clicked.connect(self.post)
        self.ui.undo.clicked.connect(self.undo)
        self.replace_rows(rows)
        self.table.itemChanged.connect(self.calculate)

    def setup_fields(self, cur, data, status):
        self.add_field("number", "Номер", QLineEdit(data.get("number", "")))
        self.add_field("document_date", "Дата", self.date_field(data.get("document_date")))
        self.add_field("status", "Статус", QLineEdit(STATUS[status]))

        if self.kind in ("receipt", "purchase_order"):
            cur.execute(LOOKUPS["supplier"])
            self.add_field("counterparty_id", "Поставщик", combo_box(cur.fetchall(), data.get("counterparty_id")))
        if self.kind in ("order", "shipment"):
            cur.execute(LOOKUPS["customer"])
            self.add_field("counterparty_id", "Покупатель", combo_box(cur.fetchall(), data.get("counterparty_id")))

        cur.execute(LOOKUPS["warehouse"])
        warehouses = cur.fetchall()
        if self.kind not in ("receipt", "purchase_order", "surplus"):
            label = "Откуда" if self.kind == "transfer" else "Склад"
            self.add_field("source_warehouse_id", label, combo_box(warehouses, data.get("source_warehouse_id")))
        if self.kind in ("receipt", "purchase_order", "surplus", "transfer"):
            label = "Куда" if self.kind == "transfer" else "Склад"
            self.add_field("destination_warehouse_id", label, combo_box(warehouses, data.get("destination_warehouse_id")))

        if self.kind == "receipt":
            self.add_field("supplier_number", "№ поставщика", QLineEdit(data.get("supplier_number") or ""))
            self.add_field("supplier_date", "Дата поставщика", self.date_field(data.get("supplier_date")))
        if self.kind in ("write_off", "surplus"):
            self.add_field("reason", "Причина", QLineEdit(data.get("reason") or ""))

    def add_field(self, name, title, widget):
        row, column = divmod(len(self.fields), 3)
        widget.setEnabled(self.editable and name != "status")
        self.ui.fields.addWidget(QLabel(title + ":"), row, column * 2)
        self.ui.fields.addWidget(widget, row, column * 2 + 1)
        self.fields[name] = widget

    def date_field(self, value):
        value = value or date.today()
        widget = QDateEdit(QDate(value.year, value.month, value.day))
        widget.setDisplayFormat("dd.MM.yyyy")
        widget.setCalendarPopup(True)
        return widget

    def replace_rows(self, rows):
        self.table.blockSignals(True)
        self.table.setRowCount(0)
        for row in rows:
            self.add_row(row)
        self.table.blockSignals(False)
        self.calculate()

    def add_row(self, row):
        product = self.products[row["product_id"]]
        values = [product["article"], product["name"], row["quantity"]]
        if self.inventory:
            values.extend([row.get("actual_quantity"), "", row["price"]])
            editable = (3,)
        else:
            values.extend([row["price"], row["vat_rate"], ""])
            editable = (2, 3, 4)

        index = self.table.rowCount()
        self.table.insertRow(index)
        for column, value in enumerate(values):
            item = QTableWidgetItem(format_value(value))
            if column == 0:
                item.setData(Qt.ItemDataRole.UserRole, product["id"])
            if not self.editable or column not in editable:
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(index, column, item)

    def select_product(self, checked=False, search=""):
        options = {}
        for product in self.products.values():
            title = product["article"] + " — " + product["name"]
            if not product["is_archived"] and search.casefold() in title.casefold():
                options[title] = product

        if not options:
            QMessageBox.information(self, "Товары", "Подходящих товаров нет.")
            return

        title, ok = QInputDialog.getItem(self, "Добавить товар", "Товар:", list(options), 0, False)
        if not ok:
            return

        product = options[title]
        for i in range(self.table.rowCount()):
            if self.cell(i, 0).data(Qt.ItemDataRole.UserRole) == product["id"]:
                self.table.selectRow(i)
                return

        price = product["purchase_price"]
        if self.kind in ("shipment", "order"):
            price = product["wholesale_price"]

        self.table.blockSignals(True)
        self.add_row({"product_id": product["id"], "quantity": 1, "price": price, "vat_rate": product["vat_rate"]})
        self.table.blockSignals(False)
        self.calculate()
        self.table.setCurrentCell(self.table.rowCount() - 1, 2)

    def search_product(self):
        search, ok = QInputDialog.getText(self, "Подбор товаров", "Артикул или наименование:")
        if ok:
            self.select_product(search=search.strip())

    def remove_row(self):
        row = self.table.currentRow()
        if row >= 0:
            self.table.removeRow(row)
            self.calculate()

    def confirm(self, message):
        answer = QMessageBox.question(self, self.windowTitle(), message, QMessageBox.StandardButton.Yes |
                                      QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        return answer == QMessageBox.StandardButton.Yes

    def fill_inventory(self):
        warehouse = self.fields["source_warehouse_id"].currentData()
        if not warehouse:
            QMessageBox.warning(self, "Опись", "Выберите склад.")
            return
        if self.table.rowCount() and not self.confirm("Заменить текущую опись?"):
            return
        try:
            with self.operation.session() as cur:
                self.replace_rows(self.operation.inventory(cur, warehouse))
        except (ValueError, PermissionError, psycopg.Error) as e:
            show_error(self, e)

    def from_order(self):
        kind = "order" if self.kind == "shipment" else "purchase_order"
        try:
            with self.operation.session() as cur:
                cur.execute("""SELECT d.*, c.name FROM documents d JOIN counterparties c ON c.id=d.counterparty_id
                    WHERE d.type=%s AND d.status='posted' ORDER BY d.document_date DESC""", (kind,))
                orders = cur.fetchall()
            choices = {"Без заказа": None}
            for order in orders:
                choices[order["number"] + " — " + order["name"]] = order
            title, ok = QInputDialog.getItem(self, "Основание", "Заказ:", list(choices), 0, False)
            if not ok:
                return
            order = choices[title]
            if not order:
                self.order_id = None
                self.ui.order.setText("Из заказа")
                return

            if self.table.rowCount() and not self.confirm("Заменить строки документа товарами из заказа?"):
                return
            with self.operation.session() as cur:
                rows = self.operation.remaining_items(cur, order["id"])
            if not rows:
                raise ValueError("Заказ уже выполнен полностью.")
            self.order_id = order["id"]
            self.ui.order.setText("Заказ № " + order["number"])
            for name in ("counterparty_id", "source_warehouse_id", "destination_warehouse_id"):
                if name in self.fields:
                    field = self.fields[name]
                    field.setCurrentIndex(field.findData(order[name]))
            self.replace_rows(rows)
        except (ValueError, PermissionError, psycopg.Error) as e:
            show_error(self, e)

    def cell(self, row, column):
        item = self.table.item(row, column)
        if item is None:
            raise ValueError("Строка заполнена не полностью.")
        return item

    def number(self, i, column, places):
        text = self.cell(i, column).text().replace(" ", "").replace(",", ".")
        try:
            value = Decimal(text)
            if value.is_finite() and 0 <= value < 10 ** (14 - places) and value == round(value, places):
                return value
        except InvalidOperation:
            pass
        title = self.headers[column]
        raise ValueError(f"Строка {i + 1}. Проверьте число в столбце «{title}».")

    def calculate(self):
        rows = []
        total = Decimal("0.00")
        tax = Decimal("0.00")
        self.table.blockSignals(True)
        try:
            for i in range(self.table.rowCount()):
                product = self.cell(i, 0).data(Qt.ItemDataRole.UserRole)
                quantity = self.number(i, 2, 3)
                row = {"product_id": product, "quantity": quantity}
                if self.inventory:
                    self.cell(i, 4).setText("")
                    actual = self.number(i, 3, 3)
                    row["actual_quantity"] = actual
                    row["price"] = Decimal(self.cell(i, 5).text().replace(" ", "").replace(",", "."))
                    row["vat_rate"] = self.products[product]["vat_rate"]
                    self.cell(i, 4).setText(format_value(actual - quantity))
                else:
                    self.cell(i, 5).setText("")
                    price = self.number(i, 3, 2)
                    rate = self.number(i, 4, 2)
                    if rate > 100:
                        raise ValueError(f"Строка {i + 1}. НДС не может превышать 100%.")
                    row["price"] = price
                    row["vat_rate"] = rate
                    amount = (quantity * price).quantize(Decimal("0.01"), ROUND_HALF_UP)
                    total += amount
                    tax += (amount * rate / (100 + rate)).quantize(Decimal("0.01"), ROUND_HALF_UP)
                    self.cell(i, 5).setText(format_value(amount))
                rows.append(row)
        except ValueError as e:
            self.ui.summary.setText(str(e))
            return None
        finally:
            self.table.blockSignals(False)

        summary = f"Позиций: {len(rows)}"
        if not self.inventory:
            summary += f"    Всего: {format_value(total)} руб.    В том числе НДС: {format_value(tax)} руб."
        self.ui.summary.setText(summary)
        return rows

    def save_draft(self):
        rows = self.calculate()
        if rows is None:
            raise ValueError(self.ui.summary.text())
        data = {"comment": self.ui.comment.text().strip(), "related_document_id": self.order_id}
        for name, field in self.fields.items():
            if name == "status":
                continue
            if isinstance(field, QLineEdit):
                data[name] = field.text().strip()
            elif isinstance(field, QDateEdit):
                data[name] = field.date().toPython()
            else:
                data[name] = field.currentData()
        self.key, self.version = self.operation.save_document(data, rows, self.key, self.version)

    def save(self):
        try:
            self.save_draft()
            self.accept()
        except (ValueError, PermissionError, psycopg.Error) as e:
            show_error(self, e)

    def post(self):
        if not self.confirm("Провести документ?"):
            return
        try:
            if self.editable:
                self.save_draft()
            self.operation.post(self.key, self.version)
            self.accept()
        except (ValueError, PermissionError, psycopg.Error) as e:
            show_error(self, e)

    def undo(self):
        if not self.confirm("Отменить проведение и вернуть документ в черновики?"):
            return
        try:
            self.operation.undo(self.key, self.version)
            self.accept()
        except (ValueError, PermissionError, psycopg.Error) as e:
            show_error(self, e)

    def reject(self):
        if not self.editable or self.confirm("Закрыть без сохранения изменений?"):
            super().reject()
