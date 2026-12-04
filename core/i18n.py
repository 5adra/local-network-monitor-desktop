from typing import Dict
from PyQt6.QtCore import QObject, pyqtSignal

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "fa": {
        "app_title": "مانیتورینگ امنیت شبکه محلی",
        "app_subtitle": "پایش زنده دستگاه‌ها، تشخیص نفوذ و تحلیل پورت‌ها",
        "lang_switch_btn": "🌐 English",
        "tab_devices": "دستگاه‌های شبکه",
        "tab_alerts": "اعلان‌های امنیتی",
        "tab_alerts_count": "اعلان‌های امنیتی ({count})",
        "kpi_total": "کل دستگاه‌ها",
        "kpi_online": "دستگاه‌های آنلاین",
        "kpi_trusted": "تجهیزات مجاز",
        "kpi_unread": "هشدارهای خوانده‌نشده",
        "subnet_label": "رنج شبکه: {subnet}",
        "status_ready": "● آماده پایش",
        "status_scanning": "◌ در حال اسکن شبکه...",
        "status_port_scanning": "◌ اسکن پورت {ip}...",
        "status_port_done": "✓ اسکن پورت تکمیل شد",
        "status_pinging": "◌ در حال تست Ping برای {ip}...",
        "status_error": "خطا: {err}",
        "auto_scan": "اسکن خودکار",
        "interval_15s": "هر ۱۵ ثانیه",
        "interval_30s": "هر ۳۰ ثانیه",
        "interval_1m": "هر ۱ دقیقه",
        "interval_5m": "هر ۵ دقیقه",
        "search_placeholder": "جستجو بر اساس IP، مک‌آدرس، سازنده یا نام...",
        "export_report": "خروجی گزارش",
        "export_alerts": "خروجی اعلان‌ها",
        "export_csv": "ذخیره با فرمت CSV (اکسل)",
        "export_json": "ذخیره با فرمت JSON",
        "scan_now": "اسکن فوری شبکه",
        "col_status": "وضعیت",
        "col_ip": "آدرس IP",
        "col_mac": "مک‌آدرس (MAC)",
        "col_vendor": "سازنده سخت‌افزار",
        "col_name": "نام دستگاه",
        "col_trust": "سطح اعتماد",
        "col_ports": "پورت‌های باز",
        "col_actions": "ابزارها و عملیات",
        "online": "آنلاین",
        "offline": "آفلاین",
        "trusted": "مجاز",
        "untrusted": "ناشناس",
        "btn_rename": "نام",
        "btn_trust": "مجاز",
        "btn_untrust": "لغو",
        "btn_ports": "پورت",
        "btn_ping": "Ping",
        "btn_wol": "WoL",
        "tip_rename": "تغییر نام دلخواه دستگاه",
        "tip_trust": "تغییر وضعیت اعتماد دستگاه",
        "tip_ports": "اسکن پورت‌های باز",
        "tip_ping": "تست تاخیر و Packet Loss",
        "tip_wol": "روشن کردن سیستم با Wake-on-LAN",
        "rename_title": "تغییر نام دستگاه",
        "rename_prompt": "نام دلخواه برای {ip} ({mac}):",
        "offline_title": "دستگاه آفلاین",
        "offline_msg": "این دستگاه در حال حاضر آفلاین است و امکان اسکن پورت وجود ندارد.",
        "ping_title": "نتیجه تست Ping - {ip}",
        "ping_summary": "گزارش اتصال برای {ip}:\n\n• درصد تلفات (Packet Loss): {loss}%\n• کمترین تاخیر (Min): {min} ms\n• میانگین تاخیر (Avg): {avg} ms\n• بیشترین تاخیر (Max): {max} ms",
        "ping_fail_title": "عدم پاسخ - {ip}",
        "ping_fail_msg": "دستگاه {ip} به درخواست Ping پاسخ نداد (100% Packet Loss).",
        "wol_title": "Wake-on-LAN",
        "wol_msg": "بسته جادویی روشن‌سازی (Magic Packet) برای مک‌آدرس {mac} ارسال شد.",
        "wol_err_title": "خطا در ارسال WoL",
        "export_ok_title": "ذخیره موفق",
        "export_ok_msg": "فایل گزارش با موفقیت در مسیر زیر ذخیره شد:\n{path}",
        "save_devices_dialog": "ذخیره لیست دستگاه‌ها",
        "save_alerts_dialog": "ذخیره تاریخچه اعلان‌ها",
        "unread_only": "فقط نمایش اعلان‌های خوانده‌نشده",
        "mark_all_read": "علامت‌گذاری همه به‌عنوان خوانده‌شده",
        "clear_history": "پاک کردن تاریخچه",
        "no_alerts": "هیچ اعلانی برای نمایش وجود ندارد.",
        "mark_read": "خوانده شد",
        "clear_confirm_title": "حذف تاریخچه",
        "clear_confirm_msg": "آیا از پاک کردن تمام اعلان‌ها مطمئن هستید؟",
        "sev_CRITICAL": "بحرانی",
        "sev_WARNING": "هشدار",
        "sev_INFO": "اطلاع‌رسانی",
        "tray_show": "نمایش پنجره برنامه",
        "tray_scan": "اسکن فوری شبکه",
        "tray_quit": "خروج کامل",
        "tray_bg_title": "برنامه در پس‌زمینه فعال است",
        "tray_bg_msg": "مانیتورینگ شبکه ادامه دارد. برای خروج کامل روی آیکون کنار ساعت راست‌کلیک کنید.",
    },
    "en": {
        "app_title": "Local Network Security Monitor",
        "app_subtitle": "Real-time LAN Discovery, ARP Spoofing Detection & Port Auditing",
        "lang_switch_btn": "🌐 فارسی",
        "tab_devices": "Network Devices",
        "tab_alerts": "Security Alerts",
        "tab_alerts_count": "Security Alerts ({count})",
        "kpi_total": "Total Devices",
        "kpi_online": "Online Now",
        "kpi_trusted": "Trusted Devices",
        "kpi_unread": "Unread Alerts",
        "subnet_label": "Subnet: {subnet}",
        "status_ready": "● Ready",
        "status_scanning": "◌ Scanning network...",
        "status_port_scanning": "◌ Scanning ports on {ip}...",
        "status_port_done": "✓ Port scan completed",
        "status_pinging": "◌ Pinging {ip}...",
        "status_error": "Error: {err}",
        "auto_scan": "Auto Scan",
        "interval_15s": "Every 15s",
        "interval_30s": "Every 30s",
        "interval_1m": "Every 1m",
        "interval_5m": "Every 5m",
        "search_placeholder": "Search by IP, MAC, Vendor, or Hostname...",
        "export_report": "Export Report",
        "export_alerts": "Export Alerts",
        "export_csv": "Export as CSV (Excel)",
        "export_json": "Export as JSON",
        "scan_now": "Scan Network Now",
        "col_status": "Status",
        "col_ip": "IP Address",
        "col_mac": "MAC Address",
        "col_vendor": "Hardware Vendor",
        "col_name": "Device Name",
        "col_trust": "Trust Level",
        "col_ports": "Open Ports",
        "col_actions": "Actions",
        "online": "Online",
        "offline": "Offline",
        "trusted": "Trusted",
        "untrusted": "Unknown",
        "btn_rename": "Name",
        "btn_trust": "Trust",
        "btn_untrust": "Revoke",
        "btn_ports": "Ports",
        "btn_ping": "Ping",
        "btn_wol": "WoL",
        "tip_rename": "Set custom device name",
        "tip_trust": "Toggle trusted status",
        "tip_ports": "Scan open TCP ports",
        "tip_ping": "Test latency & packet loss",
        "tip_wol": "Send Wake-on-LAN magic packet",
        "rename_title": "Rename Device",
        "rename_prompt": "Custom name for {ip} ({mac}):",
        "offline_title": "Device Offline",
        "offline_msg": "This device is currently offline and cannot be port-scanned.",
        "ping_title": "Ping Result - {ip}",
        "ping_summary": "Connectivity report for {ip}:\n\n• Packet Loss: {loss}%\n• Minimum Latency: {min} ms\n• Average Latency: {avg} ms\n• Maximum Latency: {max} ms",
        "ping_fail_title": "Host Unreachable - {ip}",
        "ping_fail_msg": "Host {ip} did not respond to ICMP Ping (100% Packet Loss).",
        "wol_title": "Wake-on-LAN",
        "wol_msg": "Wake-on-LAN magic packet sent to {mac}.",
        "wol_err_title": "WoL Error",
        "export_ok_title": "Export Successful",
        "export_ok_msg": "Report successfully saved to:\n{path}",
        "save_devices_dialog": "Save Devices Report",
        "save_alerts_dialog": "Save Alerts History",
        "unread_only": "Show unread alerts only",
        "mark_all_read": "Mark all as read",
        "clear_history": "Clear History",
        "no_alerts": "No security alerts to display.",
        "mark_read": "Mark Read",
        "clear_confirm_title": "Clear History",
        "clear_confirm_msg": "Are you sure you want to delete all alerts?",
        "sev_CRITICAL": "CRITICAL",
        "sev_WARNING": "WARNING",
        "sev_INFO": "INFO",
        "tray_show": "Show Application",
        "tray_scan": "Scan Network Now",
        "tray_quit": "Quit",
        "tray_bg_title": "Running in Background",
        "tray_bg_msg": "Network monitoring is still active. Right-click the tray icon to quit.",
    },
}


class LanguageManager(QObject):
    language_changed = pyqtSignal(str)

    def __init__(self, default_lang: str = "fa"):
        super().__init__()
        self._lang = default_lang if default_lang in TRANSLATIONS else "fa"

    @property
    def lang(self) -> str:
        return self._lang

    @property
    def is_rtl(self) -> bool:
        return self._lang == "fa"

    def set_language(self, lang: str) -> None:
        if lang in TRANSLATIONS and lang != self._lang:
            self._lang = lang
            self.language_changed.emit(self._lang)

    def toggle_language(self) -> None:
        self.set_language("en" if self._lang == "fa" else "fa")

    def t(self, key: str, **kwargs) -> str:
        text = TRANSLATIONS.get(self._lang, TRANSLATIONS["fa"]).get(key, key)
        if kwargs:
            return text.format(**kwargs)
        return text


i18n = LanguageManager("fa")