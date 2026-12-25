"""
═══════════════════════════════════════════════════════════════════════
 TeaPanel، App Bootstrap
 فقط Flask app + error handlers + register routes

 بارگذاری .env: قبل از هر import وابسته، از ریشهٔ پروژه با مسیر مطلق
 (مستقل از CWD، اجرا از VS Code / PowerShell / CMD / هر مسیر دیگری OK)
═══════════════════════════════════════════════════════════════════════
"""
import env_config as _env_config
_env_config.load_env()          # ← همیشه اولین کار؛ قبل از هر import دیگر

from flask import Flask, request, jsonify, redirect, url_for

import os

import core
from core import SECRET_KEY, SESSION_LIFETIME_HOURS, PANEL_PASSWORD_HASH


# APP

app = Flask(__name__, static_folder="static", static_url_path="/static")
app.secret_key = SECRET_KEY
APP_ENV = os.getenv("APP_ENV", "development").strip().lower()
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
if APP_ENV == "production":
    app.config["SESSION_COOKIE_SECURE"] = True
app.config["PERMANENT_SESSION_LIFETIME"] = SESSION_LIFETIME_HOURS * 3600
# پیوست تیکت — ۳ فایل × ۵ مگابایت + فضای اضافی برای فرم
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024


# Security headers — بدون CSP سخت‌گیرانه (Frontend از JS/CSS inline استفاده می‌کند)
@app.after_request
def _security_headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "SAMEORIGIN"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return resp


# ERROR HANDLERS

@app.errorhandler(404)
def _404(e):
    if request.path.startswith("/api/"):
        return jsonify({"ok": False, "error": "not found"}), 404
    return redirect(url_for("page_login"))


@app.errorhandler(500)
def _500(e):
    if request.path.startswith("/api/"):
        return jsonify({"ok": False, "error": "server error"}), 500
    return "Internal Server Error", 500


# REGISTER ROUTES

from routes import register_routes  # noqa: E402
register_routes(app)

from routes_finance import register_finance_routes  # noqa: E402
register_finance_routes(app)

from routes_bot_api import register_bot_routes  # noqa: E402
register_bot_routes(app)

from routes_services import register_services_routes  # noqa: E402
register_services_routes(app)


# MAIN

if __name__ == "__main__":
    if not PANEL_PASSWORD_HASH:
        print("\n  ERROR: PANEL_PASSWORD_HASH in .env is empty\n")
        raise SystemExit(1)
    import sys as _sys
    _port = 5000
    if "--port" in _sys.argv:
        try:
            _port = int(_sys.argv[_sys.argv.index("--port") + 1])
        except Exception:
            pass
    _port = int(os.getenv("PORT", str(_port)))
    print("\n" + "=" * 62)
    print("  TeaPanel v4.0، Independent Accounts + Telegram Bot")
    print(f"  http://127.0.0.1:{_port}")
    print("=" * 62 + "\n")
    app.run(host="127.0.0.1", port=_port, debug=False, threaded=True)
