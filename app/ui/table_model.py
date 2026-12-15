from datetime import datetime
from decimal import Decimal

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt
from PySide6.QtGui import QColor


def format_value(value) -> str:
    if value is None:
        return ""

    if isinstance(value, bool):
        return "Да" if value else "Нет"

    if isinstance(value, datetime):
        return value.strftime("%d.%m.%Y %H:%M")

    if isinstance(value, Decimal):
        text = format(value, ",f").replace(",", " ")
        if value.as_tuple().exponent == -3:
            text = text.rstrip("0").rstrip(".")

        return text.replace(".", ",")

    return str(value)


class TableModel(QAbstractTableModel):
    def __init__(self) -> None:
        super().__init__()
        self.headers = []
        self.rows = []
        self.stock = False

    def set_rows(self, headers: list, rows: list, stock: bool) -> None:
        self.beginResetModel()
        self.headers = headers
        self.rows = rows
        self.stock = stock
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()) -> int:
        return len(self.rows)

    def columnCount(self, parent=QModelIndex()) -> int:
        return len(self.headers)

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return self.headers[section]

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None

        row = self.rows[index.row()]
        if role == Qt.ItemDataRole.DisplayRole:
            return format_value(row[index.column()])

        if role == Qt.ItemDataRole.BackgroundRole and self.stock:
            if row[5] < row[6]:
                return QColor("#fbdfcf")

    def sort(self, column, order=Qt.SortOrder.AscendingOrder) -> None:
        if column < 0 or column >= len(self.headers):
            return

        def sort_key(row):
            value = row[column]
            if isinstance(value, str):
                value = value.casefold()

            return value is None, value

        self.beginResetModel()
        self.rows.sort(key=sort_key, reverse=order == Qt.SortOrder.DescendingOrder)
        self.endResetModel()
