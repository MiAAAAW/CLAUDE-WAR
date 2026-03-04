# CLAUDE WAR: ONE IA ARMY — Quick Start

## Prerequisites
- Python 3.11+
- Docker & Docker Compose
- Anthropic API key

## 1. Configure environment

```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

## 2. Start infrastructure

```bash
docker-compose up -d
# Starts: Redis, PostgreSQL, ChromaDB
```

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

## 4. Launch the army

```bash
python main.py
```

## Commands

Once running, type in the console:

| Command | Action |
|---|---|
| `briefing` | Show latest strategic briefing |
| `army` | Show active agents |
| `ask <question>` | Send direct query to Commander |
| `help` | Show commands |
| `quit` | Shutdown |

## Architecture

```
main.py
├── WarRoomCommander (Opus 4.6) — strategic brain
├── AuditorAgent (Sonnet 4.6)  — cross-iteration learning
├── WarResourcesAgent (Sonnet) — army management
├── ContextEngine              — world monitoring
└── Initial Scouts:
    ├── FinancialScout         — markets, VIX, gold
    ├── OsintScout             — military/geopolitical
    └── PredictionScout        — Polymarket signals
```

## Agent Tiers

- **Commander** (Opus 4.6): Strategic synthesis, briefings, consciousness loop
- **Brigade/RH** (Sonnet 4.6): Domain specialists, coordination
- **Scouts** (Haiku 4.5): Fast data collection, parallel execution

## Adding API Keys (optional but recommended)

Add to `.env`:
- `NEWS_API_KEY` — NewsAPI for news headlines
- `ACLED_API_KEY` + `ACLED_EMAIL` — Conflict data (ACLED)
- `POLYGON_API_KEY` — Financial data

Without API keys, the system uses free RSS feeds and Yahoo Finance.
