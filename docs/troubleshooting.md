# Troubleshooting

## Startup

**`ERROR: PANEL_PASSWORD_HASH in .env is empty`**
Generate the hash and set it in `.env`:
```bash
python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('YOUR_PASSWORD'))"
```

**`master.key must be 32 bytes`**
The key file exists but is corrupted/short. Restore it from backup. Do **not** delete it — a new key cannot decrypt existing server credentials. If no backup exists, the encrypted fields must be re-entered after re-keying.

**`.env` not found / settings ignored**
`.env` must be at the project root (next to `app.py`). Check with the doctor CLI: `python -m env_config`.

**App starts but sessions reset on every restart**
`SECRET_KEY` is empty → an ephemeral key is generated per process. Set a persistent `SECRET_KEY` (mandatory in production).

## Runtime

**Cannot log in after creating account**
Confirm `PANEL_EMAIL` matches the login email and that the account was created from the same `DATA_DIR` you are running.

**Bot doesn't start / doesn't answer**
1. `TELEGRAM_BOT_TOKEN` empty or revoked → re-check with BotFather.
2. `TEAPANEL_API_URL` unreachable from the bot process.
3. `TEAPANEL_BOT_API_KEY` differs between backend and bot (they must share the exact value).
4. Diagnose without real calls: `python scripts/bot_smoke_test.py`.

**Deposits / bot notifications not arriving**
Check `data/bot_outbox.json` size and the bot's log; verify `TELEGRAM_OUTBOX_POLL_INTERVAL` is not set unusually high, and that finance-admin IDs are configured in panel settings.

**TeamSpeak server errors on connect**
ServerQuery address/port/query credentials are per-server; use the central panel "test" action on the server entry. Ensure the query port is reachable from the backend host.

**A JSON file is corrupt**
The loader automatically restores the newest copy from `data/backups/`. If the whole folder is lost, restore from your external backup.

## Tests

**Tests fail on first run**
Run them from the project root with the venv active. The suite creates its own temporary `DATA_DIR`; it never needs your real `.env` values beyond what CI sets.

## Where to look

| Symptom | Log |
|---|---|
| Crypto failures | `[CRYPTO] ...` on stdout |
| Storage problems | `[STORAGE] ...` on stdout |
| Configuration problems | `python -m env_config` report |
| Audit trail | `data/audit_logs.json` |
