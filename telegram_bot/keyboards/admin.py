"""
TeaPanel Bot، Keyboard: پنل مدیریت تلگرام
دسترسی: نقش مرکزی Backend، TELEGRAM_OWNER_ID در فایل .env
یا ادمین‌های افزوده‌شده توسط Owner، مجوز نهایی همیشه در Backend است.
"""
from .main_menu import back_home_row


def admin_menu(is_owner: bool | None = None) -> dict:
    """منوی پنل مدیریت.
    is_owner: None = هنوز نامشخص (قبل از اولین فراخوانی)، در این حالت
    مدیریت ادمین‌ها هم نشان داده می‌شود و Backend خودش مجوز را رد می‌کند."""
    buttons = [
        [{"text": "📊 آمار کلی", "callback_data": "adm:stats"}],
        [{"text": "📦 سفارش‌های خدمات", "callback_data": "adm:services"},
         {"text": "🧾 رسیدهای مالی", "callback_data": "adm:receipts"}],
        [{"text": "🎫 تیکت‌های پشتیبانی", "callback_data": "adm:tickets"},
         {"text": "💰 درخواست‌های مالی", "callback_data": "adm:deposits"}],
        [{"text": "📨 وضعیت صف پیام‌ها", "callback_data": "adm:outbox"}],
    ]
    if is_owner is not False:
        buttons.append([{"text": "👥 مدیریت ادمین‌ها", "callback_data": "adm:admins"}])
    buttons.append(back_home_row())
    return {"inline_keyboard": buttons}


def capacity_keyboard(sid: str) -> dict:
    """کیبورد انتخاب ظرفیت سرور، فرمت «نوع و ظرفیت» ثابت است و فقط
    عدد ظرفیت تغییر می‌کند."""
    caps = [8, 16, 32, 64, 128, 256, 512, 1024]
    rows = [
        [{"text": f"{caps[0]}", "callback_data": f"svcap:{sid}:{caps[0]}"},
         {"text": f"{caps[1]}", "callback_data": f"svcap:{sid}:{caps[1]}"},
         {"text": f"{caps[2]}", "callback_data": f"svcap:{sid}:{caps[2]}"},
         {"text": f"{caps[3]}", "callback_data": f"svcap:{sid}:{caps[3]}"}],
        [{"text": f"{caps[4]}", "callback_data": f"svcap:{sid}:{caps[4]}"},
         {"text": f"{caps[5]}", "callback_data": f"svcap:{sid}:{caps[5]}"}],
        [{"text": f"{caps[6]}", "callback_data": f"svcap:{sid}:{caps[6]}"},
         {"text": f"{caps[7]}", "callback_data": f"svcap:{sid}:{caps[7]}"}],
        [{"text": "✍️ عدد دلخواه", "callback_data": f"svcap:{sid}:custom"},
         {"text": "❌ لغو", "callback_data": "svd:cancel:0"}],
    ]
    return {"inline_keyboard": rows}


def service_row_actions(sid: str, pending: bool) -> dict:
    rows = []
    if pending:
        rows.append([{"text": "📦 تحویل سفارش", "callback_data": f"svd:start:{sid}"}])
    else:
        rows.append([{"text": "✏️ ویرایش اطلاعات تحویل", "callback_data": f"svd:edit:{sid}"}])
    rows.append([{"text": "⬅️ بازگشت", "callback_data": "adm:services"},
                 {"text": "🏠 خانه", "callback_data": "home"}])
    return {"inline_keyboard": rows}


def svc_use_plan_keyboard(sid: str) -> dict:
    """برای بات: نوع سرویس می‌تواند همان نام پلن باشد یا متن دلخواه."""
    return {"inline_keyboard": [
        [{"text": "✔️ همان نام پلن", "callback_data": f"svd:useplan:{sid}"}],
        [{"text": "❌ لغو", "callback_data": "svd:cancel:0"}],
    ]}


def svc_confirm_keyboard(sid: str) -> dict:
    return {"inline_keyboard": [
        [{"text": "✅ تأیید و تحویل", "callback_data": f"svd:ok:{sid}"},
         {"text": "❌ لغو", "callback_data": "svd:cancel:0"}],
    ]}


def svc_back_to_service(sid: str) -> dict:
    return {"inline_keyboard": [
        [{"text": "⬅️ بازگشت به سفارش", "callback_data": f"admvs:v:{sid}"}],
    ]}


def ticket_actions(ticket_id: str, closed: bool = False) -> dict:
    """دکمه‌های یک تیکت، پاسخ / بستن / بازگشت."""
    rows = []
    if not closed:
        rows.append([{"text": "✍️ پاسخ به تیکت", "callback_data": f"admtr:{ticket_id}"}])
        rows.append([{"text": "🔒 بستن تیکت", "callback_data": f"admtc:{ticket_id}"}])
    rows.append([{"text": "⬅️ بازگشت به تیکت‌ها", "callback_data": "adm:tickets"}])
    return {"inline_keyboard": rows}


def receipts_menu_back() -> dict:
    return {"inline_keyboard": [back_home_row("m:admin")]}


def admin_row_actions(tg_id: str) -> dict:
    """دکمهٔ حذف یک ادمین، فقط Owner (Backend هم کنترل می‌کند)."""
    return {"inline_keyboard": [
        [{"text": "➖ حذف این ادمین", "callback_data": f"adma:rm:{tg_id}"}],
        [{"text": "⬅️ بازگشت", "callback_data": "adm:admins"}],
    ]}


def confirm_remove_admin(tg_id: str) -> dict:
    return {"inline_keyboard": [
        [{"text": "✅ بله، حذف شود", "callback_data": f"adma:rmok:{tg_id}"},
         {"text": "❌ انصراف", "callback_data": "adm:admins"}],
    ]}
