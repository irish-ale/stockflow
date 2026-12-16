# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'document_window.ui'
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
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QDialog, QGridLayout,
    QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QPushButton, QSizePolicy, QSpacerItem, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget)

class Ui_DocumentWindow(object):
    def setupUi(self, DocumentWindow):
        if not DocumentWindow.objectName():
            DocumentWindow.setObjectName(u"DocumentWindow")
        DocumentWindow.resize(1180, 710)
        self.layout_main = QVBoxLayout(DocumentWindow)
        self.layout_main.setSpacing(14)
        self.layout_main.setObjectName(u"layout_main")
        self.fields = QGridLayout()
        self.fields.setObjectName(u"fields")

        self.layout_main.addLayout(self.fields)

        self.tools = QHBoxLayout()
        self.tools.setObjectName(u"tools")
        self.add = QPushButton(DocumentWindow)
        self.add.setObjectName(u"add")
        self.add.setAutoDefault(False)

        self.tools.addWidget(self.add)

        self.pick = QPushButton(DocumentWindow)
        self.pick.setObjectName(u"pick")
        self.pick.setAutoDefault(False)

        self.tools.addWidget(self.pick)

        self.remove = QPushButton(DocumentWindow)
        self.remove.setObjectName(u"remove")
        self.remove.setAutoDefault(False)

        self.tools.addWidget(self.remove)

        self.fill = QPushButton(DocumentWindow)
        self.fill.setObjectName(u"fill")
        self.fill.setAutoDefault(False)

        self.tools.addWidget(self.fill)

        self.order = QPushButton(DocumentWindow)
        self.order.setObjectName(u"order")
        self.order.setAutoDefault(False)

        self.tools.addWidget(self.order)


        self.layout_main.addLayout(self.tools)

        self.items = QTableWidget(DocumentWindow)
        self.items.setObjectName(u"items")
        self.items.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.items.setMinimumSize(QSize(810, 160))

        self.layout_main.addWidget(self.items)

        self.summary = QLabel(DocumentWindow)
        self.summary.setObjectName(u"summary")
        self.summary.setAlignment(Qt.AlignmentFlag.AlignRight)

        self.layout_main.addWidget(self.summary)

        self.notes = QHBoxLayout()
        self.notes.setObjectName(u"notes")
        self.label = QLabel(DocumentWindow)
        self.label.setObjectName(u"label")

        self.notes.addWidget(self.label)

        self.comment = QLineEdit(DocumentWindow)
        self.comment.setObjectName(u"comment")

        self.notes.addWidget(self.comment)


        self.layout_main.addLayout(self.notes)

        self.actions = QHBoxLayout()
        self.actions.setObjectName(u"actions")
        self.space = QSpacerItem(10, 10, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.actions.addItem(self.space)

        self.save = QPushButton(DocumentWindow)
        self.save.setObjectName(u"save")
        self.save.setAutoDefault(False)

        self.actions.addWidget(self.save)

        self.post = QPushButton(DocumentWindow)
        self.post.setObjectName(u"post")
        self.post.setAutoDefault(False)

        self.actions.addWidget(self.post)

        self.undo = QPushButton(DocumentWindow)
        self.undo.setObjectName(u"undo")
        self.undo.setAutoDefault(False)

        self.actions.addWidget(self.undo)

        self.cancel = QPushButton(DocumentWindow)
        self.cancel.setObjectName(u"cancel")
        self.cancel.setAutoDefault(False)

        self.actions.addWidget(self.cancel)


        self.layout_main.addLayout(self.actions)


        self.retranslateUi(DocumentWindow)

        QMetaObject.connectSlotsByName(DocumentWindow)
    # setupUi

    def retranslateUi(self, DocumentWindow):
        self.add.setText(QCoreApplication.translate("DocumentWindow", u"+ \u0414\u043e\u0431\u0430\u0432\u0438\u0442\u044c \u0441\u0442\u0440\u043e\u043a\u0443", None))
        self.pick.setText(QCoreApplication.translate("DocumentWindow", u"\u041f\u043e\u0434\u0431\u043e\u0440 \u0442\u043e\u0432\u0430\u0440\u043e\u0432", None))
        self.remove.setText(QCoreApplication.translate("DocumentWindow", u"\u0423\u0434\u0430\u043b\u0438\u0442\u044c \u0441\u0442\u0440\u043e\u043a\u0443", None))
        self.fill.setText(QCoreApplication.translate("DocumentWindow", u"\u0417\u0430\u043f\u043e\u043b\u043d\u0438\u0442\u044c \u043e\u043f\u0438\u0441\u044c", None))
        self.order.setText(QCoreApplication.translate("DocumentWindow", u"\u0418\u0437 \u0437\u0430\u043a\u0430\u0437\u0430", None))
        self.label.setText(QCoreApplication.translate("DocumentWindow", u"\u041a\u043e\u043c\u043c\u0435\u043d\u0442\u0430\u0440\u0438\u0439:", None))
        self.save.setText(QCoreApplication.translate("DocumentWindow", u"\u0417\u0430\u043f\u0438\u0441\u0430\u0442\u044c", None))
        self.post.setText(QCoreApplication.translate("DocumentWindow", u"\u041f\u0440\u043e\u0432\u0435\u0441\u0442\u0438 \u0438 \u0437\u0430\u043a\u0440\u044b\u0442\u044c", None))
        self.undo.setText(QCoreApplication.translate("DocumentWindow", u"\u041e\u0442\u043c\u0435\u043d\u0438\u0442\u044c \u043f\u0440\u043e\u0432\u0435\u0434\u0435\u043d\u0438\u0435", None))
        self.cancel.setText(QCoreApplication.translate("DocumentWindow", u"\u041e\u0442\u043c\u0435\u043d\u0430", None))
        pass
    # retranslateUi

