# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'card_window.ui'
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
from PySide6.QtWidgets import (QApplication, QDialog, QFormLayout, QHBoxLayout,
    QPushButton, QSizePolicy, QSpacerItem, QVBoxLayout,
    QWidget)

class Ui_CardWindow(object):
    def setupUi(self, CardWindow):
        if not CardWindow.objectName():
            CardWindow.setObjectName(u"CardWindow")
        CardWindow.resize(600, 200)
        self.layout_main = QVBoxLayout(CardWindow)
        self.layout_main.setSpacing(14)
        self.layout_main.setObjectName(u"layout_main")
        self.fields = QFormLayout()
        self.fields.setObjectName(u"fields")
        self.fields.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)

        self.layout_main.addLayout(self.fields)

        self.actions = QHBoxLayout()
        self.actions.setObjectName(u"actions")
        self.space = QSpacerItem(10, 10, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.actions.addItem(self.space)

        self.save = QPushButton(CardWindow)
        self.save.setObjectName(u"save")
        self.save.setAutoDefault(False)

        self.actions.addWidget(self.save)

        self.cancel = QPushButton(CardWindow)
        self.cancel.setObjectName(u"cancel")
        self.cancel.setAutoDefault(False)

        self.actions.addWidget(self.cancel)


        self.layout_main.addLayout(self.actions)


        self.retranslateUi(CardWindow)

        QMetaObject.connectSlotsByName(CardWindow)
    # setupUi

    def retranslateUi(self, CardWindow):
        self.save.setText(QCoreApplication.translate("CardWindow", u"\u0417\u0430\u043f\u0438\u0441\u0430\u0442\u044c", None))
        self.cancel.setText(QCoreApplication.translate("CardWindow", u"\u041e\u0442\u043c\u0435\u043d\u0430", None))
        pass
    # retranslateUi

