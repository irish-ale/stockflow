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
