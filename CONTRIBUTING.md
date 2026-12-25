# Contributing

Thanks for considering a contribution to TeaPanel.

## How to contribute

1. Fork the repository and create a branch from `main`:
   ```bash
   git checkout -b feature/short-description
   ```
2. Make your change. Keep the scope focused — one feature or fix per pull request.
3. Add or update tests for anything you touch (`tests/`).
4. Run the full suite locally:
   ```bash
   pytest
   ```
5. Verify the app still boots: `python app.py` (with a temporary `.env`).
6. Commit with a clear message and push, then open a pull request.

## Branch model

- `main` — stable, deployable
- `develop` — integration branch
- `feature/*` — new work
- `hotfix/*` — urgent fixes to `main`

## Rules

- **No secrets.** Never commit `.env`, tokens, keys, hashes, or real user/financial data. CI and maintainers will reject any commit that contains them.
- No real credentials in tests — the test suite must stay fully synthetic.
- Do not weaken security behavior (CSRF, HMAC checks, role checks, crypto) in a pull request; such changes require an explicit threat-model discussion.
- Keep the public UI text in Persian (the project's UI language) and code documentation in English where practical.
- Every feature change must keep the existing Telegram bot contract (`/api/bot/*` + outbox) backward compatible unless the PR explicitly documents a coordinated migration.

## Bug reports

Open an issue using the bug template. Include the component (backend / bot / frontend), steps to reproduce, and expected vs actual behavior. Never paste tokens, passwords, or user data into an issue.
