"""
═══════════════════════════════════════════════════════════════════════
 TeaPanel Bot، Telegram Auth Service
 لایهٔ ارتباط با Telegram Bot API، واقعی، بدون Mock.
 پشتیبانی: sendMessage / sendPhoto / getFile / download file /
           answerCallbackQuery / setWebhook / deleteWebhook / getUpdates
═══════════════════════════════════════════════════════════════════════
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional

from .. import config

# ── پایهٔ API تلگرام — پیش‌فرض: API واقعی تلگرام ──
# فقط برای تست/CI قابل بازنویسی است (مثلاً TELEGRAM_API_BASE=http://127.0.0.1:9090/bot)
API_BASE = os.getenv("TELEGRAM_API_BASE", "https://api.telegram.org/bot").rstrip("/")
FILE_API_BASE = os.getenv("TELEGRAM_FILE_API_BASE",
                          "https://api.telegram.org/file/bot").rstrip("/")


class TelegramError(Exception):
    def __init__(self, description: str, code: int = 0, retry_after: int = 0):
        super().__init__(description)
        self.description = description
        self.code = code
        self.retry_after = retry_after


def _call(method: str, payload: Optional[dict] = None, timeout: int = 35) -> Any:
    url = f"{API_BASE}{config.TELEGRAM_BOT_TOKEN}/{method}"
    body = json.dumps(payload or {}, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=body,
                                 headers={"Content-Type": "application/json"},
                                 method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            d = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            d = json.loads(e.read().decode("utf-8"))
        except Exception:
            raise TelegramError(f"HTTP {e.code}", code=e.code)
        if d.get("parameters", {}).get("retry_after"):
            raise TelegramError(d.get("description", "telegram error"),
                                code=e.code, retry_after=d["parameters"]["retry_after"])
        raise TelegramError(d.get("description", "telegram error"), code=e.code)
    except urllib.error.URLError as e:
        raise TelegramError(f"ارتباط با تلگرام برقرار نشد: {e.reason}")
    if not d.get("ok"):
        raise TelegramError(d.get("description", "telegram error"))
    return d.get("result")


def _multipart_photo(photo_bytes: bytes, filename: str, fields: dict) -> Any:
    """sendPhoto با آپلود باینری واقعی."""
    boundary = "tpb" + str(int(__import__("time").time() * 1000))
    body = b""
    for k, v in fields.items():
        body += (f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n').encode()
    body += (f'--{boundary}\r\nContent-Disposition: form-data; name="photo"; filename="{filename}"\r\n'
             f'Content-Type: application/octet-stream\r\n\r\n').encode() + photo_bytes + b"\r\n"
    body += f"--{boundary}--\r\n".encode()
    url = f"{API_BASE}{config.TELEGRAM_BOT_TOKEN}/sendPhoto"
    req = urllib.request.Request(url, data=body, headers={
        "Content-Type": f"multipart/form-data; boundary={boundary}",
    }, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            d = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            d = json.loads(e.read().decode("utf-8"))
        except Exception:
            raise TelegramError(f"HTTP {e.code}", code=e.code)
        raise TelegramError(d.get("description", "telegram error"), code=e.code)
    if not d.get("ok"):
        raise TelegramError(d.get("description", "telegram error"))
    return d.get("result")


# ── High-level ───────────────────────────────────────────────────

def _sanitize_markup(markup: Optional[dict]) -> Optional[dict]:
    """اعتبارسنجی reply_markup قبل از ارسال به تلگرام، 
    دکمهٔ خراب (رشته به‌جای Object، متنی خالی، callback_data نامعتبر)
    حذف می‌شود و در لاگ ثبت می‌گردد؛ تا «InlineKeyboardButton must be
    an Object» هرگز کل ارسال را نکُشد."""
    if not isinstance(markup, dict):
        if markup is not None:
            print("[BOT] dropped malformed reply_markup (not a dict)")
        return None
    ik = markup.get("inline_keyboard")
    if isinstance(ik, list):
        clean = []
        for r, row in enumerate(ik):
            if not isinstance(row, list):
                print(f"[BOT] dropped bad inline row {r} (not a list): {str(row)[:80]}")
                continue
            crow = []
            for b in row:
                if not isinstance(b, dict):
                    print(f"[BOT] dropped bad button (not an Object): {str(b)[:80]}")
                    continue
                txt = b.get("text")
                if not isinstance(txt, str) or not txt.strip():
                    print(f"[BOT] dropped button without text: {str(b)[:80]}")
                    continue
                cb = b.get("callback_data")
                if cb is not None and (not isinstance(cb, str) or not cb.strip()
                                       or len(cb.encode("utf-8")) > 64):
                    print(f"[BOT] dropped button with invalid callback_data: {str(cb)[:80]}")
                    continue
                if "callback_data" not in b and "url" not in b and "web_app" not in b:
                    print(f"[BOT] dropped button without action: {str(b)[:80]}")
                    continue
                crow.append(b)
            if crow:
                clean.append(crow)
        if not clean:
            return None
        out = dict(markup)
        out["inline_keyboard"] = clean
        return out
    rk = markup.get("keyboard")
    if isinstance(rk, list):
        clean = []
        for r, row in enumerate(rk):
            if not isinstance(row, list):
                print(f"[BOT] dropped bad reply row {r}: {str(row)[:80]}")
                continue
            crow = [b for b in row if isinstance(b, (str, dict))]
            if crow:
                clean.append(crow)
        if not clean:
            return None
        out = dict(markup)
        out["keyboard"] = clean
        return out
    return markup


def get_me() -> dict:
    return _call("getMe")


def send_message(chat_id: str, text: str,
                 reply_markup: Optional[dict] = None,
                 disable_web_preview: bool = True) -> dict:
    payload: Dict[str, Any] = {
        "chat_id": str(chat_id),
        "text": text[:4096],
        "parse_mode": "HTML",
    }
    if disable_web_preview:
        payload["link_preview_options"] = {"is_disabled": True}
    reply_markup = _sanitize_markup(reply_markup)
    if reply_markup:
        payload["reply_markup"] = reply_markup
    return _call("sendMessage", payload)


def send_chat_action(chat_id: str, action: str = "typing") -> None:
    """نمایش وضعیت «در حال نوشتن…»، خطاهایش نادیده گرفته می‌شود."""
    try:
        _call("sendChatAction", {"chat_id": str(chat_id), "action": action},
              timeout=5)
    except TelegramError:
        pass


def edit_message_text(chat_id: str, message_id: int, text: str,
                      reply_markup: Optional[dict] = None) -> bool:
    """ویرایش پیام قبلی، برای منوهای Inline که چت شلوغ نشود.
    False = پیام قابل ویرایش نبود (باید پیام جدید فرستاده شود)."""
    payload: Dict[str, Any] = {
        "chat_id": str(chat_id),
        "message_id": int(message_id),
        "text": text[:4096],
        "parse_mode": "HTML",
        "link_preview_options": {"is_disabled": True},
    }
    reply_markup = _sanitize_markup(reply_markup)
    if reply_markup:
        payload["reply_markup"] = reply_markup
    try:
        _call("editMessageText", payload)
        return True
    except TelegramError as e:
        # «message is not modified» → موفق (همان متن قبلی)
        if "not modified" in (e.description or ""):
            return True
        return False


def send_photo(chat_id: str, photo_bytes: bytes, caption: str = "",
               filename: str = "receipt.jpg",
               reply_markup: Optional[dict] = None) -> dict:
    fields = {"chat_id": str(chat_id), "caption": caption[:1024], "parse_mode": "HTML"}
    if reply_markup:
        fields["reply_markup"] = json.dumps(reply_markup)
    return _multipart_photo(photo_bytes, filename, fields)


def answer_callback(callback_query_id: str, text: str = "",
                    show_alert: bool = False) -> bool:
    try:
        _call("answerCallbackQuery", {
            "callback_query_id": callback_query_id,
            "text": text[:200],
            "show_alert": show_alert,
        })
        return True
    except TelegramError:
        return False


def get_file(file_id: str) -> dict:
    return _call("getFile", {"file_id": file_id})


def download_file(file_path: str) -> bytes:
    url = f"{FILE_API_BASE}{config.TELEGRAM_BOT_TOKEN}/{file_path}"
    with urllib.request.urlopen(url, timeout=60) as resp:
        return resp.read()


def get_updates(offset: int = 0, timeout: int = 25) -> List[dict]:
    return _call("getUpdates", {
        "offset": offset,
        "timeout": timeout,
        "allowed_updates": ["message", "callback_query"],
    }, timeout=timeout + 10)


def set_webhook(url: str, secret_token: str = "") -> bool:
    payload: Dict[str, Any] = {
        "url": url,
        "allowed_updates": ["message", "callback_query"],
    }
    if secret_token:
        payload["secret_token"] = secret_token
    return _call("setWebhook", payload)


def delete_webhook() -> bool:
    return _call("deleteWebhook", {"drop_pending_updates": False})
