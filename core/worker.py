import time
from typing import Dict, List, Optional
from PyQt6.QtCore import QThread, pyqtSignal
from core.alert_manager import AlertManager
from core.database import DatabaseManager
from core.scanner import ping_host, scan_arp, scan_ports


class ScanWorker(QThread):
    scan_started = pyqtSignal()
    scan_finished = pyqtSignal(list)
    scan_error = pyqtSignal(str)

    def __init__(self, db: DatabaseManager, interval_seconds: int = 30):
        super().__init__()
        self.db = db
        self.alert_manager = AlertManager(db)
        self.interval_seconds = interval_seconds
        self.auto_scan_enabled = True
        self._running = True
        self._trigger_immediate = True
        self._scan_counter = 0

    def trigger_now(self) -> None:
        self._trigger_immediate = True

    def set_interval(self, seconds: int) -> None:
        self.interval_seconds = max(10, seconds)

    def set_auto_scan(self, enabled: bool) -> None:
        self.auto_scan_enabled = enabled

    def stop(self) -> None:
        self._running = False
        self.wait(3000)

    def run(self) -> None:
        last_scan_time = 0.0
        while self._running:
            now = time.monotonic()
            should_run = self._trigger_immediate or (
                self.auto_scan_enabled and (now - last_scan_time >= self.interval_seconds)
            )

            if should_run:
                self._trigger_immediate = False
                self.scan_started.emit()
                try:
                    scan_result = scan_arp()
                    self._scan_counter += 1

                    port_scans: Dict[str, List[int]] = {}
                    if self._scan_counter % 5 == 0:
                        trusted_macs = {
                            d["mac"] for d in self.db.get_all_devices() if d["is_trusted"]
                        }
                        for dev in scan_result.devices:
                            if dev.mac in trusted_macs:
                                port_scans[dev.mac] = scan_ports(dev.ip)

                    new_alerts = self.alert_manager.process_scan_results(
                        scan_result, port_scans=port_scans
                    )
                    self.scan_finished.emit(new_alerts)
                except Exception as exc:
                    self.scan_error.emit(str(exc))
                last_scan_time = time.monotonic()

            self.msleep(250)


class PortScanWorker(QThread):
    ports_scanned = pyqtSignal(str, list)
    scan_error = pyqtSignal(str)

    def __init__(self, mac: str, ip: str, ports: Optional[List[int]] = None):
        super().__init__()
        self.mac = mac
        self.ip = ip
        self.ports = ports

    def run(self) -> None:
        try:
            open_ports = scan_ports(self.ip, self.ports)
            self.ports_scanned.emit(self.mac, open_ports)
        except Exception as exc:
            self.scan_error.emit(str(exc))


class PingWorker(QThread):
    ping_finished = pyqtSignal(str, dict)

    def __init__(self, ip: str, count: int = 4):
        super().__init__()
        self.ip = ip
        self.count = count

    def run(self) -> None:
        result = ping_host(self.ip, count=self.count)
        self.ping_finished.emit(self.ip, result)