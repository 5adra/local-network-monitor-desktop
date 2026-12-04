import sys
from pathlib import Path
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QAction, QIcon
from PyQt6.QtWidgets import QMenu, QStyle, QSystemTrayIcon, QWidget
from core.i18n import i18n


def get_icon_path() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).resolve().parent.parent
    return base / "assets" / "icon.ico"


class NetworkTrayIcon(QSystemTrayIcon):
    show_window_requested = pyqtSignal()
    scan_now_requested = pyqtSignal()
    quit_requested = pyqtSignal()

    def __init__(self, parent: QWidget):
        icon_path = get_icon_path()
        if icon_path.exists():
            icon = QIcon(str(icon_path))
        else:
            icon = parent.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon)

        super().__init__(icon, parent)
        self.setToolTip("Local Network Monitor")

        menu = QMenu()
        self.show_action = QAction(self)
        self.show_action.triggered.connect(self.show_window_requested.emit)

        self.scan_action = QAction(self)
        self.scan_action.triggered.connect(self.scan_now_requested.emit)

        self.quit_action = QAction(self)
        self.quit_action.triggered.connect(self.quit_requested.emit)

        menu.addAction(self.show_action)
        menu.addAction(self.scan_action)
        menu.addSeparator()
        menu.addAction(self.quit_action)
        self.setContextMenu(menu)

        self.activated.connect(self._on_activated)
        i18n.language_changed.connect(self.retranslate_ui)
        self.retranslate_ui()

    def retranslate_ui(self) -> None:
        self.show_action.setText(i18n.t("tray_show"))
        self.scan_action.setText(i18n.t("tray_scan"))
        self.quit_action.setText(i18n.t("tray_quit"))

    def _on_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_window_requested.emit()

    def notify(self, title: str, message: str, severity: str = "INFO") -> None:
        icon_map = {
            "CRITICAL": QSystemTrayIcon.MessageIcon.Critical,
            "WARNING": QSystemTrayIcon.MessageIcon.Warning,
            "INFO": QSystemTrayIcon.MessageIcon.Information,
        }
        self.showMessage(
            title,
            message,
            icon_map.get(severity, QSystemTrayIcon.MessageIcon.Information),
            5000,
        )