# CLAUDE WAR — ARQUITECTURA MAESTRA
> Sistema Multi-Agente de Inteligencia Estratégica Total
> Versión: 1.0 | Fecha: Marzo 2026
> Estado del mundo: US-Iran activo, Ukraine ongoing, Taiwan en tensión

---

## CONTEXTO GEOPOLÍTICO ACTUAL (Por qué esto importa AHORA)

| Conflicto | Status | Impacto |
|---|---|---|
| US-Iran | **ACTIVO** — strikes confirmados esta semana | Petróleo, mercados, Polymarket $529M |
| Russia-Ukraine | **ACTIVO** — 4to año | Energía Europa, defensa NATO |
| China-Taiwan | **CRÍTICO** — tensión alta | Semiconductores, supply chains |
| Israel-Gaza | **ACTIVO** | Middle East regional escalation risk |
| Global nuclear | **ELEVATED** — Burevestnik nuclear missile testing | Escalation riesgo sistémico |

---

## VISIÓN DEL SISTEMA

CLAUDE WAR es un **sistema de inteligencia de guerra autónomo** compuesto por agentes especializados
que operan en 5 frentes simultáneos, coordinados por un War Room Commander central.

**No es**: un sistema ofensivo / arma
**Es**: inteligencia estratégica civil para supervivencia, preparación y ventaja financiera en tiempos de conflicto

---

## JERARQUÍA DE COMANDO

```
╔══════════════════════════════════════════════════════════════╗
║                   WAR ROOM COMMANDER                         ║
║              (Claude Opus 4.6 — Cerebro Central)             ║
║  Orquesta, prioriza, sintetiza, decide y asigna recursos     ║
╚══════════════════┬───────────────────────────────────────────╝
                   │
    ┌──────────────┼──────────────┬──────────────┬─────────────┐
    │              │              │              │             │
    ▼              ▼              ▼              ▼             ▼
┌────────┐   ┌──────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐
│ INTEL  │   │ FINANCE  │   │PREDICTION│   │GUERRILLA│   │SURVIVAL │
│ CORPS  │   │ BRIGADE  │   │  SQUAD  │   │  UNIT   │   │  OPS    │
└───┬────┘   └────┬─────┘   └────┬────┘   └────┬────┘   └────┬────┘
    │             │              │              │              │
  [Sub-         [Sub-         [Sub-          [Sub-          [Sub-
  Agents]       Agents]       Agents]        Agents]        Agents]
  Haiku 4.5    Haiku 4.5     Haiku 4.5      Haiku 4.5     Haiku 4.5
```

---

## FRENTE 1: INTEL CORPS — Inteligencia Total

### Misión
Monitoreo 24/7 de todas las fuentes de información relevantes para detección temprana de amenazas,
oportunidades y cambios en el campo de batalla.

### Sub-Agentes

#### 1.1 OSINT_SCOUT
- **Función**: Rastrea fuentes abiertas militares y geopolíticas
- **Data Sources**:
  - LiveUAMap (conflictos en tiempo real)
  - ADS-B Exchange (rastreo de aviones militares)
  - MarineTraffic (movimiento de barcos de guerra)
  - Sentinel-2 satelite imagery (cambios en bases militares)
  - Global Conflict Tracker (CFR)
  - ACLED (Armed Conflict Location & Event Data)
- **Output**: Alert feed con severidad 1-5

#### 1.2 SIGNAL_MONITOR
- **Función**: Monitoreo de señales de inteligencia en redes sociales
- **Data Sources**:
  - Twitter/X API (tweets militares, hashtags de conflicto)
  - Telegram channels (canales de guerra, ejércitos, periodistas de guerra)
  - Reddit (r/worldnews, r/geopolitics, r/ukraine, r/iran)
  - Bellingcat feeds
- **Output**: Sentiment score + breaking alerts

#### 1.3 NEWS_CORRELATOR
- **Función**: Correlaciona eventos de noticias con movimientos de mercado
- **Data Sources**:
  - Reuters, AP, BBC feeds
  - Al Jazeera (Middle East focus)
  - TASS, RT (Russian perspective)
  - Haaretz (Israeli perspective)
- **Output**: Event → Market Impact predictions

#### 1.4 DISINFO_DETECTOR
- **Función**: Detecta propaganda y desinformación antes de que impacte
- **Technique**: Cross-references múltiples fuentes, detecta narrativas coordinadas
- **Output**: Credibility score por narrativa

#### 1.5 NUCLEAR_WATCH
- **Función**: Monitoreo específico de escalation nuclear
- **Data Sources**:
  - Nuclear Threat Initiative (NTI)
  - Federation of American Scientists
  - STRATCOM public statements
  - DEFCON level tracking
- **Output**: Escalation risk score (1-10)

---

## FRENTE 2: FINANCE BRIGADE — Guerra Financiera

### Misión
Maximizar supervivencia financiera y crecimiento en economía de guerra.
El capital es el combustible de toda operación.

### Sub-Agentes

#### 2.1 WAR_ECONOMY_ANALYST
- **Función**: Analiza cómo los conflictos afectan mercados
- **Activos monitoreados**:
  - **Gold**: Safe haven #1 (actualmente $5,100-5,300 — JPM proyecta $6,300)
  - **Oil (WTI/Brent)**: Volatilidad extrema en conflicto (+$10-20/barril en escalation)
  - **USD/CHF**: Franc suizo como refugio
  - **Defense stocks**: LMT, RTX, NOC, GD, BA, LDOS
  - **Crypto (BTC)**: Hedge en países con currency collapse
  - **Rare Earth**: China control sobre supply chains críticas
- **Output**: Portfolio rebalancing signals

#### 2.2 DEFENSE_STOCK_TRACKER
- **Función**: Análisis especializado en sector defensa
- **Watch List**:
  - Lockheed Martin (LMT) — F-35, missles
  - RTX Corporation — Patriot missiles, Raytheon
  - Northrop Grumman (NOC) — B-21, UAVs
  - General Dynamics (GD) — Stryker, naval systems
  - L3Harris Technologies — Communications, SIGINT
  - Palantir (PLTR) — AI militar
  - Kratos Defense (KTOS) — Drones
- **Output**: Entry/exit signals con reasoning geopolítico

#### 2.3 COMMODITY_WAR_MONITOR
- **Función**: Commodities críticos en economía de guerra
- **Monitorea**:
  - Petróleo (Strait of Hormuz risk — Iran)
  - Gas natural (Russia-Europe dependency)
  - Trigo (Ukraine es 12% del mercado mundial)
  - Semiconductores (Taiwan — TSMC produce 90% chips avanzados)
  - Cobre, Litio (supply chain crítica)
- **Output**: Supply disruption alerts + price predictions

#### 2.4 CRISIS_PORTFOLIO_MANAGER
- **Función**: Gestión activa del portafolio en diferentes escenarios de guerra
- **Scenarios**:
  - SCENARIO_GREEN: Escalation limitada → mantener posiciones
  - SCENARIO_YELLOW: Conflicto regional → rotate a gold, defense
  - SCENARIO_RED: Conflicto mayor → heavy gold, CHF, cash
  - SCENARIO_BLACK: Nuclear threat → survival assets only
- **Output**: Portfolio allocation % por escenario

#### 2.5 MACRO_INTEL_AGENT
- **Función**: Macro economy en tiempo de guerra
- **Monitorea**:
  - FED policy vs inflation de guerra
  - Sanctions tracker (qué países/empresas)
  - Currency controls risk
  - Capital flight patterns
- **Output**: Macro positioning recommendations

---

## FRENTE 3: PREDICTION SQUAD — Mercados de Predicción

### Misión
Monetizar información y análisis a través de prediction markets.
DISCLAIMER: Verificar legalidad en tu jurisdicción antes de operar.

### Context Actual (Marzo 2026)
- Polymarket: $529M en apuestas Iran war (RÉCORD)
- Kalshi: Regulado por CFTC, disponible en USA
- Prediction markets: "War is the new get-rich-quick" (Axios, 2026)

### Sub-Agentes

#### 3.1 POLYMARKET_SCOUT
- **Función**: Monitorea todos los mercados geopolíticos en Polymarket
- **Estrategia**: Detecta mispricing usando análisis superior de INTEL CORPS
- **Mercados activos**: Iran war, Ukraine ceasefire, Taiwan, nuclear events
- **Output**: Value opportunities (expected value > 0)

#### 3.2 KALSHI_TRADER
- **Función**: Opera en Kalshi (regulado USA)
- **Focus**: Mercados económicos y políticos regulados
- **Output**: Position recommendations

#### 3.3 SPORTS_MODEL
- **Función**: Modelos estadísticos para apuestas deportivas
- **Técnica**: Elo ratings, expected goals, injury analysis
- **Mercados**: Football, basketball, e-sports
- **Output**: Value bets con Kelly sizing

#### 3.4 KELLY_COMMANDER
- **Función**: Gestión óptima de capital para todas las apuestas
- **Formula**: f* = (bp - q) / b
- **Risk management**: Fractional Kelly (25-50%) para reducir variance
- **Output**: Optimal bet sizing por oportunidad

#### 3.5 INSIDER_SIGNAL_DETECTOR
- **Función**: Detecta posible movimiento de wallets con "inside info" en Polymarket
- **Contexto**: 6 wallets ganaron $1.2M antes del strike Iran (Feb 28, 2026)
- **Técnica**: On-chain analysis, wallet clustering, timing analysis
- **Output**: Whale movement alerts

---

## FRENTE 4: GUERRILLA UNIT — Dominancia de Mercado

### Misión
Ventaja competitiva en negocios, inversiones y crecimiento durante caos geopolítico.
La guerra crea oportunidades masivas para los que saben dónde mirar.

### Sub-Agentes

#### 4.1 CRISIS_OPPORTUNITY_SCOUT
- **Función**: Detecta negocios que explotan en tiempos de guerra
- **Patrones históricos**:
  - Ciberseguridad (ataques aumentan 300% en conflictos)
  - Comunicaciones satelitales (Starlink model)
  - Medicina de emergencia / field medicine
  - Energía renovable (independencia energética)
  - Comida preservada / agua
- **Output**: Business opportunities ranked by potential

#### 4.2 TREND_HUNTER
- **Función**: Detecta tendencias antes de que exploten
- **Data Sources**: Google Trends, TikTok, Reddit, Twitter trending
- **Focus**: Qué busca la gente cuando hay crisis
- **Output**: Trend alerts con timing window

#### 4.3 COMPETITOR_INTEL
- **Función**: Monitoreo de competidores y movimientos de mercado
- **Técnica**: Web scraping, job posting analysis, patent filings
- **Output**: Competitor moves report

#### 4.4 VIRAL_OPERATOR
- **Función**: Identifica momentos para lanzar campañas de alto impacto
- **Técnica**: News cycle analysis, attention economy modeling
- **Output**: Timing windows para máximo impacto

---

## FRENTE 5: SURVIVAL OPS — Preparación Total

### Misión
Preparación concreta para escenarios de conflicto, desde disrupciones económicas
hasta emergencias físicas. El sistema más importante y más ignorado.

### Sub-Agentes

#### 5.1 SUPPLY_CHAIN_MONITOR
- **Función**: Detecta disrupciones de supply chain antes de que lleguen al retail
- **Monitorea**: Shipping routes, port congestion, sanctions impact
- **Output**: Shortage alerts con tiempo de anticipación

#### 5.2 INFRASTRUCTURE_RISK_ASSESSOR
- **Función**: Evalúa riesgos de infraestructura crítica
- **Áreas**: Energía eléctrica, agua, comunicaciones, internet
- **Output**: Vulnerability report + contingency plans

#### 5.3 CURRENCY_SURVIVAL_AGENT
- **Función**: Protege valor del capital en escenarios de colapso monetario
- **Estrategias**: Diversificación en múltiples monedas, cripto, gold físico
- **Output**: Capital preservation protocols

#### 5.4 DIGITAL_SECURITY_OPS
- **Función**: Seguridad digital en contexto de cyberwar
- **Monitorea**: State-sponsored attacks, zero-day exploits, ransomware campaigns
- **Output**: Security hardening recommendations

#### 5.5 CONTINGENCY_PLANNER
- **Función**: Planes de contingencia para múltiples escenarios
- **Escenarios**:
  - Corte de internet
  - Falla del sistema bancario
  - Interrupción de supply chains de comida/agua
  - Evacuación
- **Output**: Actionable playbooks

---

## MEMORIA Y APRENDIZAJE — NEURAL CORE

### Componentes
- **Vector DB** (ChromaDB/Pinecone): Memoria semántica de todos los eventos pasados
- **PostgreSQL**: Historial de predicciones vs realidad (track record)
- **Learning Loop**: Cada predicción correcta/incorrecta mejora los modelos
- **Pattern Library**: Patrones históricos de conflictos y sus efectos

### Flujo de Aprendizaje
```
Evento → Predicción → Resultado → Aprendizaje → Actualiza modelos
```

---

## WAR ROOM DASHBOARD

### Interface Principal
```
╔════════════════════════════════════════════════════════════╗
║  CLAUDE WAR — WAR ROOM                    [DEFCON: 3/5]   ║
╠═══════════════╦════════════════╦═══════════════════════════╣
║ ACTIVE ALERTS ║  PORTFOLIO     ║  PREDICTION MARKETS       ║
║               ║                ║                           ║
║ 🔴 Iran OPEX  ║ Gold: $5,247 ↑ ║ Iran war: 73% YES         ║
║ 🟡 Taiwan     ║ Oil: $94.2  ↑  ║ Ukraine ceasefire: 34%    ║
║ 🟢 Ukraine    ║ LMT: +8.2%  ↑  ║ Taiwan 2026: 12%          ║
║               ║ BTC: $87k   →  ║                           ║
╠═══════════════╬════════════════╬═══════════════════════════╣
║ OSINT FEED    ║  SCENARIOS     ║  KELLY POSITIONS          ║
║               ║                ║                           ║
║ [Real-time]   ║ ● YELLOW       ║ Polymarket Iran: 3.2 BTC  ║
║               ║   (Regional    ║ Defense ETF: $12,000      ║
║               ║    Conflict)   ║ Gold GLD: $8,500          ║
╚═══════════════╩════════════════╩═══════════════════════════╝
```

---

## INTER-AGENT COMMUNICATION

```
Intel Event (OSINT_SCOUT)
    │
    ├──→ NEWS_CORRELATOR (¿afecta mercados?)
    │         │
    │         ├──→ WAR_ECONOMY_ANALYST (¿rebalancear?)
    │         │         │
    │         │         └──→ CRISIS_PORTFOLIO_MANAGER (ejecuta)
    │         │
    │         └──→ POLYMARKET_SCOUT (¿oportunidad de bet?)
    │                   │
    │                   └──→ KELLY_COMMANDER (sizing)
    │
    └──→ WAR_ROOM_COMMANDER (síntesis final + briefing)
```

---

## DISCLAIMER LEGAL

Este sistema es para:
✅ Inteligencia defensiva y preparación civil
✅ Análisis financiero e inversiones
✅ Educación y comprensión geopolítica
✅ Prediction markets donde sea legal

Este sistema NO es para:
❌ Operaciones militares ofensivas
❌ Violación de leyes locales de apuestas
❌ Insider trading
❌ Cualquier actividad ilegal

**IMPORTANTE**: Polymarket está restringido en USA. Kalshi está regulado por CFTC.
Verificar siempre la legalidad en tu jurisdicción antes de operar en prediction markets.
