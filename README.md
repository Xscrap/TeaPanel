<div align="center">

<img src="https://raw.githubusercontent.com/Xscrap/TeaPanel/3669dfd92c77e01c6e8be505fb544a4833e3c12a/static/logo.svg" alt="TeaPanel logo" width="104" />

# TeaPanel

**A self-hosted TeamSpeak management platform with customer accounts, finance, subscriptions, and an independent Telegram bot.**

<img src="assets/branding/banner.svg" alt="TeaPanel — self-hosted TeamSpeak management" width="100%" />

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Flask 3.0.3](https://img.shields.io/badge/Flask%203.0.3-000000?logo=flask&logoColor=white)
![Version 4.0](https://img.shields.io/badge/version-4.0-7C8CFF)
![Storage JSON](https://img.shields.io/badge/storage-JSON-64748B)
![License not selected](https://img.shields.io/badge/license-not%20selected-lightgrey)

</div>

---

## Overview

TeaPanel is a self-hosted control panel for managing TeamSpeak services and customer accounts. It combines a Flask web application, JSON-based persistence, customer and central-admin dashboards, wallet and subscription workflows, support tickets, and a separately run Telegram bot.

The project keeps its backend and bot as independent processes. Both read the same environment configuration and communicate through authenticated backend endpoints.

## Features

| Area | Capabilities |
|---|---|
| **Authentication** | Independent customer accounts, password hashing, session handling, CSRF protection, role-based access |
| **TeamSpeak** | ServerQuery integration, server status, channels, members, groups, bans, kicks and pokes |
| **Finance** | Wallets, append-only ledger, deposit requests, receipt uploads, approval workflow |
| **Subscriptions** | Plans, orders, subscription lifecycle and expiry handling |
| **Services** | Service catalog, add-ons, purchase workflow and delivery management |
| **Support** | Tickets, attachments, internal notes and customer/admin conversations |
| **Administration** | Central administration, account controls, limits, grants, audit logs and settings |
| **Telegram bot** | Standalone process, HMAC-authenticated API, notifications, customer self-service, polling or webhook mode |
| **Storage** | JSON files, atomic writes, rotating backups and per-installation encryption key |

Feature descriptions reflect the current source tree; see the [architecture](docs/architecture.md) and [API notes](docs/api.md) for implementation boundaries.

## Product visuals

Screenshots and a demo recording are intentionally not included yet. A safe, isolated runtime could not be verified in this preparation environment, so no mock UI is presented as a real TeaPanel screenshot.

The repository does include product branding and source-grounded architecture diagrams:

- [System architecture](assets/diagrams/architecture.svg)
- [Request and data flow](assets/diagrams/request-flow.svg)
- [Deployment architecture](assets/diagrams/deployment.svg)

## Technology

| Layer | Technology |
|---|---|
| Backend | Python 3.10+, Flask 3.0.3 |
| Web UI | HTML5, CSS3, vanilla JavaScript |
| Templates | Jinja |
| Storage | JSON files |
| Encryption | AES-GCM via `cryptography` |
| Authentication | Werkzeug password hashing and Flask sessions |
| Bot | Telegram Bot API, standalone Python process |
| Bot authentication | HMAC-SHA256 |
| Tests | pytest |
| CI | GitHub Actions |

## Architecture

![TeaPanel system architecture](assets/diagrams/architecture.svg)

- `app.py` bootstraps Flask and registers the route modules.
- `routes*.py` handles browser/API requests and delegates business operations to `core*.py`.
- `core.py` provides shared JSON storage, authentication helpers, and AES-GCM encryption.
- Runtime JSON records live under `DATA_DIR`; they are not part of the source distribution.
- `telegram_bot/` runs independently and communicates with `/api/bot/*` using HMAC authentication.
- The backend's outbox stores outbound notifications for the bot to retrieve.

More detail: [Architecture](docs/architecture.md).

## Requirements

**Required**
- Python 3.10 or newer
- `pip`
- Git
- A writable project data directory

**Only when using the related features**
- A reachable TeamSpeak server for TeamSpeak management
- A Telegram bot token for the Telegram bot

## Installation

### Windows PowerShell

```powershell
git clone https://github.com/Xscrap/TeaPanel.git
Set-Location TeaPanel
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

### Linux / macOS

```bash
git clone https://github.com/Xscrap/TeaPanel.git
cd TeaPanel
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

## Configuration

Edit `.env` and set the required backend values. Do not commit `.env`.

Generate a Flask signing secret:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Generate the shared bot HMAC key:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Generate the administrator password hash:

```bash
python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('YOUR_PASSWORD'))"
```

Set at least:
- `PANEL_EMAIL`
- `PANEL_PASSWORD_HASH`
- `SECRET_KEY`
- `TEAPANEL_BOT_API_KEY`

For bot operation, also configure `TELEGRAM_BOT_TOKEN` and the bot's backend URL. The master key is generated by the application on first run; keep it private and back it up securely with the encrypted data. Never copy a real master key into the repository.

Full reference: [Configuration](docs/configuration.md).

## Run

Start the backend:

```bash
python app.py
```

Start the Telegram bot in a separate terminal:

```bash
pip install -r telegram_bot/requirements.txt
python telegram_bot/bot.py
```

Or use the unified launcher:

```bash
python run_all.py
```

Backend-only and bot-only modes are available with `--backend` and `--bot`. The backend defaults to `127.0.0.1:5000`; `PORT` or `--port` can override the port.

## Tests

Install the test dependencies and run:

```bash
pip install pytest requests
python -m pytest -q
```

The test fixtures are designed to use temporary test data. Review the [test configuration](tests/conftest.py) if adapting the suite for another environment.

## Documentation

| Document | Description |
|---|---|
| [Installation](docs/installation.md) | Local setup and first run |
| [Configuration](docs/configuration.md) | Environment variables and secret generation |
| [Architecture](docs/architecture.md) | Modules, request flow and storage |
| [API](docs/api.md) | Browser and bot API behavior |
| [Security](docs/security.md) | Key management and application security |
| [Deployment](docs/deployment.md) | Linux, systemd and reverse proxy guidance |
| [Troubleshooting](docs/troubleshooting.md) | Common setup and runtime issues |
| [Persian documentation](docs/fa/) | Persian guides and project reports |
| [Contributing](CONTRIBUTING.md) | Development and contribution workflow |
| [Changelog](CHANGELOG.md) | Version history |
| [Security policy](SECURITY.md) | Vulnerability reporting |

## Security notes

- Keep `.env`, `data/`, uploads, receipts, backups and the master key out of Git.
- Use a unique `SECRET_KEY` and HMAC key per installation.
- Protect `MASTER_KEY_FILE`; losing it can make encrypted server credentials unrecoverable.
- Use HTTPS and a trusted reverse proxy in production.
- Run the security preflight before committing:

```bash
python scripts/security_preflight.py
```

The GitHub security workflow also runs Gitleaks against the repository history. A clean scan does not replace operational security review.

## Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Please include focused tests for behavior changes and never attach real customer data, credentials, or runtime files.

## License

No license has been selected by the project owner. Until one is explicitly chosen, all rights are reserved by default; do not assume permission to reuse, modify, or redistribute this project.

---

<div align="center">

**TeaPanel · v4.0**

[Documentation](docs/) · [Security Policy](SECURITY.md) · [Contributing](CONTRIBUTING.md)

</div>
