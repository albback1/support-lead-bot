# Support Lead Bot

[Русская версия](README.md)

## Overview

Support Lead Bot is a Telegram bot for product discovery, lead capture and customer support. This repository is an anonymized portfolio edition of a solution previously used in production, as reported by its owner. It preserves the original modular bot architecture and core workflows while replacing organization-specific content and identifiers with synthetic data.

The default mode runs an offline demonstration through the real aiogram dispatcher. No Telegram account, bot token, PostgreSQL server or corporate infrastructure is required. The bot's conversation UI remains in Russian; this documentation is in English.

## Business Problem

Catalog inquiries and requests for human assistance need a clear entry point and a predictable handoff. The bot combines a navigable catalog with contact collection and a support conversation. Separate Telegram groups receive sales leads and support questions, allowing an operator to answer a visitor through the bot.

For a Project Manager / Technical Project Manager portfolio, the repository makes the workflow boundaries, integration dependencies, privacy decisions and release verification visible. It does not claim measured business impact, traffic volumes, delivery timelines or individual contributions that cannot be established from the source archive.

## Key Features

- Catalog navigation with nine empty demonstration cards and generic categories.
- Lead capture through a visitor's own shared phone contact or Telegram identity.
- Support chat with a finite state machine, a stop action and an operator reply flow.
- Separate destination groups for leads and support in Telegram mode.
- Administrator commands for seven-day bans and unbanning.
- Flood controls: three messages within one second or five within three seconds; a five-minute temporary block and a one-day ban after three warnings.
- A 30-second cooldown for repeated `/support` requests.
- Database-backed visitor records, warning counts and bans.
- A network-free demo using a mock Telegram session and SQLite.

The inherited FAQ handlers remain unfinished placeholders and are hidden from the main menu. There is no CRM integration, broadcasting implementation, web dashboard, AI assistant or attachment intake in the support form. Operator replies may contain media supported by Telegram's `copyMessage` method.

## Tech Stack

| Area | Implementation |
| --- | --- |
| Runtime | Python 3.12, asyncio |
| Telegram framework | aiogram 3 (3.34.0 in this edition) |
| Persistence | SQLAlchemy 2 async ORM (2.0.58) |
| Database drivers | asyncpg 0.32.0; aiosqlite 0.22.1 for local demo |
| Configuration | pydantic-settings 2.16.4, Pydantic 2, python-dotenv |
| Packaging | pip and pinned runtime requirements |
| Containers | Docker, Docker Compose; PostgreSQL 15 |
| Tests | Python unittest, in-memory SQLite, mock Telegram transport |

The supplied application used aiogram 3.16.0, SQLAlchemy 2.0.45, asyncpg and PostgreSQL, with a Python 3.11 Docker image. SQLite and the offline transport were added for this public edition. Alembic appeared in the supplied dependency list, but there were no migration files or migration calls; it is not part of the current application. The dependency named `asyncio` was removed because asyncio is part of Python's standard library.

## Architecture

```mermaid
flowchart LR
    Visitor[Telegram visitor] --> Dispatcher[aiogram dispatcher]
    Offline[Synthetic offline updates] --> Dispatcher
    Dispatcher --> Guard[Anti-spam middleware]
    Guard --> Handlers[Feature routers and support FSM]
    Handlers --> Content[Texts and keyboards]
    Handlers --> ORM[SQLAlchemy async sessions]
    Guard --> ORM
    ORM --> Database[(SQLite or PostgreSQL)]
    Handlers --> Transport[Telegram API or mock session]
    Transport --> Leads[Lead group]
    Transport --> Support[Support group]
    Support --> Reply[Operator replies to bot message]
    Reply --> Handlers
    Transport --> Visitor
```

Feature handlers, keyboards, text content, state definitions and persistence stay in separate modules. The support FSM and rate-limit windows live in memory. A support question carries a final-line routing marker with the visitor's Telegram ID. Only replies to this bot's own messages in the configured support group are relayed to visitors. Group membership is the operator authorization boundary.

There is no external corporate API in the supplied code. The organization-specific dependencies were content URLs, Telegram media identifiers and the deployment environment. External website destinations are removed; offline mode mocks Telegram API requests. PostgreSQL remains available for a live deployment.

## Project Structure

```text
support-lead-bot/
├── README.md                   # Russian documentation
├── README_ENG.md               # English documentation
├── main.py                     # Startup and dispatcher assembly
├── config.py                   # Validated environment settings
├── app/
│   ├── demo.py                 # Mock API session and scripted conversation
│   ├── handlers/               # Start, catalog, leads, support, admin, FAQ
│   ├── keyboards/              # Inline and reply keyboards
│   ├── database/               # Async engine, ORM models and queries
│   ├── utils/                  # Anti-spam logic and middleware
│   ├── states.py               # Support FSM state
│   ├── texts.py                # Synthetic product and conversation content
│   └── media_config.py         # Empty optional media slots
├── tests/test_bot.py            # Workflow and security regression tests
├── docs/RELEASE_NOTES.md        # Changes, verification and limits
├── requirements.txt
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
└── docker-compose.yml
```

## Getting Started

### Offline demo

Install Python 3.12, then run from the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python main.py
```

On Windows, activate with `.venv\Scripts\activate`.

The finite demo executes onboarding, catalog navigation, Telegram and phone lead capture, a support question and an operator reply, then exits. API calls are recorded in memory and synthetic visitor records are stored in `demo.db`. It is a scripted demonstration, not an interactive Telegram simulator. Run it again to repeat the scenario; delete `demo.db` to reset its data.

Expected output:

```text
Offline demo completed: 22 mock API calls; support=1, leads=2.
Covered: onboarding, catalog, Telegram/phone leads, support question and operator reply.
No network requests were sent. Synthetic visitor records are stored in the configured database.
```

Alternatively, with Docker and Compose installed:

```bash
docker compose run --rm demo
```

This container uses a disposable SQLite database in `/tmp`. The dependency installation and image build need internet access; the demo itself makes no network requests.

### Telegram mode

Create your own Telegram bot and two private groups. Add the bot to both groups with permissions to send messages. To receive ordinary operator replies, configure its group privacy settings or administrator permissions appropriately. Obtain your own user ID and the two group IDs.

In `.env`, set `MODE=telegram`, a real `BOT_TOKEN`, a positive `ADMIN_ID`, and your own negative `GROUP_ID_CHAT` and `GROUP_ID_LEAD`. Keep `DB_BACKEND=sqlite` for a simple local Telegram trial, then run `python main.py`. Live mode requires internet access to Telegram; it does not require access to the original organization.

For the PostgreSQL Compose deployment, also set a strong `DB_PASS` and run:

```bash
docker compose --profile telegram up --build postgres bot
```

Compose sets the bot's database backend to PostgreSQL and its database host to `postgres`. PostgreSQL is available only inside the Compose network; no database port is published to the host. Database tables are created at startup with `create_all`; there is no migration system.

## Configuration

Copy `.env.example` to `.env`. Environment variables override the file. Never commit `.env`.

| Variable | Default | Purpose |
| --- | --- | --- |
| `MODE` | `demo` | `demo` or `telegram` |
| `BOT_TOKEN` | empty | Required only in Telegram mode |
| `ADMIN_ID` | `0` | Administrator's user ID; positive in Telegram mode |
| `GROUP_ID_CHAT` | empty | Your support group; required for Telegram mode |
| `GROUP_ID_LEAD` | empty | Your lead group; required for Telegram mode |
| `DB_BACKEND` | `sqlite` | `sqlite` or `postgres` |
| `SQLITE_PATH` | `demo.db` | Local database path; `:memory:` is also supported |
| `DB_HOST` | `localhost` | PostgreSQL host; Compose overrides it |
| `DB_PORT` | `5432` | PostgreSQL port |
| `DB_USER` | `demo` | PostgreSQL user |
| `DB_PASS` | empty | Required for PostgreSQL |
| `DB_NAME` | `support_lead_bot` | PostgreSQL database |

The application rejects Telegram mode without credentials and replacement group IDs. Database URLs use SQLAlchemy's URL builder to handle special characters in passwords. The support input limit is 3,500 characters to leave room for routing metadata within Telegram's message limit.

## Usage Examples

- Send `/start`, read the demo data notice and select **Продолжить демо** to open the menu.
- Use `/catalog`, choose a generic category and open a demonstration card. Information buttons display a local notice.
- Use `/contact` to request a callback or Telegram follow-up. Only a visitor's own shared contact is accepted.
- Use `/support`, select **Продолжить**, type a question and end with `/stop` or **Завершить чат**. `/menu` also exits the support state.
- In the configured support group, reply to the bot's forwarded question. The bot copies the reply to the visitor without forwarding the operator's identity.
- As the configured administrator, use `/admin`, `/ban 404 demo-reason` or `/unban 404`. `404` is a synthetic example; replace it with the intended visitor's ID.

Run the regression suite:

```bash
python -m unittest discover -s tests -v
python -m pip check
```

Tests use an in-memory database and the offline transport. They do not contact Telegram or PostgreSQL. Test configuration overrides the environment in the test process.

## Production Background

According to the project owner, the original solution was used in production. The provided source implements a catalog, lead collection, support routing and moderation for a business. This public edition keeps those workflow boundaries and the handler/keyboard/database organization.

The source archive alone cannot establish production uptime, user counts, conversion rates, commercial results or the author's precise role. No such metrics or claims are asserted here. This repository starts with a new, independent Git history and is intended as a portfolio project.

The public edition changes operational behavior in a few places: it defaults to a finite offline demo; uses fictional catalog content; limits support input to 3,500 characters; verifies reply provenance and contact ownership; escapes user content in HTML; fixes flood and ban checks; and removes an unreliable inactivity timer. Support ends explicitly through stop/menu actions. See [release notes](docs/RELEASE_NOTES.md) for validation and remaining limits.

## Privacy & Anonymization

Organization names, commercial links, product names, prices, specifications and Telegram media file IDs have been removed or replaced. The archive contained no `.env`, database dump or Git history. No literal bot token or production group/admin ID was found in its configuration. Deployment group IDs and credentials are empty. The offline transport uses small in-process fixture keys, synthetic visitors and a constructor value generated at runtime for the mock Bot. No literal bot token is stored.

In Telegram mode the database stores Telegram ID, username, full name, message counters, last activity, warning counts and bans. Phone numbers are sent to the lead group; support text and a routing ID are sent to the support group. These payloads are not stored in application database columns. Telegram itself retains messages according to its service behavior. Local demo data is synthetic. Application diagnostics do not intentionally log message text, phone numbers, credentials or visitor IDs.

The onboarding notice describes demo data handling; the **Продолжить демо** action is not a legal consent or compliance system. Configure your own privacy notice, access controls, retention and deletion procedures before using the project with real visitors. There is no automatic data-retention or deletion workflow. Deleting the local SQLite file resets local stored records; PostgreSQL and Telegram group data require separate management.

This edition was reviewed for source-specific identifiers and common credential patterns, and its pinned dependencies were checked against public vulnerability advisories. These checks cannot guarantee the absence of every secret or vulnerability.
