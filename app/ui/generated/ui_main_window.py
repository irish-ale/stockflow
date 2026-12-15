# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'main_window.ui'
##
## Created by: Qt User Interface Compiler version 6.12.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QCheckBox, QComboBox,
    QDateEdit, QHBoxLayout, QHeaderView, QLabel,
    QLineEdit, QListWidget, QListWidgetItem, QMainWindow,
    QMenuBar, QPushButton, QSizePolicy, QSpacerItem,
    QStatusBar, QTableView, QVBoxLayout, QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1594, 932)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.main_layout = QHBoxLayout(self.centralwidget)
        self.main_layout.setSpacing(0)
        self.main_layout.setObjectName(u"main_layout")
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.navigation = QListWidget(self.centralwidget)
        self.navigation.setObjectName(u"navigation")
        self.navigation.setMinimumSize(QSize(210, 0))
        self.navigation.setMaximumSize(QSize(300, 16777215))
        self.navigation.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.main_layout.addWidget(self.navigation)

        self.workspace = QWidget(self.centralwidget)
        self.workspace.setObjectName(u"workspace")
        self.content = QVBoxLayout(self.workspace)
        self.content.setSpacing(18)
        self.content.setObjectName(u"content")
        self.content.setContentsMargins(21, 14, 24, 20)
        self.title = QLabel(self.workspace)
        self.title.setObjectName(u"title")

        self.content.addWidget(self.title)

        self.tools = QHBoxLayout()
        self.tools.setSpacing(14)
        self.tools.setObjectName(u"tools")
        self.tools.setContentsMargins(0, 0, 0, 0)
        self.refresh = QPushButton(self.workspace)
        self.refresh.setObjectName(u"refresh")

        self.tools.addWidget(self.refresh)

        self.export_pdf = QPushButton(self.workspace)
        self.export_pdf.setObjectName(u"export_pdf")

        self.tools.addWidget(self.export_pdf)

        self.print_table = QPushButton(self.workspace)
        self.print_table.setObjectName(u"print_table")

        self.tools.addWidget(self.print_table)

        self.button_space = QSpacerItem(1, 1, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.tools.addItem(self.button_space)


        self.content.addLayout(self.tools)

        self.filters = QHBoxLayout()
        self.filters.setSpacing(18)
        self.filters.setObjectName(u"filters")
        self.filters.setContentsMargins(0, 0, 0, 0)
        self.search = QLineEdit(self.workspace)
        self.search.setObjectName(u"search")
        self.search.setClearButtonEnabled(True)

        self.filters.addWidget(self.search)

        self.stock_filters = QHBoxLayout()
        self.stock_filters.setSpacing(14)
        self.stock_filters.setObjectName(u"stock_filters")
        self.warehouse = QComboBox(self.workspace)
        self.warehouse.setObjectName(u"warehouse")
        self.warehouse.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)

        self.stock_filters.addWidget(self.warehouse)

        self.category = QComboBox(self.workspace)
        self.category.setObjectName(u"category")
        self.category.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)

        self.stock_filters.addWidget(self.category)

        self.low_stock = QCheckBox(self.workspace)
        self.low_stock.setObjectName(u"low_stock")

        self.stock_filters.addWidget(self.low_stock)

        self.stock_filters.setStretch(0, 29)
        self.stock_filters.setStretch(1, 24)

        self.filters.addLayout(self.stock_filters)

        self.filters.setStretch(0, 46)
        self.filters.setStretch(1, 70)

        self.content.addLayout(self.filters)

        self.period = QWidget(self.workspace)
        self.period.setObjectName(u"period")
        self.dates = QHBoxLayout(self.period)
        self.dates.setSpacing(12)
        self.dates.setObjectName(u"dates")
        self.dates.setContentsMargins(0, 0, 0, 0)
        self.from_label = QLabel(self.period)
        self.from_label.setObjectName(u"from_label")

        self.dates.addWidget(self.from_label)

        self.start_date = QDateEdit(self.period)
        self.start_date.setObjectName(u"start_date")
        self.start_date.setCalendarPopup(True)

        self.dates.addWidget(self.start_date)

        self.to_label = QLabel(self.period)
        self.to_label.setObjectName(u"to_label")

        self.dates.addWidget(self.to_label)

        self.end_date = QDateEdit(self.period)
        self.end_date.setObjectName(u"end_date")
        self.end_date.setCalendarPopup(True)

        self.dates.addWidget(self.end_date)

        self.period_space = QSpacerItem(1, 1, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.dates.addItem(self.period_space)


        self.content.addWidget(self.period)

        self.table = QTableView(self.workspace)
        self.table.setObjectName(u"table")
        self.table.setWordWrap(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.table.setMinimumSize(QSize(0, 120))

        self.content.addWidget(self.table)

        self.legend = QWidget(self.workspace)
        self.legend.setObjectName(u"legend")
        self.legend_layout = QHBoxLayout(self.legend)
        self.legend_layout.setSpacing(9)
        self.legend_layout.setObjectName(u"legend_layout")
        self.legend_layout.setContentsMargins(0, 0, 0, 0)
        self.swatch = QLabel(self.legend)
        self.swatch.setObjectName(u"swatch")
        self.swatch.setMinimumSize(QSize(27, 23))
        self.swatch.setMaximumSize(QSize(27, 23))

        self.legend_layout.addWidget(self.swatch)

        self.explanation = QLabel(self.legend)
        self.explanation.setObjectName(u"explanation")

        self.legend_layout.addWidget(self.explanation)

        self.legend_space = QSpacerItem(1, 1, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.legend_layout.addItem(self.legend_space)


        self.content.addWidget(self.legend)

        self.summary = QLabel(self.workspace)
        self.summary.setObjectName(u"summary")

        self.content.addWidget(self.summary)

        self.bottom_space = QSpacerItem(1, 1, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.content.addItem(self.bottom_space)

        self.content.setStretch(7, 1)

        self.main_layout.addWidget(self.workspace)

        self.main_layout.setStretch(1, 1)
        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"\u0418\u043d\u0444\u043e\u0440\u043c\u0430\u0446\u0438\u043e\u043d\u043d\u0430\u044f \u0441\u0438\u0441\u0442\u0435\u043c\u0430 \u0443\u0447\u0435\u0442\u0430 \u0442\u043e\u0432\u0430\u0440\u043e\u0432 - \u0433\u043b\u0430\u0432\u043d\u043e\u0435 \u043e\u043a\u043d\u043e", None))
        self.title.setText(QCoreApplication.translate("MainWindow", u"\u041e\u0441\u0442\u0430\u0442\u043a\u0438 \u0442\u043e\u0432\u0430\u0440\u043e\u0432", None))
        self.refresh.setText(QCoreApplication.translate("MainWindow", u"\u041e\u0431\u043d\u043e\u0432\u0438\u0442\u044c", None))
        self.export_pdf.setText(QCoreApplication.translate("MainWindow", u"\u042d\u043a\u0441\u043f\u043e\u0440\u0442 \u0432 PDF", None))
        self.print_table.setText(QCoreApplication.translate("MainWindow", u"\u041f\u0435\u0447\u0430\u0442\u044c", None))
        self.search.setPlaceholderText(QCoreApplication.translate("MainWindow", u"\u041f\u043e\u0438\u0441\u043a \u043f\u043e \u0430\u0440\u0442\u0438\u043a\u0443\u043b\u0443 \u0438\u043b\u0438 \u043d\u0430\u0438\u043c\u0435\u043d\u043e\u0432\u0430\u043d\u0438\u044e\u2026", None))
        self.low_stock.setText(QCoreApplication.translate("MainWindow", u"\u041d\u0438\u0436\u0435 \u043c\u0438\u043d\u0438\u043c\u0443\u043c\u0430", None))
        self.from_label.setText(QCoreApplication.translate("MainWindow", u"\u041f\u0435\u0440\u0438\u043e\u0434 \u0441", None))
        self.start_date.setDisplayFormat(QCoreApplication.translate("MainWindow", u"dd.MM.yyyy", None))
        self.to_label.setText(QCoreApplication.translate("MainWindow", u"\u043f\u043e", None))
        self.end_date.setDisplayFormat(QCoreApplication.translate("MainWindow", u"dd.MM.yyyy", None))
        self.explanation.setText(QCoreApplication.translate("MainWindow", u"- \u0441\u0432\u043e\u0431\u043e\u0434\u043d\u044b\u0439 \u043e\u0441\u0442\u0430\u0442\u043e\u043a \u043d\u0438\u0436\u0435 \u043c\u0438\u043d\u0438\u043c\u0430\u043b\u044c\u043d\u043e\u0433\u043e (\u0442\u043e\u0432\u0430\u0440 \u043a \u0437\u0430\u043a\u0430\u0437\u0443)", None))
        self.summary.setText(QCoreApplication.translate("MainWindow", u"\u0412\u0441\u0435\u0433\u043e \u043f\u043e\u0437\u0438\u0446\u0438\u0439: 0", None))
    # retranslateUi

