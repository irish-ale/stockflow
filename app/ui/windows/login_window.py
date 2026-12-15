import psycopg
from PySide6.QtWidgets import QDialog, QMessageBox

from app.services.auth_service import AuthService
from app.ui.generated.ui_login_window import Ui_LoginWindow


class LoginWindow(QDialog):
    def __init__(self, db_config: dict) -> None:
        super().__init__()
        self.ui = Ui_LoginWindow()
        self.ui.setupUi(self)
        self.service = AuthService(db_config)
        self.user = None

        self.ui.sign_in.clicked.connect(self.sign_in)
        self.ui.cancel.clicked.connect(self.reject)
        self.ui.login.setFocus()

    def sign_in(self) -> None:
        login = self.ui.login.text().strip()
        password = self.ui.password.text()

        try:
            self.user = self.service.login(login, password)
            self.accept()
        except ValueError as e:
            QMessageBox.warning(self, "Вход в систему", str(e))
            if login:
                self.ui.password.setFocus()
            else:
                self.ui.login.setFocus()
        except psycopg.errors.UndefinedTable:
            QMessageBox.warning(self, "Ошибка входа", "В базе данных отсутствуют таблицы пользователей или ролей.")
        except psycopg.errors.InsufficientPrivilege:
            QMessageBox.warning(self, "Ошибка входа", "Нет доступа к таблицам пользователей и ролей.")
        except psycopg.OperationalError:
            QMessageBox.warning(self, "Ошибка подключения", "Проверьте доступность сервера и параметры в config.json.")
        except psycopg.Error:
            QMessageBox.warning(self, "Ошибка входа", "Не удалось получить данные пользователя из базы.")
        finally:
            self.ui.password.clear()
