# Deployment

TeaPanel is two processes: the Flask backend and the Telegram bot. This guide covers a production deployment on Linux behind nginx.

## 1. Layout

```
/srv/teapanel/            # project (from git)
/srv/teapanel/.env        # real secrets (0600)
/srv/teapanel/data/       # runtime data — service-user owned, backed up
```

```bash
sudo useradd -r -s /usr/sbin/nologin teapanel
sudo -u teapanel python3 -m venv .venv
sudo -u teapanel .venv/bin/pip install -r requirements.txt -r telegram_bot/requirements.txt
```

## 2. Environment

```bash
cp .env.example .env && chmod 600 .env
```

Set `APP_ENV=production`, a persistent `SECRET_KEY`, `SITE_PUBLIC_URL=https://panel.example.com`, `TRUST_PROXY_HEADERS=true` (behind nginx), and the Telegram variables. Verify with `python -m env_config --doctor`.

## 3. systemd services

`/etc/systemd/system/teapanel-backend.service`:

```ini
[Unit]
Description=TeaPanel backend
After=network.target

[Service]
User=teapanel
WorkingDirectory=/srv/teapanel
ExecStart=/srv/teapanel/.venv/bin/python app.py
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

`/etc/systemd/system/teapanel-bot.service`:

```ini
[Unit]
Description=TeaPanel Telegram bot
After=teapanel-backend.service
Requires=teapanel-backend.service

[Service]
User=teapanel
WorkingDirectory=/srv/teapanel
ExecStart=/srv/teapanel/.venv/bin/python telegram_bot/bot.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable --now teapanel-backend teapanel-bot
```

## 4. Reverse proxy + HTTPS (nginx)

```nginx
server {
    listen 443 ssl http2;
    server_name panel.example.com;

    ssl_certificate     /etc/letsencrypt/live/panel.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/panel.example.com/privkey.pem;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        # optional basic rate limiting for public endpoints
        # limit_req zone=public burst=20 nodelay;
    }
}
```

The backend binds to `127.0.0.1` — never expose Flask directly to the internet.

## 5. Telegram run mode

- **polling** (default): the bot calls Telegram; nothing must be reachable from outside. Simplest and works behind any firewall.
- **webhook**: set `TELEGRAM_RUN_MODE=webhook`, `TELEGRAM_WEBHOOK_URL=https://panel.example.com/tg-webhook`, and a random `TELEGRAM_WEBHOOK_SECRET`; the webhook listener binds `TELEGRAM_WEBHOOK_HOST/PORT`. Telegram requires a valid HTTPS certificate.

## 6. Backups

- `data/*.json` + `data/backups/` → schedule regular copies.
- Protect the backup of `data/master.key` as strictly as the secrets themselves.
- `BACKUP_KEEP` controls per-file JSON rotation inside `data/backups/`.

## 7. Updates

```bash
cd /srv/teapanel && sudo -u teapanel git pull
sudo -u teapanel .venv/bin/pip install -r requirements.txt -r telegram_bot/requirements.txt
sudo systemctl restart teapanel-backend teapanel-bot
pytest        # from a checkout — see tests
```

Never change `MASTER_KEY_FILE` without an explicit migration plan — old encrypted data becomes unrecoverable.
