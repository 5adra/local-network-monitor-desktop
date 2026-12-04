from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCloseEvent
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)
from core.database import DatabaseManager
from core.i18n import i18n
from core.worker import ScanWorker
from ui.alerts_tab import AlertsTab
from ui.devices_tab import DevicesTab
from ui.tray_icon import NetworkTrayIcon


class MainWindow(QMainWindow):
    def __init__(self, db: DatabaseManager):
        super().__init__()
        self.db = db
        self._force_quit = False
        self._tray_hint_shown = False

        self.resize(1160, 720)
        self._setup_ui()

        # آیکون کنار ساعت ویندوز
        self.tray = NetworkTrayIcon(self)
        self.tray.show_window_requested.connect(self._restore_window)
        self.tray.scan_now_requested.connect(self._trigger_scan)
        self.tray.quit_requested.connect(self._quit_application)
        self.tray.show()

        # ترد اسکن پسزمینه
        self.worker = ScanWorker(self.db, interval_seconds=30)
        self.worker.scan_started.connect(lambda: self.devices_tab.set_scanning_state(True))
        self.worker.scan_finished.connect(self._on_scan_finished)
        self.worker.scan_error.connect(self._on_scan_error)

        # اتصال رویدادها
        self.devices_tab.manual_scan_requested.connect(self._trigger_scan)
        self.devices_tab.interval_changed.connect(self.worker.set_interval)
        self.devices_tab.auto_scan_toggled.connect(self.worker.set_auto_scan)
        self.devices_tab.devices_updated.connect(self._refresh_kpis)
        self.alerts_tab.alerts_updated.connect(self._refresh_kpis)

        i18n.language_changed.connect(self.retranslate_ui)
        self.retranslate_ui()
        self._refresh_kpis()
        self.worker.start()

    def _create_kpi_card(self, value_obj_name: str):
        card = QFrame()
        card.setObjectName("kpiCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 12, 16, 12)
        card_layout.setSpacing(4)

        title_lbl = QLabel()
        title_lbl.setObjectName("kpiTitle")
        title_lbl.setStyleSheet("background: transparent;")

        val_lbl = QLabel("0")
        val_lbl.setObjectName(value_obj_name)
        val_lbl.setStyleSheet("background: transparent;")

        card_layout.addWidget(title_lbl)
        card_layout.addWidget(val_lbl)
        return card, title_lbl, val_lbl

    def _setup_ui(self) -> None:
        central = QWidget()
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(16, 16, 16, 16)
        root_layout.setSpacing(14)

        # ۱. هدر بالای برنامه
        header_frame = QFrame()
        header_frame.setObjectName("appHeader")
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(18, 14, 18, 14)

        titles_box = QVBoxLayout()
        titles_box.setSpacing(2)
        self.header_title = QLabel()
        self.header_title.setObjectName("headerTitle")
        self.header_title.setStyleSheet("background: transparent;")

        self.header_subtitle = QLabel()
        self.header_subtitle.setObjectName("headerSubtitle")
        self.header_subtitle.setStyleSheet("background: transparent;")

        titles_box.addWidget(self.header_title)
        titles_box.addWidget(self.header_subtitle)

        self.lang_btn = QPushButton()
        self.lang_btn.setObjectName("langBtn")
        self.lang_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.lang_btn.clicked.connect(i18n.toggle_language)

        header_layout.addLayout(titles_box)
        header_layout.addStretch()
        header_layout.addWidget(self.lang_btn)
        root_layout.addWidget(header_frame)

        # ۲. ردیف ۴ کارت آمار (KPI Cards)
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(12)

        c1, self.kpi_total_title, self.kpi_total_val = self._create_kpi_card("kpiValue")
        c2, self.kpi_online_title, self.kpi_online_val = self._create_kpi_card("kpiValueGreen")
        c3, self.kpi_trusted_title, self.kpi_trusted_val = self._create_kpi_card("kpiValueBlue")
        c4, self.kpi_unread_title, self.kpi_unread_val = self._create_kpi_card("kpiValueAmber")

        kpi_row.addWidget(c1)
        kpi_row.addWidget(c2)
        kpi_row.addWidget(c3)
        kpi_row.addWidget(c4)
        root_layout.addLayout(kpi_row)

        # ۳. تبهای اصلی
        self.tabs = QTabWidget()
        self.devices_tab = DevicesTab(self.db)
        self.alerts_tab = AlertsTab(self.db)

        self.tabs.addTab(self.devices_tab, "")
        self.tabs.addTab(self.alerts_tab, "")
        root_layout.addWidget(self.tabs, stretch=1)

        self.setCentralWidget(central)

    def retranslate_ui(self) -> None:
        direction = Qt.LayoutDirection.RightToLeft if i18n.is_rtl else Qt.LayoutDirection.LeftToRight
        QApplication.setLayoutDirection(direction)
        self.setLayoutDirection(direction)
        self.tabs.setLayoutDirection(direction)
        self.devices_tab.setLayoutDirection(direction)
        self.alerts_tab.setLayoutDirection(direction)

        self.setWindowTitle(i18n.t("app_title"))
        self.header_title.setText(i18n.t("app_title"))
        self.header_subtitle.setText(i18n.t("app_subtitle"))
        self.lang_btn.setText(i18n.t("lang_switch_btn"))

        self.kpi_total_title.setText(i18n.t("kpi_total"))
        self.kpi_online_title.setText(i18n.t("kpi_online"))
        self.kpi_trusted_title.setText(i18n.t("kpi_trusted"))
        self.kpi_unread_title.setText(i18n.t("kpi_unread"))

        self.tabs.setTabText(0, i18n.t("tab_devices"))
        self._refresh_kpis()

    def _refresh_kpis(self) -> None:
        devices = self.db.get_all_devices()
        total = len(devices)
        online = sum(1 for d in devices if d["is_online"])
        trusted = sum(1 for d in devices if d["is_trusted"])
        unread = self.db.get_unread_count()

        self.kpi_total_val.setText(str(total))
        self.kpi_online_val.setText(str(online))
        self.kpi_trusted_val.setText(str(trusted))
        self.kpi_unread_val.setText(str(unread))

        tab_title = (
            i18n.t("tab_alerts_count", count=unread)
            if unread > 0
            else i18n.t("tab_alerts")
        )
        self.tabs.setTabText(1, tab_title)

    def _trigger_scan(self) -> None:
        self.worker.trigger_now()

    def _on_scan_finished(self, new_alerts: list) -> None:
        self.devices_tab.set_scanning_state(False)
        self.devices_tab.refresh_table()
        self.alerts_tab.refresh_alerts()
        self._refresh_kpis()

        for alert in new_alerts:
            if alert["severity"] in ("WARNING", "CRITICAL"):
                self.tray.notify(alert["title"], alert["message"], alert["severity"])

    def _on_scan_error(self, error_msg: str) -> None:
        self.devices_tab.set_scanning_state(False)
        self.devices_tab.status_label.setText(i18n.t("status_error", err=error_msg))

    def _restore_window(self) -> None:
        self.showNormal()
        self.activateWindow()

    def _quit_application(self) -> None:
        self._force_quit = True
        self.worker.stop()
        self.tray.hide()
        QApplication.quit()

    def closeEvent(self, event: QCloseEvent) -> None:
        if self._force_quit:
            event.accept()
            return
        event.ignore()
        self.hide()
        if not self._tray_hint_shown:
            self.tray.notify(
                i18n.t("tray_bg_title"),
                i18n.t("tray_bg_msg"),
                "INFO",
            )
            self._tray_hint_shown = True