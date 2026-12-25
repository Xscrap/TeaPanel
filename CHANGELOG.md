# Changelog

All notable changes to TeaPanel are documented here. The project follows [Semantic Versioning](https://semver.org/) (`MAJOR.MINOR.PATCH`).

## [4.0] — current release

### Panel
- Independent-account system (email / username / password) with forced Telegram profile completion
- Central admin panel: accounts, tiers, limits, ban/suspend, impersonation, grants, announcements, audit
- Wallet + append-only ledger, deposit requests with receipt upload and admin approval
- Plans, orders, subscriptions with expiry management
- Service catalog + addons with delivery workflow
- Ticketing with attachments, internal notes, unread badges
- Persian RTL UI (dark/night themes, Vazirmatn font), responsive layout, animated password-strength meter

### Telegram bot
- Standalone process with HMAC-authenticated backend API and outbox queue
- Customer flow: wallet, deposits, subscriptions, tickets, notifications
- Admin flow: deposit approval, service delivery, ticket answering, admin management
- Polling and webhook run modes

### Security
- AES-GCM encryption of server credentials with a per-installation master key (0600)
- CSRF protection on all mutating API calls; session rotation on login; secure cookies in production
- HMAC signature + replay protection on the bot API
- Environment validation with sensitive-value masking (`python -m env_config`)

### Public-repository preparation (this release)
- Sanitized all example IPs/domains/tokens to documentation values
- Restructured docs: English core docs + `docs/fa/` Persian guides, version reports archived
- Added `.env.example` coverage for all consumed variables, professional `.gitignore`, GitHub Actions CI, issue/PR templates

## Historical versions

Versions before 4.0 were developed privately; their detailed release notes (in Persian) are preserved in the project archive and are not part of this public repository.
