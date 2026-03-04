# Prediction Scout — Agent Specification

## Role

The **PredictionScout** monitors prediction markets — primarily Polymarket and Kalshi — to extract the crowd's real-money assessment of geopolitical outcomes. Prediction markets are often the fastest aggregators of public information: they price events before analysts confirm them and before media reports them.

This scout translates prediction market signals into strategic intelligence.

---

## Identity

```
Name:       PredictionScout
Tier:       SCOUT
Model:      claude-haiku-4-5
Thinking:   disabled (fast numeric processing)
Effort:     low
Cycle:      300 seconds (5 minutes)
Idle Mode:  Kelly sizing analysis — optimal position sizing if betting these markets
```

---

## What It Monitors

### Primary: Polymarket

Polymarket is the world's largest prediction market by volume. In the current geopolitical environment (March 2026), it has **$529M+ in active war-related contracts** — a record.

```
KEY CONTRACT CATEGORIES:
├── Iran War / Military Action
│   ├── "Will the US launch military strikes on Iran in 2026?"
│   ├── "Will Iran attack Israel in 2026?"
│   ├── "Will Strait of Hormuz be closed in 2026?"
│   └── "Iran nuclear weapon by 2027?"
│
├── Middle East Escalation
│   ├── "Hezbollah-Israel ground invasion 2026?"
│   ├── "US troops killed in Middle East 2026?"
│   └── "Israeli strike on Iran nuclear sites?"
│
├── Ukraine-Russia
│   ├── "Ukraine loses territory in 2026?"
│   ├── "Russia uses tactical nuclear weapon?"
│   ├── "NATO Article 5 invoked 2026?"
│   └── "Ceasefire agreement 2026?"
│
├── Taiwan
│   ├── "China military action on Taiwan 2026?"
│   ├── "Taiwan invasion by 2027?"
│   └── "US military response to Taiwan attack?"
│
├── Nuclear
│   ├── "Nuclear weapon used in conflict by 2027?"
│   └── "DPRK nuclear test 2026?"
│
└── Economic / Systemic
    ├── "Oil above $120/bbl in 2026?"
    ├── "Global recession 2026?"
    └── "USD loses reserve currency status by 2030?"
```

### Secondary: Kalshi

Kalshi covers US-regulated prediction markets with slightly different contract universe, particularly strong on:
- US policy decisions (sanctions, military authorizations)
- Economic indicators (recession, inflation)
- Congressional and executive action contracts

### Tertiary: Metaculus (Aggregation)

Metaculus is not a market but a community forecasting platform. It provides:
- Long-range probability estimates (5-10 year horizon)
- Expert community consensus
- Different bias profile than money-driven markets

---

## Signal Detection Logic

### Shift Detection

The primary signal is **probability movement**, not absolute probability:

```
SHIFT THRESHOLDS:
- Minor shift:    Δ5% in 24h     → Note in daily report
- Moderate shift: Δ10% in 24h    → Include in next Commander briefing
- Major shift:    Δ15% in 6h     → Report immediately
- Emergency:      Δ20% in 1h     → Emergency report to Commander

WHY SHIFTS MATTER MORE THAN ABSOLUTES:
- A market at 65% moving to 80% (+15%) is more significant than one at 85% staying at 85%
- Velocity of change = new information being priced in
- Sharp moves often precede public announcement by 1-6 hours
```

### Convergence Signal

```
CONVERGENCE ALERT (highest priority):
Multiple contracts in same scenario all moving same direction simultaneously

Example:
- "Iran attacks Israel" +18% in 4 hours
- "Strait of Hormuz closure" +12% in 4 hours
- "Oil above $120" +22% in 4 hours
- "US military strike Iran" +8% in 4 hours

→ All four moving together = market pricing in imminent escalation
→ Report as RED, cross-validate with WorldMonitorScout and FinancialScout
```

### Divergence Signal

```
DIVERGENCE ALERT (worth investigating):
Market probability and FinancialScout signals moving in opposite directions

Example:
- "Iran attacks Israel" +15% in Polymarket
- VIX flat, Gold flat, Defense stocks flat

Interpretation: Either markets are wrong (overreacting to unconfirmed intel)
                Or financial markets haven't priced it yet (1-2 hour lead)
Report: Flag divergence, recommend WorldMonitorScout priority check
```

---

## Kelly Sizing Analysis

In idle mode, the PredictionScout computes **Kelly criterion position sizing** as a calibration exercise — not for actual trading, but as a tool to stress-test its own probability estimates:

```
KELLY FORMULA:
f* = (bp - q) / b

where:
b = odds offered (market odds)
p = PredictionScout's estimated probability
q = 1 - p

If Kelly fraction is very different from market-implied fraction:
→ Scout believes market is mispriced
→ Report as "Market Mispricing Signal" to Commander

Example:
- Market: "Iran strikes Israel" = 65% ($1 → $1.54 if YES)
- Scout estimate based on OSINT synthesis: 82%
- Kelly: (0.54 × 0.82 - 0.18) / 0.54 = 0.49 → 49% of bankroll
- This very high Kelly fraction signals: Scout believes market is significantly underpriced
- Report: "Polymarket underpricing Iran strike by ~17% vs. OSINT synthesis"
```

---

## Output Format

```
PredictionReport {
    timestamp:      datetime
    cycle:          int
    contracts: [
        {
            id:           string
            title:        string
            platform:     Polymarket | Kalshi | Metaculus
            probability:  float
            volume_24h:   float (USD)
            delta_1h:     float
            delta_6h:     float
            delta_24h:    float
            delta_7d:     float
            shift_signal: None | MINOR | MODERATE | MAJOR | EMERGENCY
        }
    ]
    convergence_alerts: list[string]
    divergence_alerts:  list[string]
    kelly_insights:     list[string]  // mispricings detected
    top_movers:         list[contract]  // sorted by abs(delta_6h)
    domain:             Domain.PREDICTION
    severity:           AlertSeverity
    summary:            string  // Claude-generated
    predictions: [      // captured by Auditor
        { prediction: str, confidence: float, horizon_hrs: int }
    ]
}
```

---

## Predictions It Makes

PredictionScout makes second-order predictions the Auditor tracks:

- "Polymarket 'Iran attack' contract at 65% and accelerating — will cross 75% within 6 hours based on current velocity"
- "Convergence signal active — expect WorldMonitorScout to report kinetic event within 4 hours"
- "Market divergence from OSINT: either markets are overreacting or kinetic event imminent — resolve within 2 hours"
- "Kalshi recession contract sudden +18% — cross-domain signal for FinancialScout"

---

## Data Sources

**Polymarket:** Public API at `https://gamma-api.polymarket.com/` — no auth required
- `GET /markets?active=true&closed=false&tag_slug=geopolitics`
- `GET /markets/{id}` — specific contract with history

**Kalshi:** Public API — limited without auth, more with API key
- `KALSHI_API_KEY` in `.env` (optional)

**Metaculus:** `https://www.metaculus.com/api2/questions/` — public, no auth

**Fallback:** If APIs unavailable, worldmonitor.app `/api/polymarket/v1` provides Polymarket data

---

## Cross-Domain Collaboration

```
WITH WORLDMONITORSCOUT:
- Prediction shift → WorldMonitorScout checks for triggering event
- Kinetic event → Prediction markets should price it within 30-60 minutes
- If markets don't move after confirmed kinetic event: investigate suppression or market failure

WITH FINANCIALSCOUT:
- Parallel signals: Polymarket + VIX both moving → strong confirmation
- Divergence: only one moving → weaker signal, investigate which is more accurate
- Historical: markets have led VIX by 1-2 hours in past conflicts

WITH COMMANDER:
- Extreme contract movements (>20% shift) → direct Commander alert
- Weekly market landscape briefing: full probability map of active scenarios
- Kelly mispricings: where does CLAUDE WAR's assessment differ from markets?
```

---

## Market Intelligence vs. Market Manipulation

The scout is aware that prediction markets can be gamed:

```
MANIPULATION SIGNALS TO WATCH:
- Large single-wallet buys pushing price sharply up (wash trading)
- Probability spike not followed by volume confirmation
- Market moves on very low volume (easy to move, less informative)
- Reversal within 30 minutes (failed manipulation attempt)

CREDIBILITY WEIGHTING:
- High volume + sustained move = high credibility signal
- Low volume + sharp move = possible manipulation, reduce weight
- Cross-platform confirmation (Polymarket + Kalshi same direction) = maximum credibility
```

---

## Memory

```
Short-term:  Last 20 readings per contract (100 minutes of history)
             Used for: velocity calculation, trend detection
Vector:      ChromaDB — "find all times Polymarket led kinetic events by X hours"
Episodic:    PostgreSQL world_events (domain=PREDICTION)
```

---

## What PredictionScout Does NOT Do

- Does not execute trades or manage any capital
- Does not monitor sports or entertainment markets
- Does not provide financial advice
- Does not scrape markets without respecting their rate limits
- Does not interpret domestic political markets (elections, legislation)

---

## See Also

- `FINANCIAL_SCOUT.md` — Primary cross-validation partner
- `WORLDMONITOR_SCOUT.md` — Real-world event cross-validation
- `AUDITOR_AGENT.md` — Tracks whether prediction market signals were accurate
