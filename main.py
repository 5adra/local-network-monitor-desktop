import sys
from pathlib import Path
from PyQt6.QtGui import QFont, QFontDatabase, QIcon
from PyQt6.QtWidgets import QApplication
from core.database import DatabaseManager
from ui.main_window import MainWindow


def get_resource_dir() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


def load_app_fonts(base_dir: Path) -> None:
    fonts_dir = base_dir / "assets" / "fonts"
    loaded_family = None

    if fonts_dir.exists():
        for font_file in sorted(fonts_dir.glob("*.ttf")):
            font_id = QFontDatabase.addApplicationFont(str(font_file))
            if font_id != -1:
                families = QFontDatabase.applicationFontFamilies(font_id)
                if families and not loaded_family:
                    loaded_family = families[0]

    if loaded_family:
        QApplication.setFont(QFont(loaded_family, 10))


def main() -> None:
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    base_dir = get_resource_dir()
    load_app_fonts(base_dir)

    icon_path = base_dir / "assets" / "icon.ico"
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))

    qss_path = base_dir / "ui" / "styles.qss"
    if qss_path.exists():
        app.setStyleSheet(qss_path.read_text(encoding="utf-8"))

    db = DatabaseManager()
    window = MainWindow(db)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()