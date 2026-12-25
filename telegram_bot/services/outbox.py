"""
═══════════════════════════════════════════════════════════════════════
 TeaPanel Bot، Outbox Service
 پمپ صف پیام‌های Backend → تلگرام:
   • دریافت پیام‌های UNSENT از /api/bot/outbox
   • ارسال واقعی (متن یا تصویر رسید + دکمه‌های مدیر)
   • ACK فقط پس از ارسال موفق، جلوگیری از ارسال تکراری
   • پیام منقضی هرگز ارسال نمی‌شود (TTL سمت Backend اعمال می‌شود)
   • خطای یک پیام کل ربات را متوقف نمی‌کند
   • رعایت retry_after تلگرام
═══════════════════════════════════════════════════════════════════════
"""
import time

from .. import config
from . import api_client, telegram_auth as tg
from .api_client import ApiError
from ..keyboards.main_menu import admin_deposit_actions


def pump_once() -> None:
    """یک دور کامل: گرفتن صف، ارسال، ACK."""
    try:
        messages = api_client.fetch_outbox(limit=20)
    except ApiError as e:
        print(f"[OUTBOX] fetch error: {e.message}")
        return
    if not messages:
        return
    sent_ids = []
    for m in messages:
        chat_id = str(m.get("chat_id", ""))
        text = m.get("text", "")
        kind = m.get("kind", "message")
        meta = m.get("meta") or {}
        if not chat_id:
            # پیام بدون مقصد (مثلاً dev_code) — ACK تا صف گیر نکند
            sent_ids.append(m["id"])
            continue
        try:
            if kind == "admin_deposit" and meta.get("request_id"):
                rid = meta["request_id"]
                photo_sent = False
                try:
                    img, mime = api_client.download_receipt(rid)
                    if img and mime.startswith("image/"):
                        tg.send_photo(chat_id, img,
                                      caption=text,
                                      filename="receipt." + mime.split("/")[-1].split(";")[0],
                                      reply_markup=admin_deposit_actions(rid))
                        photo_sent = True
                except (ApiError, tg.TelegramError):
                    pass  # رسیدی نیست یا خطا — متن ساده با دکمه‌ها فرستاده می‌شود
                if not photo_sent:
                    tg.send_message(chat_id, text, reply_markup=admin_deposit_actions(rid))
            else:
                tg.send_message(chat_id, text)
            sent_ids.append(m["id"])
        except tg.TelegramError as e:
            print(f"[OUTBOX] send error to {chat_id}: {e.description}")
            if e.retry_after:
                time.sleep(e.retry_after)
            break  # بقیه در دور بعد — پیام‌های قبلی ACK شده‌اند (بدون تکرار)
    if sent_ids:
        try:
            api_client.ack_outbox(sent_ids)
        except ApiError as e:
            print(f"[OUTBOX] ack error: {e.message}")
