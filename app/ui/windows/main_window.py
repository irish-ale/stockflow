from datetime import date
from decimal import Decimal, ROUND_HALF_UP

import psycopg
from PySide6.QtCore import QDate, QSize, Qt, QTimer
from PySide6.QtWidgets import QMainWindow, QMessageBox, QListWidgetItem, QFileDialog, QBoxLayout, QPushButton

from app.services.documents import Documents
from app.services.operations import Operations, FIELDS
from app.ui.windows.card_window import CardWindow, show_error
from app.ui.windows.document_window import DocumentWindow

from app.models.user import User
from app.reports.invoice import print_invoice
from app.reports.pdf_report import save_report
from app.services.main_service import MainService, DOCUMENTS, REPORTS
from app.ui.generated.ui_main_window import Ui_MainWindow
from app.ui.sections import GROUPS, TITLES, HEADERS
from app.ui.table_model import TableModel, format_value


class MainWindow(QMainWindow):
    def __init__(self, db_config: dict, user: User) -> None:
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.service = MainService(db_config, user)
        self.user = user
        self.section = ""
        self.rows = []
        self.items = {}
        self.connection_status = "подключено"

        self.model = TableModel()
        self.ui.navigation.setFixedWidth(290)
        self.ui.content.setStretch(4, 1)
        self.ui.content.setStretch(7, 0)
        self.ui.table.setModel(self.model)
        self.ui.table.verticalHeader().hide()
        self.ui.table.verticalHeader().setDefaultSectionSize(44)
        header = self.ui.table.horizontalHeader()
        header.setFixedHeight(44)
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        header.setStretchLastSection(True)
        header.setSortIndicatorClearable(False)
        self.ui.table.setSortingEnabled(True)
        self.ui.export_pdf.setToolTip("Экспорт доступен для отчётов руководителя")
        self.ui.print_table.setToolTip("Печать выбранной приходной или расходной накладной")

        today = QDate.currentDate()
        self.ui.start_date.setDate(QDate(today.year(), today.month(), 1))
        self.ui.end_date.setDate(today)
        self.ui.summary.setWordWrap(True)
        self.ui.statusbar.setSizeGripEnabled(False)
        self.setup_navigation()

        self.ui.navigation.currentItemChanged.connect(self.open_section)
        self.create_button = QPushButton("Создать")
        self.open_button = QPushButton("Открыть")
        self.ui.tools.insertWidget(0, self.create_button)
        self.ui.tools.insertWidget(1, self.open_button)
        self.create_button.clicked.connect(self.create_record)
        self.open_button.clicked.connect(self.open_record)
        self.ui.table.doubleClicked.connect(self.open_record)
        self.ui.refresh.clicked.connect(self.refresh)
        self.ui.search.textChanged.connect(self.filter_rows)
        self.ui.category.currentIndexChanged.connect(self.filter_rows)
        self.ui.warehouse.currentIndexChanged.connect(self.load_rows)
        self.ui.low_stock.toggled.connect(self.filter_rows)
        self.ui.start_date.dateChanged.connect(self.load_rows)
        self.ui.end_date.dateChanged.connect(self.load_rows)
        self.ui.export_pdf.clicked.connect(self.export_pdf)
        self.ui.print_table.clicked.connect(self.print_document)

        self.update_status()

        if self.service.sections:
            first = self.service.sections[0]
            self.ui.navigation.setCurrentItem(self.items[first])
        else:
            self.ui.workspace.setEnabled(False)
            self.ui.title.setText("Нет доступных разделов")

    def setup_navigation(self) -> None:
        file_menu = self.ui.menubar.addMenu("Файл")
        file_menu.addAction("Обновить", self.refresh)
        file_menu.addAction("Выход", self.close)

        for group, sections in GROUPS.items():
            menu = self.ui.menubar.addMenu(group)
            heading = None

            for section in sections:
                if section not in self.service.sections:
                    continue

                if heading is None:
                    heading = QListWidgetItem(group.upper())
                    heading.setFlags(Qt.ItemFlag.ItemIsEnabled)
                    heading.setSizeHint(QSize(0, 39))
                    font = heading.font()
                    font.setBold(True)
                    font.setPixelSize(17)
                    heading.setFont(font)
                    self.ui.navigation.addItem(heading)

                item = QListWidgetItem("   " + TITLES[section])
                item.setToolTip(TITLES[section])
                item.setData(Qt.ItemDataRole.UserRole, section)
                item.setSizeHint(QSize(0, 36))
                self.ui.navigation.addItem(item)
                self.items[section] = item

                action = menu.addAction(TITLES[section])
                action.setData(section)

            menu.setEnabled(heading is not None)
            menu.triggered.connect(self.select_section)

        help_menu = self.ui.menubar.addMenu("Справка")
        help_menu.addAction("О программе", self.show_info)

    def select_section(self, action) -> None:
        self.ui.navigation.setCurrentItem(self.items[action.data()])

    def show_info(self) -> None:
        QMessageBox.information(self, "О программе", "StockFlow\nИнформационная система учета товаров в оптовой торговле.")

    def update_status(self) -> None:
        name = self.user.full_name
        role = self.user.role_name
        self.ui.statusbar.showMessage(f"Пользователь: {name} ({role})   |   Сервер БД: PostgreSQL, {self.connection_status}")

    def open_section(self, item) -> None:
        if item is None:
            return

        section = item.data(Qt.ItemDataRole.UserRole)
        if not section:
            return

        self.create_button.setVisible(Operations(self.service, section).can_edit())
        self.open_button.setVisible(section in DOCUMENTS or section in FIELDS)
        self.ui.export_pdf.setVisible(section in REPORTS)
        self.ui.print_table.setVisible(section in ("receipt", "shipment"))
        self.section = section
        self.rows = []
        self.ui.title.setText(TITLES[section])
        self.ui.search.clear()
        self.ui.low_stock.setChecked(False)

        stock = section in ("stock", "reorder")
        warehouse = section == "stock" or section in REPORTS
        self.ui.warehouse.setVisible(warehouse)
        self.ui.category.setVisible(warehouse or section in ("products", "users") or section in DOCUMENTS)
        self.ui.low_stock.setVisible(section == "stock")
        self.ui.legend.setVisible(stock)
        self.ui.period.setVisible(section in ("balance", "sales", "turnover"))
        self.ui.from_label.setVisible(section != "balance")
        self.ui.start_date.setVisible(section != "balance")
        self.ui.to_label.setText("На дату" if section == "balance" else "по")

        if (warehouse and section != "sales") or section == "products":
            self.ui.search.setPlaceholderText("Поиск по артикулу или наименованию...")
        else:
            self.ui.search.setPlaceholderText("Поиск по таблице...")

        self.model.set_rows(self.get_headers(), [], stock)
        self.set_columns()
        QTimer.singleShot(0, self.set_columns)
        if section in DOCUMENTS:
            self.ui.table.sortByColumn(1, Qt.SortOrder.DescendingOrder)
        elif section == "audit_log":
            self.ui.table.sortByColumn(0, Qt.SortOrder.DescendingOrder)
        else:
            self.ui.table.sortByColumn(0, Qt.SortOrder.AscendingOrder)

        self.refresh()

    def create_record(self):
        self.edit_record(None)

    def open_record(self):
        index = self.ui.table.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Открыть", "Выберите строку.")
            return
        self.edit_record(self.model.rows[index.row()][-1])

    def edit_record(self, key):
        try:
            if self.section in DOCUMENTS:
                window = DocumentWindow(Documents(self.service, self.section), key, self)
            elif self.section in FIELDS:
                window = CardWindow(Operations(self.service, self.section), key, self)
            else:
                return
            window.exec()
            window.deleteLater()
            self.refresh()
        except (ValueError, PermissionError, psycopg.Error) as e:
            show_error(self, e)

    def get_headers(self) -> list:
        if self.section in DOCUMENTS:
            return HEADERS["documents"]
        return HEADERS[self.section]

    def set_columns(self) -> None:
        if not self.section:
            return

        table = self.ui.table
        width = table.viewport().width()
        headers = self.get_headers()

        if self.section in ("stock", "reorder"):
            widths = [115, max(190, width - 770), 60, 106, 92, 125, 108, 155]
        else:
            widths = []
            for name in headers:
                size = max(140, width // len(headers), len(name) * 10 + 36)
                widths.append(size)

        for column, size in enumerate(widths):
            table.setColumnWidth(column, size)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if hasattr(self, "section") and self.section:
            if self.width() < 1350:
                self.ui.filters.setDirection(QBoxLayout.Direction.TopToBottom)
                self.ui.filters.setSpacing(8)
            else:
                self.ui.filters.setDirection(self.ui.filters.Direction.LeftToRight)

            QTimer.singleShot(0, self.set_columns)

    def fill_filter(self, combo, rows: list, label: str) -> None:
        selected = combo.currentData()
        combo.blockSignals(True)
        combo.clear()

        if label != "Склад":
            combo.addItem(f"{label}: Все", None)
        elif rows and self.section in REPORTS:
            combo.addItem("Все склады", None)
        elif not rows:
            combo.addItem("Нет складов", None)

        for row_id, name in rows:
            combo.addItem(f"{label}: {name}", row_id)

        index = combo.findData(selected)
        if index >= 0:
            combo.setCurrentIndex(index)

        combo.setToolTip(combo.currentText())

        combo.blockSignals(False)

    def refresh(self) -> None:
        if not self.section:
            return

        if self.section == "stock" or self.section in REPORTS:
            try:
                warehouses, categories = self.service.get_filters(self.section)
            except (psycopg.Error, PermissionError) as e:
                self.show_error(e)
                return

            self.fill_filter(self.ui.warehouse, warehouses, "Склад")
            self.fill_filter(self.ui.category, categories, "Категория")

        self.load_rows()

    def load_rows(self) -> None:
        first = self.ui.start_date.date()
        last = self.ui.end_date.date()
        start = date(first.year(), first.month(), first.day())
        end = date(last.year(), last.month(), last.day())
        warehouse_id = self.ui.warehouse.currentData()

        try:
            self.rows = self.service.get_rows(self.section, warehouse_id, start, end)
        except (psycopg.Error, PermissionError, ValueError) as e:
            self.show_error(e)
            return

        if self.section in DOCUMENTS:
            statuses = sorted({row[5] for row in self.rows})
            options = []
            for status in statuses:
                options.append((status, status))
            self.fill_filter(self.ui.category, options, "Статус")

        if self.section in ("users", "products"):
            label = "Роль" if self.section == "users" else "Категория"
            values = set()
            for row in self.rows:
                values.add(row[2])

            options = []
            for value in sorted(values):
                options.append((value, value))

            self.fill_filter(self.ui.category, options, label)

        self.connection_status = "подключено"
        self.update_status()
        self.filter_rows()

    def filter_rows(self) -> None:
        search = self.ui.search.text().strip().casefold()
        category = self.ui.category.currentData()
        self.ui.category.setToolTip(self.ui.category.currentText())
        self.ui.warehouse.setToolTip(self.ui.warehouse.currentText())
        stock = self.section in ("stock", "reorder")
        low_only = self.ui.low_stock.isChecked() or self.section == "reorder"
        rows = []
        total = Decimal("0.00")

        for row in self.rows:
            if self.section == "stock" or self.section in REPORTS:
                if category is not None and row[-1] != category:
                    continue
                row = row[:-1]

            elif self.section in ("users", "products"):
                if category is not None and row[2] != category:
                    continue

            elif self.section in DOCUMENTS and category is not None and row[5] != category:
                continue

            if stock and low_only and row[5] >= row[6]:
                continue

            if search:
                values = row[:len(self.get_headers())]
                if stock or self.section in ("turnover", "balance", "products"):
                    values = row[:2]

                found = False
                for value in values:
                    if search in format_value(value).casefold():
                        found = True
                        break

                if not found:
                    continue

            if stock:
                total += row[3] * row[7]
            elif self.section == "sales":
                total += row[5]

            rows.append(row)

        self.model.set_rows(self.get_headers(), rows, stock)
        header = self.ui.table.horizontalHeader()
        self.model.sort(header.sortIndicatorSection(), header.sortIndicatorOrder())
        self.ui.table.setMaximumHeight(min(16777215, 48 + max(3, len(rows)) * 44))
        self.ui.export_pdf.setEnabled(bool(rows) and self.section in REPORTS)
        self.ui.print_table.setEnabled(bool(rows) and self.section in ("receipt", "shipment"))

        summary = f"Всего позиций: {len(rows)}"
        total = total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if stock:
            summary += f"    Стоимость остатков по оптовым ценам: {format_value(total)} руб."
        elif self.section == "sales":
            summary += f"    Сумма продаж: {format_value(total)} руб."

        if not rows:
            if (stock or self.section in REPORTS) and self.ui.warehouse.itemText(0) == "Нет складов":
                summary = "В справочнике нет складов."
            elif self.rows:
                summary = "По заданным условиям ничего не найдено."
            else:
                summary = "Нет записей."

        self.ui.summary.setText(summary)

    def show_error(self, error: Exception) -> None:
        self.rows = []
        self.filter_rows()
        if isinstance(error, psycopg.OperationalError):
            self.connection_status = "нет соединения"
            message = "Нет соединения с сервером. Проверьте сеть и нажмите «Обновить»."
        elif isinstance(error, psycopg.errors.InsufficientPrivilege):
            message = "Недостаточно прав PostgreSQL. Попросите администратора проверить права роли приложения."
        elif isinstance(error, psycopg.Error):
            message = "Не удалось прочитать данные. Проверьте структуру базы данных."
        else:
            message = str(error)

        self.ui.summary.setText(message)
        self.update_status()
        QMessageBox.warning(self, "Ошибка", message)

    def report_details(self) -> str:
        details = self.ui.warehouse.currentText() + "    " + self.ui.category.currentText()
        start = self.ui.start_date.text()
        end = self.ui.end_date.text()

        if self.section == "balance":
            details += f"    На дату: {end}"
        elif self.section in ("turnover", "sales"):
            details += f"    Период: {start} – {end}"

        search = self.ui.search.text().strip()
        if search:
            details += f"    Поиск: {search}"

        return details

    def export_pdf(self) -> None:
        if self.section not in REPORTS or not self.model.rows:
            return

        title = TITLES[self.section]
        path, _ = QFileDialog.getSaveFileName(self, "Сохранить отчёт", title + ".pdf", "Документ PDF (*.pdf)")
        if not path:
            return

        if not path.lower().endswith(".pdf"):
            path += ".pdf"

        try:
            self.service.check_session(self.section)
        except (psycopg.Error, PermissionError) as e:
            self.show_error(e)
            return

        rows = []
        for row in self.model.rows:
            values = []
            for value in row:
                values.append(format_value(value))
            rows.append(values)

        try:
            save_report(path, title, self.report_details(), self.model.headers, rows, self.ui.summary.text())
        except OSError:
            QMessageBox.warning(self, "Ошибка записи", "Закройте PDF, если он открыт, и проверьте права на запись.")

    def print_document(self) -> None:
        index = self.ui.table.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Печать", "Выберите накладную в таблице.")
            return

        document = self.model.rows[index.row()][:6]
        try:
            rows = self.service.get_invoice(self.section, document[0])
        except (psycopg.Error, PermissionError) as e:
            self.show_error(e)
            return

        if not rows:
            QMessageBox.warning(self, "Печать", "В накладной нет товарных позиций.")
            return

        print_invoice(self, self.section, document, rows)
