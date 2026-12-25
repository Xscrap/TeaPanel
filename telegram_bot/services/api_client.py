"""
═══════════════════════════════════════════════════════════════════════
 TeaPanel Bot، API Client
 ارتباط با Backend اصلی TeaPanel با احراز هویت HMAC سرویس:
   X-Bot-TS    : unix seconds (±300s)
   X-Bot-Nonce : random یک‌بارمصرف
   X-Bot-Sign  : HMAC-SHA256(secret, "ts|nonce|" + raw_body)
 هیچ منطق مالی در این فایل نیست، فقط کلاینت HTTP برای Backend.
═══════════════════════════════════════════════════════════════════════
"""
import hashlib
import hmac
import json
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, Optional, Tuple

from .. import config


class ApiError(Exception):
    def __init__(self, message: str, error_code: str = "", status: int = 0):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.status = status


def _request(method: str, path: str, payload: Optional[dict] = None,
             timeout: int = 20) -> Any:
    url = config.TEAPANEL_API_URL.rstrip("/") + path
    body = b"" if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    ts = str(int(time.time()))
    nonce = secrets.token_hex(8)
    sign = hmac.new(
        config.TEAPANEL_BOT_API_KEY.encode(),
        f"{ts}|{nonce}|".encode() + body,
        hashlib.sha256,
    ).hexdigest()
    headers = {
        "Content-Type": "application/json",
        "X-Bot-TS": ts,
        "X-Bot-Nonce": nonce,
        "X-Bot-Sign": sign,
    }
    req = urllib.request.Request(url, data=body if method == "POST" else None,
                                 headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            d = json.loads(e.read().decode("utf-8"))
            raise ApiError(d.get("error", "خطای Backend"),
                           error_code=d.get("error_code", ""), status=e.code)
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise ApiError(f"Backend HTTP {e.code}", status=e.code)
    except urllib.error.URLError as e:
        raise ApiError(f"ارتباط با سرور برقرار نشد: {e.reason}")
    except TimeoutError:
        raise ApiError("پاسخ Backend بیش از حد طول کشید")


def get(path: str, params: Optional[dict] = None, timeout: int = 20) -> Any:
    if params:
        path = path + "?" + urllib.parse.urlencode(params)
    return _request("GET", path, None, timeout=timeout)


def post(path: str, payload: Optional[dict] = None, timeout: int = 20) -> Any:
    return _request("POST", path, payload or {}, timeout=timeout)


# ── Typed helpers ────────────────────────────────────────────────

def ping() -> dict:
    return get("/api/bot/ping")


def resolve(telegram_id: str) -> Optional[dict]:
    """حساب متصل به این telegram_id، None اگر متصل نیست."""
    try:
        d = post("/api/bot/resolve", {"telegram_id": telegram_id})
        return d.get("account")
    except ApiError as e:
        if e.error_code == "not_linked":
            return None
        raise


def resolve_status(telegram_id: str) -> Tuple[Optional[dict], bool]:
    """(حساب متصل یا None، آیا پنل مدیریت تلگرام دارد؟)
    پنل مدیریت بر اساس فایل تنظیمات Backend (TELEGRAM_OWNER_ID)، فهرست
    ادمین‌های افزوده‌شده توسط Owner یا نقش مرکزی حساب متصل است."""
    try:
        d = post("/api/bot/resolve", {"telegram_id": telegram_id})
        return d.get("account"), bool(d.get("bot_admin", False))
    except ApiError as e:
        if e.error_code == "not_linked":
            return None, False
        raise


def consume_link(token: str, telegram_id: str, telegram_username: str = "") -> dict:
    d = post("/api/bot/link/consume", {
        "token": token, "telegram_id": telegram_id,
        "telegram_username": telegram_username,
    })
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d["account"]


def start_consume(token: str, telegram_id: str, telegram_username: str = "") -> Tuple[str, dict]:
    """نقطهٔ ورود یکسان /start <token>:
       توکن ثبت‌نام → نهایی‌سازی ثبت‌نام در Backend
       توکن اتصال → اتصال حساب موجود
       خروجی: (kind, account)، kind: registration | link"""
    d = post("/api/bot/start/consume", {
        "token": token, "telegram_id": telegram_id,
        "telegram_username": telegram_username,
    })
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d.get("kind", "link"), d["account"]


def register_code_consume(code: str, telegram_id: str,
                          telegram_username: str = "") -> dict:
    """مصرف کد ۶ رقمی ثبت‌نام، روش اصلی (مستقل از دستگاه):
       کاربر در سایت کد می‌گیرد و در ربات وارد می‌کند."""
    d = post("/api/bot/register/code/consume", {
        "code": code, "telegram_id": telegram_id,
        "telegram_username": telegram_username,
    })
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d["account"]


def account(telegram_id: str) -> dict:
    d = post("/api/bot/account", {"telegram_id": telegram_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def wallet(telegram_id: str, tx_limit: int = 10) -> dict:
    d = post("/api/bot/wallet", {"telegram_id": telegram_id, "tx_limit": tx_limit})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def payment_info() -> dict:
    d = get("/api/bot/payment-info")
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"))
    return d


def create_deposit(telegram_id: str, amount: int) -> dict:
    d = post("/api/bot/deposit/create", {"telegram_id": telegram_id, "amount": str(amount)})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def upload_receipt(telegram_id: str, request_id: str,
                   filename: str, file_bytes: bytes) -> dict:
    import base64
    d = post("/api/bot/deposit/%s/receipt" % request_id, {
        "telegram_id": telegram_id,
        "filename": filename,
        "data_b64": base64.b64encode(file_bytes).decode("ascii"),
    }, timeout=30)
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def set_phone(telegram_id: str, phone: str) -> dict:
    """ثبت شمارهٔ تلفن حساب از Contact تلگرام، در Backend."""
    d = post("/api/bot/phone", {"telegram_id": telegram_id, "phone": phone})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def deposit_status(telegram_id: str, request_id: str) -> dict:
    d = get("/api/bot/deposit/%s" % request_id, {"telegram_id": telegram_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d["request"]


def download_receipt(request_id: str) -> Tuple[bytes, str]:
    """دریافت تصویر رسید (Response باینری از Backend)، (bytes, mimetype)."""
    url = config.TEAPANEL_API_URL.rstrip("/") + "/api/bot/deposit/%s/receipt-image" % request_id
    ts = str(int(time.time()))
    nonce = secrets.token_hex(8)
    sign = hmac.new(
        config.TEAPANEL_BOT_API_KEY.encode(),
        f"{ts}|{nonce}|".encode() + b"",
        hashlib.sha256,
    ).hexdigest()
    req = urllib.request.Request(url, headers={
        "X-Bot-TS": ts, "X-Bot-Nonce": nonce, "X-Bot-Sign": sign,
    }, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.read(), resp.headers.get("Content-Type", "image/jpeg")
    except urllib.error.HTTPError as e:
        raise ApiError(f"دریافت رسید ناموفق بود (HTTP {e.code})", status=e.code)
    except urllib.error.URLError as e:
        raise ApiError(f"ارتباط با سرور برقرار نشد: {e.reason}")


def decide_deposit(telegram_id: str, request_id: str,
                   action: str, reason: str = "", note: str = "") -> dict:
    d = post("/api/bot/deposit/decide", {
        "telegram_id": telegram_id, "request_id": request_id,
        "action": action, "reason": reason, "note": note,
    })
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def plans() -> list:
    d = get("/api/bot/plans")
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"))
    return d.get("plans", [])


def subscription(telegram_id: str) -> dict:
    d = post("/api/bot/subscription", {"telegram_id": telegram_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def purchase(telegram_id: str, plan_id: str) -> dict:
    d = post("/api/bot/purchase", {"telegram_id": telegram_id, "plan_id": plan_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def fetch_outbox(limit: int = 20) -> list:
    d = get("/api/bot/outbox", {"limit": limit})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"))
    return d.get("messages", [])


def ack_outbox(ids: list) -> int:
    d = post("/api/bot/outbox/ack", {"ids": ids})
    return d.get("acked", 0)


# ── Link Code (اتصال با کد شش‌رقمی) ───────────────────────────────

def link_code_new(telegram_id: str, telegram_username: str = "") -> dict:
    d = post("/api/bot/link/code/new", {
        "telegram_id": telegram_id, "telegram_username": telegram_username,
    })
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


# ── Account extras (فعالیت / نشست / امنیت) ────────────────────────

def activity(telegram_id: str, limit: int = 12) -> list:
    d = post("/api/bot/activity", {"telegram_id": telegram_id, "limit": limit})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"))
    return d.get("activities", [])


def sessions(telegram_id: str) -> dict:
    d = post("/api/bot/sessions", {"telegram_id": telegram_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"))
    return d


def unbind_request(telegram_id: str) -> dict:
    d = post("/api/bot/security/unbind/request", {"telegram_id": telegram_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def unbind_confirm(telegram_id: str, challenge_id: str, code: str) -> dict:
    d = post("/api/bot/security/unbind/confirm", {
        "telegram_id": telegram_id, "challenge_id": challenge_id, "code": code,
    })
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


# ── Tickets (پشتیبانی) ────────────────────────────────────────────

def tickets_list(telegram_id: str) -> dict:
    d = post("/api/bot/tickets", {"telegram_id": telegram_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"))
    return d


def ticket_create(telegram_id: str, category: str, subject: str, body: str) -> dict:
    d = post("/api/bot/tickets/create", {
        "telegram_id": telegram_id, "category": category,
        "subject": subject, "body": body,
    })
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def ticket_get(telegram_id: str, ticket_id: str) -> dict:
    d = post("/api/bot/tickets/%s" % ticket_id, {"telegram_id": telegram_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def ticket_reply(telegram_id: str, ticket_id: str, body: str) -> dict:
    d = post("/api/bot/tickets/%s/reply" % ticket_id, {
        "telegram_id": telegram_id, "body": body,
    })
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def ticket_close(telegram_id: str, ticket_id: str) -> dict:
    d = post("/api/bot/tickets/%s/close" % ticket_id, {"telegram_id": telegram_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def ticket_read(telegram_id: str, ticket_id: str) -> None:
    post("/api/bot/tickets/%s/read" % ticket_id, {"telegram_id": telegram_id})


# ── Notifications (مرکز اعلان‌ها) ─────────────────────────────────

def notifications(telegram_id: str) -> dict:
    d = post("/api/bot/notifications", {"telegram_id": telegram_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"))
    return d


# ── Services (سرویس‌های من) ───────────────────────────────────────

def services(telegram_id: str) -> dict:
    d = post("/api/bot/services", {"telegram_id": telegram_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"))
    return d


# ── Admin (پنل مدیریت — مجوز واقعی در Backend) ───────────────────

def admin_summary(telegram_id: str) -> dict:
    d = post("/api/bot/admin/summary", {"telegram_id": telegram_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def admin_deposits(telegram_id: str) -> list:
    d = post("/api/bot/admin/deposits", {"telegram_id": telegram_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d.get("deposits", [])


def admin_tickets(telegram_id: str) -> list:
    d = post("/api/bot/admin/tickets", {"telegram_id": telegram_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d.get("tickets", [])


def admin_outbox(telegram_id: str) -> dict:
    d = post("/api/bot/admin/outbox", {"telegram_id": telegram_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d.get("outbox", {})


def admin_ticket_get(telegram_id: str, ticket_id: str) -> dict:
    d = post("/api/bot/admin/ticket/%s" % ticket_id, {"telegram_id": telegram_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def admin_ticket_reply(telegram_id: str, ticket_id: str, body: str) -> dict:
    d = post("/api/bot/admin/ticket/%s/reply" % ticket_id, {
        "telegram_id": telegram_id, "body": body,
    })
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def admin_ticket_close(telegram_id: str, ticket_id: str) -> dict:
    d = post("/api/bot/admin/ticket/%s/close" % ticket_id, {"telegram_id": telegram_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def admin_admins_list(telegram_id: str) -> dict:
    d = post("/api/bot/admin/admins/list", {"telegram_id": telegram_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def admin_admins_add(telegram_id: str, new_tg_id: str) -> dict:
    d = post("/api/bot/admin/admins/add", {
        "telegram_id": telegram_id, "new_admin_id": new_tg_id,
    })
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def admin_admins_remove(telegram_id: str, target_tg_id: str) -> dict:
    d = post("/api/bot/admin/admins/remove", {
        "telegram_id": telegram_id, "target_id": target_tg_id,
    })
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


# ── Admin Services (مدیریت خدمات — فهرست/جزئیات/تحویل) ────────────

def admin_services(telegram_id: str, pending_only: bool = True) -> dict:
    d = post("/api/bot/admin/services", {
        "telegram_id": telegram_id, "pending_only": bool(pending_only),
    })
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d


def admin_service_get(telegram_id: str, service_id: str) -> dict:
    d = post("/api/bot/admin/service/%s" % service_id, {"telegram_id": telegram_id})
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا"), error_code=d.get("error_code", ""))
    return d["service"]


def admin_service_deliver(telegram_id: str, service_id: str,
                          payload: dict, action: str = "deliver") -> dict:
    d = post("/api/bot/admin/service/%s/deliver" % service_id, {
        "telegram_id": telegram_id, "payload": payload, "action": action,
    })
    if not d.get("ok"):
        raise ApiError(d.get("error", "خطا") or d.get("message", "خطا"),
                       error_code=d.get("error_code", ""))
    return d
