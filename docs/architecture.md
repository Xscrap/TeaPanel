# Architecture

## Overview

TeaPanel consists of two independent processes sharing one `.env` and one `data/` directory:

1. **Flask backend** (`app.py`) — renders the panel, serves the JSON API, enforces auth/CSRF, and exposes an HMAC-signed bot API.
2. **Telegram bot** (`telegram_bot/bot.py`) — talks to users, polls the backend API, and drains the outbox message queue.

There is no external database. All state is JSON files under `data/`, loaded/saved by `core.py` with rotation backups.

## Module map

| Module | Responsibility |
|---|---|
| `app.py` | Flask bootstrap, error handlers, security headers, route registration |
| `env_config.py` | Single `.env` loader, validation, `doctor()` CLI, sensitive-value masking |
| `core.py` | Paths, AES-GCM crypto (master key), JSON storage + backups, accounts, sessions, auth helpers |
| `core_finance.py` | Wallet, append-only ledger, deposits, plans, orders, auth challenges |
| `core_fees.py` | Fee calculation rules |
| `core_services.py` | Service catalog, addons, delivery |
| `core_botlink.py` | Telegram account-link tokens, bot outbox queue |
| `core_registration.py` | Forced Telegram registration challenge |
| `telegram_service.py` | Backend-side outbox pump for the bot |
| `routes.py` | Pages + customer/central JSON API (auth, CSRF guard) |
| `routes_finance.py` | Wallet/deposit/order/account routes |
| `routes_services.py` | Service catalog routes |
| `routes_bot_api.py` | `/api/bot/*` — HMAC-authenticated bot endpoints |
| `telegram_bot/` | Standalone bot: `bot.py` (entry), `config.py` (env only), `handlers/`, `keyboards/`, `services/`, `utils/` |

## Request flow

### Browser → backend

```
Browser ──► routes.py (CSRF guard on every /api/* mutation)
        ──► session validation (core.py, signed cookie)
        ──► role check (central / finance / customer / subuser)
        ──► core*.py business logic (atomic writes, audit)
        ──► data/*.json
```

### Bot → backend

```
telegram_bot ──► /api/bot/* with HMAC signature headers (TEAPANEL_BOT_API_KEY)
             ──► routes_bot_api.py verifies signature + freshness (replay protection)
             ──► core*.py
Back end ──► data/bot_outbox.json ──► bot pumps every TELEGRAM_OUTBOX_POLL_INTERVAL
             ──► Telegram Bot API (polling or webhook mode)
```

## Storage layout (`data/`, runtime only, git-ignored)

| File | Content |
|---|---|
| `master.key` | 32 random bytes — AES-GCM key for server credentials (mode 0600, created on first run) |
| `accounts.json` | User accounts (password hashes, roles, limits) |
| `servers.json` | Registered TeamSpeak servers (connection data encrypted) |
| `wallets.json`, `ledger.json` | Balances and the append-only financial ledger |
| `orders.json`, `plans.json` | Orders, subscription plans |
| `tickets.json`, `ticket_messages.json`, `ticket_uploads/`, `receipts/`, `uploads/` | Tickets and attachments |
| `audit_logs.json` | Audit trail (rotated after `AUDIT_RETENTION_DAYS`) |
| `settings.json` | Panel settings (limits, finance card info, toggles) |
| `bot_outbox.json` | Outgoing message queue for the bot |
| `backups/` | Rotated JSON backups (`BACKUP_KEEP`) |

Missing files are created with valid empty defaults on first run; a corrupt JSON file is restored from the newest backup automatically.

## Crypto design

- The master key is generated with `os.urandom(32)` on first start and stored at `MASTER_KEY_FILE` with mode `0600`. It is never written to source, logs, or reports.
- `encrypt_str()` / `decrypt_str()` use AES-256-GCM (`cryptography` package) with a fresh 12-byte nonce per value.
- If the key file is missing a new one is created; if it exists but is invalid (wrong length) startup fails loudly instead of silently re-keying and locking out old data.
- Changing the master key requires a deliberate migration: decrypt all values with the old key, then re-encrypt with the new one. There is no silent path.

## Roles

- **central** — full administration (accounts, servers, settings, impersonation)
- **finance** — deposit approval, ledger access (requires explicit finance-admin grant + optional Telegram ID list)
- **customer** — own servers, wallet, orders, tickets
- **subuser** — scoped access to a specific server via grants
