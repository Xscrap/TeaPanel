# راهنمای ساخت و تنظیم ربات در BotFather

این راهنما، ربات واقعی TeaPanel را به Telegram API وصل می‌کند. زمان لازم: ~۵ دقیقه.

## ۱) ساخت ربات

1. در تلگرام به [@BotFather](https://t.me/BotFather) پیام بدهید و `/newbot` بزنید.
2. **نام نمایشی** را وارد کنید، مثلاً: `TeaPanel`
3. **Username** را وارد کنید — باید با `bot` تمام شود، مثلاً: `TeaPanelBot`
4. BotFather یک **Token** می‌دهد به شکل:
   ```
   <BOT_TOKEN_FROM_BOTFATHER>
   ```
   این توکن را فقط در `.env` قرار دهید (`TELEGRAM_BOT_TOKEN=`) — هرگز در سورس کد، Git یا فایل .env.example.

## ۲) تنظیمات پیشنهادی در BotFather

| دستور | کار | مقدار پیشنهادی |
|---|---|---|
| `/setdescription` | توضیح ربات | «ربات رسمی TeaPanel — اعلان‌ها، شارژ کیف پول و اشتراک‌ها» |
| `/setabouttext` | متن About | «TeaPanel Bot — حساب مستقل سایت را به تلگرام متصل می‌کند» |
| `/setuserpic` | عکس ربات | لوگوی TeaPanel |
| `/setcommands` | فهرست دستورها | `start - اتصال حساب و منوی اصلی` |
| `/setprivacy` | حریم خصوصی | **Disable** (ربات باید متن‌های دلخواه مثل مبلغ و دلیل رد را بخواند) |

> توجه: اگر `Disable` نکنید، متن‌های ارسالی کاربر (مبلغ دلخواه، دلیل رد، شمارهٔ پلن) به ربات نمی‌رسد.

## ۳) متغیرهای محیطی ربات

در `.env` ریشهٔ پروژه (یا `telegram_bot/.env`):

```env
TELEGRAM_BOT_TOKEN=<توکن BotFather>
TELEGRAM_BOT_USERNAME=TeaPanelBot
TEAPANEL_API_URL=http://127.0.0.1:5000
TEAPANEL_BOT_API_KEY=<کلید مشترک تصادفی — تولید: python -c "import secrets; print(secrets.token_urlsafe(32))">
SITE_PUBLIC_URL=https://panel.example.com
TELEGRAM_RUN_MODE=polling
```

همین `TEAPANEL_BOT_API_KEY` باید در `.env` **پنل** هم باشد، چون Backend درخواست‌های ربات را با HMAC-SHA256 همین کلید احراز می‌کند.

## ۴) فعال‌سازی از پنل مرکزی

1. با حساب مدیر مرکزی وارد پنل شوید → **مدیریت مالی → تنظیمات**.
2. مقادیر زیر را ذخیره کنید:
   - «Username ربات رسمی» = `TeaPanelBot` (برای ساخت Deep Link اتصال)
   - «آدرس عمومی سایت» = آدرس قابل دسترس کاربران (دکمهٔ «بازگشت به سایت»)
   - «شناسه‌های تلگرام مدیران مجاز» = شناسهٔ عددی مدیران دارای مجوز مالی (با کاما)
   - تیک «اتصال تلگرام (ربات) فعال باشد»
3. اطلاعات کارت مقصد (شماره/نام/بانک) را در همان بخش وارد کنید — ربات این اطلاعات را از تنظیمات می‌خواند و چیزی هاردکد نیست.

> شناسهٔ عددی تلگرام مدیر: بعد از اتصال حساب مدیر به ربات، از `GET /api/bot/resolve` یا لاگ `telegram_bound` قابل مشاهده است (یا با ربات @userinfobot).

## ۵) اجرا

```bash
pip install -r telegram_bot/requirements.txt
python telegram_bot/bot.py
```

خروجی موفق:

```
==============================================================
  TeaPanel Bot  @TeaPanelBot
  API: http://127.0.0.1:5000
  Mode: polling
==============================================================
[BOT] Backend API: OK
[BOT] Long Polling started — Ctrl+C for exit
```

## ۶) Webhook در Production (اختیاری)

به‌جای Long Polling:

```env
TELEGRAM_RUN_MODE=webhook
TELEGRAM_WEBHOOK_URL=https://panel.example.com/tg-webhook
TELEGRAM_WEBHOOK_SECRET=<رشتهٔ تصادفی>
TELEGRAM_WEBHOOK_PORT=8081
```

ربات در استارت، webhook را با `setWebhook` و `secret_token` ثبت می‌کند و فقط updateهایی را می‌پذیرد که هدر `X-Telegram-Bot-Api-Secret-Token` آن‌ها با `TELEGRAM_WEBHOOK_SECRET` مطابقت داشته باشد. TLS معتبر (https) برای تلگرام الزامی است.

## ۷) چک‌لیست تست نهایی

- [ ] `/start` بدون حساب متصل → پیام راهنمای اتصال + لینک سایت (بدون امکان ساخت حساب)
- [ ] از سایت لینک بگیرید → `/start <token>` → پیام «اتصال برقرار شد»
- [ ] استفادهٔ دوباره از همان لینک → «این لینک قبلاً استفاده شده است»
- [ ] اتصال همان Telegram ID به حساب دوم → «قبلاً به یک حساب دیگر متصل است»
- [ ] «💳 شارژ کیف پول» → مبالغ پیشنهادی از تنظیمات → اطلاعات کارت → ارسال رسید → Pending
- [ ] پیام مدیر با دکمه‌های تأیید/رد → تأیید → موجودی کاربر در **سایت و ربات** یکی و به‌روز
- [ ] «ویرایش اطلاعات» در سایت → کد تأیید از ربات می‌رسد → ویرایش انجام می‌شود
