# API

All endpoints are JSON over HTTP and served by the Flask backend. Every mutating request requires a valid CSRF token in the session (enforced by the global guard in `routes.py`), except the HMAC-signed bot API which uses signature headers instead.

Full route list: `rg '@app.route' routes*.py` (~200 routes). This document groups the surface.

## Authentication pages & session

| Endpoint | Method | Notes |
|---|---|---|
| `/` | GET | Public landing page (indexable) |
| `/robots.txt`, `/sitemap.xml` | GET | SEO endpoints — sitemap contains the public landing page only |
| `/login`, `/register`, `/complete-profile`, `/connect-telegram`, `/no-access` | GET | Auth pages (`noindex`) |
| `/api/auth/login` | POST | Email/username + password; session fixation is prevented by session rotation |
| `/api/auth/register` | POST | Independent account creation |
| `/api/auth/complete-profile` | POST | Set password / username on first login |
| `/api/auth/logout` | POST | Destroy session |
| `/api/bot` pages | – | Panel routes under `/panel`, `/central` are auth + role protected (`noindex`) |

## Customer API (`/api/customer/*`)

Server operations against the TeamSpeak ServerQuery: channel CRUD (`/api/customer/channel/*`), members (`kick`, `move`, `poke`, `perms`, `remove`, `toggle`, `password`), bans (`ban`, `ban_ip`, `unban`), database entries (`/api/customer/db/*`), ranks (`/api/customer/ranks/*`), server setup (`/api/customer/server/setup`). Every request validates that the caller owns (or has a grant for) the target server — ownership is never inferred from the client.

## Account API (`/api/account/*`)

Profile view/edit (`/api/account/profile`, `/api/account/edit`), edit verification codes (`/api/account/edit/request-code`, `/verify-code`), password change, Telegram link flow (`/api/account/telegram/link/start`, `/link/code`, `/telegram/status`), active sessions (`/api/account/sessions`, `/logout-all`), activity.

## Finance API (`/api/wallet/*`, `/api/plans`, `/api/central/finance/*`)

- `GET /api/wallet` — balance; `GET /api/wallet/transactions` — ledger entries
- `POST /api/wallet/deposit` — create deposit request; receipt upload via `/api/wallet/deposit/<rid>/receipt`
- `POST /api/wallet/purchase` — buy a plan with wallet balance (atomic debit + order + ledger append)
- Central: `/api/central/finance/deposits`, `/decide` (approve/reject), `/ledger`, `/plans` CRUD, `/settings`
- Finance approval requires the finance role; the role list lives in panel settings (`finance_admin_telegram_ids` affects bot notifications only)

## Services API (`/api/services/*`, `/api/central/services/*`)

Catalog browsing (`/api/services/catalog`, `/meta`, `/<sid>`, `/history`), central management (create/update/cancel/deliver), addon catalog (`/api/central/catalog`, `/addons/<aid>`), central plan management.

## Central admin API (`/api/central/*`)

Accounts (create, change-role/password/limits/expiry, apply-tier, ban/suspend, delete, view-password, wallet-credit), grants, access requests, announcements, audit (`/clear`), servers (edit/test/reveal — reveal is audit-logged), impersonation (`/impersonate/<aid>`, `/stop`), settings.

## Bot API (`/api/bot/*`, in `routes_bot_api.py`)

Authenticated exclusively by HMAC request signing with `TEAPANEL_BOT_API_KEY` — never exposed in the browser session:

- Account: `/api/bot/account`, `/api/bot/activity`
- Admin: summary, deposits, outbox, services (+ `/deliver`), ticket detail, admins add/list/remove
- Every handler validates role/permissions on the backend; "hidden in the bot UI" is never treated as authorization

## Error format

```json
{ "ok": false, "error": "human-readable message" }
```

Internal errors return a generic message; stack traces are never sent to clients.
