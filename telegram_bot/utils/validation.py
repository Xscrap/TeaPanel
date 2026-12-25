"""
═══════════════════════════════════════════════════════════════════════
 TeaPanel Bot، Validation helpers
 اعتبارسنجی ورودی‌های کاربر قبل از ارسال به Backend
═══════════════════════════════════════════════════════════════════════
"""
import re


def parse_amount(text: str) -> int | None:
    """مبلغ تومانی از متن کاربر، خروجی: عدد یا None.
    پشتیبانی: «500000»، «۵۰۰,۰۰۰»، «500000 تومان»"""
    if not text:
        return None
    # تبدیل ارقام فارسی به لاتین
    fa = "۰۱۲۳۴۵۶۷۸۹"
    for i, ch in enumerate(fa):
        text = text.replace(ch, str(i))
    raw = text.strip().replace(",", "").replace("،", "")
    raw = re.sub(r"\s*تومان\s*$", "", raw).strip()
    if not raw.isdigit():
        return None
    try:
        v = int(raw)
    except ValueError:
        return None
    return v if v > 0 else None


def is_digits(text: str, min_len: int = 1, max_len: int = 40) -> bool:
    t = (text or "").strip()
    return bool(t) and t.isdigit() and min_len <= len(t) <= max_len


def is_ticket_id(text: str) -> bool:
    """فرمت شناسهٔ تیکت: tkt_<hex>"""
    t = (text or "").strip()
    return bool(re.fullmatch(r"tkt_[0-9a-fA-F]{4,32}", t))
