# Pull Request

## What does this PR do?

<!-- One paragraph: problem + solution. -->

## Type of change

- [ ] Bug fix
- [ ] New feature
- [ ] Refactor (no behavior change)
- [ ] Documentation
- [ ] Tests / CI
- [ ] Security improvement

## Checklist

- [ ] `pytest` passes locally
- [ ] New/changed logic is covered by tests
- [ ] App boots: `python app.py` (temporary `.env`) — and `python telegram_bot/bot.py` imports fine if the bot was touched
- [ ] No secrets (tokens, keys, hashes, real user/financial data) are committed
- [ ] `.env.example` updated if a new environment variable was introduced
- [ ] Docs updated (README / docs/) when behavior or setup changes
- [ ] Bot API contract (`/api/bot/*`, outbox) unchanged — or the PR documents a coordinated migration

## Security note (required for auth/finance/crypto changes)

<!-- Describe the threat model impact, if any. -->
