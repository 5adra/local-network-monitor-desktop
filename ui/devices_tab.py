from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QAction, QColor
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMenu,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
from core.database import DatabaseManager
from core.i18n import i18n
from core.scanner import get_lan_interface_and_subnet, send_wake_on_lan
from core.worker import PingWorker, PortScanWorker


class DevicesTab(QWidget):
    manual_scan_requested = pyqtSignal()
    interval_changed = pyqtSignal(int)
    auto_scan_toggled = pyqtSignal(bool)
    devices_updated = pyqtSignal()

    def __init__(self, db: DatabaseManager):
        super().__init__()
        self.db = db
        self._active_workers = []
        self._is_scanning = False
        _, self._subnet = get_lan_interface_and_subnet()
        self._setup_ui()
        i18n.language_changed.connect(self.retranslate_ui)
        self.retranslate_ui()
        self.refresh_table()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(12)

        # نوار ابزار و جستجو
        top_bar = QHBoxLayout()
        top_bar.setSpacing(8)

        self.subnet_label = QLabel()
        self.subnet_label.setObjectName("statCard")

        self.search_input = QLineEdit()
        self.search_input.setObjectName("searchInput")
        self.search_input.setMinimumWidth(240)
        self.search_input.setClearButtonEnabled(True)
        self.search_input.textChanged.connect(self.refresh_table)

        self.status_label = QLabel()
        self.status_label.setStyleSheet("color: #38bdf8; font-weight: bold;")

        self.auto_checkbox = QCheckBox()
        self.auto_checkbox.setChecked(True)
        self.auto_checkbox.toggled.connect(self.auto_scan_toggled.emit)

        self.interval_combo = QComboBox()
        for val in (15, 30, 60, 300):
            self.interval_combo.addItem("", val)
        self.interval_combo.setCurrentIndex(1)
        self.interval_combo.currentIndexChanged.connect(self._on_interval_change)

        self.export_btn = QPushButton()
        export_menu = QMenu(self)
        self.export_csv_action = QAction(self)
        self.export_csv_action.triggered.connect(lambda: self._export_devices("csv"))
        self.export_json_action = QAction(self)
        self.export_json_action.triggered.connect(lambda: self._export_devices("json"))
        export_menu.addAction(self.export_csv_action)
        export_menu.addAction(self.export_json_action)
        self.export_btn.setMenu(export_menu)

        self.scan_btn = QPushButton()
        self.scan_btn.setObjectName("primaryBtn")
        self.scan_btn.clicked.connect(self.manual_scan_requested.emit)

        top_bar.addWidget(self.subnet_label)
        top_bar.addWidget(self.search_input, stretch=1)
        top_bar.addWidget(self.status_label)
        top_bar.addWidget(self.auto_checkbox)
        top_bar.addWidget(self.interval_combo)
        top_bar.addWidget(self.export_btn)
        top_bar.addWidget(self.scan_btn)
        layout.addLayout(top_bar)

        # جدول دستگاهها
        self.table = QTableWidget(0, 8)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(self.table)

    def retranslate_ui(self) -> None:
        self.subnet_label.setText(i18n.t("subnet_label", subnet=self._subnet))
        self.search_input.setPlaceholderText(i18n.t("search_placeholder"))
        self.status_label.setText(
            i18n.t("status_scanning" if self._is_scanning else "status_ready")
        )
        self.auto_checkbox.setText(i18n.t("auto_scan"))

        interval_keys = ["interval_15s", "interval_30s", "interval_1m", "interval_5m"]
        for idx, key in enumerate(interval_keys):
            self.interval_combo.setItemText(idx, i18n.t(key))

        self.export_btn.setText(i18n.t("export_report"))
        self.export_csv_action.setText(i18n.t("export_csv"))
        self.export_json_action.setText(i18n.t("export_json"))
        self.scan_btn.setText(i18n.t("scan_now"))

        self.table.setHorizontalHeaderLabels([
            i18n.t("col_status"),
            i18n.t("col_ip"),
            i18n.t("col_mac"),
            i18n.t("col_vendor"),
            i18n.t("col_name"),
            i18n.t("col_trust"),
            i18n.t("col_ports"),
            i18n.t("col_actions"),
        ])
        self.refresh_table()

    def _on_interval_change(self) -> None:
        seconds = self.interval_combo.currentData()
        if seconds:
            self.interval_changed.emit(int(seconds))

    def set_scanning_state(self, is_scanning: bool) -> None:
        self._is_scanning = is_scanning
        self.scan_btn.setEnabled(not is_scanning)
        self.status_label.setText(
            i18n.t("status_scanning" if is_scanning else "status_ready")
        )

    def refresh_table(self) -> None:
        query = self.search_input.text().strip().lower()
        devices = self.db.get_all_devices()

        if query:
            devices = [
                d for d in devices
                if query in d["ip"].lower()
                or query in d["mac"].lower()
                or query in d.get("vendor", "").lower()
                or query in d["hostname"].lower()
                or query in d["custom_name"].lower()
            ]

        self.table.setRowCount(0)
        for row_idx, dev in enumerate(devices):
            self.table.insertRow(row_idx)
            self.table.setRowHeight(row_idx, 44)

            status_text = i18n.t("online" if dev["is_online"] else "offline")
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            status_item.setForeground(QColor("#22c55e" if dev["is_online"] else "#ef4444"))
            self.table.setItem(row_idx, 0, status_item)

            ip_item = QTableWidgetItem(dev["ip"])
            ip_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row_idx, 1, ip_item)

            mac_item = QTableWidgetItem(dev["mac"])
            mac_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row_idx, 2, mac_item)

            vendor_item = QTableWidgetItem(dev.get("vendor", "Unknown"))
            vendor_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            vendor_item.setForeground(QColor("#94a3b8"))
            self.table.setItem(row_idx, 3, vendor_item)

            name_display = dev["custom_name"] if dev["custom_name"] else dev["hostname"]
            if dev["custom_name"] and dev["hostname"] != "Unknown":
                name_display = f"{dev['custom_name']} ({dev['hostname']})"
            self.table.setItem(row_idx, 4, QTableWidgetItem(name_display))

            trust_text = i18n.t("trusted" if dev["is_trusted"] else "untrusted")
            trust_item = QTableWidgetItem(trust_text)
            trust_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            trust_item.setForeground(QColor("#38bdf8" if dev["is_trusted"] else "#f59e0b"))
            self.table.setItem(row_idx, 5, trust_item)

            ports_str = ", ".join(map(str, dev["open_ports"])) if dev["open_ports"] else "-"
            ports_item = QTableWidgetItem(ports_str)
            ports_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row_idx, 6, ports_item)

            actions_widget = QWidget()
            actions_widget.setStyleSheet("background: transparent;")
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(4, 2, 4, 2)
            actions_layout.setSpacing(4)

            rename_btn = QPushButton(i18n.t("btn_rename"))
            rename_btn.setObjectName("tableActionBtn")
            rename_btn.setToolTip(i18n.t("tip_rename"))
            rename_btn.clicked.connect(lambda _, d=dev: self._rename_device(d))

            trust_btn = QPushButton(i18n.t("btn_untrust" if dev["is_trusted"] else "btn_trust"))
            trust_btn.setObjectName("tableActionBtn")
            trust_btn.setToolTip(i18n.t("tip_trust"))
            trust_btn.clicked.connect(lambda _, d=dev: self._toggle_trust(d))

            port_btn = QPushButton(i18n.t("btn_ports"))
            port_btn.setObjectName("tableActionBtn")
            port_btn.setToolTip(i18n.t("tip_ports"))
            port_btn.clicked.connect(lambda _, d=dev: self._scan_device_ports(d))

            ping_btn = QPushButton(i18n.t("btn_ping"))
            ping_btn.setObjectName("tableActionBtn")
            ping_btn.setToolTip(i18n.t("tip_ping"))
            ping_btn.clicked.connect(lambda _, d=dev: self._ping_device(d))

            wol_btn = QPushButton(i18n.t("btn_wol"))
            wol_btn.setObjectName("tableActionBtn")
            wol_btn.setToolTip(i18n.t("tip_wol"))
            wol_btn.clicked.connect(lambda _, d=dev: self._wake_device(d))

            actions_layout.addWidget(rename_btn)
            actions_layout.addWidget(trust_btn)
            actions_layout.addWidget(port_btn)
            actions_layout.addWidget(ping_btn)
            actions_layout.addWidget(wol_btn)
            self.table.setCellWidget(row_idx, 7, actions_widget)

    def _rename_device(self, dev: dict) -> None:
        current = dev["custom_name"] or dev["hostname"]
        new_name, ok = QInputDialog.getText(
            self,
            i18n.t("rename_title"),
            i18n.t("rename_prompt", ip=dev["ip"], mac=dev["mac"]),
            text=current,
        )
        if ok:
            self.db.set_device_custom_name(dev["mac"], new_name)
            self.refresh_table()
            self.devices_updated.emit()

    def _toggle_trust(self, dev: dict) -> None:
        self.db.set_device_trusted(dev["mac"], not dev["is_trusted"])
        self.refresh_table()
        self.devices_updated.emit()

    def _scan_device_ports(self, dev: dict) -> None:
        if not dev["is_online"]:
            QMessageBox.warning(self, i18n.t("offline_title"), i18n.t("offline_msg"))
            return
        self.status_label.setText(i18n.t("status_port_scanning", ip=dev["ip"]))
        worker = PortScanWorker(dev["mac"], dev["ip"])
        worker.ports_scanned.connect(self._on_ports_scanned)
        worker.finished.connect(lambda: self._active_workers.remove(worker))
        self._active_workers.append(worker)
        worker.start()

    def _on_ports_scanned(self, mac: str, open_ports: list) -> None:
        existing = self.db.get_device(mac)
        if existing:
            self.db.upsert_device(
                mac=mac,
                ip=existing["ip"],
                hostname=existing["hostname"],
                is_online=existing["is_online"],
                open_ports=open_ports,
            )
        self.status_label.setText(i18n.t("status_port_done"))
        self.refresh_table()

    def _ping_device(self, dev: dict) -> None:
        self.status_label.setText(i18n.t("status_pinging", ip=dev["ip"]))
        worker = PingWorker(dev["ip"], count=4)
        worker.ping_finished.connect(self._on_ping_finished)
        worker.finished.connect(lambda: self._active_workers.remove(worker))
        self._active_workers.append(worker)
        worker.start()

    def _on_ping_finished(self, ip: str, result: dict) -> None:
        self.status_label.setText(i18n.t("status_ready"))
        if result["success"]:
            summary = i18n.t(
                "ping_summary",
                ip=ip,
                loss=result["loss_pct"],
                min=result["min_ms"],
                avg=result["avg_ms"],
                max=result["max_ms"],
            )
            QMessageBox.information(self, i18n.t("ping_title", ip=ip), summary)
        else:
            QMessageBox.warning(
                self, i18n.t("ping_fail_title", ip=ip), i18n.t("ping_fail_msg", ip=ip)
            )

    def _wake_device(self, dev: dict) -> None:
        try:
            send_wake_on_lan(dev["mac"])
            QMessageBox.information(
                self, i18n.t("wol_title"), i18n.t("wol_msg", mac=dev["mac"])
            )
        except Exception as exc:
            QMessageBox.critical(self, i18n.t("wol_err_title"), str(exc))

    def _export_devices(self, fmt: str) -> None:
        ext = "CSV (*.csv)" if fmt == "csv" else "JSON (*.json)"
        default_name = f"network_devices.{fmt}"
        path, _ = QFileDialog.getSaveFileName(
            self, i18n.t("save_devices_dialog"), default_name, ext
        )
        if not path:
            return
        if fmt == "csv":
            self.db.export_devices_csv(path)
        else:
            self.db.export_devices_json(path)
        QMessageBox.information(
            self, i18n.t("export_ok_title"), i18n.t("export_ok_msg", path=path)
        )