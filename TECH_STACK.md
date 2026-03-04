# CLAUDE WAR — TECH STACK

## Core AI
| Componente | Modelo | Uso |
|---|---|---|
| War Room Commander | claude-opus-4-6 | Orquestación, síntesis, decisiones críticas |
| Brigade Leaders | claude-sonnet-4-6 | Análisis complejo por frente |
| Scout Agents | claude-haiku-4-5-20251001 | Data gathering, clasificación rápida, alerts |

**SDK**: `@anthropic-ai/sdk` (Node.js) o `anthropic` (Python)

## Backend
```
Python 3.12+
├── anthropic (Claude API)
├── fastapi (API REST)
├── asyncio (concurrent agents)
├── aiohttp (async HTTP requests)
├── playwright (web scraping)
├── pandas + numpy (data analysis)
├── scikit-learn (modelos estadísticos)
└── redis (message bus entre agentes)
```

## Bases de Datos
| DB | Uso |
|---|---|
| PostgreSQL | Historial de eventos, predicciones, track record |
| ChromaDB | Vector store para memoria semántica |
| Redis | Message bus real-time entre agentes |
| TimescaleDB | Time-series data (precios, alertas) |

## Data Feeds (OSINT & Mercados)
```
Mercados Financieros:
├── Yahoo Finance API (gratis)
├── Alpha Vantage (free tier)
├── Polygon.io (stocks real-time)
└── CoinGecko (crypto)

OSINT / Inteligencia:
├── ACLED API (conflict data)
├── NewsAPI (noticias globales)
├── Twitter/X API (social signals)
├── RSS feeds (Reuters, AP, BBC, Al Jazeera)
└── FlightAware / ADS-B Exchange (tracking aviones)

Prediction Markets:
├── Polymarket API (GraphQL)
└── Kalshi API (REST)
```

## Frontend — War Room Dashboard
```
Next.js 15 (React)
├── TailwindCSS (styling)
├── shadcn/ui (components)
├── Recharts (gráficos financieros)
├── Leaflet (mapas de conflicto)
├── Socket.io (real-time updates)
└── Vercel / Docker deploy
```

## Infraestructura
```
Docker Compose
├── war-room-commander (orchestrator)
├── intel-corps (5 scout agents)
├── finance-brigade (5 finance agents)
├── prediction-squad (5 betting agents)
├── guerrilla-unit (4 business agents)
├── survival-ops (5 survival agents)
├── postgres (persistent data)
├── redis (message bus)
└── chromadb (vector memory)
```

## Estructura de Directorios
```
CLAUDE WAR/
├── ARCHITECTURE.md
├── TECH_STACK.md
├── ROADMAP.md
├── docker-compose.yml
├── src/
│   ├── commander/
│   │   └── war_room_commander.py
│   ├── agents/
│   │   ├── intel/
│   │   │   ├── osint_scout.py
│   │   │   ├── signal_monitor.py
│   │   │   ├── news_correlator.py
│   │   │   ├── disinfo_detector.py
│   │   │   └── nuclear_watch.py
│   │   ├── finance/
│   │   │   ├── war_economy_analyst.py
│   │   │   ├── defense_stock_tracker.py
│   │   │   ├── commodity_monitor.py
│   │   │   ├── crisis_portfolio_manager.py
│   │   │   └── macro_intel.py
│   │   ├── prediction/
│   │   │   ├── polymarket_scout.py
│   │   │   ├── kalshi_trader.py
│   │   │   ├── sports_model.py
│   │   │   ├── kelly_commander.py
│   │   │   └── insider_signal.py
│   │   ├── guerrilla/
│   │   │   ├── crisis_opportunity.py
│   │   │   ├── trend_hunter.py
│   │   │   ├── competitor_intel.py
│   │   │   └── viral_operator.py
│   │   └── survival/
│   │       ├── supply_chain_monitor.py
│   │       ├── infrastructure_risk.py
│   │       ├── currency_survival.py
│   │       ├── digital_security.py
│   │       └── contingency_planner.py
│   ├── core/
│   │   ├── message_bus.py
│   │   ├── memory.py
│   │   ├── base_agent.py
│   │   └── schemas.py
│   └── dashboard/
│       └── (Next.js app)
├── config/
│   ├── agents.yaml
│   └── scenarios.yaml
└── tests/
```

## Variables de Entorno Necesarias
```bash
ANTHROPIC_API_KEY=sk-ant-...
POLYMARKET_API_KEY=...
KALSHI_API_KEY=...
ALPHA_VANTAGE_KEY=...
NEWS_API_KEY=...
TWITTER_BEARER_TOKEN=...
ACLED_API_KEY=...
POSTGRES_URL=postgresql://...
REDIS_URL=redis://...
```
