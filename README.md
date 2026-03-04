# CLAUDE WAR: ONE IA ARMY

> A multi-agent AI system for real-time strategic intelligence. One army of Claude models — each specialized, all connected — synthesizing the global conflict landscape 24/7.

---

## What Is This

CLAUDE WAR is an autonomous multi-agent system built on the Anthropic API. It deploys a hierarchy of Claude models that continuously monitor world events, financial markets, prediction markets, and open-source intelligence — then synthesizes everything into strategic briefings.

The system thinks in real time. When the world changes, the army adapts.

**Not a dashboard. Not a news aggregator. An AI army that reasons about conflict.**

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│           WAR ROOM COMMANDER (Opus 4.6)             │
│     Strategic synthesis · Lattice · Briefings       │
└────────────┬───────────────────────┬────────────────┘
             │                       │
    ┌────────▼────────┐   ┌─────────▼────────┐
    │  AUDITOR AGENT  │   │ WAR RESOURCES RH │
    │  (Sonnet 4.6)   │   │  (Sonnet 4.6)    │
    │ Cross-iteration │   │ Spawn · Retire   │
    │ learning loop   │   │ Army management  │
    └─────────────────┘   └────────┬─────────┘
                                   │ spawns
        ┌──────────────────────────┼──────────────────────────┐
        │                          │                           │
┌───────▼────────┐   ┌─────────────▼──────────┐   ┌──────────▼──────────┐
│  SCOUTS LAYER  │   │   ANALYSTS LAYER        │   │  SPECIALISTS LAYER  │
│  (Haiku 4.5)   │   │   (Sonnet 4.6)          │   │  (Opus/Sonnet 4.6)  │
│                │   │                         │   │                     │
│ WorldMonitor   │   │ Nuclear · Cyber          │   │ ExtremeOptions      │
│ Financial      │   │ CognitiveWarfare         │   │ FuturesCommand      │
│ OSINT          │   │ EconomicWarfare          │   │ GhostkillDivision   │
│ Prediction     │   │ Autonomous · Energy      │   │                     │
└────────────────┘   │ SupplyChain · Bio        │   └─────────────────────┘
                     │ Spatial · Quantum        │
                     └─────────────────────────┘
```

### Agent Tiers

| Tier | Model | Role | Always On |
|---|---|---|---|
| Commander | claude-opus-4-6 | Strategic synthesis, briefings | Yes |
| Auditor | claude-sonnet-4-6 | Error tracking, blind spot detection | Yes |
| RH (Resources) | claude-sonnet-4-6 | Army spawn/retire management | Yes |
| Scouts | claude-haiku-4-5 | Fast real-time data collection | Yes (4 core scouts) |
| Analysts | claude-sonnet-4-6 | Deep domain reasoning | Spawned on demand |
| Specialists | claude-opus-4-6 | Extreme scenarios, futures, counter-AI | Spawned on demand |

---

## Intelligence Sources

The army pulls from these live sources:

| Layer | Sources |
|---|---|
| **Conflict Events** | worldmonitor.app · ACLED · GDELT · UCDP |
| **News** | 170+ RSS feeds (Reuters, AP, BBC, Al Jazeera, RFE/RL, and more) |
| **OSINT** | 26 Telegram channels via worldmonitor.app |
| **Financial** | Yahoo Finance: VIX, Gold, Oil, S&P, DXY, BTC + 8 defense stocks |
| **Prediction Markets** | Polymarket · Kalshi · Metaculus |
| **Military** | ADS-B flight tracking · AIS vessel tracking |
| **Nuclear** | IAEA feeds · radiation alert networks |
| **Alerts** | OREF (Israeli rocket alerts, real-time) |
| **Live Cameras** | Tehran · Tel Aviv · Jerusalem · Kyiv · Beirut (via worldmonitor.app) |

---

## Key Features

### Strategic Briefings
The Commander synthesizes all incoming intelligence into structured briefings every 5 minutes — or immediately when RED/BLACK events are detected. Each briefing includes executive summary, top threats with probabilities, strategic options, and escalation recommendations.

### Consciousness Loop
When the Commander has been idle, it generates its own questions — "What is the current readiness level of the USS Gerald Ford?" — and dispatches them to RH for scout deployment. The army asks itself what it doesn't know.

### Cross-Iteration Learning
The Auditor tracks every prediction made by every agent. When the horizon passes, it resolves the outcome, classifies the error type (7 categories), and delivers a targeted correction to the agent that made it. The army gets smarter every cycle.

### Dynamic Army Composition
RH continuously audits the army: domain coverage, idle agents, capability gaps, overloaded queues. When the world changes, the army changes. A new conflict zone triggers a regional WorldMonitorScout. A nuclear anomaly spawns a NuclearAnalyst. Escalation to BLACK activates the ExtremeOptionsBureau.

### Adversary Framing Analysis
OsintScout tracks Russian (TASS), Iranian (PressTV), and Chinese (Global Times/Xinhua) state media to detect pre-operational narrative patterns — the propaganda built before military action.

### Prediction Market Intelligence
PredictionScout monitors Polymarket ($529M+ in active war contracts as of March 2026) for probability shifts. A 20%+ shift in a geopolitical contract within an hour is an emergency signal routed directly to the Commander.

### CII Severity Mapping
worldmonitor.app's Country Instability Index (CII) — a composite of news activity, conflict data, geo-convergence, and military signals — maps directly to the army's internal severity scale (WHITE → YELLOW → ORANGE → RED → BLACK).

---

## Strategic Lattice

The Commander maintains a living nested plan structure — plans within plans within plans:

```
Master Plan
├── Theater A: Middle East
│   ├── Iran Escalation Scenarios
│   │   ├── A1a: Economic war track
│   │   ├── A1b: Proxy activation track
│   │   └── A1c: Direct confrontation track
│   └── Israel-Lebanon Arc
├── Theater B: Ukraine-Russia
│   └── NATO Article 5 contingency
└── Theater C: Taiwan Strait
    └── Economic decoupling scenarios
```

Each node has: probability, horizon, trigger conditions, required capabilities.

---

## Extreme Options Bureau

A dedicated Opus 4.6 agent that analyzes the complete option space for any scenario — including options that would normally be filtered before analysis.

**Analysis ≠ Endorsement.**

Five option categories (A through E), six metrics per option: probability of success, collateral cost, reversibility, execution timeline, escalation risk, and whether the adversary could use the same option against us.

The human decides. The bureau informs.

---

## Tech Stack

```
AI            Anthropic API — Opus 4.6 · Sonnet 4.6 · Haiku 4.5
              Adaptive thinking (all agents)
              Streaming for long-form synthesis

Message Bus   Redis pub/sub — inter-agent communication
              Each agent has a personal channel + broadcast channel
              Army management channel for RH

Memory        ChromaDB — vector/semantic memory (cross-agent search)
              PostgreSQL — episodic memory (predictions, audit records, briefings)
              In-memory deque — short-term context per agent

Infrastructure Docker Compose — Redis · PostgreSQL · ChromaDB
              Python 3.11+ · asyncio throughout
              structlog · rich console

APIs          worldmonitor.app (primary intel feed)
              Yahoo Finance / Polygon.io (financial)
              ACLED (conflict events)
              NewsAPI / RSS (news)
              Polymarket / Kalshi (prediction markets)
```

---

## Repository Structure

```
CLAUDE WAR/
│
├── README.md                    ← you are here
├── QUICKSTART.md                ← get running in 5 minutes
│
├── docs/
│   ├── ARCHITECTURE.md          ← full system blueprint
│   ├── TECH_STACK.md            ← technical stack detail
│   ├── ROADMAP.md               ← 12-week implementation plan
│   ├── WAR_DOMAINS_2030.md      ← 12 domains of modern/future warfare
│   ├── AGENT_ARCHITECTURE.md   ← base agent class + infrastructure
│   ├── AGENT_FLOW.md           ← message flow diagrams
│   ├── NESTED_STRATEGY_ENGINE.md ← Strategic Lattice in depth
│   ├── FUTURES_COMMAND.md      ← long-range horizon reasoning
│   ├── COUNTER_AI_OPS.md       ← adversary AI detection (Ghostkill)
│   └── EXTREME_OPTIONS_BUREAU.md ← think the unthinkable
│
├── agents/
│   ├── WAR_ROOM_COMMANDER.md   ← Commander spec
│   ├── AUDITOR_AGENT.md        ← Auditor spec
│   ├── WAR_RESOURCES_AGENT.md  ← RH spec
│   ├── scouts/
│   │   ├── WORLDMONITOR_SCOUT.md  ← worldmonitor.app integration
│   │   ├── FINANCIAL_SCOUT.md     ← markets + war economy score
│   │   ├── OSINT_SCOUT.md         ← news + conflict data + narrative
│   │   └── PREDICTION_SCOUT.md    ← Polymarket + Kelly sizing
│   └── analysts/
│       └── DOMAIN_ANALYSTS.md     ← 10 specialist analysts (on-demand)
│
├── src/
│   ├── core/
│   │   ├── schemas.py           ← all shared types
│   │   ├── base_agent.py        ← abstract base class
│   │   ├── message_bus.py       ← Redis pub/sub
│   │   ├── memory.py            ← vector + episodic + short-term
│   │   ├── agent_registry.py   ← Redis-backed agent registry
│   │   └── context_engine.py   ← world state monitoring
│   ├── commander/
│   │   └── war_room_commander.py
│   ├── auditor/
│   │   └── auditor_agent.py
│   ├── rh/
│   │   └── war_resources_agent.py
│   ├── scouts/
│   │   ├── financial_scout.py
│   │   ├── osint_scout.py
│   │   └── prediction_scout.py
│   ├── analysts/
│   │   └── generic_analyst.py
│   └── specialists/
│       └── extreme_options_agent.py
│
├── sql/
│   └── init.sql                 ← PostgreSQL schema
├── docker-compose.yml
├── requirements.txt
└── main.py                      ← entry point
```

---

## Quick Start

**Prerequisites:** Python 3.11+ · Docker · Anthropic API key

```bash
# 1. Clone and configure
git clone https://github.com/your-username/claude-war
cd claude-war
cp .env.example .env
# Edit .env → add ANTHROPIC_API_KEY

# 2. Start infrastructure
docker-compose up -d
# Starts: Redis · PostgreSQL · ChromaDB

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch
python main.py
```

**CLI commands once running:**
```
WAR ROOM > briefing    — Latest strategic briefing
WAR ROOM > army        — Active agent status
WAR ROOM > ask <query> — Direct query to Commander
WAR ROOM > quit        — Shutdown
```

**Optional API keys** (add to `.env` for enhanced coverage):
```
NEWS_API_KEY      — NewsAPI headlines
ACLED_API_KEY     — Conflict event data
ACLED_EMAIL       — Required with ACLED key
POLYGON_API_KEY   — Higher-frequency financial data
KALSHI_API_KEY    — Kalshi prediction markets
```

Without optional keys: system uses free RSS feeds, Yahoo Finance, and public Polymarket API.

---

## Design Principles

**Scouts collect. Analysts reason. Commander synthesizes.**
Each tier has one job. No agent does another's job.

**Analysis ≠ Endorsement.**
The Extreme Options Bureau analyzes options that would never be recommended — because what you can't imagine the enemy doing is exactly what they'll do.

**The army learns across iterations.**
The Auditor closes the feedback loop that most multi-agent systems lack. Every wrong prediction becomes a correction. Every blind spot becomes a new scout deployment.

**The army questions itself.**
When the Commander is idle, it generates its own questions. The system actively hunts for what it doesn't know.

**The human decides. The army informs.**
No action is taken by the system. All strategic options require human decision. The army's job is to make sure no option, no threat, no signal goes unnoticed.

---

## Current Status

**Architecture:** Complete — full 24-agent army designed across 6 documentation layers

**Implementation:** Core infrastructure built (Python)
- ✅ Base agent class (async, adaptive thinking, spawn/retire)
- ✅ Redis message bus (pub/sub, registry)
- ✅ Memory layer (ChromaDB + PostgreSQL + short-term)
- ✅ Commander, Auditor, RH agents
- ✅ Financial, OSINT, Prediction scouts
- ✅ Extreme Options specialist
- ⬜ WorldMonitor Scout (Python — .md spec complete)
- ⬜ Domain Analysts (Python — .md specs complete)
- ⬜ Dashboard (Next.js — planned)

**Data sources active:**
- ✅ Yahoo Finance (no key needed)
- ✅ RSS feeds (no key needed)
- ✅ Polymarket public API (no key needed)
- ⬜ worldmonitor.app integration (in progress)
- ⬜ ACLED (requires free API key)

---

## Roadmap

| Phase | Description | Status |
|---|---|---|
| 0 | Core infrastructure (bus, memory, registry) | ✅ Done |
| 1 | Commander + Auditor + RH | ✅ Done |
| 2 | Core scouts (Financial, OSINT, Prediction) | ✅ Done |
| 3 | worldmonitor.app integration (WorldMonitorScout) | 🔄 In progress |
| 4 | Domain Analysts (10 specialists) | 📋 Designed |
| 5 | Extreme Options + Ghostkill + Futures | 📋 Designed |
| 6 | Next.js dashboard + API server | 📋 Planned |

---

## Warning

This system is designed for **strategic awareness and analysis**. It does not:
- Execute trades or financial positions
- Take any action in the real world
- Make decisions on behalf of the user
- Access non-public information

All intelligence produced is based on open-source data and AI reasoning. It should be treated as one analytical perspective among many, not as ground truth.

---

## License

MIT

---

*Built with the Anthropic API — Claude Opus 4.6 · Sonnet 4.6 · Haiku 4.5*
