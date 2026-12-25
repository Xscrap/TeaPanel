# Configuration

All configuration lives in one `.env` file at the project root. `.env` is loaded exactly once by `env_config.load_env()` (absolute path, independent of the working directory) and is never committed.

Quick check at any time:

```bash
python -m env_config     # prints MISSING / EMPTY / SET per variable — never values
```

## Variables

| Variable | Required (backend / bot) | Default | Description |
|---|---|---|---|
| `APP_ENV` | – / – | `development` | `development` or `production`. In production: secure session cookies, stricter messages |
| `PANEL_EMAIL` | ✓ / – | `admin@local` | Central admin login email |
| `PANEL_PASSWORD_HASH` | ✓ / – | – | Werkzeug password hash (`scrypt:...`). Generate: see below |
| `SECRET_KEY` | ✓ / – | ephemeral random | Flask session signing key. Must be persistent in production |
| `DATA_DIR` | – / – | `./data` | Storage directory (relative paths resolve against the project root) |
| `MASTER_KEY_FILE` | – / – | `<DATA_DIR>/master.key` | Path of the AES-GCM master key (32 random bytes, mode 0600) |
| `DEFAULT_SERVER_LIMIT` | – / – | `1` | Default number of servers per customer |
| `DEFAULT_MEMBER_LIMIT` | – / – | `10` | Default member limit per server |
| `DEFAULT_EXPIRY_DAYS` | – / – | `30` | Default subscription length in days |
| `AUDIT_RETENTION_DAYS` | – / – | `30` | How long audit log entries are kept |
| `BACKUP_KEEP` | – / – | `20` | Number of JSON backups kept per file |
| `TRUST_PROXY_HEADERS` | – / – | `false` | Set `true` **only** behind a trusted reverse proxy |
| `TELEGRAM_BOT_TOKEN` | – / ✓ | – | Bot token from @BotFather |
| `TELEGRAM_BOT_USERNAME` | – / – | – | Bot username (no `@`), used for deep links and site registration |
| `TEAPANEL_BOT_API_KEY` | ✓ / ✓ | – | HMAC shared secret for all `/api/bot/*` calls |
| `TEAPANEL_API_URL` | – / ✓ | `http://127.0.0.1:5000` | Backend base URL the bot calls |
| `SITE_PUBLIC_URL` | – / – | `http://127.0.0.1:5000` | Public site URL (buttons, `robots.txt`/`sitemap.xml` links) |
| `TELEGRAM_ADMIN_IDS` | – / – | – | Space/comma-separated Telegram numeric IDs for notifications only |
| `TELEGRAM_OWNER_ID` | – / – | – | Telegram numeric ID of the bot owner panel |
| `TELEGRAM_RUN_MODE` | – / – | `polling` | `polling` or `webhook` |
| `TELEGRAM_WEBHOOK_URL` | – / – | – | Webhook URL (webhook mode only) |
| `TELEGRAM_WEBHOOK_SECRET` | – / – | – | Telegram `secret_token` for webhook validation |
| `TELEGRAM_WEBHOOK_HOST` | – / – | `0.0.0.0` | Webhook listener bind host |
| `TELEGRAM_WEBHOOK_PORT` | – / – | `8081` | Webhook listener port |
| `TELEGRAM_OUTBOX_POLL_INTERVAL` | – / – | `3` | Seconds between outbox queue pumps |
| `TELEGRAM_SUPPORT_TEXT` | – / – | (default text) | Support button text in the bot |
| `PORT` | – / – | `5000` | Backend port (also settable via `python app.py --port`) |
| `TELEGRAM_API_BASE` | test only | Telegram API | Override **only** in tests/smoke tests |

## Generating secrets

```bash
# PANEL_PASSWORD_HASH
python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('YOUR_PASSWORD'))"

# SECRET_KEY
python -c "import secrets; print(secrets.token_hex(32))"

# TEAPANEL_BOT_API_KEY
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## Rules enforced by the loader

- `.env.example` is never loaded as a real configuration file.
- Invalid values (bad hash format, unknown run mode, ...) are reported with a human-readable error instead of failing silently.
- Sensitive variables (`PANEL_PASSWORD_HASH`, `SECRET_KEY`, `TEAPANEL_BOT_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_WEBHOOK_SECRET`) are masked in every diagnostic report.
- Values set in the OS environment take precedence and are not overwritten by `.env` (useful for CI).
