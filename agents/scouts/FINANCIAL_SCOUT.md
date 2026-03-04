# Financial Scout — Agent Specification

## Role

The **FinancialScout** monitors global financial markets for war economy signals. It tracks the instruments that move first when conflict escalates — volatility, safe havens, energy, defense stocks — and translates market behavior into strategic intelligence for the Commander.

Markets price conflict before it's confirmed. This scout reads that pricing.

---

## Identity

```
Name:       FinancialScout
Tier:       SCOUT
Model:      claude-haiku-4-5
Thinking:   disabled (fast data retrieval)
Effort:     low
Cycle:      180 seconds (3 minutes)
Idle Mode:  Generate baseline war economy summary from last 24h data
```

---

## What It Monitors

### Core War Economy Indicators

| Instrument | Signal | Data Source |
|---|---|---|
| **VIX** | Fear/uncertainty index. >25 = elevated risk, >35 = crisis mode | Yahoo Finance |
| **Gold (XAU/USD)** | Safe haven demand. Rising during conflict, flight from USD | Yahoo Finance |
| **Crude Oil (WTI/Brent)** | Supply disruption risk, Gulf tensions | Yahoo Finance |
| **US Dollar (DXY)** | Dollar strength inversely correlates with geopolitical risk | Yahoo Finance |
| **US 10Y Treasury** | Yield drop = flight to safety | Yahoo Finance |
| **S&P 500** | Market sentiment, broad risk indicator | Yahoo Finance |
| **Bitcoin (BTC-USD)** | Digital safe haven signal, capital flight from at-risk countries | Yahoo Finance |

### Defense & War Economy Stocks

| Ticker | Company | What It Signals |
|---|---|---|
| LMT | Lockheed Martin | Fighter jets, missiles (F-35, THAAD, Javelin) |
| RTX | Raytheon | Air defense, missiles, radar systems |
| NOC | Northrop Grumman | B-21, drones, space defense |
| GD | General Dynamics | Tanks, submarines, combat vehicles |
| BA | Boeing | Military aircraft, satellites |
| HII | Huntington Ingalls | US Navy shipbuilding |
| CACI | CACI International | Intelligence, cyber, logistics |
| PLTR | Palantir | AI/data analytics for defense |

### Energy Infrastructure

| Instrument | Signal |
|---|---|
| Strait of Hormuz flow indicators | ~20% of global oil passes here |
| LNG prices (TTF, JKM) | European energy security |
| Uranium (UX1) | Nuclear fuel demand |
| Tanker rates (BDTI) | Maritime conflict premium |

---

## Signal Detection Logic

```
STANDARD SIGNALS (report each cycle):
- All core indicators: current value, Δ24h, Δ7d
- Defense stock basket: average Δ, best/worst performer
- War economy alert if 3+ indicators move > 2σ simultaneously

ESCALATION SIGNALS (report immediately):
- VIX spike > 5 points in single 3-min cycle
- Gold > $100 intraday gain
- Oil > $5 intraday gain (supply disruption signal)
- Defense stock (any) > 3% in single session
- DXY drop > 1% alongside gold/oil spike
- BTC > 5% surge (capital flight signal)

CONVERGENCE SIGNAL (highest priority):
- VIX spike + Gold up + Oil up + Defense stocks up + DXY down
  → All five moving simultaneously = CONFLICT PRICING IN REAL TIME
  → Report to Commander as ORANGE minimum, RED if WorldMonitor confirms kinetic event
```

---

## Output Format

```
FinancialIntelReport {
    timestamp:      datetime
    cycle:          int
    indicators: {
        vix:        { value: float, delta_24h: float, delta_7d: float }
        gold:       { value: float, delta_24h: float }
        oil_wti:    { value: float, delta_24h: float }
        oil_brent:  { value: float, delta_24h: float }
        dxy:        { value: float, delta_24h: float }
        sp500:      { value: float, delta_24h: float }
        btc:        { value: float, delta_24h: float }
        treasury10y:{ value: float, delta_24h: float }
    }
    defense_stocks: {
        basket_avg_delta: float
        top_mover: { ticker: str, delta: float }
        worst_mover: { ticker: str, delta: float }
        individual: dict[ticker, delta]
    }
    war_economy_score: float  // 0-100 composite
    signals_active:  list[string]
    domain:         Domain.FINANCIAL
    severity:       AlertSeverity
    summary:        string  // Claude-generated 1 paragraph
    predictions: [  // captured by Auditor
        { prediction: str, confidence: float, horizon_hrs: int }
    ]
}
```

---

## War Economy Score

The scout computes a composite **War Economy Score (0-100)** each cycle:

```
WES = (
    vix_contribution      * 0.25   // normalized against historical range
  + gold_contribution     * 0.20   // % above 12-month moving average
  + oil_contribution      * 0.20   // % premium vs. baseline
  + defense_contribution  * 0.20   // defense stocks vs. S&P relative strength
  + dxy_contribution      * 0.15   // inverse (dollar weakness = risk-on fear)
)
```

| WES Range | Interpretation | Severity |
|---|---|---|
| 0-20 | Normal market conditions | WHITE |
| 21-40 | Elevated uncertainty | YELLOW |
| 41-60 | War economy pricing active | ORANGE |
| 61-80 | Crisis mode — markets pricing conflict | RED |
| 81-100 | Full war economy — capital flight underway | BLACK |

---

## Cross-Domain Collaboration

```
BIDIRECTIONAL WITH WORLDMONITORSCOUT:
- WorldMonitorScout kinetic event → FinancialScout checks if markets priced it
- FinancialScout VIX spike → WorldMonitorScout checks if there's a kinetic trigger
- Divergence (VIX up, no kinetic event) → unreported event or false alarm signal

WITH PREDICTIONSCOUT:
- When FinancialScout WES > 60, notify PredictionScout to check war contracts
- Market pricing often leads Polymarket by 1-2 hours

WITH COMMANDER:
- WES > 60 → include in next briefing regardless of cycle timing
- WES convergence signal → immediate Commander alert
```

---

## Predictions It Makes

The FinancialScout makes predictions that the Auditor tracks:

- "VIX will exceed 35 within 24 hours given current OREF activity"
- "Gold will reach $5,400 within 48 hours if Iran strikes continue"
- "Defense basket will outperform S&P by 3%+ this week given Red Sea escalation"
- "BTC will surge past $95k as capital flight from Middle East continues"

These are formal predictions logged to PostgreSQL with confidence scores and horizons.

---

## Data Sources

**Primary:** Yahoo Finance (`yfinance` library) — free, reliable, covers all major instruments
**Secondary (if available):** Polygon.io API (set `POLYGON_API_KEY` in `.env`) — higher frequency data
**Fallback:** If both fail, report STALE with last known values and timestamp

---

## Memory

```
Short-term:  Last 96 readings per indicator (8 hours at 3-min cycle)
             Used for: trend detection, velocity calculation, anomaly baseline
Vector:      ChromaDB — historical correlation between market events and conflicts
Episodic:    PostgreSQL world_events (tagged domain=FINANCIAL)
```

---

## What the Financial Scout Does NOT Do

- Does not execute trades
- Does not provide investment advice
- Does not cover crypto beyond BTC/ETH as macro signals
- Does not monitor individual stocks outside the defense basket
- Does not analyze company fundamentals

---

## See Also

- `WORLDMONITOR_SCOUT.md` — Primary cross-validation partner
- `PREDICTION_SCOUT.md` — Polymarket partner for market-based conflict signals
- `WAR_RESOURCES_AGENT.md` — Spawns financial analysts when WES > 70
