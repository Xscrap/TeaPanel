"""
═══════════════════════════════════════════════════════════════════════
 TeaPanel، Unified Environment Loader (منبع واحد بارگذاری تنظیمات)

 قانون طلایی:
   • یک فایل .env  ←  دو برنامه (Backend و ربات) از همان یکی می‌خوانند.
   • مسیر پروژه با __file__ و به‌صورت مطلق تشخیص داده می‌شود، 
     نتیجه به مسیر فعلی ترمینال (CWD) وابسته نیست؛ VS Code / PowerShell /
     CMD / cron / مسیر کاری دلخواه همه یکسان کار می‌کنند.
   • override=False → متغیرهای محیطی سیستم (و ورودی‌های تست/CI) اولویت
     دارند و هرگز بی‌دلیل بازنویسی نمی‌شوند.
   • فایل .env.example هرگز به‌عنوان جایگزین .env بارگذاری نمی‌شود.
   • هیچ مقدار محرمانه‌ای در خروجی‌ها/لاگ‌ها نمایش داده نمی‌شود.

 استفاده:
   import env_config ; env_config.load_env()   ← قبل از import ماژول‌های دیگر

 خودآزمایی تنظیمات (بدون نمایش مقادیر محرمانه):
   python env_config.py --doctor
═══════════════════════════════════════════════════════════════════════
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

# مسیرهای مطلق — مستقل از CWD

PROJECT_ROOT = Path(__file__).resolve().parent
ENV_FILE     = PROJECT_ROOT / ".env"          # تنها فایل تنظیمات واقعی
ENV_EXAMPLE  = PROJECT_ROOT / ".env.example"  # فقط نمونه — هرگز load نمی‌شود

_loaded = False
_last_result: dict | None = None


class EnvMissingError(RuntimeError):
    """فایل .env وجود ندارد، پیام واضح و راهنما به کاربر."""


def load_env(*, report_missing: bool = True) -> dict:
    """بارگذاری .env پروژه، یک‌بارمصرف و Idempotent.

    خروجی: گزارش بدون محرمانه‌ها:
      { "env_file": str, "loaded": bool, "loaded_keys": [...],
        "system_keys": [...] }  (فقط نام کلیدها، بدون مقدار)
    """
    global _loaded, _last_result
    if _loaded and _last_result is not None:
        return _last_result

    from dotenv import load_dotenv

    if not ENV_FILE.is_file():
        # ⚠️ fallback به .env.example اکیداً ممنوع است.
        msg = (
            "\n[ENV ERROR] فایل .env در ریشهٔ پروژه یافت نشد:\n"
            f"  مسیر مورد انتظار: {ENV_FILE}\n"
            "  راه‌حل: یک‌بار از .env.example کپی بگیرید و مقادیر واقعی را "
            "تنظیم کنید:\n"
            f"    cp {ENV_EXAMPLE} {ENV_FILE}\n"
        )
        if report_missing:
            print(msg, file=sys.stderr)
        _last_result = {"env_file": str(ENV_FILE), "loaded": False,
                        "loaded_keys": [], "system_keys": []}
        _loaded = True
        return _last_result

    # فایل واقعی با مسیر مطلق — بدون توجه به CWD
    load_dotenv(dotenv_path=str(ENV_FILE), override=False, encoding="utf-8")

    loaded_keys = _parse_keys(ENV_FILE)
    # کلیدهایی که از فایل آمده‌اند و از قبل در محیط سیستم بودند (بازنویسی نشدند)
    system_keys = [k for k in loaded_keys if k in os.environ
                   and os.environ[k] != ""]
    _last_result = {"env_file": str(ENV_FILE), "loaded": True,
                    "loaded_keys": loaded_keys, "system_keys": sorted(system_keys)}
    _loaded = True
    return _last_result


def _parse_keys(env_file: Path) -> list:
    """فقط نام کلیدهای فایل .env (بدون مقدار)، برای گزارش."""
    keys = []
    for raw in env_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            keys.append(line.split("=", 1)[0].strip())
    return [k for k in keys if k]


def resolve_path(value: str, default: Path) -> Path:
    """مسیر نسبی در .env (مثل ./data) نسبت به ریشهٔ پروژه حل می‌شود، 
    نه نسبت به CWD. این تفاوت حیاتی است: در غیر این صورت اگر پنل از
    مسیر دیگری اجرا شود، Master Key در جای اشتباه جست‌وجو می‌شود."""
    v = (value or "").strip()
    if not v:
        return default
    p = Path(v)
    return (p if p.is_absolute() else (PROJECT_ROOT / p)).resolve()


# VALIDATORS — تشخیص تعریف‌نشده / خالی / نامعتبر (بدون لاگ مقدار)

_RE_TG_TOKEN  = re.compile(r"^\d{4,15}:[A-Za-z0-9_-]{15,}$")
_RE_NUM_ID    = re.compile(r"^\d{4,15}$")
_RE_URL       = re.compile(r"^https?://[^\s]+$")


def validate_value(key: str, value: str) -> str:
    """اعتبارسنجی مقدار یک متغیر → "" (معتبر) یا متن خطا (بدون نمایش مقدار)."""
    v = (value or "").strip()
    if key in ("TELEGRAM_BOT_TOKEN", "TELEGRAM_WEBHOOK_SECRET"):
        if not v:
            return ""
        if key == "TELEGRAM_BOT_TOKEN" and not _RE_TG_TOKEN.match(v):
            return "قالب توکن تلگرام نامعتبر است (انتظار: <bot_id>:<hash>)"
        return ""
    if key in ("TEAPANEL_API_URL", "SITE_PUBLIC_URL", "TELEGRAM_WEBHOOK_URL"):
        if not v:
            return ""
        if not _RE_URL.match(v):
            return "آدرس باید با http:// یا https:// شروع شود"
        return ""
    if key == "TELEGRAM_ADMIN_IDS":
        if not v:
            return ""
        bad = [x for x in re.split(r"[,]\s+", v) if x and not _RE_NUM_ID.match(x)]
        if bad:
            return "شناسهٔ مدیر باید عددی ۴ تا ۱۵ رقم باشد (با کاما یا فاصله جدا شود)"
        return ""
    if key == "TEAPANEL_BOT_API_KEY":
        if not v:
            return ""
        if len(v) < 24:
            return "کلید HMAC سرویس ربات باید حداقل ۲۴ کاراکتر باشد"
        return ""
    if key in ("TELEGRAM_OUTBOX_POLL_INTERVAL", "TELEGRAM_WEBHOOK_PORT",
               "DEFAULT_SERVER_LIMIT", "DEFAULT_MEMBER_LIMIT",
               "AUDIT_RETENTION_DAYS", "BACKUP_KEEP", "DEFAULT_EXPIRY_DAYS", "PORT"):
        if not v:
            return ""
        try:
            n = float(v) if key == "TELEGRAM_OUTBOX_POLL_INTERVAL" else int(v)
        except ValueError:
            return "باید عدد باشد"
        if n <= 0:
            return "باید عدد مثبت باشد"
        if key == "TELEGRAM_OUTBOX_POLL_INTERVAL" and n < 1:
            return "کمتر از ۱ ثانیه مجاز نیست"
        return ""
    if key == "TELEGRAM_RUN_MODE":
        if v and v.lower() not in ("polling", "webhook"):
            return "فقط polling یا webhook"
        return ""
    if key == "PANEL_PASSWORD_HASH":
        if v and not v.startswith(("scrypt:", "pbkdf2:", "argon2")):
            return "هش Werkzeug انتظار می‌رود (scrypt:...)"
        return ""
    if key == "APP_ENV":
        if v and v.lower() not in ("development", "production"):
            return "فقط development یا production"
        return ""
    return ""


# REQUIRED / OPTIONAL MAP — وضعیت هر متغیر برای هر برنامه

# (اجباری بودن برای Backend، اجباری بودن برای ربات، توضیح)
VARIABLES: dict[str, tuple[bool, bool, str]] = {
    "APP_ENV":                        (False, False, "development | production"),
    "PANEL_EMAIL":                    (True,  False, "ایمیل مدیر مرکزی"),
    "PANEL_PASSWORD_HASH":            (True,  False, "هش رمز مدیر (Werkzeug)"),
    "SECRET_KEY":                     (True,  False, "کلید امضای Session"),
    "DATA_DIR":                       (False, False, "پوشهٔ داده (نسبی نسبت به ریشهٔ پروژه)"),
    "MASTER_KEY_FILE":                (False, False, "فایل Master Key رمزنگاری"),
    "DEFAULT_SERVER_LIMIT":           (False, False, "سقف پیش‌فرض سرور"),
    "DEFAULT_MEMBER_LIMIT":           (False, False, "سقف پیش‌فرض اعضا"),
    "AUDIT_RETENTION_DAYS":           (False, False, "نگهداری لاگ ممیزی"),
    "BACKUP_KEEP":                    (False, False, "تعداد نسخهٔ پشتیبان"),
    "TRUST_PROXY_HEADERS":            (False, False, "فقط پشت Reverse Proxy معتمد"),
    "TELEGRAM_BOT_TOKEN":             (False, True,  "توکن ربات از @BotFather، اجباری برای اجرای ربات"),
    "TELEGRAM_BOT_USERNAME":          (False, False, "یوزرنیم ربات بدون @، اجباری برای ثبت‌نام سایت و Deep Link"),
    "TEAPANEL_BOT_API_KEY":           (True,  True,  "کلید مشترک HMAC ربات ↔ Backend"),
    "TEAPANEL_API_URL":               (False, True,  "آدرس Backend برای ربات"),
    "SITE_PUBLIC_URL":                (False, False, "آدرس عمومی سایت"),
    "TELEGRAM_ADMIN_IDS":             (False, False, "شناسهٔ تلگرام مدیران (اطلاع‌رسانی)"),
    "TELEGRAM_OWNER_ID":              (False, False, "شناسهٔ تلگرام Owner، پنل مدیریت ربات + افزودن ادمین"),
    "TELEGRAM_RUN_MODE":              (False, False, "polling | webhook"),
    "TELEGRAM_WEBHOOK_URL":           (False, False, "فقط برای حالت webhook"),
    "TELEGRAM_WEBHOOK_SECRET":        (False, False, "فقط برای حالت webhook"),
    "TELEGRAM_WEBHOOK_HOST":          (False, False, "فقط برای حالت webhook"),
    "TELEGRAM_WEBHOOK_PORT":          (False, False, "فقط برای حالت webhook"),
    "TELEGRAM_OUTBOX_POLL_INTERVAL":  (False, False, "فاصلهٔ پمپ صف پیام‌ها (ثانیه)"),
    "DEFAULT_EXPIRY_DAYS":            (False, False, "مدت پیش‌فرض اشتراک (روز)"),
    "TELEGRAM_SUPPORT_TEXT":          (False, False, "متن دکمهٔ پشتیبانی ربات"),
    "PORT":                           (False, False, "پورت Backend (اختیاری)"),
    "TELEGRAM_API_BASE":              (False, False, "فقط برای تست: پایهٔ Telegram Bot API"),
    "TELEGRAM_FILE_API_BASE":         (False, False, "فقط برای تست: پایهٔ Telegram File API"),
}

# متغیرهایی که مقدارشان محرمانه است — در هیچ گزارشی نمایش داده نمی‌شوند
SENSITIVE = {"PANEL_PASSWORD_HASH", "SECRET_KEY", "TEAPANEL_BOT_API_KEY",
             "TELEGRAM_BOT_TOKEN", "TELEGRAM_WEBHOOK_SECRET"}


def status_of(key: str) -> str:
    """MISSING | EMPTY | SET، برای گزارش بدون نمایش مقدار."""
    if key not in os.environ:
        return "MISSING"
    if not (os.environ[key] or "").strip():
        return "EMPTY"
    return "SET"


def doctor() -> int:
    """گزارش کامل وضعیت تنظیمات، بدون نمایش هیچ محرمانه‌ای. خروجی CLI."""
    rep = load_env()
    print("=" * 66)
    print("  TeaPanel، Environment Doctor")
    print("=" * 66)
    print(f"  پروژه (PROJECT_ROOT) : {PROJECT_ROOT}")
    print(f"  فایل .env            : {rep['env_file']}")
    if rep["loaded"]:
        print(f"  وضعیت                : بارگذاری موفق ({len(rep['loaded_keys'])} کلید)")
        if rep["system_keys"]:
            print(f"  از محیط سیستم        : {', '.join(rep['system_keys'])} "
                  "(اولویت سیستم، بازنویسی نشد)")
    else:
        print("  وضعیت                : ✗ فایل .env یافت نشد، "
              "از .env.example کپی بگیرید")
    print("-" * 66)

    problems = 0
    for key, (req_backend, req_bot, desc) in VARIABLES.items():
        st = status_of(key)
        mark = {"SET": "[SET   ]", "EMPTY": "[EMPTY ]", "MISSING": "[MISSNG]"}[st]
        need = ("Backend+Bot" if req_backend and req_bot else
                "Backend" if req_backend else
                "Bot" if req_bot else "optional")
        line = f"  {mark} {key:<30} ({need:<11}) {desc}"
        err = validate_value(key, os.environ.get(key, "") if st != "MISSING" else "")
        if st != "SET" and (req_backend or req_bot):
            problems += 1
            line += f"  ← الزامی ({need}) اما {st}"
        elif err:
            problems += 1
            line += f"  ← نامعتبر: {err}"
        print(line)

    print("-" * 66)
    if problems:
        print(f"  نتیجه: {problems} مشکل — مقادیر را در .env اصلاح کنید")
    else:
        print("  نتیجه: همهٔ متغیرهای الزامی تنظیم شده‌اند ✓")
    print("=" * 66)
    return 1 if (problems or not rep["loaded"]) else 0


if __name__ == "__main__":
    if "--doctor" in sys.argv:
        raise SystemExit(doctor())
    print("استفاده: python env_config.py --doctor")
