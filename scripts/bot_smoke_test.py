# -*- coding: utf-8 -*-
"""
═══════════════════════════════════════════════════════════════════════
 TeaPanel، Bot Service End-to-End Smoke Test
 سرویس واقعی ربات (telegram_bot/bot.py) را با Backend واقعی اجرا می‌کند؛
 فقط Telegram Bot API با یک سرور HTTP محلی جابه‌جا می‌شود (TELEGRAM_API_BASE).

 سناریو:
   ۱) بوت Backend + Fake Telegram API + سرویس ربات
   ۲) ثبت‌نام مستقل کاربر → دریافت Deep Link از سایت
   ۳) /start <token> از سمت تلگرام → اتصال حساب → پیام موفقیت از ربات
   ۴) /start بدون توکن → منوی اصلی (حساب متصل)
   ۵) درخواست شارژ از سایت → اعلان مدیر از صف Outbox توسط ربات پمپ و ارسال می‌شود

 اجرا:  python scripts/bot_smoke_test.py
═══════════════════════════════════════════════════════════════════════
"""
import http.cookiejar
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT, "tests"))
from _server import TestServer  # noqa: E402

BOT_TOKEN = "TEST_TOKEN_PLACEHOLDER"
ADMIN_TG_ID = "888001"
USER_TG_ID = "777123456"

results = []


def step(name, ok, extra=""):
    results.append((name, ok))
    print(("PASS" if ok else "FAIL"), "|", name, "|", str(extra)[:140])
    if not ok:
        raise SystemExit(f"FAILED: {name} {extra}")


# Fake Telegram Bot API

class FakeTG:
    def __init__(self):
        self.lock = threading.Lock()
        self.updates = []          # pending updates for getUpdates
        self.sent = []             # every outgoing call: {method, payload}
        self._uid = 1000
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        self.port = s.getsockname()[1]
        s.close()

    def push_update(self, message=None, callback=None):
        with self.lock:
            self._uid += 1
            u = {"update_id": self._uid}
            if message is not None:
                u["message"] = message
            if callback is not None:
                u["callback_query"] = callback
            self.updates.append(u)

    def pop_updates(self):
        with self.lock:
            out, self.updates = self.updates, []
            return out

    def record(self, method, payload):
        with self.lock:
            self.sent.append({"method": method, "payload": payload})

    def messages(self):
        with self.lock:
            return [m for m in self.sent if m["method"] == "sendMessage"]

    def base(self):
        return f"http://127.0.0.1:{self.port}/bot{BOT_TOKEN}"


class Handler(BaseHTTPRequestHandler):
    fake = None

    def log_message(self, *a):  # silence
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        path = self.path.split("?")[0]
        parts = path.rsplit("/", 1)
        method = parts[-1] if len(parts) > 1 else ""
        n = int(self.headers.get("Content-Length", 0) or 0)
        try:
            payload = json.loads(self.rfile.read(n).decode() or "{}")
        except Exception:
            payload = {}
        f = self.fake
        if method == "getMe":
            self._json({"ok": True, "result": {
                "id": 1, "is_bot": True, "first_name": "TeaPanel",
                "username": "TeaPanelBot"}})
        elif method == "getUpdates":
            ups = f.pop_updates()
            self._json({"ok": True, "result": ups})
        elif method in ("sendMessage", "sendPhoto", "answerCallbackQuery",
                        "setWebhook", "deleteWebhook", "editMessageText"):
            f.record(method, payload)
            self._json({"ok": True, "result": {"message_id": len(f.sent)}})
        elif method == "sendChatAction":
            self._json({"ok": True, "result": True})
        elif method == "getFile":
            self._json({"ok": True, "result": {
                "file_id": "x", "file_path": "photos/x.jpg"}})
        else:
            self._json({"ok": False, "description": "unknown method"}, 404)


# Site client

class Site:
    def __init__(self, base):
        self.base = base
        self.jar = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.jar))

    def req(self, path, data=None):
        h = {}
        if data is not None:
            tok = json.loads(self.op.open(
                self.base + "/api/auth/csrf", timeout=10).read())["csrf"]
            h["X-CSRF-Token"] = tok
            h["Content-Type"] = "application/json"
            r = urllib.request.Request(self.base + path,
                                       data=json.dumps(data).encode(),
                                       headers=h, method="POST")
        else:
            r = urllib.request.Request(self.base + path, headers=h)
        try:
            resp = self.op.open(r, timeout=10)
            return resp.status, json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode())


def wait_for(fake, contains, timeout=25):
    """منتظر می‌ماند تا ربات پیامی شامل متن داده‌شده به Fake API بفرستد."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        for m in fake.messages():
            if contains in (m["payload"].get("text") or ""):
                return m["payload"]
        time.sleep(0.4)
    return None


# SCENARIO

def main():
    fake = FakeTG()
    Handler.fake = fake
    httpd = ThreadingHTTPServer(("127.0.0.1", fake.port), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    print(f"fake telegram api on :{fake.port}")

    srv = TestServer()
    srv.start()
    base = srv.base
    print(f"backend on {base}")

    bot_env = {
        **srv.env,
        "TELEGRAM_BOT_TOKEN": BOT_TOKEN,
        "TELEGRAM_API_BASE": fake.base(),
        "TELEGRAM_FILE_API_BASE": fake.base().replace("/bot", "/file/bot"),
        "TEAPANEL_API_URL": base,
        "TEAPANEL_BOT_API_KEY": "test-bot-service-key-123",
        "SITE_PUBLIC_URL": base,
        "TELEGRAM_ADMIN_IDS": ADMIN_TG_ID,
        "TELEGRAM_RUN_MODE": "polling",
        "TELEGRAM_OUTBOX_POLL_INTERVAL": "1",
    }
    bot = subprocess.Popen(
        [sys.executable, os.path.join(PROJECT, "telegram_bot", "bot.py")],
        env=bot_env, cwd=PROJECT,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

    def bot_logs():
        try:
            bot.wait(timeout=2)
            out = bot.stdout.read().decode(errors="replace") if bot.stdout else ""
            return out[-3000:]
        except Exception:
            return ""

    try:
        # ── ربات بالا آمده؟ getMe باید صدا زده شده باشد ──
        time.sleep(2.5)
        if bot.poll() is not None:
            raise SystemExit("bot exited early:\n" + bot_logs())
        step("bot service started (polling)", True, f"pid={bot.pid}")

        user = Site(base)
        UNIQ = "smoke" + secrets.token_hex(4)
        c, d = user.req("/api/auth/register", {
            "username": UNIQ, "email": f"{UNIQ}@t.com",
            "password": "smokepass1", "confirm_password": "smokepass1"})
        step("register step-1 returns telegram challenge", c == 200 and d.get("ok") and d.get("next") == "telegram", f"http={c}")
        token = d["deep_link"].split("start=", 1)[1]

        admin = Site(base)
        c, d = admin.req("/api/auth/login",
                         {"identifier": "admin@local", "password": "testpass123"})
        assert d.get("ok")
        c, d = admin.req("/api/central/finance/settings", {
            "telegram_integration_enabled": True,
            "finance_admin_telegram_ids": [ADMIN_TG_ID]})
        step("telegram integration + finance admins configured", d.get("ok"), f"http={c}")

        # ── کاربر در تلگرام: /start <token> → نهایی‌سازی ثبت‌نام ──
        fake.push_update(message={
            "chat": {"id": int(USER_TG_ID)},
            "from": {"id": int(USER_TG_ID), "username": "smoke_user"},
            "text": f"/start {token}"})
        m = wait_for(fake, "ثبت‌نام شما کامل شد")
        step("bot completed registration → account created", m is not None,
             (m or {}).get("text", "")[:80])

        c, d = user.req("/api/auth/login",
                        {"identifier": UNIQ, "password": "smokepass1"})
        step("login with password after registration", c == 200 and d.get("ok"), f"http={c}")

        # ── /start بدون توکن → منوی اصلی ──
        fake.push_update(message={
            "chat": {"id": int(USER_TG_ID)},
            "from": {"id": int(USER_TG_ID), "username": "smoke_user"},
            "text": "/start"})
        m = wait_for(fake, "خوش آمدید")
        step("plain /start → main menu (linked)", m is not None)

        # ── توکن یک‌بارمصرف: همان توکن دوباره ──
        fake.push_update(message={
            "chat": {"id": int(USER_TG_ID)},
            "from": {"id": int(USER_TG_ID), "username": "smoke_user"},
            "text": f"/start {token}"})
        m = wait_for(fake, "قبلاً استفاده شده")
        step("one-time token: reuse rejected", m is not None)

        # ── شارژ از سایت → اعلان مدیر از طریق Outbox پمپ ربات ──
        c, d = user.req("/api/wallet/deposit", {"amount": 150000})
        step("site deposit created", c == 200 and d.get("ok"), f"http={c}")
        m = wait_for(fake, "درخواست شارژ جدید")
        step("bot pumped admin notification from outbox", m is not None,
             (m or {}).get("text", "")[:80].replace("\n", " "))
        step("notification went to finance admin chat", m is not None
             and str(m.get("chat_id")) == ADMIN_TG_ID,
             (m or {}).get("chat_id"))

        n_sent = len(fake.messages())
        step("bot service end-to-end OK", n_sent >= 4, f"messages_sent={n_sent}")
        print("\n════ BOT SMOKE TEST: "
              f"{sum(1 for _, o in results if o)}/{len(results)} PASS ════")
        return 0
    finally:
        bot.terminate()
        try:
            bot.wait(timeout=8)
        except Exception:
            bot.kill()
        httpd.shutdown()
        srv.stop()


if __name__ == "__main__":
    raise SystemExit(main())
