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
