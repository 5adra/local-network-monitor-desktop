import re
import socket
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple
from scapy.all import ARP, Ether, srp, conf

try:
    from core.vendor_lookup import lookup_vendor
except ImportError:
    from vendor_lookup import lookup_vendor

conf.verb = 0

COMMON_PORTS = [21, 22, 23, 25, 53, 80, 139, 443, 445, 3389, 8080]
VIRTUAL_KEYWORDS = ("loopback", "vmware", "virtualbox", "vethernet", "wintun", "wireguard", "tun", "tap", "vpn")


@dataclass
class NetworkDevice:
    ip: str
    mac: str
    hostname: str = "Unknown"
    vendor: str = "Unknown"
    open_ports: List[int] = field(default_factory=list)


@dataclass
class ScanResult:
    devices: List[NetworkDevice]
    ip_conflicts: Dict[str, List[str]] = field(default_factory=dict)


def get_lan_interface_and_subnet(preferred_subnet: Optional[str] = None) -> Tuple[Optional[object], str]:
    candidates = []

    for iface in conf.ifaces.values():
        ip = getattr(iface, "ip", None)
        mac = getattr(iface, "mac", None) or ""
        desc = (getattr(iface, "description", "") or getattr(iface, "name", "")).lower()

        if not ip or ip.startswith("127.") or ip.startswith("169.254."):
            continue
        if not mac or mac == "00:00:00:00:00:00":
            continue
        if any(kw in desc for kw in VIRTUAL_KEYWORDS):
            continue

        prefix = ".".join(ip.split(".")[:3])
        subnet = f"{prefix}.0/24"
        candidates.append((iface, subnet, ip))

    if preferred_subnet:
        target_prefix = ".".join(preferred_subnet.split(".")[:3])
        for iface, subnet, ip in candidates:
            if ip.startswith(target_prefix + "."):
                return iface, preferred_subnet

    for iface, subnet, ip in candidates:
        if ip.startswith("192.168."):
            return iface, subnet

    if candidates:
        return candidates[0][0], candidates[0][1]

    return None, preferred_subnet or "192.168.1.0/24"


def resolve_hostname(ip: str) -> str:
    try:
        return socket.gethostbyaddr(ip)[0]
    except (socket.herror, socket.gaierror):
        return "Unknown"


def scan_arp(subnet: Optional[str] = None, timeout: int = 3) -> ScanResult:
    iface, target_subnet = get_lan_interface_and_subnet(subnet)
    arp_request = ARP(pdst=target_subnet)
    broadcast = Ether(dst="ff:ff:ff:ff:ff:ff")
    packet = broadcast / arp_request

    srp_kwargs = {"timeout": timeout, "verbose": False}
    if iface is not None:
        srp_kwargs["iface"] = iface

    answered, _ = srp(packet, **srp_kwargs)

    ip_to_macs: Dict[str, Set[str]] = {}
    devices_by_mac: Dict[str, NetworkDevice] = {}

    for _, received in answered:
        ip = received.psrc
        mac = received.hwsrc.upper()
        ip_to_macs.setdefault(ip, set()).add(mac)

        if mac not in devices_by_mac:
            hostname = resolve_hostname(ip)
            vendor = lookup_vendor(mac)
            devices_by_mac[mac] = NetworkDevice(
                ip=ip, mac=mac, hostname=hostname, vendor=vendor
            )

    ip_conflicts = {
        ip: sorted(list(macs)) for ip, macs in ip_to_macs.items() if len(macs) > 1
    }

    devices = list(devices_by_mac.values())
    devices.sort(key=lambda d: int(d.ip.split(".")[-1]))
    return ScanResult(devices=devices, ip_conflicts=ip_conflicts)


def _check_port(ip: str, port: int, timeout: float = 0.5) -> Optional[int]:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        if s.connect_ex((ip, port)) == 0:
            return port
    return None


def scan_ports(ip: str, ports: Optional[List[int]] = None, max_workers: int = 20) -> List[int]:
    target_ports = ports or COMMON_PORTS
    open_ports: List[int] = []

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(_check_port, ip, port) for port in target_ports]
        for future in futures:
            result = future.result()
            if result is not None:
                open_ports.append(result)

    return sorted(open_ports)


def ping_host(ip: str, count: int = 4) -> Dict[str, Any]:
    """اجرای تست Ping و محاسبه تاخیر و درصد تلفات بسته"""
    flag = "-n" if sys.platform.startswith("win") else "-c"
    cmd = ["ping", flag, str(count), "-w", "1000", ip]
    creation_flags = subprocess.CREATE_NO_WINDOW if sys.platform.startswith("win") else 0

    try:
        proc = subprocess.run(
            cmd, capture_output=True, text=True, timeout=10, creationflags=creation_flags
        )
        output = proc.stdout

        loss_match = re.search(r"\((\d+)%\s*loss\)", output, re.IGNORECASE)
        loss_pct = int(loss_match.group(1)) if loss_match else (0 if proc.returncode == 0 else 100)

        times = [int(t) for t in re.findall(r"time[=<]\s*(\d+)\s*ms", output, re.IGNORECASE)]
        min_ms = min(times) if times else None
        max_ms = max(times) if times else None
        avg_ms = round(sum(times) / len(times)) if times else None

        return {
            "success": len(times) > 0,
            "loss_pct": loss_pct,
            "min_ms": min_ms,
            "avg_ms": avg_ms,
            "max_ms": max_ms,
        }
    except Exception:
        return {
            "success": False,
            "loss_pct": 100,
            "min_ms": None,
            "avg_ms": None,
            "max_ms": None,
        }


def send_wake_on_lan(mac: str) -> None:
    """ارسال بسته جادویی Wake-on-LAN روی Broadcast شبکه محلی"""
    clean_hex = mac.replace(":", "").replace("-", "").strip()
    if len(clean_hex) != 12:
        raise ValueError(f"مک‌آدرس نامعتبر است: {mac}")

    mac_bytes = bytes.fromhex(clean_hex)
    magic_packet = b"\xff" * 6 + mac_bytes * 16

    _, subnet = get_lan_interface_and_subnet()
    subnet_broadcast = ".".join(subnet.split(".")[:3]) + ".255"

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.sendto(magic_packet, (subnet_broadcast, 9))
        sock.sendto(magic_packet, ("255.255.255.255", 9))