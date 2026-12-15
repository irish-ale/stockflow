# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'login_window.ui'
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
from PySide6.QtWidgets import (QApplication, QDialog, QGridLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QSizePolicy,
    QSpacerItem, QWidget)

class Ui_LoginWindow(object):
    def setupUi(self, LoginWindow):
        if not LoginWindow.objectName():
            LoginWindow.setObjectName(u"LoginWindow")
        LoginWindow.resize(540, 232)
        self.login_layout = QGridLayout(LoginWindow)
        self.login_layout.setObjectName(u"login_layout")
        self.login_layout.setHorizontalSpacing(12)
        self.login_layout.setVerticalSpacing(18)
        self.login_layout.setContentsMargins(24, 24, 24, 24)
        self.login_label = QLabel(LoginWindow)
        self.login_label.setObjectName(u"login_label")

        self.login_layout.addWidget(self.login_label, 0, 0, 1, 1)

        self.login = QLineEdit(LoginWindow)
        self.login.setObjectName(u"login")
        self.login.setMaxLength(50)

        self.login_layout.addWidget(self.login, 0, 1, 1, 1)

        self.password_label = QLabel(LoginWindow)
        self.password_label.setObjectName(u"password_label")

        self.login_layout.addWidget(self.password_label, 1, 0, 1, 1)

        self.password = QLineEdit(LoginWindow)
        self.password.setObjectName(u"password")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)

        self.login_layout.addWidget(self.password, 1, 1, 1, 1)

        self.vertical_space = QSpacerItem(1, 4, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.login_layout.addItem(self.vertical_space, 2, 0, 1, 2)

        self.buttons_layout = QHBoxLayout()
        self.buttons_layout.setSpacing(14)
        self.buttons_layout.setObjectName(u"buttons_layout")
        self.horizontal_space = QSpacerItem(1, 1, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.buttons_layout.addItem(self.horizontal_space)

        self.sign_in = QPushButton(LoginWindow)
        self.sign_in.setObjectName(u"sign_in")

        self.buttons_layout.addWidget(self.sign_in)

        self.cancel = QPushButton(LoginWindow)
        self.cancel.setObjectName(u"cancel")
        self.cancel.setAutoDefault(False)

        self.buttons_layout.addWidget(self.cancel)


        self.login_layout.addLayout(self.buttons_layout, 3, 0, 1, 2)

#if QT_CONFIG(shortcut)
        self.login_label.setBuddy(self.login)
        self.password_label.setBuddy(self.password)
#endif // QT_CONFIG(shortcut)

        self.retranslateUi(LoginWindow)

        self.sign_in.setDefault(True)


        QMetaObject.connectSlotsByName(LoginWindow)
    # setupUi

    def retranslateUi(self, LoginWindow):
        LoginWindow.setWindowTitle(QCoreApplication.translate("LoginWindow", u"\u0418\u043d\u0444\u043e\u0440\u043c\u0430\u0446\u0438\u043e\u043d\u043d\u0430\u044f \u0441\u0438\u0441\u0442\u0435\u043c\u0430 \u0443\u0447\u0435\u0442\u0430 \u0442\u043e\u0432\u0430\u0440\u043e\u0432 - \u0432\u0445\u043e\u0434 \u0432 \u0441\u0438\u0441\u0442\u0435\u043c\u0443", None))
        self.login_label.setText(QCoreApplication.translate("LoginWindow", u"\u041b\u043e\u0433\u0438\u043d:", None))
        self.password_label.setText(QCoreApplication.translate("LoginWindow", u"\u041f\u0430\u0440\u043e\u043b\u044c:", None))
        self.sign_in.setText(QCoreApplication.translate("LoginWindow", u"\u0412\u043e\u0439\u0442\u0438", None))
        self.cancel.setText(QCoreApplication.translate("LoginWindow", u"\u041e\u0442\u043c\u0435\u043d\u0430", None))
    # retranslateUi

