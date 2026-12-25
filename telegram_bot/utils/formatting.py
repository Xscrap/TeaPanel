"""
═══════════════════════════════════════════════════════════════════════
 TeaPanel Bot، Formatting helpers
 قالب‌بندی نمایش (تاریخ تهران، مبلغ، HTML-escape، وضعیت‌ها)
═══════════════════════════════════════════════════════════════════════
"""
from datetime import datetime, timezone, timedelta

TEHRAN_TZ = timezone(timedelta(hours=3, minutes=30))


def fmt_ts(ts) -> str:
    """UTC timestamp → تاریخ/ساعت تهران."""
    try:
        if not ts:
            return "…"
        dt = datetime.fromtimestamp(int(ts), tz=TEHRAN_TZ)
        return dt.strftime("%Y-%m-%d %H:%M")
    except Exception:
        return "…"


def esc(s: str) -> str:
    """HTML escape برای متن‌های کاربر (parse_mode=HTML)."""
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def money(v) -> str:
    """مبلغ تومانی با جداکنندهٔ هزارگان."""
    try:
        return f"{int(v or 0):,}"
    except Exception:
        return "0"


SUB_STATUS_FA = {
    "ACTIVE": "✅ فعال",
    "EXPIRED": "⌛️ منقضی",
    "NONE": "بدون اشتراک",
    "NO_SUBSCRIPTION": "بدون اشتراک",
    "PENDING": "در انتظار تأیید",
}

SRV_STATUS_FA = {
    "CONNECTED": "🟢 متصل",
    "DISCONNECTED": "⚪️ قطع",
    "CONNECTING": "🟡 در حال اتصال",
    "ERROR": "🔴 خطا",
}

TKT_STATUS_FA = {
    "open": "🟢 باز",
    "in_progress": "🔵 در حال بررسی",
    "waiting": "🟡 در انتظار پاسخ شما",
    "resolved": "✅ حل‌شده",
    "closed": "⚫️ بسته",
}

TKT_CATEGORY_FA = {
    "technical": "🔧 فنی",
    "billing": "💳 مالی",
    "access": "🔑 دسترسی",
    "other": "📄 سایر",
}

ACTION_FA = {
    "login": "ورود به سایت",
    "login_failed": "تلاش ناموفق ورود",
    "logout": "خروج",
    "deposit_requested": "درخواست شارژ کیف پول",
    "receipt_uploaded": "ارسال رسید پرداخت",
    "deposit_approved": "تأیید شارژ",
    "deposit_rejected": "رد شارژ",
    "subscription_purchase": "خرید اشتراک",
    "subscription_purchase_bot": "خرید اشتراک (ربات)",
    "ticket_create": "ثبت تیکت",
    "ticket_reply": "پاسخ تیکت",
    "ticket_close": "بستن تیکت",
    "telegram_bound": "اتصال تلگرام",
    "telegram_bound_by_code": "اتصال تلگرام با کد",
    "telegram_unbound": "قطع اتصال تلگرام",
    "telegram_unbind_code_requested": "درخواست کد قطع اتصال",
    "telegram_unbind_code_failed": "کد قطع اتصال اشتباه",
    "account_registered": "ثبت‌نام حساب",
    "password_change": "تغییر رمز عبور",
    "bot_link_code_created": "دریافت کد اتصال از ربات",
    "bot_unbind_code_requested": "درخواست کد قطع اتصال (ربات)",
    "bot_unbind_code_failed": "کد قطع اتصال اشتباه (ربات)",
}


def action_fa(action: str) -> str:
    return ACTION_FA.get(action, action or "…")
