"""
TeaPanel Bot، Keyboard: سرویس‌های من (مرحلهٔ ۷)
"""
from .main_menu import back_home_row


def services_menu() -> dict:
    return {"inline_keyboard": [
        [{"text": "🖥 سرویس‌های من", "callback_data": "srv:list"}],
        [{"text": "📊 وضعیت سرورها", "callback_data": "srv:status"}],
        [{"text": "👥 اعضا و محدودیت‌ها", "callback_data": "srv:members"}],
        [{"text": "📅 اعتبار سرویس‌ها", "callback_data": "srv:credit"}],
        back_home_row(),
    ]}


def server_detail_row(server_id: str) -> dict:
    return {"inline_keyboard": [
        [{"text": "📋 جزئیات سرویس", "callback_data": f"srv:detail:{server_id}"}],
        back_home_row("m:services"),
    ]}
