"""
TeaPanel Bot، Keyboard: اعلان‌ها (مرحلهٔ ۹) + امنیت (مرحلهٔ ۱۰)
"""
from .main_menu import back_home_row


def notifications_menu() -> dict:
    return {"inline_keyboard": [
        [{"text": "📢 اعلان‌های سیستم", "callback_data": "ntf:system"}],
        [{"text": "💬 پاسخ‌های خوانده‌نشده", "callback_data": "tkt:unread"}],
        [{"text": "🧾 درخواست‌های مالی", "callback_data": "ntf:finance"}],
        back_home_row(),
    ]}


def security_menu(connected: bool) -> dict:
    rows = [
        [{"text": "🔗 وضعیت اتصال تلگرام", "callback_data": "sec:status"}],
        [{"text": "💻 نشست‌های فعال سایت", "callback_data": "sec:sessions"}],
    ]
    if connected:
        rows.append([{"text": "🔓 قطع اتصال حساب", "callback_data": "sec:unbind"}])
    else:
        rows.append([{"text": "🔐 اتصال حساب با کد ۶ رقمی", "callback_data": "lnk:code"}])
    rows.append(back_home_row())
    return {"inline_keyboard": rows}


def unbind_confirm_kb() -> dict:
    """تأیید نهایی برای عملیات حساس قطع اتصال."""
    return {"inline_keyboard": [
        [{"text": "⚠️ بله، کد تأیید بفرست", "callback_data": "secunbind:yes"},
         {"text": "❌ لغو", "callback_data": "secunbind:no"}],
    ]}
