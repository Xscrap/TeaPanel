"""
TeaPanel Bot، Keyboard: پشتیبانی / تیکت (مرحلهٔ ۸)
"""
from .main_menu import back_home_row, cancel_row


def support_menu() -> dict:
    return {"inline_keyboard": [
        [{"text": "🎫 ایجاد تیکت جدید", "callback_data": "tkt:new"}],
        [{"text": "📂 تیکت‌های من", "callback_data": "tkt:list"}],
        [{"text": "💬 پاسخ‌های جدید", "callback_data": "tkt:unread"}],
        [{"text": "📋 پیگیری تیکت", "callback_data": "tkt:track"}],
        back_home_row(),
    ]}


def ticket_categories() -> dict:
    return {"inline_keyboard": [
        [{"text": "🔧 فنی", "callback_data": "tktcat:technical"},
         {"text": "💳 مالی", "callback_data": "tktcat:billing"}],
        [{"text": "🔑 دسترسی", "callback_data": "tktcat:access"},
         {"text": "📄 سایر", "callback_data": "tktcat:other"}],
        cancel_row(),
    ]}


def ticket_view(ticket_id: str, can_reply: bool) -> dict:
    rows = []
    if can_reply:
        rows.append([{"text": "💬 ارسال پاسخ", "callback_data": f"tktreply:{ticket_id}"},
                     {"text": "⚫️ بستن تیکت", "callback_data": f"tktclose:{ticket_id}"}])
    rows.append(back_home_row("m:support"))
    return {"inline_keyboard": rows}


def ticket_item_row(ticket_id: str, subject: str, unread: int) -> list:
    label = ("🔴 " if unread else "") + (subject or ticket_id)[:24]
    return [{"text": label, "callback_data": f"tktv:{ticket_id}"}]
