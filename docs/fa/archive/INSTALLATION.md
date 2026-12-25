# راهنمای کامل نصب، تنظیم و اجرای TeaPanel

این سند از صفر تا اجرای کامل Backend + ربات تلگرام + تست‌ها را پوشش می‌دهد.
تمام نام متغیرهای محیطی این سند از کد واقعی پروژه استخراج شده‌اند (حدس زده نشده‌اند).

---

## ۱. پیش‌نیازها

| پیش‌نیاز | نسخه | منبع بررسی |
|---|---|---|
| Python | 3.10+ (تست‌شده: 3.12) | `requirements.txt` و محیط اجرا |
| Flask | 3.0.3 | `requirements.txt` |
| Werkzeug | 3.0.3 | `requirements.txt` |
| python-dotenv | 1.0.1 | `requirements.txt` + `telegram_bot/requirements.txt` |
| cryptography | 43.0.1 | `requirements.txt` |
| pytest / requests | آخرین نسخه پایدار | فقط برای اجرای تست‌ها |

هیچ پکیج دیگری لازم نیست — ربات تلگرام عمداً بدون فریم‌ورک سنگین با کتابخانهٔ استاندارد نوشته شده است.

---

## ۲. ساختار پوشه‌ها (واقعی)

```text
TeaPanel/
│
├── app.py                    # نقطهٔ ورود Backend  →  python app.py
├── core.py                   # مدل‌ها، ذخیره‌سازی، رمزنگاری، احراز هویت
├── routes.py                 # مسیرهای پنل (auth، پنل مشتری/مرکزی)
├── routes_finance.py         # مسیرهای مالی + حساب + کد تأیید ویرایش
├── routes_bot_api.py         # API اختصاصی ربات (HMAC)
├── core_finance.py           # کیف پول، Ledger، Deposit، Plan، Order، AuthChallenge
├── core_botlink.py           # توکن اتصال تلگرام + صف Outbox
├── core_registration.py      # چالش ثبت‌نام اجباری با تلگرام
├── telegram_service.py       # صف پیام‌های خروجی بک‌اند برای ربات
├── requirements.txt
├── pytest.ini
│
├── .env                      # ⬅ مقادیر واقعی — فقط روی سیستم شما (در Git نیست)
├── .env.example              # نمونهٔ کامل متغیرها با توضیح
├── .gitignore
├── README.md
│
├── data/                     # ⬅ ذخیره‌سازی JSON (دسترسی نوشتن لازم دارد)
│   ├── accounts.json  wallets.json  ledger.json  plans.json ...
│   ├── master.key            # کلید رمزنگاری — خودکار ساخته می‌شود؛ هرگز از دست ندهید
│   ├── uploads/receipts/     # رسیدهای شارژ (ذخیرهٔ خصوصی)
│   └── backups/              # بکاپ چرخشی خودکار هر فایل داده
│
├── templates/                # قالب‌های پنل
├── static/                   # panel.js / panel.css
├── docs/                     # همین مستندات
├── tests/                    # تست‌های خودکار
├── scripts/bot_smoke_test.py # تست دود ربات
│
└── telegram_bot/             # سرویس مستقل ربات  →  python telegram_bot/bot.py
    ├── bot.py
    ├── config.py             # خواندن متغیرهای .env ربات
    ├── handlers/             # start، account، wallet، deposit، subscriptions، support
    ├── keyboards/
    ├── services/             # api_client.py (HMAC) ، telegram_auth.py
    ├── README.md
    └── requirements.txt      # فقط python-dotenv
```

### محل دقیق فایل‌ها

| فایل | محل | توضیح |
|---|---|---|
| `.env` | ریشهٔ پروژه، کنار `app.py` | هر دو سرویس (Backend و Bot) از همین می‌خوانند |
| `.env.example` | ریشهٔ پروژه | الگوی کپی |
| Token ربات | `TELEGRAM_BOT_TOKEN` در `.env` | از @BotFather |
| Username ربات | `TELEGRAM_BOT_USERNAME` در `.env` | بدون @ — برای Deep Link |
| مدیران تلگرام | `TELEGRAM_ADMIN_IDS` در `.env` + `finance_admin_telegram_ids` در تنظیمات پنل مرکزی | مجوز مالی واقعی از ترکیب نقش + اتصال + فهرست پنل |
| اطلاعات ذخیره‌سازی | `DATA_DIR` (پیش‌فرض `./data`) | باید **دسترسی نوشتن** داشته باشد |
| کلید رمزنگاری | `MASTER_KEY_FILE` (پیش‌فرض `data/master.key`) | خودکار ساخته می‌شود؛ از دست رفتن آن = ناخوانا شدن داده‌های رمزشده |

---

## ۳. نصب روی Windows — قدم‌به‌قدم

```powershell
# ۱) نصب Python 3.10+ از python.org (گزینهٔ Add to PATH تیک بخورد)
py --version

# ۲) باز کردن ترمینال در پوشهٔ اصلی پروژه
cd C:\path\to\TeaPanel

# ۳) ساخت Virtual Environment
py -m venv .venv

# ۴) فعال‌سازی
.venv\Scripts\Activate.ps1
# اگر PowerShell اجازه نداد:
#   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

# ۵) نصب وابستگی‌ها
python -m pip install --upgrade pip
pip install -r requirements.txt

# ۶) ساخت .env از نمونه و تکمیل مقادیر واقعی
copy .env.example .env
notepad .env

# ۷) آماده‌سازی پوشهٔ داده — خودکار است؛ فقط مطمئن شوید data وجود دارد:
mkdir data 2>$null

# ۸) اجرای تست‌ها
python -m pytest -v

# ۹) اجرای Backend
python app.py

# ۱۰) اجرای ربات — در ترمینال دوم با همان venv فعال:
.venv\Scripts\Activate.ps1
python telegram_bot/bot.py
```

در Linux فقط به‌جای `py -m venv .venv` از `python3 -m venv .venv` و به‌جای `Activate.ps1` از `source .venv/bin/activate` استفاده کنید.

---

## ۴. تنظیم `.env` — متغیرهای واقعی پروژه

نام دقیق متغیرها از `core.py`، `core_finance.py`، `routes_bot_api.py` و `telegram_bot/config.py` استخراج شده‌اند.

### Backend (core.py)

| متغیر | اجباری؟ | توضیح |
|---|---|---|
| `PANEL_EMAIL` | ✅ | ایمیل/شناسه حساب مدیر مرکزی (پیش‌فرض `admin@local`) |
| `PANEL_PASSWORD_HASH` | ✅ | hash رمز مدیر — تولید: `python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('YOUR_PASSWORD'))"` |
| `SECRET_KEY` | ✅ (production) | کلید امضای Session — در production تصادفیِ ۶۴ کاراکتری |
| `DATA_DIR` | اختیاری | مسیر ذخیره‌سازی (پیش‌فرض `./data`) |
| `MASTER_KEY_FILE` | اختیاری | پیش‌فرض `data/master.key` |
| `DEFAULT_SERVER_LIMIT` / `DEFAULT_MEMBER_LIMIT` | اختیاری | محدودیت پیش‌فرض حساب تازه |
| `AUDIT_RETENTION_DAYS` / `BACKUP_KEEP` | اختیاری | نگهداری لاگ/بکاپ |
| `TRUST_PROXY_HEADERS` | اختیاری | فقط `true` پشت Reverse Proxy معتمد |
| `APP_ENV` | اختیاری | `development` (پیش‌فرض) یا `production` — روی رفتار تحویل کد DEV اثر دارد |
| `PORT` | اختیاری | پورت اجرای Backend (یا `python app.py --port N`) |

### ربات تلگرام (telegram_bot/config.py)

| متغیر | اجباری؟ | توضیح |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | ✅ | از @BotFather |
| `TEAPANEL_API_URL` | ✅ | آدرس Backend برای ربات (پیش‌فرض `http://127.0.0.1:5000`) |
| `TEAPANEL_BOT_API_KEY` | ✅ | کلید مشترک HMAC بین ربات و Backend — تولید: `python -c "import secrets; print(secrets.token_urlsafe(32))"` |
| `TELEGRAM_BOT_USERNAME` | ✅ عملاً | username ربات بدون @ — بدون آن Deep Link ثبت‌نام/اتصال ساخته نمی‌شود |
| `SITE_PUBLIC_URL` | اختیاری | آدرس عمومی سایت برای دکمهٔ «بازگشت به سایت» |
| `TELEGRAM_ADMIN_IDS` | اختیاری | شناسه‌های عددی مدیران (اطلاع‌رسانی) |
| `TELEGRAM_RUN_MODE` | اختیاری | `polling` (پیش‌فرض) یا `webhook` |
| `TELEGRAM_WEBHOOK_URL` / `TELEGRAM_WEBHOOK_SECRET` / `TELEGRAM_WEBHOOK_HOST` / `TELEGRAM_WEBHOOK_PORT` | فقط webhook | تنظیمات وبهوک production |
| `TELEGRAM_OUTBOX_POLL_INTERVAL` | اختیاری | فاصلهٔ پمپ صف پیام‌ها (ثانیه) |
| `TELEGRAM_SUPPORT_TEXT` | اختیاری | متن پشتیبانی ربات |

**نکتهٔ مهم امنیتی:** `TEAPANEL_BOT_API_KEY` باید دقیقاً یک مقدار باشد که در `.env` مشترک است؛ Backend بدون آن کل API ربات را کامل بسته نگه می‌دارد (401).

### مقادیر حساس

- Token ربات، `SECRET_KEY`، `TEAPANEL_BOT_API_KEY` و hash رمز مدیر فقط در `.env` — هرگز در سورس، Git، گزارش یا `.env.example`.
- اطلاعات کارت بانکی از **پنل مرکزی ← تنظیمات مالی** داخل پنل ثبت می‌شود (ذخیره در `data/settings.json`)، نه در `.env`.

---

## ۵. اجرای هم‌زمان Backend و Bot

دو ترمینال جداگانه، هر دو از ریشهٔ پروژه و همان venv:

```bash
# ترمینال ۱ — Backend
python app.py

# ترمینال ۲ — Bot
python telegram_bot/bot.py
```

- هر دو از یک venv و یک `.env` استفاده می‌کنند.
- Backend فقط `Flask` + `python-dotenv` + `cryptography` می‌خواهد؛ ربات فقط `python-dotenv`.
- **مطمئن شوید ربات متصل شده:** لاگ ربات پس از شروع، نتیجهٔ `ping` به Backend را نشان می‌دهد (`backend ping ok`). اگر خطای 401 دیدید یعنی `TEAPANEL_BOT_API_KEY` بین دو سرویس یکسان نیست.
- در production فقط **یک نمونهٔ ربات** اجرا کنید (دو نمونه = دریافت دوبارهٔ همان آپدیت‌ها و رفتار غیرقابل پیش‌بینی).
- Logها: خروجی هر دو سرویس روی stdout است؛ خطاهای ذخیره‌سازی با پیشوند `[STORAGE]`، خطاهای رمزنگاری با `[CRYPTO]` و اعلان‌های تلگرام با `[TELEGRAM]` چاپ می‌شوند.

---

## ۶. تنظیمات عملیاتی (production)

- **HTTPS:** Backend خودش TLS ندارد؛ پشت Nginx/Caddy با HTTPS قرار دهید و `TRUST_PROXY_HEADERS=true` بگذارید (فقط پشت پراکسی معتمد).
- **Webhook در مقابل Polling:** توسعه = `polling` (بدون نیاز به دامنه). production = `webhook` با `TELEGRAM_WEBHOOK_URL` روی HTTPS و `TELEGRAM_WEBHOOK_SECRET` تصادفی.
- **جلوگیری از اجرای چند نمونه ربات:** سرویس را با systemd/Task Scheduler به‌صورت singleton اجرا کنید و قبل از استارت بررسی کنید نمونهٔ دیگری فعال نیست.
- **Session/Cookie:** کوکی HttpOnly + SameSite=Lax فعال است؛ `SECRET_KEY` را در production قطعی و تصادفی بگذارید (در توسعه اگر خالی باشد هر بار تصادفی می‌شود و نشست‌ها با ری‌استارت می‌ریزند).
- **CSRF:** همهٔ POSTهای `/api/*` با توکن CSRF نشست محافظت می‌شوند؛ API ربات مستثناست و به‌جای آن HMAC + timestamp + nonce یک‌بارمصرف دارد.
- **جلوگیری از ثبت اطلاعات حساس در Log:** لاگ‌ها فقط شناسه‌ها/اقدام را ثبت می‌کنند؛ رمز و توکن خام هرگز لاگ یا ذخیره نمی‌شوند (فقط hash).
- **Backup و بازیابی:** هر نوشتنِ فایل داده، یک بکاپ چرخشی در `data/backups/` می‌سازد (تعداد = `BACKUP_KEEP`). برای بازیابی، فایل `.bak` مربوطه را به `data/` کپی کنید. از `data/` و `master.key` به‌صورت دوره‌ای بکاپ خارجی بگیرید — بدون `master.key` داده‌های رمزشده قابل بازیابی نیستند.
- **محیط توسعه در مقابل عملیاتی:** در `APP_ENV=development` اگر تلگرام در دسترس نباشد کدهای تأیید در صف DEV (`data/bot_outbox.json`) هم قابل مشاهده‌اند؛ در `production` این مسیر بسته است و کد فقط از طریق ربات واقعی ارسال می‌شود.

---

## ۷. تست‌ها

```bash
python -m pytest -v           # روش ۱ (پل pytest)
python tests/run_tests.py     # روش ۲ (اجراکنندهٔ مستقل)
```

- سرور تست خودکار با `DATA_DIR` موقت و تمیز بوت می‌شود؛ **دادهٔ واقعی شما استفاده نمی‌شود**.
- سناریوها: رگرسیون، ثبت‌نام اجباری تلگرام، مالی، ربات واقعی (HMAC)، ویرایش با کد، اشتراک/دسترسی TeaSpeak.
- تست دود ربات واقعی (با Telegram API ساختگی): `python scripts/bot_smoke_test.py`
- برای اجرا روی سرور بیرونی: متغیر `TEST_BASE` را تنظیم کنید (`TEST_BASE=http://127.0.0.1:5000 python tests/run_tests.py`).

---

## ۸. گردش‌های اصلی سیستم

### ثبت‌نام (اجباری با تلگرام)
1. `/register` → اطلاعات → Registration Challenge (رمز فقط hash، ایمیل/شماره رمزنگاری‌شده، توکن ۱۵ دقیقه یک‌بارمصرف).
2. کاربر Deep Link را در ربات باز می‌کند و Start می‌زند.
3. ربات با HMAC به `/api/bot/start/consume` گزارش می‌دهد؛ Backend یکتایی username/email/phone/telegram-id را بررسی و حساب + Wallet را اتمیک می‌سازد.
4. سایت با polling متوجه تکمیل می‌شود و کاربر را وارد می‌کند.
5. هیچ حسابی بدون تأیید ربات ساخته نمی‌شود؛ Replay و Race با قفل + یک‌بارمصرف بودن توکن مسدود است.

### اشتراک
- حساب تازه = `NO_SUBSCRIPTION`؛ فقط خرید از Backend اشتراک فعال می‌کند.
- تمدید فعال → انتهای اعتبار فعلی؛ تمدید منقضی → از زمان خرید جدید.
- ورود به سایت بدون اشتراک آزاد است؛ امکانات TeaSpeak فقط با اشتراک فعال (کنترل در Backend با `subscription_required` روی ۳۵ endpoint).

### ویرایش اطلاعات حساب
تنظیمات ← اکانت ← «ویرایش اطلاعات» → برای حساب متصل به تلگرام، کد ۶ رقمی یک‌بارمصرف از ربات می‌آید (۵ دقیقه، hash، محدودیت تلاش)؛ حساب بدون تلگرام از مسیر امن رمز فعلی استفاده می‌کند. صفحهٔ مستقل «حساب من» حذف شده و همهٔ اطلاعات فقط در تنظیمات است.

### مالی
شارژ با رسید (JPG/PNG/WEBP، بررسی magic bytes، ذخیرهٔ خصوصی) → تأیید مدیر با مجوز مالی → افزایش اتمیک موجودی + یک رکورد Ledger. ربات هیچ‌وقت مستقیم به موجودی دست نمی‌زند.

---

## ۹. عیب‌یابی

| نشانه | علت محتمل / راه‌حل |
|---|---|
| Backend بلافاصله خارج می‌شود | `PANEL_PASSWORD_HASH` خالی است؛ خط چاپ‌شده در ترمینال را ببینید |
| `bot api disabled` در پاسخ `/api/bot/*` | `TEAPANEL_BOT_API_KEY` در `.env` خالی است |
| ربات: 401 هنگام تماس با Backend | مقدار `TEAPANEL_BOT_API_KEY` بین Backend و ربات یکسان نیست |
| ربات پیام‌ها را پمپ نمی‌کند | `telegram_integration_enabled` در تنظیمات پنل خاموش است یا ربات اجرا نیست |
| Deep Link کار نمی‌کند | `TELEGRAM_BOT_USERNAME` را چک کنید (بدون @ و دقیقاً username ربات) |
| «کدهای فعال زیاد است» | سقف کد/توکن هم‌زمان پر شده — چند دقیقه صبر کنید |
| فایل داده خراب شد | `load_json` خودکار از آخرین بکاپ `data/backups/` بازیابی می‌کند |
| نشست‌ها با هر ری‌استارت می‌ریزند | `SECRET_KEY` را در `.env` ثابت بگذارید |
