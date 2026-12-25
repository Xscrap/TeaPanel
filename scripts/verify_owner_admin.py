# -*- coding: utf-8 -*-
"""بررسی نهایی: پنل مدیریت Owner بدون حساب متصل + عدم تعلیق TSQuery."""
import os, sys, time, json, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TESTS = os.path.join(ROOT, "tests")
sys.path.insert(0, HERE)
sys.path.insert(0, TESTS)

from _server import TestServer  # noqa: E402

OWNER_ID = "999001"  # Owner تعریف‌شده در env سرور آزمایشی

srv = TestServer()
srv.start()
os.environ["TEAPANEL_BOT_API_KEY"] = srv.env["TEAPANEL_BOT_API_KEY"]

BASE = srv.base
KEY = srv.env["TEAPANEL_BOT_API_KEY"]


def bot_post(path, payload):
    import hashlib, hmac as _hmac, secrets as _secrets
    data = json.dumps(payload).encode()
    ts = str(int(time.time()))
    nonce = _secrets.token_hex(8)
    sign = _hmac.new(KEY.encode(), f"{ts}|{nonce}|".encode() + data,
                     hashlib.sha256).hexdigest()
    req = urllib.request.Request(BASE + path, data=data, method="POST",
                                 headers={"Content-Type": "application/json",
                                          "X-Bot-TS": ts, "X-Bot-Nonce": nonce,
                                          "X-Bot-Sign": sign})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode())


def check(name, fn):
    try:
        d = fn()
        ok = d.get("ok")
        print(f"{'PASS' if ok else 'FAIL'} | {name} | {json.dumps(d, ensure_ascii=False)[:120]}")
        return bool(ok)
    except Exception as e:
        print(f"FAIL | {name} | {e!r}")
        return False


results = []
# Owner بدون حساب متصل — همهٔ بخش‌های پنل مدیریت باید ok=True بدهند
results.append(check("resolve (unlinked owner)", lambda: bot_post("/api/bot/resolve", {"telegram_id": OWNER_ID})))
results.append(check("admin summary", lambda: bot_post("/api/bot/admin/summary", {"telegram_id": OWNER_ID})))
results.append(check("admin deposits (view)", lambda: bot_post("/api/bot/admin/deposits", {"telegram_id": OWNER_ID})))
results.append(check("admin tickets", lambda: bot_post("/api/bot/admin/tickets", {"telegram_id": OWNER_ID})))
results.append(check("admin outbox", lambda: bot_post("/api/bot/admin/outbox", {"telegram_id": OWNER_ID})))
results.append(check("admin admins list", lambda: bot_post("/api/bot/admin/admins/list", {"telegram_id": OWNER_ID})))
results.append(check("admin add admin", lambda: bot_post("/api/bot/admin/admins/add",
                 {"telegram_id": OWNER_ID, "new_admin_id": "777123456"})))
results.append(check("admin admins list after add", lambda: bot_post("/api/bot/admin/admins/list", {"telegram_id": OWNER_ID})))
results.append(check("admin remove admin", lambda: bot_post("/api/bot/admin/admins/remove",
                 {"telegram_id": OWNER_ID, "target_id": "777123456"})))
# غیرادمین باید forbidden بگیرد نه ok
def _deny():
    try:
        d = bot_post("/api/bot/admin/summary", {"telegram_id": "111222333"})
        return {"ok": not d.get("ok"), "_note": "denied as expected"}
    except urllib.error.HTTPError as e:
        # غیرادمینِ بدون اتصال → 400 not_linked؛ غیرادمینِ متصل → 403 forbidden
        return {"ok": e.code in (400, 403), "_note": f"HTTP {e.code}"}
results.append(check("non-admin denied", _deny))

# ── تأیید/رد مالی توسط Owner بدون حساب متصل (از داخل ربات) ──
import requests as _rq


def _csrf(s):
    return s.get(BASE + "/api/auth/csrf").json()["csrf"]


def _decide_flow():
    UNIQ = "ov" + os.urandom(3).hex()
    s = _rq.Session()
    r = s.post(BASE + "/api/auth/register", json={
        "username": UNIQ, "email": UNIQ + "@t.com",
        "password": "userpass1", "confirm_password": "userpass1"},
        headers={"X-CSRF-Token": _csrf(s)})
    d = r.json()
    if not d.get("ok"):
        return {"ok": False, "_note": f"register failed: {d}"}
    d = bot_post("/api/bot/register/code/consume",
                 {"code": d.get("reg_code", ""), "telegram_id": "555000123",
                  "telegram_username": "ovuser"})
    if not d.get("ok"):
        return {"ok": False, "_note": f"bot consume failed: {d}"}
    r = s.post(BASE + "/api/auth/login", json={"identifier": UNIQ, "password": "userpass1"})
    if not r.json().get("ok"):
        return {"ok": False, "_note": "login failed"}
    r = s.post(BASE + "/api/wallet/deposit", json={"amount": "300000"},
               headers={"X-CSRF-Token": _csrf(s)})
    d = r.json()
    rid = d.get("request_id", "")
    if not rid:
        return {"ok": False, "_note": f"deposit failed: {d}"}
    d = bot_post("/api/bot/deposit/decide",
                 {"telegram_id": OWNER_ID, "request_id": rid, "action": "approve"})
    if not d.get("ok"):
        return {"ok": False, "_note": f"file-admin approve failed: {d}"}
    r = s.get(BASE + "/api/wallet")
    bal = r.json().get("wallet", {}).get("balance", 0)
    if bal != 300000:
        return {"ok": False, "_note": f"balance {bal} != 300000"}
    r = s.post(BASE + "/api/wallet/deposit", json={"amount": "150000"},
               headers={"X-CSRF-Token": _csrf(s)})
    rid2 = r.json().get("request_id", "")
    d = bot_post("/api/bot/deposit/decide",
                 {"telegram_id": OWNER_ID, "request_id": rid2,
                  "action": "reject", "reason": "رسید واضح نیست"})
    if not d.get("ok"):
        return {"ok": False, "_note": f"file-admin reject failed: {d}"}
    return {"ok": True, "_note": "approve→balance=300k, reject→ok (unlinked owner)"}


results.append(check("file-admin deposit approve/reject", _decide_flow))

srv.stop()

# ── TSQuery: نباید هیچ‌وقت برای همیشه معلق شود ──
os.environ.pop("TEST_DATA_DIR", None)
os.environ.pop("TEST_BASE", None)
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import env_config; env_config.load_env()
import core

class FakeSrv:
    id = "srv-dead"
    host = "127.0.0.1"
    query_port = 59999          # پورت بسته — اتصال باید سریع رد شود
    query_user = "x"
    query_pass = "y"
    voice_port = 9987

t0 = time.time()
try:
    core.get_ts_for_server(FakeSrv())
    dt = time.time() - t0
    print(f"FAIL | dead TS connected?! {dt:.1f}s")
    results.append(False)
except Exception:
    dt = time.time() - t0
    ok = dt < 15
    print(f"{'PASS' if ok else 'FAIL'} | dead TS fails fast | {dt:.1f}s")
    results.append(ok)

# سناریوی قفل مرگ‌آور قدیمی: خطای وسط کوئری → reconnect → نباید هنگ کند
q = core.TSQuery("127.0.0.1", 59999, "", "", 0)
t0 = time.time()
try:
    q._query("serverinfo")
    print("FAIL | _query unexpectedly returned")
    results.append(False)
except Exception:
    dt = time.time() - t0
    ok = dt < 15
    print(f"{'PASS' if ok else 'FAIL'} | _query error path not hanging | {dt:.1f}s")
    results.append(ok)

print("\n" + ("ALL OK" if all(results) else "SOME FAILED"))
sys.exit(0 if all(results) else 1)
