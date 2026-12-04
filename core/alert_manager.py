from typing import Any, Dict, List, Optional
from core.database import DatabaseManager
from core.scanner import ScanResult


class AlertManager:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def process_scan_results(
        self,
        scan_result: ScanResult,
        port_scans: Optional[Dict[str, List[int]]] = None,
    ) -> List[Dict[str, Any]]:
        new_alerts: List[Dict[str, Any]] = []
        scanned_devices = scan_result.devices
        all_existing = self.db.get_all_devices()
        existing_map = {d["mac"]: d for d in all_existing}
        trusted_ip_map = {d["ip"]: d for d in all_existing if d["is_trusted"]}
        is_first_scan = len(existing_map) == 0
        online_macs = set()

        # ۱. تشخیص تداخل هم‌زمان IP (حمله ARP Spoofing)
        for conflict_ip, mac_list in scan_result.ip_conflicts.items():
            alert = self.db.add_alert(
                severity="CRITICAL",
                title="هشدار امنیتی: احتمال حمله ARP Spoofing",
                message=f"چند مک‌آدرس هم‌زمان از IP {conflict_ip} استفاده می‌کنند: {', '.join(mac_list)}",
            )
            new_alerts.append(alert)

        for dev in scanned_devices:
            mac = dev.mac.upper()
            online_macs.add(mac)
            existing = existing_map.get(mac)

            # ۲. تشخیص جعل IP یک دستگاه مجاز (مانند مودم)
            trusted_owner = trusted_ip_map.get(dev.ip)
            if trusted_owner and trusted_owner["mac"] != mac:
                owner_name = trusted_owner["custom_name"] or trusted_owner["hostname"] or trusted_owner["mac"]
                alert = self.db.add_alert(
                    severity="CRITICAL",
                    title="هشدار امنیتی: جعل IP دستگاه مجاز",
                    message=(
                        f"دستگاه ناشناس {mac} ({dev.vendor}) با آدرس IP متعلق به دستگاه مجاز "
                        f"«{owner_name}» ({dev.ip}) در شبکه ظاهر شده است!"
                    ),
                    device_mac=mac,
                )
                new_alerts.append(alert)

            if existing is None:
                self.db.upsert_device(
                    mac=mac,
                    ip=dev.ip,
                    hostname=dev.hostname,
                    vendor=dev.vendor,
                    is_online=True,
                    is_trusted=False,
                )
                if not is_first_scan:
                    alert = self.db.add_alert(
                        severity="WARNING",
                        title="دستگاه ناشناس جدید شناسایی شد",
                        message=f"IP: {dev.ip} | MAC: {mac} | سازنده: {dev.vendor} | نام: {dev.hostname}",
                        device_mac=mac,
                    )
                    new_alerts.append(alert)
            else:
                display_name = existing["custom_name"] or existing["hostname"] or mac

                if existing["ip"] != dev.ip:
                    alert = self.db.add_alert(
                        severity="INFO",
                        title="تغییر آدرس IP دستگاه",
                        message=f"{display_name} ({mac}): از {existing['ip']} به {dev.ip} تغییر کرد.",
                        device_mac=mac,
                    )
                    new_alerts.append(alert)

                if not existing["is_online"] and existing["is_trusted"]:
                    alert = self.db.add_alert(
                        severity="INFO",
                        title="دستگاه مجاز آنلاین شد",
                        message=f"{display_name} ({dev.ip}) مجدداً به شبکه متصل شد.",
                        device_mac=mac,
                    )
                    new_alerts.append(alert)

                # ۳. بررسی باز شدن پورت جدید روی دستگاه مجاز
                updated_ports = None
                if port_scans and mac in port_scans:
                    current_ports = port_scans[mac]
                    prev_ports = set(existing["open_ports"])
                    newly_opened = sorted(list(set(current_ports) - prev_ports))
                    if newly_opened and prev_ports:
                        alert = self.db.add_alert(
                            severity="WARNING",
                            title="پورت جدید روی دستگاه مجاز باز شد",
                            message=f"{display_name} ({dev.ip}): پورت‌های جدید {newly_opened} شناسایی شدند.",
                            device_mac=mac,
                        )
                        new_alerts.append(alert)
                    updated_ports = current_ports

                self.db.upsert_device(
                    mac=mac,
                    ip=dev.ip,
                    hostname=dev.hostname,
                    vendor=dev.vendor,
                    is_online=True,
                    open_ports=updated_ports,
                )

        if is_first_scan and scanned_devices:
            alert = self.db.add_alert(
                severity="INFO",
                title="اسکن اولیه شبکه تکمیل شد",
                message=f"تعداد {len(scanned_devices)} دستگاه شناسایی و در دیتابیس ثبت شد.",
            )
            new_alerts.append(alert)

        went_offline = self.db.mark_offline_devices(online_macs)
        for dev in went_offline:
            if dev["is_trusted"]:
                display_name = dev["custom_name"] or dev["hostname"] or dev["mac"]
                alert = self.db.add_alert(
                    severity="CRITICAL",
                    title="دستگاه مهم آفلاین شد",
                    message=f"{display_name} ({dev['ip']}) از شبکه قطع شد.",
                    device_mac=dev["mac"],
                )
                new_alerts.append(alert)

        return new_alerts