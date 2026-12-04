[README.md](https://github.com/user-attachments/files/35877997/README.md)
<<<<<<< HEAD


Local Network Security Monitor یک نرم‌افزار دسکتاپ سبک، چندنخی (Multithreaded) و کاملاً مستقل برای سیستم‌عامل ویندوز است که با Python، PyQt6 و Scapy توسعه داده شده است. این برنامه بدون نیاز به اینترنت، سرویس‌های ابری یا ربات‌های پیام‌رسان، شبکه محلی (Wi-Fi یا LAN) شما را به‌صورت لحظه‌ای پایش کرده و هرگونه اتصال ناشناس یا فعالیت مشکوک امنیتی را شناسایی می‌کند.

✨ قابلیت‌ها و امکانات کلیدی

🔍 شناسایی خودکار دستگاه‌های شبکه (ARP Discovery): اسکن دوره‌ای زیرشبکه محلی برای استخراج دقیق آدرس IP، مک‌آدرس (MAC)، نام میزبان (Hostname) و تشخیص نام شرکت سازنده سخت‌افزار از طریق دیتابیس آفلاین IEEE OUI (همراه با تشخیص مک‌آدرس تصادفی گوشی‌های اندروید و iOS).

🛡️ تشخیص حمله ARP Spoofing و جعل IP: صدور فوری هشدار بحرانی (CRITICAL) در صورت مشاهده تداخل IP (استفاده هم‌زمان دو مک‌آدرس از یک IP) یا جعل آدرس IP تجهیزات مجاز (مانند مودم و روتر اصلی).

🔔 پنل اختصاصی اعلان‌ها و نوتیفیکیشن ویندوز: دسته‌بندی هوشمند رویدادها در سه سطح اطلاع‌رسانی، هشدار و بحرانی داخل برنامه، همراه با نمایش نوتیفیکیشن پاپ‌آپ کنار ساعت ویندوز (System Tray) حتی زمانی که پنجره برنامه بسته شده است.

✅ مدیریت تجهیزات مجاز (Trusted) و پایش پورت‌ها: امکان تایید تجهیزات اصلی شبکه (مودم، سرور، سیستم شخصی) به‌عنوان مجاز جهت دریافت هشدار فوری در صورت قطعی ناگهانی (Offline) یا باز شدن پورت TCP جدید.

🛠️ ابزارهای داخلی عیب‌یابی و کنترل شبکه:

اسکنر سریع پورت‌های باز (TCP Port Scanner): بررسی هم‌زمان پورت‌های پرکاربرد روی هر دستگاه آنلاین.

تست زنده Ping: اندازه‌گیری میانگین تاخیر (Latency بر حسب میلی‌ثانیه) و درصد تلفات بسته (Packet Loss).

روشن کردن از راه دور (Wake-on-LAN): ارسال بسته جادویی (Magic Packet) برای روشن کردن سیستم‌های خاموش شبکه.

جستجوی آنی و خروجی گزارش: فیلتر سریع دستگاه‌ها و ذخیره گزارش کامل دستگاه‌ها و تاریخچه هشدارها در فرمت‌های CSV (سازگار با اکسل) و JSON.

🌐 رابط کاربری دوزبانه (فارسی / انگلیسی) و طراحی مدرن: تغییر آنی زبان برنامه با چرخش خودکار چیدمان (RTL / LTR)، مجهز به فونت استاندارد وزیرمتن (Vazirmatn)، کارت‌های آمار زنده (KPI) و تم تیره چشم‌نواز.

📂 ساختار معماری پروژه

local-network-monitor-desktop/
├── assets/
│   ├── fonts/            # فایل‌های فونت وزیرمتن (Vazirmatn)
│   ├── icon.ico          # آیکون چندسایزه ویندوز برای فایل اجرایی
│   └── icon.png          # لوگوی اصلی برنامه
├── core/
│   ├── scanner.py        # اسکن ARP، اسکنر پورت‌ها، تست Ping و Wake-on-LAN
│   ├── vendor_lookup.py  # تشخیص آفلاین شرکت سازنده سخت‌افزار و مک‌آدرس تصادفی
│   ├── database.py       # مدیریت دیتابیس SQLite و خروجی گزارش CSV/JSON
│   ├── alert_manager.py  # موتور تحلیل رویدادها و تشخیص حمله ARP Spoofing
│   ├── worker.py         # تردهای پس‌زمینه (QThread) برای جلوگیری از فریز شدن رابط کاربری
│   └── i18n.py           # موتور ترجمه دوزبانه و مدیریت چیدمان راست‌به‌چپ/چپ‌به‌راست
├── ui/
│   ├── main_window.py    # پنجره اصلی، هدر، کارت‌های آمار KPI و اتصال به System Tray
│   ├── devices_tab.py    # جدول زنده دستگاه‌ها، نوار جستجو و ابزارهای شبکه
│   ├── alerts_tab.py     # کارت‌های تعاملی هشدارهای امنیتی
│   ├── tray_icon.py      # کنترلر آیکون کنار ساعت ویندوز
│   └── styles.qss        # فایل استایل و تم تیره برنامه
├── data/                 # محل ذخیره دیتابیس محلی SQLite
├── main.py               # نقطه شروع اجرای برنامه
├── requirements.txt      # لیست کتابخانه‌های مورد نیاز
├── LICENSE               # مجوز انتشار MIT
└── README.md             # مستندات پروژه


⚙️ پیش‌نیازها و راهنمای نصب

نصب درایور Npcap در ویندوز (الزامی برای Scapy):
ابتدا آخرین نسخه Npcap را دانلود و نصب کنید. در مراحل نصب، حتماً تیک گزینه Install Npcap in WinPcap API-compatible Mode را فعال نمایید.

دریافت سورس‌کد و نصب کتابخانه‌های پایتون:

git clone https://github.com/5adra/local-network-monitor-desktop.git
cd local-network-monitor-desktop
pip install -r requirements.txt


اجرای برنامه (با دسترسی Administrator):
ترمینال (PowerShell یا CMD) را در حالت Run as Administrator باز کرده و دستور زیر را اجرا کنید:

python main.py


📦 ساخت فایل اجرایی مستقل ویندوز (.exe)

برای بسته‌بندی کل برنامه (همراه با فونت وزیرمتن، آیکون، فایل استایل و دیتابیس سازندگان سخت‌افزار) در یک فایل .exe مستقل که به‌صورت خودکار دسترسی Administrator درخواست کند، دستور زیر را اجرا کنید:

pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --uac-admin `
  --icon="assets\icon.ico" `
  --add-data "assets;assets" `
  --add-data "ui\styles.qss;ui" `
  --collect-data mac_vendor_lookup `
  --name "LocalNetworkMonitor" main.py


فایل اجرایی نهایی در مسیر dist\LocalNetworkMonitor.exe ایجاد خواهد شد.

 English Documentation

Local Network Security Monitor is a lightweight, multithreaded, standalone Windows desktop application built with Python, PyQt6, and Scapy. Designed to operate completely locally without cloud dependencies or external messaging APIs, it continuously monitors your Local Area Network (LAN/Wi-Fi), audits connected devices, and detects network intrusion attempts in real time.

✨ Key Features

🔍 Automated ARP Network Discovery: Periodically sweeps the local subnet to discover active IP and MAC addresses, hostnames, and hardware vendors via offline IEEE OUI lookup (including randomized mobile MAC detection for Android/iOS).

🛡️ ARP Spoofing & IP Conflict Detection: Immediately raises a CRITICAL security alert if multiple MAC addresses claim the same IP address or if an unknown host spoofs the IP of a trusted device (such as your default gateway).

🔔 In-App Security Feed & Windows System Tray: Categorizes network events into INFO, WARNING, and CRITICAL cards with read/unread tracking, while delivering native Windows System Tray notifications when minimized to the background.

✅ Trusted Infrastructure & Port Auditing: Mark essential infrastructure (routers, servers, personal workstations) as Trusted to receive instant alerts when they go offline or when unexpected TCP ports open.

🛠️ Built-in Network Diagnostics & Utilities:

Multi-threaded TCP Port Scanner: Audits common service ports on online devices.

Live ICMP Ping Tester: Measures minimum, average, and maximum latency (ms) along with packet loss percentage.

Wake-on-LAN (WoL): Sends magic packets over the local broadcast address to power on remote machines.

Instant Search & Reporting: Filter devices in real time and export device inventories or alert logs to CSV (Excel-ready) and JSON.

🌐 Bilingual UI (Persian & English) with Modern Dark Theme: Switch seamlessly at runtime between Persian (RTL) and English (LTR), featuring bundled Vazirmatn typography and live KPI summary cards.

📂 Project Structure

local-network-monitor-desktop/
├── assets/
│   ├── fonts/            # Bundled Vazirmatn font files
│   ├── icon.ico          # Multi-resolution Windows executable icon
│   └── icon.png          # Application logo
├── core/
│   ├── scanner.py        # ARP sweep, TCP port scanner, ICMP Ping & WoL
│   ├── vendor_lookup.py  # Offline OUI vendor & randomized mobile MAC lookup
│   ├── database.py       # SQLite persistence & CSV/JSON report exporter
│   ├── alert_manager.py  # Security event correlation & ARP spoofing detection
│   ├── worker.py         # QThread background workers
│   └── i18n.py           # Bilingual translation & RTL/LTR layout manager
├── ui/
│   ├── main_window.py    # Main dashboard, KPI cards & tray integration
│   ├── devices_tab.py    # Live device table, search bar & network tools
│   ├── alerts_tab.py     # Interactive security alert cards
│   ├── tray_icon.py      # Windows System Tray controller
│   └── styles.qss        # Custom dark mode stylesheet
├── data/                 # Local SQLite database directory (git-ignored)
├── main.py               # Application entry point
├── requirements.txt      # Python dependencies
├── LICENSE               # MIT License
└── README.md             # Project documentation


⚙️ Prerequisites & Installation

Install Npcap on Windows (Required by Scapy):
Download and install Npcap. During setup, make sure to check Install Npcap in WinPcap API-compatible Mode.

Clone the Repository & Install Dependencies:

git clone https://github.com/5adra/local-network-monitor-desktop.git
cd local-network-monitor-desktop
pip install -r requirements.txt


Run the Application (as Administrator):
Open PowerShell or Command Prompt as Administrator and run:

python main.py


📦 Building a Standalone Windows .exe

To bundle the entire application—including fonts, icons, stylesheets, and the OUI vendor database—into a single executable with automatic UAC elevation:

pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --uac-admin `
  --icon="assets\icon.ico" `
  --add-data "assets;assets" `
  --add-data "ui\styles.qss;ui" `
  --collect-data mac_vendor_lookup `
  --name "LocalNetworkMonitor" main.py


The standalone executable will be generated at dist\LocalNetworkMonitor.exe.

📄 License

This project is licensed under the MIT License - see the LICENSE file for details.
=======
<p align="center">
  <img src="assets/icon.png" width="110" alt="Local Network Monitor Logo">
</p>

<h1 align="center">Local Network Security Monitor</h1>
<h3 align="center">مانیتورینگ امنیت شبکه محلی</h3>

<p align="center">
  <a href="#-english-documentation">English</a> •
  <a href="#-مستندات-فارسی">فارسی</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/GUI-PyQt6-41CD52?logo=qt&logoColor=white" alt="PyQt6">
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?logo=windows&logoColor=white" alt="Windows">
  <img src="https://img.shields.io/badge/Language-EN%20%7C%20FA-38bdf8" alt="Bilingual">
  <img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License">
</p>

---

## 🇬🇧 English Documentation

A standalone, multithreaded Windows desktop application built with **Python**, **PyQt6**, and **Scapy** for real-time LAN discovery, ARP spoofing detection, and device auditing—with zero dependency on external cloud services or third-party messaging APIs.

### Key Features

* **Automated ARP Network Discovery:** Periodically scans the local subnet to detect active IP and MAC addresses, hostnames, and hardware manufacturers via offline IEEE OUI lookup (plus randomized mobile MAC detection).
* **ARP Spoofing & IP Spoof Detection:** Immediately triggers a `CRITICAL` security alert if multiple MAC addresses claim the same IP or if an unknown device spoofs a trusted device's IP (such as the default gateway).
* **In-App Security Alerts Feed & Windows System Tray:** Categorizes events (`INFO`, `WARNING`, `CRITICAL`) inside a dedicated Alerts tab with read/unread tracking alongside native Windows System Tray popup notifications.
* **Trusted Infrastructure & Port Auditing:** Mark critical devices (router, servers, personal systems) as **Trusted** to receive instant alerts when they go offline or when unexpected TCP ports open.
* **Built-in Network Utilities:**
  * Multi-threaded TCP port scanner
  * Live ICMP Ping latency & packet-loss tester
  * Wake-on-LAN (WoL) magic packet sender
  * Live device search & CSV / JSON report exporter
* **Bilingual Interface (English & Persian):** Instant runtime switching between English (`LTR`) and Persian (`RTL`) with bundled **Vazirmatn** typography and a modern dark theme.

### Project Structure

```text
local-network-monitor-desktop/
├── assets/
│   ├── fonts/            # Bundled Vazirmatn font files
│   ├── icon.ico          # Multi-resolution Windows executable icon
│   └── icon.png          # Application logo
├── core/
│   ├── scanner.py        # ARP sweep, TCP port scanner, ICMP Ping & WoL
│   ├── vendor_lookup.py  # Offline OUI vendor & mobile randomized MAC lookup
│   ├── database.py       # SQLite persistence & CSV/JSON report exporter
│   ├── alert_manager.py  # Security event correlation & ARP spoofing detection
│   ├── worker.py         # QThread background workers
│   └── i18n.py           # Bilingual translation & RTL/LTR manager
├── ui/
│   ├── main_window.py    # Main dashboard, KPI cards & tray integration
│   ├── devices_tab.py    # Live device table, search & network tools
│   ├── alerts_tab.py     # Interactive security alert cards
│   ├── tray_icon.py      # Windows System Tray controller
│   └── styles.qss        # Custom dark mode stylesheet
├── data/                 # Local SQLite database directory (git-ignored)
├── main.py               # Application entry point
├── requirements.txt
├── LICENSE
└── README.md
```

### Prerequisites & Installation

1. **Install Npcap (Windows):** Download and install [Npcap](https://npcap.com/) with *"Install Npcap in WinPcap API-compatible Mode"* enabled.
2. **Clone & Install Dependencies:**
   ```powershell
   git clone https://github.com/5adra/local-network-monitor-desktop.git
   cd local-network-monitor-desktop
   pip install -r requirements.txt
   ```
3. **Run the Application (as Administrator):**
   ```powershell
   python main.py
   ```

### Building Standalone Windows `.exe`

```powershell
pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --uac-admin `
  --icon="assets\icon.ico" `
  --add-data "assets;assets" `
  --add-data "ui\styles.qss;ui" `
  --collect-data mac_vendor_lookup `
  --name "LocalNetworkMonitor" main.py
```

---

<div dir="rtl">

## 🇮🇷 مستندات فارسی

یک نرم‌افزار دسکتاپ مستقل و چندنخی (Multithreaded) برای ویندوز که با **Python**، **PyQt6** و **Scapy** توسعه داده شده است. این برنامه بدون نیاز به اینترنت، سرویس‌های ابری یا ربات‌های پیام‌رسان، شبکه محلی (LAN) را به‌صورت زنده پایش کرده و تهدیدات امنیتی را شناسایی می‌کند.

### قابلیت‌های کلیدی

* **شناسایی خودکار دستگاه‌های شبکه (ARP Discovery):** اسکن دوره‌ای شبکه محلی برای استخراج آدرس IP، مک‌آدرس (MAC)، نام میزبان و تشخیص شرکت سازنده سخت‌افزار به‌صورت کاملاً آفلاین (همراه با تشخیص مک‌آدرس تصادفی گوشی‌های هوشمند).
* **تشخیص حمله ARP Spoofing و جعل IP:** صدور فوری هشدار **بحرانی (CRITICAL)** در صورت تداخل IP یا زمانی که یک دستگاه ناشناس از آدرس IP تجهیزات مجاز (مانند مودم اصلی) استفاده کند.
* **پنل اختصاصی اعلان‌ها و نوتیفیکیشن ویندوز:** دسته‌بندی رویدادها در سطوح `اطلاع‌رسانی`، `هشدار` و `بحرانی` همراه با نمایش نوتیفیکیشن پاپ‌آپ کنار ساعت ویندوز (System Tray).
* **مدیریت تجهیزات مجاز (Trusted) و پایش پورت‌ها:** امکان تایید تجهیزات حساس (مودم، سرور یا سیستم شخصی) برای دریافت هشدار فوری هنگام قطعی یا باز شدن پورت غیرمنتظره.
* **ابزارهای داخلی مدیریت شبکه:**
  * اسکنر سریع و چندنخی پورت‌های باز TCP
  * تست زنده Ping همراه با محاسبه میانگین تاخیر (Latency) و درصد Packet Loss
  * روشن کردن سیستم‌های خاموش از راه دور با **Wake-on-LAN (WoL)**
  * جستجوی آنی دستگاه‌ها و دریافت خروجی گزارش با فرمت‌های **CSV (اکسل)** و **JSON**
* **رابط کاربری دوزبانه (فارسی / انگلیسی):** تغییر آنی زبان برنامه با پشتیبانی کامل از چیدمان راست‌به‌چپ (`RTL`)، فونت **وزیرمتن (Vazirmatn)** و تم تیره مدرن.

### پیش‌نیازها و نحوه اجرا

1. **نصب Npcap در ویندوز:** ابتدا برنامه [Npcap](https://npcap.com/) را دانلود کرده و هنگام نصب، گزینه *"Install Npcap in WinPcap API-compatible Mode"* را فعال کنید.
2. **دریافت سورس و نصب کتابخانه‌ها:**
   ```powershell
   git clone https://github.com/5adra/local-network-monitor-desktop.git
   cd local-network-monitor-desktop
   pip install -r requirements.txt
   ```
3. **اجرای برنامه (با دسترسی Administrator):**
   ```powershell
   python main.py
   ```

### ساخت فایل اجرایی مستقل ویندوز (`.exe`)

برای تبدیل کل پروژه به یک فایل `.exe` مستقل که به‌صورت خودکار دسترسی Administrator درخواست کند، دستور زیر را اجرا کنید:

```powershell
pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --uac-admin `
  --icon="assets\icon.ico" `
  --add-data "assets;assets" `
  --add-data "ui\styles.qss;ui" `
  --collect-data mac_vendor_lookup `
  --name "LocalNetworkMonitor" main.py
```

</div>
>>>>>>> 15b47b8 (docs: add bilingual English and Persian README)
