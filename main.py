import json
import sys

from PySide6.QtCore import Qt, QLibraryInfo, QTranslator
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox

from app.config import BASE_DIR, load_config
from app.ui.windows.login_window import LoginWindow
from app.ui.windows.main_window import MainWindow


def main() -> None:
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.styleHints().setColorScheme(Qt.ColorScheme.Light)

    translator = QTranslator()
    translator.load("qtbase_ru", QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath))
    app.installTranslator(translator)

    style = BASE_DIR / "resources" / "styles" / "main.qss"
    if style.is_file():
        app.setStyleSheet(style.read_text(encoding="utf-8"))

    try:
        config = load_config()
    except FileNotFoundError:
        QMessageBox.critical(None, "Ошибка запуска", "В папке приложения отсутствует config.json.")
        return
    except (json.JSONDecodeError, UnicodeDecodeError):
        QMessageBox.critical(None, "Ошибка запуска", "Проверьте формат JSON и кодировку UTF-8 в config.json.")
        return
    except OSError:
        QMessageBox.critical(None, "Ошибка запуска", "Не удалось прочитать config.json. Проверьте права доступа.")
        return
    except ValueError as e:
        QMessageBox.critical(None, "Ошибка запуска", str(e))
        return

    login = LoginWindow(config["database"])
    if login.exec() != QDialog.DialogCode.Accepted or login.user is None:
        return

    window = MainWindow(config["database"], login.user)
    window.showMaximized()
    app.exec()


if __name__ == "__main__":
    main()
