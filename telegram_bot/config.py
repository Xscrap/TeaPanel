"""
═══════════════════════════════════════════════════════════════════════
 TeaPanel Bot، Configuration
 همهٔ مقادیر حساس فقط از Environment Variables خوانده می‌شوند.
 هیچ Token یا Secret در سورس کد قرار ندارد.

 بارگذاری یکپارچه: تنظیمات از همان فایل .env اصلی پروژه (ریشهٔ پروژه)
 خوانده می‌شود که Backend هم استفاده می‌کند، با مسیر مطلق و مستقل از CWD.
 (منطق تکراری load_dotenv حذف شد؛ تنها نقطهٔ بارگذاری: env_config)
═══════════════════════════════════════════════════════════════════════
"""
import os
import sys

# اطمینان از دسترسی به ماژول env_config در ریشهٔ پروژه
# (چه به‌صورت پکیج import شود چه مستقیم — مسیر مطلق با __file__)
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import env_config  # noqa: E402

# بارگذاری .env اصلی پروژه — یک‌بارمصرف، مسیر مطلق، override=False
env_config.load_env()

# متغیرهای تست/CI که از محیط سیستم می‌آیند (مثل TELEGRAM_API_BASE در smoke test)
# بعد از load_env در دسترس‌اند — override=False آن‌ها را بازنویسی نمی‌کند.


def _get(key: str, default: str = "") -> str:
    return os.getenv(key, default).strip()


# ── Telegram ──
TELEGRAM_BOT_TOKEN     = _get("TELEGRAM_BOT_TOKEN")
TELEGRAM_BOT_USERNAME  = _get("TELEGRAM_BOT_USERNAME").lstrip("@")
TELEGRAM_ADMIN_IDS     = [x.strip() for x in _get("TELEGRAM_ADMIN_IDS").replace(",", " ").split() if x.strip().isdigit()]

# ── Backend ──
TEAPANEL_API_URL       = _get("TEAPANEL_API_URL", "http://127.0.0.1:5000").rstrip("/")
TEAPANEL_BOT_API_KEY   = _get("TEAPANEL_BOT_API_KEY")
SITE_PUBLIC_URL        = _get("SITE_PUBLIC_URL", "http://127.0.0.1:5000")

# ── Run mode ──
# polling (پیش‌فرض — مناسب Local و اجرای مستقل) | webhook (Production)
RUN_MODE               = _get("TELEGRAM_RUN_MODE", "polling").lower()
TELEGRAM_WEBHOOK_URL   = _get("TELEGRAM_WEBHOOK_URL")           # https://host/path
TELEGRAM_WEBHOOK_SECRET = _get("TELEGRAM_WEBHOOK_SECRET")       # secret_token وبهوک
WEBHOOK_HOST           = _get("TELEGRAM_WEBHOOK_HOST", "0.0.0.0")
WEBHOOK_PORT           = int(_get("TELEGRAM_WEBHOOK_PORT", "8081"))

# ── Behaviour ──
OUTBOX_POLL_INTERVAL   = float(_get("TELEGRAM_OUTBOX_POLL_INTERVAL", "3"))   # ثانیه
SUPPORT_TEXT           = _get("TELEGRAM_SUPPORT_TEXT",
                              "برای پشتیبانی، تیکت خود را از طریق سایت ثبت کنید یا با مدیر تماس بگیرید.")

REQUIRED = {
    "TELEGRAM_BOT_TOKEN": TELEGRAM_BOT_TOKEN,
    "TEAPANEL_API_URL": TEAPANEL_API_URL,
    "TEAPANEL_BOT_API_KEY": TEAPANEL_BOT_API_KEY,
}

# متغیرهای الزامی که باید مقدار معتبر داشته باشند — با تشخیص MISSING/EMPTY
REQUIRED_KEYS = ("TELEGRAM_BOT_TOKEN", "TEAPANEL_BOT_API_KEY")


def _fmt_err(missing: list, invalid: list) -> str:
    lines = ["\n[CONFIG ERROR] تنظیمات ربات معتبر نیست:"]
    if missing:
        lines.append("  متغیرهای الزامی تنظیم نشده‌اند:")
        lines += [f"    - {m}" for m in missing]
    if invalid:
        lines.append("  مقادیر نامعتبر:")
        lines += [f"    - {i}" for i in invalid]
    lines.append(f"  فایل تنظیمات: {env_config.ENV_FILE}")
    lines.append("  مقادیر را در .env قرار دهید (نمونهٔ امن: .env.example)")
    return "\n".join(lines) + "\n"


def validate(strict: bool = True) -> list:
    """اعتبارسنجی تنظیمات ربات، تفاوت قائل می‌شود بین تعریف‌نشده،
    خالی و نامعتبر. فقط پس از موفقیت، ربات مجاز به شروع است."""
    missing = [k for k in REQUIRED_KEYS
               if env_config.status_of(k) != "SET"]
    invalid = []
    for k, v in REQUIRED.items():
        if k in missing:
            continue
        err = env_config.validate_value(k, v)
        if err:
            invalid.append(f"{k}: {err}")
    # حالت webhook نیازمند آدرس وبهوک است
    if RUN_MODE == "webhook" and not TELEGRAM_WEBHOOK_URL:
        missing.append("TELEGRAM_WEBHOOK_URL")
    if strict and (missing or invalid):
        raise SystemExit(_fmt_err(missing, invalid))
    return missing
