"""
TeaPanel Bot، Keyboard: کیف پول (مرحلهٔ ۶)
"""
from .main_menu import back_home_row


def wallet_menu(deposit_enabled: bool) -> dict:
    topup = [{"text": "➕ افزایش موجودی", "callback_data": "wal:topup"}] \
        if deposit_enabled else \
        [{"text": "⛔️ شارژ غیرفعال است", "callback_data": "noop"}]
    return {"inline_keyboard": [
        [{"text": "💰 موجودی فعلی", "callback_data": "wal:balance"}],
        topup,
        [{"text": "📜 تاریخچه تراکنش‌ها", "callback_data": "wal:txs"}],
        [{"text": "💳 پرداخت‌های قبلی", "callback_data": "wal:payments"},
         {"text": "🧾 درخواست‌های مالی", "callback_data": "wal:requests"}],
        back_home_row(),
    ]}
