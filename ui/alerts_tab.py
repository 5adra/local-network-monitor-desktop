from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMenu,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)
from core.database import DatabaseManager
from core.i18n import i18n

SEVERITY_COLORS = {
    "CRITICAL": "#ef4444",
    "WARNING": "#f59e0b",
    "INFO": "#38bdf8",
}


class AlertsTab(QWidget):
    alerts_updated = pyqtSignal()

    def __init__(self, db: DatabaseManager):
        super().__init__()
        self.db = db
        self._setup_ui()
        i18n.language_changed.connect(self.retranslate_ui)
        self.retranslate_ui()
        self.refresh_alerts()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(12)

        top_bar = QHBoxLayout()
        self.unread_only_cb = QCheckBox()
        self.unread_only_cb.toggled.connect(self.refresh_alerts)

        self.export_btn = QPushButton()
        export_menu = QMenu(self)
        self.export_csv_action = QAction(self)
        self.export_csv_action.triggered.connect(lambda: self._export_alerts("csv"))
        self.export_json_action = QAction(self)
        self.export_json_action.triggered.connect(lambda: self._export_alerts("json"))
        export_menu.addAction(self.export_csv_action)
        export_menu.addAction(self.export_json_action)
        self.export_btn.setMenu(export_menu)

        self.mark_all_btn = QPushButton()
        self.mark_all_btn.setObjectName("primaryBtn")
        self.mark_all_btn.clicked.connect(self._mark_all_read)

        self.clear_btn = QPushButton()
        self.clear_btn.setObjectName("dangerBtn")
        self.clear_btn.clicked.connect(self._clear_all)

        top_bar.addWidget(self.unread_only_cb)
        top_bar.addStretch()
        top_bar.addWidget(self.export_btn)
        top_bar.addWidget(self.mark_all_btn)
        top_bar.addWidget(self.clear_btn)
        layout.addLayout(top_bar)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.container = QWidget()
        self.cards_layout = QVBoxLayout(self.container)
        self.cards_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.cards_layout.setSpacing(10)
        self.scroll_area.setWidget(self.container)
        layout.addWidget(self.scroll_area)

    def retranslate_ui(self) -> None:
        self.unread_only_cb.setText(i18n.t("unread_only"))
        self.export_btn.setText(i18n.t("export_alerts"))
        self.export_csv_action.setText(i18n.t("export_csv"))
        self.export_json_action.setText(i18n.t("export_json"))
        self.mark_all_btn.setText(i18n.t("mark_all_read"))
        self.clear_btn.setText(i18n.t("clear_history"))
        self.refresh_alerts()

    def refresh_alerts(self) -> None:
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        alerts = self.db.get_alerts(unread_only=self.unread_only_cb.isChecked())
        if not alerts:
            empty_label = QLabel(i18n.t("no_alerts"))
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_label.setStyleSheet("color: #64748b; font-size: 14px; padding: 30px;")
            self.cards_layout.addWidget(empty_label)
            return

        for alert in alerts:
            card = self._build_alert_card(alert)
            self.cards_layout.addWidget(card)

    def _build_alert_card(self, alert: dict) -> QFrame:
        card = QFrame()
        card.setObjectName("alertCard")
        sev = alert["severity"]
        color = SEVERITY_COLORS.get(sev, "#38bdf8")
        border_side = "border-right" if i18n.is_rtl else "border-left"
        border_width = "2px" if not alert["is_read"] else "1px"
        card.setStyleSheet(
            f"QFrame#alertCard {{ {border_side}: 5px solid {color}; border-width: {border_width}; }}"
        )

        card_layout = QHBoxLayout(card)
        card_layout.setContentsMargins(12, 10, 12, 10)

        text_layout = QVBoxLayout()
        header_row = QHBoxLayout()

        sev_text = i18n.t(f"sev_{sev}")
        badge = QLabel(f"[{sev_text}]")
        badge.setStyleSheet(f"color: {color}; font-weight: bold; background: transparent;")

        title_lbl = QLabel(alert["title"])
        title_lbl.setStyleSheet("font-weight: bold; font-size: 14px; color: #f8fafc; background: transparent;")

        time_lbl = QLabel(alert["timestamp"])
        time_lbl.setStyleSheet("color: #94a3b8; font-size: 12px; background: transparent;")

        header_row.addWidget(badge)
        header_row.addWidget(title_lbl)
        header_row.addStretch()
        header_row.addWidget(time_lbl)

        msg_lbl = QLabel(alert["message"])
        msg_lbl.setStyleSheet("color: #cbd5e1; background: transparent;")
        msg_lbl.setWordWrap(True)

        text_layout.addLayout(header_row)
        text_layout.addWidget(msg_lbl)
        card_layout.addLayout(text_layout, stretch=1)

        if not alert["is_read"]:
            read_btn = QPushButton(i18n.t("mark_read"))
            read_btn.clicked.connect(lambda _, aid=alert["id"]: self._mark_one_read(aid))
            card_layout.addWidget(read_btn)

        return card

    def _mark_one_read(self, alert_id: int) -> None:
        self.db.mark_alert_read(alert_id)
        self.refresh_alerts()
        self.alerts_updated.emit()

    def _mark_all_read(self) -> None:
        self.db.mark_all_alerts_read()
        self.refresh_alerts()
        self.alerts_updated.emit()

    def _clear_all(self) -> None:
        reply = QMessageBox.question(
            self, i18n.t("clear_confirm_title"), i18n.t("clear_confirm_msg")
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.db.clear_alerts()
            self.refresh_alerts()
            self.alerts_updated.emit()

    def _export_alerts(self, fmt: str) -> None:
        ext = "CSV (*.csv)" if fmt == "csv" else "JSON (*.json)"
        default_name = f"network_alerts.{fmt}"
        path, _ = QFileDialog.getSaveFileName(
            self, i18n.t("save_alerts_dialog"), default_name, ext
        )
        if not path:
            return
        if fmt == "csv":
            self.db.export_alerts_csv(path)
        else:
            self.db.export_alerts_json(path)
        QMessageBox.information(
            self, i18n.t("export_ok_title"), i18n.t("export_ok_msg", path=path)
        )