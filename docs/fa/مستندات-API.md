# مستندات API — حساب مستقل، اتصال تلگرام، کیف پول و پرداخت

عمومی: همهٔ POSTهای نشست‌دار هدر `X-CSRF-Token` (از `GET /api/auth/csrf`) می‌خواهند؛ کوکی نشست HttpOnly.
خطاها: `{"ok": false, "error": "..."}` با کد ۴۰۰/۴۰۱/۴۰۳/۴۰۴/۴۲۹/۵۰۰.
**ورود فقط با رمز عبور است — هیچ endpoint ورود تلگرامی وجود ندارد.**

## احراز هویت (مستقل از تلگرام)

| متد | مسیر | شرح |
|---|---|---|
| GET | `/api/auth/csrf` | توکن CSRF برای نشست مهمان |
| POST | `/api/auth/login` | `{identifier, password}` — identifier می‌تواند username، ایمیل یا شمارهٔ تلفن (E.164/09xx) باشد؛ Rate limit ۵ شکست/۱۰ دقیقه؛ خطای عمومی بدون افشای وجود حساب |
| POST | `/api/auth/register` | ثبت‌نام دو مرحله‌ای — `{username, email, phone?, password, confirm_password}` → پاسخ شامل `reg_code` (**کد ۶ رقمی — روش اصلی تأیید**: کاربر کد را در ربات با «📝 ثبت‌نام با کد» یا `/verify` وارد می‌کند) + `deep_link` (سازگاری با جریان قدیمی) + `challenge_id`؛ حساب فقط پس از مصرف کد/توکن در ربات ساخته می‌شود؛ ممنوع اگر `allow_self_register=false` |
| POST | `/api/auth/logout` | ابطال نشست جاری |
| GET | `/api/auth/me` | اطلاعات حساب نشست جاری |

قوانین ثبت‌نام: username یکتا `[A-Za-z0-9_]{3,32}`، ایمیل معتبر و یکتا، شماره (اختیاری) نرمال‌سازی E.164 و یکتا، رمز ≥ ۶ کاراکتر. Telegram ID در هیچ مرحله‌ای لازم نیست.

## حساب من (نیازمند نشست)

| متد | مسیر | شرح |
|---|---|---|
| GET | `/api/account/profile` | `{profile: {id, username, email, phone, telegram_id, telegram_username, telegram_connected, bot_configured, role, status, created_at, last_login, expires_at}}` |
| POST | `/api/account/edit/request-code` | شروع تأیید هویت برای ویرایش: حساب متصل به تلگرام → `{method: "telegram_code", challenge_id, expires_in}` و کد با ربات ارسال می‌شود؛ حساب بدون تلگرام → `{method: "password"}` (تأیید با رمز فعلی) |
| POST | `/api/account/edit/verify-code` | `{challenge_id, code}` → نشست ویرایش ۱۸۰ ثانیه‌ای باز می‌شود؛ کد hash-شده، یک‌بارمصرف، ۵ دقیقه، ۵ تلاش، متصل به User ID و عملیات |
| POST | `/api/account/edit` | ویرایش `{username?, email?, phone?, profile_note?}` — شرط: نشست ویرایش معتبر، یا (فقط برای حساب بدون تلگرام) `current_password` صحیح؛ یکتایی همهٔ فیلدها → ۴۰۹ |
| POST | `/api/account/change-password` | `{current_password, new_password}` — فرآیند مستقل و امن تغییر رمز |
| POST | `/api/account/telegram/link/start` | ساخت توکن اتصال یک‌بارمصرف → `{deep_link: "https://t.me/<bot>?start=<token>", expires_in: 900}` — فقط وقتی حساب متصل نیست و ربات تنظیم شده |
| GET | `/api/account/telegram/status` | `{connected, telegram_id, telegram_username, bot_configured}` |
| POST | `/api/account/telegram` | فقط قطع اتصال: `{action: "unbind-request"}` → کد به ربات ارسال می‌شود؛ سپس `{action: "unbind-confirm", challenge_id, code}`. **اتصال دستی با telegram_id حذف شده است** — اتصال فقط با توکن Deep Link |
| GET | `/api/account/sessions` | رجیستری نشست‌ها (بک‌اند — از UI سایت حذف شده) |
| POST | `/api/account/sessions/logout-all` | ابطال همهٔ نشست‌ها به‌جز جاری |
| GET | `/api/account/activity` | تاریخچهٔ فعالیت خود کاربر |
| GET | `/api/account/orders` | تاریخچهٔ خرید/تمدید اشتراک |

## جریان اتصال تلگرام (Account Binding — روش ورود نیست)

1. کاربر در سایت `POST /api/account/telegram/link/start` می‌زند → لینک اختصاصی می‌گیرد.
2. کاربر لینک را باز می‌کند و در ربات `/start <token>` می‌زند.
3. ربات `POST /api/bot/link/consume` را صدا می‌زند؛ بک‌اند توکن را بررسی و مصرف می‌کند:
   یک‌بارمصرف، ۱۵ دقیقه، فقط SHA-256 هش ذخیره می‌شود، یکتایی Telegram ID در کل سیستم.
4. سایت با polling روی `/api/account/telegram/status` اتصال را نشان می‌دهد.
- تغییر username تلگرام اتصال را نمی‌شکند (شناسهٔ عددی ذخیره می‌شود و username هر /start به‌روز می‌شود).

## کیف پول (مشترک بین سایت و ربات — Backend مرجع نهایی)

| متد | مسیر | شرح |
|---|---|---|
| GET | `/api/wallet` | `{wallet, integrity_ok, payment_info, pending_deposits, settings_public}` |
| GET | `/api/wallet/transactions?type=&status=&from=&to=&q=` | Ledger خود کاربر با فیلتر |
| GET | `/api/wallet/deposits` | درخواست‌های شارژ خود کاربر |
| POST | `/api/wallet/deposit` | `{amount}` — محدوده از تنظیمات؛ حداکثر ۳ Pending؛ Rate limit |
| POST | `/api/wallet/deposit/<id>/receipt` | multipart `receipt` — jpg/jpeg/png/webp + Magic-Bytes |
| GET | `/api/wallet/deposit/<id>/receipt` | تصویر رسید — فقط صاحب یا مدیر مرکزی |
| GET | `/api/plans` | پلن‌های فعال |
| POST | `/api/wallet/purchase` | `{plan_id}` — کسر اتمیک از کیف پول + تمدید تجمعی |

## پنل مالی مرکزی (فقط CENTRAL_OWNER / CENTRAL_ADMIN)

| متد | مسیر | شرح |
|---|---|---|
| GET | `/api/central/finance/deposits?status=` | همهٔ درخواست‌ها |
| POST | `/api/central/finance/deposit/decide` | `{request_id, action, reason?}` — تأیید اتمیک (Ledger + موجودی + وضعیت)؛ تأیید دوم → ۴۰۰ |
| GET | `/api/central/finance/ledger` | دفتر کل |
| GET / POST | `/api/central/finance/settings` | تنظیمات مالی + `telegram_bot_username` + `site_public_url` + `finance_admin_telegram_ids` |
| GET / POST | `/api/central/finance/plans` | مدیریت پلن‌ها |
| POST | `/api/central/finance/plans/<id>` و `/<id>/delete` | ویرایش / حذف (با سفارش → فقط غیرفعال) |
| POST | `/api/central/account/set-identity` | تنظیم تلفن/تلگرام/وضعیت هر حساب با یکتایی |

## API سرویس ربات (`/api/bot/*`) — احراز هویت HMAC سرویس

هدرهای الزامی هر درخواست:

| هدر | مقدار |
|---|---|
| `X-Bot-TS` | unix seconds — بیش از ±۳۰۰ ثانیه اختلاف → ۴۰۱ |
| `X-Bot-Nonce` | random یک‌بارمصرف — تکرار → ۴۰۱ (ضد Replay) |
| `X-Bot-Sign` | `HMAC-SHA256(TEAPANEL_BOT_API_KEY, "ts|nonce|" + raw_body)` |

کلید مشترک: `TEAPANEL_BOT_API_KEY` در `.env` (هرگز در سورس). بدون کلید، کل `/api/bot/*` بسته است (۴۰۱). همهٔ endpointها Rate limit دارند و عملیات حساس Audit Log می‌شوند. **ربات اجازهٔ تغییر مستقیم Balance ندارد — همهٔ عملیات مالی از همان توابع `core_finance` سایت اجرا می‌شوند.**

| متد | مسیر | شرح |
|---|---|---|
| GET | `/api/bot/ping` | سلامت + username ربات |
| POST | `/api/bot/resolve` | `{telegram_id}` → حساب متصل یا `not_linked` |
| POST | `/api/bot/link/consume` | `{token, telegram_id, telegram_username}` → مصرف توکن Deep Link و اتصال؛ خطاها: `invalid_token` / `token_expired` / `token_used` / `telegram_already_bound` |
| POST | `/api/bot/account` | حساب + کیف پول کاربر متصل |
| POST | `/api/bot/wallet` | موجودی + تراکنش‌ها + Pendingها (نمای ربات از همان دادهٔ سایت) |
| GET | `/api/bot/payment-info` | اطلاعات کارت و مبالغ — فقط از تنظیمات مرکزی (بدون هاردکد) |
| POST | `/api/bot/deposit/create` | `{telegram_id, amount}` → درخواست شارژ Pending + اطلاع‌رسانی مدیران |
| POST | `/api/bot/deposit/<rid>/receipt` | `{telegram_id, filename, data_b64}` — رسید از تلگرام با اعتبارسنجی Magic-Bytes/حجم |
| GET | `/api/bot/deposit/<rid>` | وضعیت درخواست (صاحب یا مدیر مجاز مالی) |
| GET | `/api/bot/deposit/<rid>/receipt-image` | باینری تصویر رسید — برای ارسال به مدیران در تلگرام |
| POST | `/api/bot/deposit/decide` | `{telegram_id, request_id, action: approve|reject, reason?}` — مجوز: نقش مرکزی + اتصال تلگرام + عضویت در `finance_admin_telegram_ids`؛ Telegram Admin ID به‌تنهایی مجوز نمی‌دهد |
| GET | `/api/bot/plans` | پلن‌های فعال |
| POST | `/api/bot/subscription` | اشتراک + تاریخچهٔ خرید کاربر |
| POST | `/api/bot/purchase` | `{telegram_id, plan_id}` — خرید/تمدید از کیف پول مشترک (اتمیک در Backend) |
| GET | `/api/bot/outbox?limit=` | پیام‌های صف بک‌اند (کدهای تأیید، نتیجهٔ پرداخت، اعلان مدیران با `kind: "admin_deposit"`) |
| POST | `/api/bot/outbox/ack` | `{ids: [...]}` — علامت‌گذاری ارسال‌شده (دوفازی؛ پیام ack نشده دوباره می‌آید) |
| POST | `/api/bot/register/code/consume` | `{code, telegram_id, telegram_username?}` — مصرف کد ۶ رقمی ثبت‌نام (روش اصلی، مستقل از دستگاه) → ساخت اتمیک حساب + Wallet + اتصال تلگرام؛ خطاها: `invalid_code` / `token_used` / `token_expired` / `telegram_already_bound` / `username_taken` … ؛ Rate limit ۱۰ تلاش/۱۰ دقیقه per telegram_id |
| POST | `/api/bot/admin/ticket/<tid>` | مشاهدهٔ کامل تیکت + پیام‌ها (هر تیکتی) — مجوز: نقش مرکزی یا فایل ادمین‌ها |
| POST | `/api/bot/admin/ticket/<tid>/reply` | `{body}` — پاسخ پشتیبانی به تیکت از ربات؛ author_role=central + اعلان Outbox به مشتری + Audit Log |
| POST | `/api/bot/admin/ticket/<tid>/close` | بستن تیکت از ربات |
| POST | `/api/bot/admin/admins/list` | فهرست Owner + ادمین‌های پنل تلگرام + `is_owner` |
| POST | `/api/bot/admin/admins/add` | `{new_admin_id}` — افزودن ادمین پنل تلگرام — **فقط Owner** (`owner_required` برای بقیه) |
| POST | `/api/bot/admin/admins/remove` | `{target_id}` — حذف ادمین پنل تلگرام — **فقط Owner** |
| POST | `/api/bot/resolve` (به‌روزرسانی) | پاسخ شامل `bot_admin: true/false` — پنل مدیریت تلگرام بر اساس `TELEGRAM_OWNER_ID` در `.env`، فهرست ادمین‌های Owner یا نقش مرکزی حساب متصل |


## پنل مدیریت تلگرام — Owner در فایل تنظیمات + ادمین‌ها

- **Owner**: مقدار `TELEGRAM_OWNER_ID` در فایل `.env` (بخش ID owner) — فقط همین مقدار مالک پنل است. Owner حتی بدون حساب متصل به سایت، پنل مدیریت ربات را می‌بیند (پاسخ `resolve` با `bot_admin: true`).
- **ادمین‌ها**: فهرست `data/telegram_bot_admins.json` — فقط Owner می‌تواند با شناسهٔ عددی تلگرام ادمین اضافه/حذف کند (از داخل ربات: پنل مدیریت ← 👥 مدیریت ادمین‌ها). هر تغییر Audit Log می‌شود.
- **قابلیت‌های پنل تلگرام**: آمار کلی، تیکت‌های پشتیبانی (مشاهده/پاسخ/بستن + اعلان خودکار به مشتری)، رسیدهای مالی (مشاهدهٔ تصویر رسید)، وضعیت صف پیام‌ها، مدیریت ادمین‌ها (Owner).
- **تأیید مالی (تأیید/رد شارژ)**: از قاعدهٔ قبلی پیروی می‌کند — نقش مالی + اتصال تلگرام + `finance_admin_telegram_ids` در پنل مرکزی؛ شناسهٔ Owner به‌تنهایی مجوز تأیید مالی نمی‌دهد.
- برای غیرفعال‌کردن دسترسی Owner کافی است `TELEGRAM_OWNER_ID` را از `.env` خالی/حذف کنید (نیاز به ری‌استارت Backend).

## ثبت‌نام با کد ۶ رقمی (روش اصلی)

1. کاربر در سایت `/register` ثبت‌نام می‌کند → پاسخ شامل `reg_code` (۶ رقم) است و در صفحه به‌صورت بزرگ نمایش داده می‌شود (کلیک = کپی).
2. کاربر در ربات دکمهٔ «📝 ثبت‌نام با کد ۶ رقمی» را می‌زند یا `/verify` (یا `/verify <کد>`) می‌فرستد.
3. ربات `POST /api/bot/register/code/consume` را صدا می‌زند؛ Backend حساب + کیف پول را اتمیک می‌سازد و telegram_id را متصل می‌کند.
4. صفحهٔ سایت با polling متوجه مصرف‌شدن می‌شود → ورود خودکار → چون اشتراکی وجود ندارد، به پنل «بدون اشتراک» (`/no-access`) هدایت می‌شود — نه صفحهٔ اتصال سرور.

امنیت کد: تصادفی با `secrets`، فقط SHA-256 ذخیره می‌شود، یک‌بارمصرف، اعتبار ۱۵ دقیقه (همان چالش ثبت‌نام)، سقف ۵ تلاش مصرف، سقف ۵ چالش فعال per-IP، Rate limit جداگانه روی endpoint مصرف (۱۰/۱۰ دقیقه per telegram_id).
