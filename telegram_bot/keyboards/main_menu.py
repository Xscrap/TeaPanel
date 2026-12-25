"""
═══════════════════════════════════════════════════════════════════════
 TeaPanel Bot، Keyboards: منوی اصلی + کیبوردهای مشترک (Inline)
 هر دکمه callback_data مشخص دارد؛ هیچ دکمهٔ صرفاً نمایشی وجود ندارد.
 صفحات فرعی همیشه دکمهٔ 🏠 خانه دارند.
═══════════════════════════════════════════════════════════════════════
"""
from .. import config


def home_row() -> dict:
    return [{"text": "🏠 خانه", "callback_data": "home"}]


def back_home_row(back_cb: str = "home") -> dict:
    return [{"text": "⬅️ بازگشت", "callback_data": back_cb},
            {"text": "🏠 خانه", "callback_data": "home"}]


def cancel_row() -> dict:
    return [{"text": "❌ لغو", "callback_data": "cancel"}]


def main_menu(role: str = "", show_admin: bool = False) -> dict:
    """منوی اصلی، با Inline Keyboard.
    show_admin: نمایش دکمهٔ پنل مدیریت، بر اساس پاسخ واقعی Backend
    (نقش مرکزی، TELEGRAM_OWNER_ID یا فهرست ادمین‌های Owner)."""
    buttons = [
        [{"text": "🛒 خرید اشتراک", "callback_data": "sub:plans"}],
        [{"text": "👤 حساب کاربری", "callback_data": "m:account"},
         {"text": "💰 کیف پول", "callback_data": "m:wallet"}],
        [{"text": "🖥 سرویس‌های من", "callback_data": "m:services"},
         {"text": "🎫 پشتیبانی", "callback_data": "m:support"}],
        [{"text": "🔔 اعلان‌ها", "callback_data": "m:notifs"},
         {"text": "🛡 امنیت حساب", "callback_data": "m:security"}],
        [{"text": "📚 راهنما", "callback_data": "m:help"}],
    ]
    if show_admin or role in ("CENTRAL_ADMIN", "CENTRAL_OWNER"):
        buttons.append([{"text": "⚙️ پنل مدیریت", "callback_data": "m:admin"}])
    return {"inline_keyboard": buttons}


def reply_keyboard(role: str = "", bot_admin: bool = False) -> dict:
    """دکمه‌های شیشه‌ای، نوار Reply Keyboard پایین صفحهٔ تلگرام.
    برچسب‌ها در bot.py به همان بخش‌های منوی Inline وصل می‌شوند."""
    rows = [
        ["🛒 خرید اشتراک"],
        ["👤 حساب کاربری", "💰 کیف پول"],
        ["🖥 سرویس‌های من", "🎫 پشتیبانی"],
        ["🔔 اعلان‌ها", "🛡 امنیت حساب"],
    ]
    if bot_admin or role in ("CENTRAL_ADMIN", "CENTRAL_OWNER"):
        rows.append(["⚙️ پنل مدیریت"])
    rows.append(["📚 راهنما", "🏠 خانه"])
    return {
        "keyboard": rows,
        "resize_keyboard": True,
        "is_persistent": True,
        "input_field_placeholder": "منوی TeaPanel…",
    }


def contact_request_keyboard() -> dict:
    """کیبورد درخواست شمارهٔ تلفن، دکمهٔ Contact شیشه‌ای.
    شمارهٔ کاربر فقط با فشردن همین دکمه و بدون تایپ به ربات می‌رسد."""
    return {
        "keyboard": [[{"text": "📞 اشتراک‌گذاری شمارهٔ تلفن", "request_contact": True}]],
        "resize_keyboard": True,
        "one_time_keyboard": True,
    }


def welcome_text(username: str = "") -> str:
    name = f" <b>{username}</b>" if username else ""
    return (
        "🍵 به TeaPanel خوش آمدید!\n\n"
        f"سلام{name}.\n"
        "از طریق منوی زیر می‌توانید حساب و سرویس‌های خود را مدیریت کنید."
    )


def connect_guide(site_url: str = "") -> dict:
    """کاربر بدون حساب متصل، ثبت‌نام با کد ۶ رقمی (اصلی)، اتصال با کد، لینک سایت."""
    return {"inline_keyboard": [
        [{"text": "📝 ثبت‌نام با کد ۶ رقمی", "callback_data": "reg:start"}],
        [{"text": "🔐 دریافت کد اتصال (۶ رقم)", "callback_data": "lnk:code"}],
        [{"text": "🌐 بازگشت به سایت", "url": (site_url or config.SITE_PUBLIC_URL or "https://telegram.org").rstrip("/")}],
    ]}


def guide_text(site_url: str = "") -> str:
    site = (site_url or config.SITE_PUBLIC_URL or "").rstrip("/")
    return (
        "📚 <b>راهنمای ربات TeaPanel</b>\n\n"
        "📝 <b>ثبت‌نام با کد</b>، از سایت ثبت‌نام کنید، کد ۶ رقمی را در ربات بفرستید (/verify)\n"
        "👤 <b>حساب کاربری</b>، اطلاعات، وضعیت اشتراک و فعالیت‌های اخیر\n"
        "💰 <b>کیف پول</b>، موجودی، شارژ با رسید، تراکنش‌ها\n"
        "🖥 <b>سرویس‌های من</b>، سرورها، وضعیت و محدودیت‌های پلن\n"
        "🎫 <b>پشتیبانی</b>، ثبت و پیگیری تیکت با پشتیبانی سایت\n"
        "🔔 <b>اعلان‌ها</b>، اعلان‌های سیستم و پاسخ‌های جدید تیکت\n"
        "🛡 <b>امنیت حساب</b>، اتصال تلگرام، نشست‌های فعال، قطع اتصال\n\n"
        "⚠️ هیچ عملیات حساسی بدون تأیید انجام نمی‌شود.\n"
        "برای لغو هر عملیات چندمرحله‌ای، دکمهٔ «❌ لغو» را بزنید.\n\n"
        f"🌐 سایت TeaPanel: {site}"
    )


# ── Deposit (شارژ) ────────────────────────────────────────────────

def deposit_amounts(presets: list) -> dict:
    """دکمه‌های Inline مبالغ پیشنهادی شارژ."""
    buttons = []
    row = []
    for i, amount in enumerate(presets[:6], 1):
        row.append({"text": f"{int(amount):,} تومان", "callback_data": f"dep:{int(amount)}"})
        if i % 2 == 0:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([{"text": "✍️ مبلغ دلخواه", "callback_data": "dep:custom"}])
    buttons.append(back_home_row("m:wallet"))
    return {"inline_keyboard": buttons}


# ── Admin deposit actions (مدیر مالی) ─────────────────────────────

def admin_deposit_actions(request_id: str) -> dict:
    return {"inline_keyboard": [
        [
            {"text": "✅ تأیید پرداخت", "callback_data": f"dep:ok:{request_id}"},
            {"text": "❌ رد پرداخت", "callback_data": f"dep:no:{request_id}"},
        ],
        [{"text": "🔍 مشاهده جزئیات", "callback_data": f"dep:info:{request_id}"}],
    ]}


def confirm_reject(request_id: str) -> dict:
    return {"inline_keyboard": [[
        {"text": "بدون دلیل", "callback_data": f"dep:noreason:{request_id}"},
        {"text": "❌ لغو", "callback_data": "dep:cancel"},
    ]]}


# ── Subscription purchase ─────────────────────────────────────────

def purchase_confirm(plan_id: str) -> dict:
    return {"inline_keyboard": [
        [{"text": "✅ خرید و پرداخت از کیف پول", "callback_data": f"buy:ok:{plan_id}"}],
        [{"text": "❌ لغو", "callback_data": "buy:cancel"}],
    ]}


def back_home() -> dict:
    return {"inline_keyboard": [back_home_row()]}
