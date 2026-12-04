import csv
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

import sys

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "data" / "network_monitor.db"
DEFAULT_DB_PATH = BASE_DIR / "data" / "network_monitor.db"


class DatabaseManager:
    def __init__(self, db_path: Path = DEFAULT_DB_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS devices (
                    mac TEXT PRIMARY KEY,
                    ip TEXT NOT NULL,
                    hostname TEXT DEFAULT 'Unknown',
                    vendor TEXT DEFAULT 'Unknown',
                    custom_name TEXT DEFAULT '',
                    is_trusted INTEGER DEFAULT 0,
                    is_online INTEGER DEFAULT 1,
                    open_ports TEXT DEFAULT '[]',
                    first_seen TEXT NOT NULL,
                    last_seen TEXT NOT NULL
                )
            """)
            cols = [row["name"] for row in conn.execute("PRAGMA table_info(devices)").fetchall()]
            if "vendor" not in cols:
                conn.execute("ALTER TABLE devices ADD COLUMN vendor TEXT DEFAULT 'Unknown'")

            conn.execute("""
                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    title TEXT NOT NULL,
                    message TEXT NOT NULL,
                    device_mac TEXT,
                    is_read INTEGER DEFAULT 0
                )
            """)
            conn.commit()

    def get_all_devices(self) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM devices ORDER BY is_online DESC, ip ASC"
            ).fetchall()
        devices = []
        for row in rows:
            item = dict(row)
            item["open_ports"] = json.loads(item["open_ports"] or "[]")
            item["is_trusted"] = bool(item["is_trusted"])
            item["is_online"] = bool(item["is_online"])
            item["vendor"] = item.get("vendor") or "Unknown"
            devices.append(item)
        return devices

    def get_device(self, mac: str) -> Optional[Dict[str, Any]]:
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM devices WHERE mac = ?", (mac.upper(),)
            ).fetchone()
        if not row:
            return None
        item = dict(row)
        item["open_ports"] = json.loads(item["open_ports"] or "[]")
        item["is_trusted"] = bool(item["is_trusted"])
        item["is_online"] = bool(item["is_online"])
        item["vendor"] = item.get("vendor") or "Unknown"
        return item

    def upsert_device(
        self,
        mac: str,
        ip: str,
        hostname: str = "Unknown",
        vendor: Optional[str] = None,
        is_online: bool = True,
        open_ports: Optional[List[int]] = None,
        is_trusted: Optional[bool] = None,
    ) -> None:
        mac = mac.upper()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        existing = self.get_device(mac)

        with self._get_connection() as conn:
            if existing is None:
                ports_json = json.dumps(open_ports or [])
                trusted_val = 1 if is_trusted else 0
                final_vendor = vendor or "Unknown"
                conn.execute(
                    """
                    INSERT INTO devices (mac, ip, hostname, vendor, custom_name, is_trusted, is_online, open_ports, first_seen, last_seen)
                    VALUES (?, ?, ?, ?, '', ?, ?, ?, ?, ?)
                    """,
                    (mac, ip, hostname, final_vendor, trusted_val, int(is_online), ports_json, now, now),
                )
            else:
                final_hostname = hostname if hostname != "Unknown" else existing["hostname"]
                final_vendor = vendor if (vendor and vendor != "Unknown") else existing["vendor"]
                final_ports = json.dumps(open_ports) if open_ports is not None else json.dumps(existing["open_ports"])
                final_trusted = int(is_trusted) if is_trusted is not None else int(existing["is_trusted"])
                conn.execute(
                    """
                    UPDATE devices
                    SET ip = ?, hostname = ?, vendor = ?, is_trusted = ?, is_online = ?, open_ports = ?, last_seen = ?
                    WHERE mac = ?
                    """,
                    (ip, final_hostname, final_vendor, final_trusted, int(is_online), final_ports, now, mac),
                )
            conn.commit()

    def set_device_trusted(self, mac: str, is_trusted: bool) -> None:
        with self._get_connection() as conn:
            conn.execute(
                "UPDATE devices SET is_trusted = ? WHERE mac = ?",
                (int(is_trusted), mac.upper()),
            )
            conn.commit()

    def set_device_custom_name(self, mac: str, custom_name: str) -> None:
        with self._get_connection() as conn:
            conn.execute(
                "UPDATE devices SET custom_name = ? WHERE mac = ?",
                (custom_name.strip(), mac.upper()),
            )
            conn.commit()

    def mark_offline_devices(self, online_macs: Set[str]) -> List[Dict[str, Any]]:
        normalized_online = {m.upper() for m in online_macs}
        went_offline: List[Dict[str, Any]] = []

        for dev in self.get_all_devices():
            if dev["is_online"] and dev["mac"] not in normalized_online:
                went_offline.append(dev)
                with self._get_connection() as conn:
                    conn.execute(
                        "UPDATE devices SET is_online = 0 WHERE mac = ?",
                        (dev["mac"],),
                    )
                    conn.commit()
        return went_offline

    def add_alert(
        self, severity: str, title: str, message: str, device_mac: Optional[str] = None
    ) -> Dict[str, Any]:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        sev = severity.upper()
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO alerts (timestamp, severity, title, message, device_mac, is_read)
                VALUES (?, ?, ?, ?, ?, 0)
                """,
                (now, sev, title, message, device_mac),
            )
            alert_id = cursor.lastrowid
            conn.commit()
        return {
            "id": alert_id,
            "timestamp": now,
            "severity": sev,
            "title": title,
            "message": message,
            "device_mac": device_mac,
            "is_read": False,
        }

    def get_alerts(self, unread_only: bool = False, limit: int = 200) -> List[Dict[str, Any]]:
        query = "SELECT * FROM alerts"
        if unread_only:
            query += " WHERE is_read = 0"
        query += " ORDER BY id DESC LIMIT ?"

        with self._get_connection() as conn:
            rows = conn.execute(query, (limit,)).fetchall()
        alerts = []
        for row in rows:
            item = dict(row)
            item["is_read"] = bool(item["is_read"])
            alerts.append(item)
        return alerts

    def get_unread_count(self) -> int:
        with self._get_connection() as conn:
            row = conn.execute("SELECT COUNT(*) AS cnt FROM alerts WHERE is_read = 0").fetchone()
        return int(row["cnt"]) if row else 0

    def mark_alert_read(self, alert_id: int) -> None:
        with self._get_connection() as conn:
            conn.execute("UPDATE alerts SET is_read = 1 WHERE id = ?", (alert_id,))
            conn.commit()

    def mark_all_alerts_read(self) -> None:
        with self._get_connection() as conn:
            conn.execute("UPDATE alerts SET is_read = 1 WHERE is_read = 0")
            conn.commit()

    def clear_alerts(self) -> None:
        with self._get_connection() as conn:
            conn.execute("DELETE FROM alerts")
            conn.commit()

    def export_devices_json(self, filepath: str) -> None:
        devices = self.get_all_devices()
        Path(filepath).write_text(
            json.dumps(devices, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def export_devices_csv(self, filepath: str) -> None:
        devices = self.get_all_devices()
        fields = [
            "mac", "ip", "hostname", "vendor", "custom_name",
            "is_trusted", "is_online", "open_ports", "first_seen", "last_seen",
        ]
        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for dev in devices:
                row = dict(dev)
                row["open_ports"] = ",".join(map(str, row["open_ports"]))
                writer.writerow(row)

    def export_alerts_json(self, filepath: str) -> None:
        alerts = self.get_alerts(limit=1000)
        Path(filepath).write_text(
            json.dumps(alerts, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def export_alerts_csv(self, filepath: str) -> None:
        alerts = self.get_alerts(limit=1000)
        fields = ["id", "timestamp", "severity", "title", "message", "device_mac", "is_read"]
        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(alerts)