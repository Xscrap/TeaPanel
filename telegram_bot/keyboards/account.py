"""
TeaPanel Bot، Keyboard: حساب کاربری (مرحلهٔ ۵)
"""
from .main_menu import back_home_row


def account_menu() -> dict:
    return {"inline_keyboard": [
        [{"text": "👤 اطلاعات حساب", "callback_data": "acc:info"},
         {"text": "⭐ وضعیت اشتراک", "callback_data": "acc:sub"}],
        [{"text": "📅 تاریخچه اشتراک", "callback_data": "acc:subhist"}],
        [{"text": "🖥 محدودیت‌های حساب", "callback_data": "acc:limits"}],
        [{"text": "🔗 اتصال تلگرام", "callback_data": "acc:link"},
         {"text": "🔒 امنیت حساب", "callback_data": "m:security"}],
        [{"text": "📊 فعالیت‌های اخیر", "callback_data": "acc:activity"}],
        back_home_row(),
    ]}


def link_menu(connected: bool) -> dict:
    if connected:
        return {"inline_keyboard": [
            [{"text": "🔓 قطع اتصال تلگرام", "callback_data": "sec:unbind"}],
            back_home_row("m:account"),
        ]}
    return {"inline_keyboard": [
        [{"text": "🔐 دریافت کد اتصال (۶ رقم)", "callback_data": "lnk:code"}],
        back_home_row("m:account"),
    ]}


def subscription_menu(purchase_enabled: bool) -> dict:
    row = back_home_row("m:account")   # خودش یک سطر کامل است — دوباره داخل لیست نکنیم
    if purchase_enabled:
        return {"inline_keyboard": [
            [{"text": "🛒 خرید / تمدید اشتراک", "callback_data": "sub:plans"}],
            [{"text": "📅 تاریخچه اشتراک", "callback_data": "acc:subhist"}],
            row,
        ]}
    return {"inline_keyboard": [
        [{"text": "📅 تاریخچه اشتراک", "callback_data": "acc:subhist"}],
        row,
    ]}
