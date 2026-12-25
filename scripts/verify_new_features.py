# -*- coding: utf-8 -*-
"""تست یکپارچهٔ ویژگی‌های جدید این دور:
  ۱) /api/services/history، تاریخچهٔ یکپارچهٔ خرید و تمدید
  ۲) /api/services/watch، واچر رفرش خودکار
  ۳) تحویل با ظرفیت مرکب (server_capacity)، فرمت ثابت «سرور TeamSpeak ظرفیت N شارژ، از نوع یاتکا اختصاصی»
  ۴) تحویل/فهرست از API ربات (HMAC)، /api/bot/admin/services + deliver
اجرا:  python scripts/verify_new_features.py
"""
import hashlib
import hmac
import json
import os
import secrets
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tests"))

import requests  # noqa: E402
from _server import TestServer  # noqa: E402

BASE = None
BOT_KEY = "test-bot-service-key-123"
fails = []


def step(name, ok, extra=""):
    print(("PASS" if ok else "FAIL"), "|", name, "|", extra)
    if not ok:
        fails.append(name)


def bot_post(path, payload=None):
    body = json.dumps(payload or {}, ensure_ascii=False).encode("utf-8")
    ts = str(int(time.time()))
    nc = secrets.token_hex(8)
    sign = hmac.new(BOT_KEY.encode(), f"{ts}|{nc}|".encode() + body, hashlib.sha256).hexdigest()
    r = requests.post(BASE + path, data=body, headers={
        "X-Bot-TS": ts, "X-Bot-Nonce": nc, "X-Bot-Sign": sign,
        "Content-Type": "application/json"})
    try:
        return r.status_code, r.json()
    except Exception:
        return r.status_code, r.text[:200]


def admin_bot_post(path, payload=None):
    """درخواست ربات با شناسهٔ تلگرام Owner (از .env تست: 999001)."""
    p = dict(payload or {})
    p["telegram_id"] = "999001"
    return bot_post(path, p)


class C:
    def __init__(self):
        self.s = requests.Session()

    def csrf(self):
        return self.s.get(BASE + "/api/auth/csrf").json()["csrf"]

    def post(self, path, data=None):
        return self.s.post(BASE + path, json=data or {}, headers={"X-CSRF-Token": self.csrf()})

    def get(self, path):
        return self.s.get(BASE + path)


def register_client(srv):
    c = C()
    uniq = "svcuser" + secrets.token_hex(4)
    r = c.post("/api/auth/register", {
        "username": uniq,
        "email": uniq + "@t.local",
        "password": "Passw0rd!x", "confirm_password": "Passw0rd!x",
    })
    assert r.status_code == 200, r.text
    token = (r.json().get("deep_link") or "").split("?start=")[-1]
    st, d = bot_post("/api/bot/start/consume", {
        "token": token, "telegram_id": "999" + str(secrets.randbelow(99999999)).zfill(8),
        "telegram_username": "t"})
    assert st == 200 and d.get("ok"), (st, d)
    r = c.post("/api/auth/login", {"identifier": uniq, "password": "Passw0rd!x"})
    assert r.status_code == 200 and r.json().get("ok"), r.text
    return c


def main():
    global BASE
    srv = TestServer()
    srv.start()
    BASE = srv.base
    try:
        # ورود ادمین مرکزی
        admin = C()
        r = admin.post("/api/auth/login", {"identifier": "admin@local", "password": "testpass123"})
        assert r.status_code == 200, r.text

        # کاربر + شارژ + خرید سرور
        c = register_client(srv)
        r = c.post("/api/wallet/deposit", {"amount": 500000})
        dep_id = r.json()["request"]["id"]
        r = admin.post("/api/central/finance/deposit/decide",
                       {"request_id": dep_id, "action": "approve"})
        assert r.json().get("ok"), r.text

        cat = c.get("/api/services/catalog").json()
        plan = cat["ts_server"][1]  # پلن ۵۳٬۰۰۰
        r = c.post("/api/services/purchase", {"plan_id": plan["id"], "months": 3})
        d = r.json()
        step("purchase ts_server 3 months", d.get("ok"), str(d)[:120])
        sid = d.get("service_id", "")

        # ── watch: pending=1 ──
        w = c.get("/api/services/watch").json()
        step("watch pending_count=1", w.get("ok") and w.get("pending_count") == 1, str(w)[:150])
        marker1 = w.get("marker")

        # ── history: خرید در تاریخچهٔ یکپارچه هست ──
        h = c.get("/api/services/history").json()
        items = h.get("history", [])
        step("history contains purchase", h.get("ok") and any(
            i["kind"] == "service" and i["type"] == "PURCHASE" and i["plan_name"] == plan["name"]
            for i in items), f"n={len(items)}")

        # ── تحویل با ظرفیت مرکب از پنل مرکزی ──
        payload = {
            "server_capacity": "64",
            "datacenter": "آسیاتک", "domain_addr": "tsww.example.org:5649",
            "ip_addr": "198.51.100.10:5649", "yq_addr": "ip.tsww.example.org",
            "yq_query_port": "10011", "yq_port": "5649",
            "yq_username": "serveradmin", "yq_password": "s3cret",
            "yq_admin_token": "tok-1",
        }
        r = admin.post(f"/api/central/services/{sid}/deliver", {"payload": payload})
        d = r.json()
        step("deliver with capacity", d.get("ok"), str(d)[:150])
        det = admin.get(f"/api/central/services/{sid}").json()["service"]
        expected = "سرور TeamSpeak ظرفیت 64 شارژ، از نوع یاتکا اختصاصی"
        step("composed server_type_text exact", det["raw_payload"].get("server_type_text") == expected,
             repr(det["raw_payload"].get("server_type_text")))
        step("capacity stored", det["raw_payload"].get("server_capacity") == "64")

        # ── کاربر: کارت سرویس متن مرکب + history + watch تغییر کرده ──
        my = c.get("/api/services/my").json()["services"]
        card = my[0]
        step("user card shows composed type",
             card["payload"].get("server_type_text", {}).get("value") == expected,
             str(card["payload"].get("server_type_text"))[:120])
        step("card status ACTIVE", card["status"] == "ACTIVE")

        w2 = c.get("/api/services/watch").json()
        step("watch marker changed + latest_delivered", w2["marker"] != marker1
             and w2["pending_count"] == 0 and w2["latest_delivered_at"] > 0, str(w2)[:150])

        # ── تحویل ظرفیت نامعتبر رد شود ──
        r = c.post("/api/services/purchase", {"plan_id": cat["ts_server"][0]["id"], "months": 1})
        sid2 = r.json().get("service_id", "")
        r = admin.post(f"/api/central/services/{sid2}/deliver",
                       {"payload": {"server_capacity": "99999", "datacenter": "x", "domain_addr": "x",
                                    "ip_addr": "x", "yq_addr": "x", "yq_query_port": "1", "yq_port": "1",
                                    "yq_username": "x", "yq_password": "x", "yq_admin_token": "x"}})
        step("invalid capacity rejected", r.status_code == 400 and "invalid_capacity" in r.text,
             f"{r.status_code} {r.text[:120]}")

        # ── تحویل بات از ربات تلگرام (HMAC) ──
        r = c.post("/api/services/purchase", {"plan_id": cat["ts_bot"][0]["id"], "months": 1,
                                              "bot_name": "LEGACY", "bot_server_addr": "1.2.3.4:5649"})
        bid = r.json().get("service_id", "")
        st, lst = admin_bot_post("/api/bot/admin/services", {"pending_only": True})
        step("bot admin services list", st == 200 and lst.get("ok")
             and lst.get("pending_count") >= 1, f"{st} {str(lst)[:120]}")
        st, res = admin_bot_post(f"/api/bot/admin/service/{bid}/deliver", {
            "payload": {"service_type": "بنر بات", "bot_name": "LEGACY", "bot_server_addr": "1.2.3.4:5649"},
        })
        step("bot deliver ts_bot", st == 200 and res.get("ok"), f"{st} {str(res)[:150]}")

        # ── تحویل دوباره رد شود ──
        st, res = admin_bot_post(f"/api/bot/admin/service/{bid}/deliver", {
            "payload": {"service_type": "x", "bot_name": "x", "bot_server_addr": "1.2.3.4"}})
        step("double deliver rejected", st == 400 and res.get("error_code") == "already_delivered",
             f"{st} {str(res)[:120]}")

        # ── history: تمدید سرویس هم ردیف مستقل دارد ──
        r = c.post("/api/services/purchase", {"plan_id": plan["id"], "months": 1})
        step("renew service ok", r.json().get("ok") and r.json().get("type") == "RENEWAL", str(r.json())[:120])
        h2 = c.get("/api/services/history").json()["history"]
        step("history has renewal row", any(i["type"] == "RENEWAL" and i["kind"] == "service" for i in h2),
             f"n={len(h2)}")
        step("history has no pending dup", sum(1 for i in h2 if i["type"] == "PURCHASE"
                                               and i["plan_name"] == plan["name"]) == 1)

        # ── مجوز: کاربر عادی نمی‌تواند از API ربات ادمین لیست بگیرد ──
        st, res = bot_post("/api/bot/admin/services", {"telegram_id": "12345"})
        step("unauthorized bot admin rejected", st in (400, 403), f"{st}")

        print("\n" + ("ALL PASS" if not fails else f"FAILED: {fails}"))
        return 0 if not fails else 1
    finally:
        srv.stop()


if __name__ == "__main__":
    sys.exit(main())
