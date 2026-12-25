# Security

## Secrets and key management

| Secret | Where it lives | Never in |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | `.env` | source, git, logs, reports |
| `SECRET_KEY` | `.env` | source, git, logs |
| `TEAPANEL_BOT_API_KEY` | `.env` (backend + bot) | source, git, logs |
| Master key (32 bytes) | `data/master.key` (mode 0600) | git, source, backups committed to git |
| Passwords | Werkzeug scrypt hashes only | plain text anywhere |

- `.env` is git-ignored; only `.env.example` (empty secret values) is tracked.
- `env_config.py` masks all sensitive variables in diagnostics — the doctor CLI prints `MISSING / EMPTY / SET`, never values.
- **If any secret leaks, assume it is compromised:** revoke it at the issuer (BotFather for bot tokens) and replace it in `.env`. Removing it from git history alone is not sufficient.

## Master key / AES-GCM

- Generated with `os.urandom(32)` at `MASTER_KEY_FILE` on first run; stored with mode `0600`.
- AES-256-GCM, fresh 12-byte nonce per value (`core.encrypt_str` / `decrypt_str`).
- Invalid key file → loud startup failure (no silent re-key, which would make old ciphertext unrecoverable).
- Decryption failures return an empty value and log a generic message — no exception details are exposed.
- Rotation requires an explicit migration (decrypt with old key → re-encrypt with new). There is no automatic path.

## Web application

- **CSRF** — global guard on every `/api/*` mutating request; token is issued per session.
- **Sessions** — signed cookies (`SECRET_KEY`), `HttpOnly`, `SameSite=Lax`, `Secure` in production; rotation on login prevents fixation; `/api/account/sessions/logout-all` for revocation.
- **Authorization** — role checks server-side on every route (central / finance / customer / subuser). Hidden UI is never treated as access control; object ownership (own server, own wallet) is validated on every request.
- **XSS** — Jinja auto-escaping is on; the frontend avoids injecting untrusted HTML.
- **File uploads** — ticket attachments and receipts are size-limited (`MAX_CONTENT_LENGTH` 20 MB, receipt limit from settings), stored under `data/` which is never served statically.
- **Path traversal** — storage paths are built from constants, not from client input.
- **Error handling** — API errors return generic messages; no stack traces to clients.
- **Security headers** — `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy: strict-origin-when-cross-origin` are set on every response.
- **Rate limiting** — verification-code flows are throttled/cooldown-protected in `core_finance.py`; consider adding a reverse-proxy-level limiter (e.g. nginx `limit_req`) for public endpoints in production.

## Bot ↔ backend

- Every `/api/bot/*` request must carry a valid HMAC signature derived from `TEAPANEL_BOT_API_KEY`; requests are rejected otherwise, with replay protection on signed payloads.
- The bot never stores backend data outside `data/` on its own host; it polls the outbox queue.

## Production hardening checklist

1. `APP_ENV=production` (secure cookies, stricter behavior)
2. HTTPS termination (reverse proxy) + `TRUST_PROXY_HEADERS=true` only if the proxy is trusted
3. Persistent `SECRET_KEY`; stable `MASTER_KEY_FILE` path included in backups
4. Filesystem permissions: `.env` 0600, `data/` owned by the service user only
5. Regular backups of `data/` — **excluding** any copies you cannot keep secret (the master key backup must be protected too)
6. `python -m env_config` before every deploy; investigate any `EMPTY` secret
7. Run `pytest` after upgrades
8. Monitor audit logs (`AUDIT_RETENTION_DAYS`) for unexpected impersonation/finance actions
