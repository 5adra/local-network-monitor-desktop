from mac_vendor_lookup import MacLookup, VendorNotFoundError

_mac_lookup = MacLookup()


def lookup_vendor(mac: str) -> str:
    """تشخیص شرکت سازنده از دیتابیس کامل IEEE یا تشخیص مک‌آدرس تصادفی گوشی"""
    if not mac or len(mac) < 8:
        return "Unknown"

    clean_mac = mac.upper().replace("-", ":")

    try:
        return _mac_lookup.lookup(clean_mac)
    except (VendorNotFoundError, KeyError, ValueError):
        pass

    # بررسی بیت Locally Administered برای مک‌آدرس تصادفی اندروید و iOS
    if clean_mac[1] in ("2", "6", "A", "E"):
        return "Randomized MAC (Mobile)"

    return "Unknown"


if __name__ == "__main__":
    print("Database loaded successfully.")