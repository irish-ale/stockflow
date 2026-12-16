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
