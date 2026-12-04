# Portfolio edition release notes

## Changes

- Renamed the project and container configuration to Support Lead Bot.
- Preserved modular aiogram feature routers, keyboards, support FSM, ORM entities and async persistence.
- Replaced nine catalog entries with generic demonstration entries A1–C3; removed commercial specifications and prices.
- Removed all external website destinations; removed nine Telegram photo file IDs and retained optional text-only media slots.
- Added a finite offline scenario using actual handlers, a mock Telegram session and local SQLite. PostgreSQL and real Telegram polling remain available.
- Added `.env.example`, focused ignore rules and validated live-mode configuration.
- Converted the UTF-16 dependency file to UTF-8; removed unused Alembic and third-party asyncio packages; refreshed and pinned runtime dependencies.
- Fixed ban-query datetime shadowing, database failure behavior, early three-message flood detection, expired temporary-block cleanup and stale cooldown entries.
- Restricted private workflows to private chats. Restricted operator replies to the configured support group and this bot's messages, with a validated final-line recipient marker.
- Escaped support text in HTML, capped input size and rejected contacts belonging to another Telegram user.
- Removed raw message/exception diagnostics and unused support payload storage in the FSM.
- Removed the unreliable per-message inactivity task: it never updated activity, could close a newer chat and referenced a missing keyboard. Explicit stop/menu actions remain.
- Added Russian and English READMEs and focused regression tests. FAQ remains hidden and unfinished; no production metrics or unimplemented features are claimed.

## Verification

Verified on macOS ARM64 with Python 3.12:

- All 27 unittest regressions passed, using the real dispatcher, mock transport and in-memory SQLite.
- Scripted demo completed with 22 mock API calls, one support question and two leads.
- Dependency installation from the pinned runtime file and `pip check` were verified.
- Dependency advisory and final source leak checks are recorded in the separate publication review supplied to the owner.

Live Telegram delivery, PostgreSQL runtime behavior and Docker builds were not exercised in this environment. No bot credentials or PostgreSQL/Docker runtime were available. Mock tests do not establish production readiness.

## Remaining limits

- FSM state and flood windows are process-local and reset on restart. Run one bot process; there is no shared state or horizontal scaling setup.
- SQLAlchemy `create_all` creates tables but does not migrate existing schemas.
- Support replies trust members of the configured support group; keep group membership restricted. There is no persistent ticket-to-operator assignment model.
- FAQ remains a prototype. Website destinations are removed and catalog cards do not include photos.
- No broadcast implementation, inactivity timeout, attachment intake, CRM integration or automatic retention/deletion workflow is included.
- Delivery retries, concurrent visitor upserts and service monitoring remain simple; this edition is a portfolio demonstration.

## Documentation and privacy revision

The default README is now Russian; README_ENG.md retains the English version. Deployment group IDs are empty, literal mock credentials and website URLs are removed, and catalog labels use generic categories. Only synthetic runtime/test fixtures remain.
