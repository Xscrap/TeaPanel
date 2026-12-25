# Installation

## 1. Prerequisites

- Python **3.10 or newer** (3.12 recommended) — `python --version`
- pip — `pip --version`
- Git

## 2. Get the source

```bash
git clone https://github.com/Xscrap/TeaPanel.git
cd TeaPanel
```

## 3. Create a virtual environment

Linux / macOS:

```bash
python -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

## 4. Install dependencies

```bash
pip install -r requirements.txt          # backend
pip install -r telegram_bot/requirements.txt   # only if you run the bot
```

`requirements.txt` contains: Flask, Werkzeug, python-dotenv, cryptography. Nothing else is required — the bot uses the Python standard library only.

## 5. Configure the environment

```bash
cp .env.example .env
```

Minimum required values (generation one-liners):

```bash
python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('YOUR_PASSWORD'))"   # PANEL_PASSWORD_HASH
python -c "import secrets; print(secrets.token_hex(32))"    # SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(32))" # TEAPANEL_BOT_API_KEY
```

| Variable | Required for | Purpose |
|---|---|---|
| `PANEL_EMAIL` | Backend | Central admin login email |
| `PANEL_PASSWORD_HASH` | Backend | Werkzeug hash (scrypt/...) of the admin password — never store plain text |
| `SECRET_KEY` | Backend | Flask session signing — must be stable across restarts in production |
| `TEAPANEL_BOT_API_KEY` | Backend + Bot | HMAC shared secret for `/api/bot/*` |
| `TELEGRAM_BOT_TOKEN` | Bot | Bot token from @BotFather |
| `TEAPANEL_API_URL` | Bot | Where the bot reaches the backend, e.g. `http://127.0.0.1:5000` |

Verify the configuration:

```bash
python -m env_config        # environment doctor — prints status, never secret values
```

## 6. First run

```bash
python app.py
```

On first run the application:

1. Creates `data/` and `data/backups/`
2. Generates a random 32-byte master key at `data/master.key` (mode `0600`) — **back this file up; losing it makes previously encrypted values unrecoverable**
3. Creates every missing JSON store with a valid empty structure (`accounts.json`, `wallets.json`, `ledger.json`, `orders.json`, `plans.json`, `tickets.json`, `settings.json`, ...)

Open `http://127.0.0.1:5000` and log in with `PANEL_EMAIL` + the password you hashed.

## 7. Run the bot (optional)

```bash
python telegram_bot/bot.py
```

Default run mode is `polling`. For production behind HTTPS you can switch to `TELEGRAM_RUN_MODE=webhook` — see [deployment.md](deployment.md).

Smoke-test the bot against a fake Telegram API (no real calls):

```bash
python scripts/bot_smoke_test.py
```

## 8. Run the tests

```bash
pip install pytest requests
pytest
```

The suite boots the real Flask app against a temporary data directory and a fake TeamSpeak/Telegram server. It never modifies real project data.
