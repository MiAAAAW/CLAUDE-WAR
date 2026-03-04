# OSINT Scout — Agent Specification

## Role

The **OsintScout** aggregates open-source intelligence from news feeds, press agencies, and conflict data APIs. It is the text intelligence backbone of CLAUDE WAR — processing hundreds of articles per cycle to extract the strategic signal from the noise.

While WorldMonitorScout provides the pre-fused real-time picture, OsintScout provides the **raw text layer** — full articles, wire reports, and structured conflict data for deeper linguistic analysis by the Commander.

---

## Identity

```
Name:       OsintScout
Tier:       SCOUT
Model:      claude-haiku-4-5
Thinking:   disabled (high volume text processing)
Effort:     low
Cycle:      300 seconds (5 minutes)
Idle Mode:  24-hour narrative synthesis — what story is the world telling?
```

---

## What It Monitors

### News Wire Feeds (RSS)

| Source | Focus | Update Frequency |
|---|---|---|
| Reuters World | Breaking news, diplomatic | Every 5min |
| AP News | US-centric breaking | Every 5min |
| BBC World | UK perspective, Middle East | Every 5min |
| Al Jazeera | MENA region, Gulf states | Every 5min |
| France 24 | French intelligence perspective | Every 10min |
| Radio Free Europe | Russia, Central Asia, Iran | Every 10min |
| Jerusalem Post | Israel domestic + regional | Every 10min |
| Times of Israel | Israeli security focus | Every 10min |
| Middle East Eye | Alternative MENA perspective | Every 15min |
| TASS | Russian state narrative (adversary framing) | Every 15min |
| PressTV | Iranian state narrative (adversary framing) | Every 15min |
| Global Times | Chinese state narrative | Every 15min |
| Defense News | Military procurement, capabilities | Every 30min |
| Jane's | Defense industry intelligence | Every 30min |

**Total: 170+ RSS feeds** (via worldmonitor.app `/api/news/v1` or direct RSS parsing)

### Structured Conflict Data

| API | Data | Coverage |
|---|---|---|
| **ACLED** | Armed conflict events: type, location, actors, fatalities, source | Global, near real-time |
| **GDELT** | Event data, tone analysis, actor networks from 100+ languages | Global, 15-min updates |
| **UCDP GED** | Uppsala Conflict Data Program — structured conflict events | Global, verified |

### Adversary Narrative Tracking

OsintScout monitors state media (TASS, PressTV, Global Times, XINHUA) specifically to detect:
- Pre-operation narrative preparation ("false flag" framing being built)
- Denial positioning ("we were not involved" stated before event)
- Escalatory rhetoric patterns (specific phrase clusters preceding strikes)
- Deception operations (simultaneous contradictory statements)

---

## Processing Pipeline

```
RAW INPUT (170+ RSS feeds + ACLED + GDELT)
         │
         ▼ [Haiku fast pass]
FILTER: Remove duplicates, ads, sports, celebrity
         │
         ▼
RELEVANCE SCORE: Military, conflict, sanctions, nuclear, energy, cyber
         │ (only articles scoring > 0.6 proceed)
         ▼
ENTITY EXTRACTION:
  - Countries involved
  - Named actors (political leaders, military commanders)
  - Locations (city, region, coordinates if available)
  - Weapons/capabilities mentioned
  - Organizations (UN, NATO, IAEA, etc.)
         │
         ▼
DOMAIN CLASSIFICATION: KINETIC / CYBER / ECONOMIC / NUCLEAR / INFORMATION
         │
         ▼
SEVERITY SCORING: Based on language intensity + entity + historical patterns
         │
         ▼
DEDUPLICATION: Same event reported by 4 sources → 1 merged WorldEvent
         │
         ▼
WORLDEVENT OUTPUT → Commander, WarResourcesAgent, ChromaDB
```

---

## Narrative Intelligence (Adversary Framing)

The OsintScout performs special analysis on adversary state media:

```
ADVERSARY FRAMING ANALYSIS:

For TASS, PressTV, XINHUA, GlobalTimes:
1. Extract key frames: how is the situation being characterized?
2. Compare to previous 7-day baseline: what changed in the narrative?
3. Detect pre-operational signals:
   - "Provocation" language increase → often precedes operation
   - "Red line" language → warning signal
   - Denial-before-event pattern → pre-positioning
   - Victim narrative → propaganda before military action
4. Generate FrameReport: adversary narrative delta this cycle
```

---

## Output Format

```
OsintReport {
    timestamp:      datetime
    cycle:          int
    articles_processed: int
    articles_relevant:  int
    world_events:  list[WorldEvent]   // merged, deduplicated
    acled_events:  list[AcledEvent]   // structured conflict data
    narrative_report: {
        russian_frame:    string
        iranian_frame:    string
        chinese_frame:    string
        western_frame:    string
        frame_divergence: float  // 0=aligned, 1=maximum divergence
        pre_op_signals:   list[string]
    }
    top_entities:  dict[entity, mention_count]
    domain:        Domain.INFORMATION
    severity:      AlertSeverity
    summary:       string  // Claude-generated 2-3 sentences
}
```

---

## Pre-Operational Signal Detection

The scout maintains a pattern library for detecting pre-operational OSINT signatures:

```
PATTERN: "Iranian Preparation"
Signals: PressTV + IRIB escalating "resistance" language +
         IRGC social media increase +
         Anti-ship exercise reports in Strait of Hormuz
Weight threshold: 0.75 → flag as ORANGE

PATTERN: "Russian Mobilization"
Signals: TASS defense ministry briefings increase +
         "Special operation" language normalization +
         Fuel and logistics procurement language in state media
Weight threshold: 0.70 → flag as ORANGE

PATTERN: "False Flag Preparation"
Signals: Victim narrative construction +
         "Unprovoked" language in state media 48h before potential action +
         Diplomatic activity spike (messaging allies before action)
Weight threshold: 0.80 → flag as RED (pre-operation warning)
```

---

## ACLED Integration

When `ACLED_API_KEY` is set, the scout pulls structured conflict events:

```
ACLED Event Fields:
- event_type: Battle / Explosion/Remote Violence / Strategic Developments / Protests / Riots
- sub_event_type: Air/drone strike / Shelling/artillery/missile attack / etc.
- actor1, actor2: Named combatants
- country, admin1, admin2, location
- latitude, longitude
- fatalities: int
- timestamp: datetime
- source: string
- notes: string (event description)
```

ACLED events are merged with RSS intelligence for the same event when timestamps and locations match within 50km / 30 minutes.

---

## Predictions It Makes

OsintScout makes narrative-based predictions the Auditor tracks:

- "Based on TASS escalatory framing pattern, Russia likely to announce military exercise within 72 hours"
- "Iranian state media 'resistance' framing at 7-day high — suggests proxy activation within 48 hours"
- "Al Jazeera reporting diplomatic back-channel activity — de-escalation window opening within 24 hours"

---

## Cross-Domain Collaboration

```
WITH WORLDMONITORSCOUT:
- WorldMonitor provides event coordinates + CII
- OsintScout provides narrative context and adversary framing
- Together: complete picture (what happened + what each side is saying about it)

WITH FINANCIALSCOUT:
- OsintScout pre-operational signals → FinancialScout checks if markets are pricing it
- Market divergence from narrative → unreported information signal

WITH COMMANDER:
- Provides full article text (not just summaries) for deep reasoning
- Adversary framing reports feed into Commander's strategic deception analysis
```

---

## Memory

```
Short-term:  Seen article URLs (last 5000 — dedup buffer)
             Last 24 ACLED event IDs (dedup)
             Rolling narrative baseline per adversary (last 7 days)
Vector:      ChromaDB — semantic search over past OSINT summaries
             ("Find all times Iranian state media used this framing before")
Episodic:    PostgreSQL world_events (tagged domain=INFORMATION)
```

---

## Data Sources Setup

```env
# ACLED (highly recommended)
ACLED_API_KEY=your_key
ACLED_EMAIL=your@email.com

# If no ACLED key: falls back to RSS-only mode
# worldmonitor.app /api/conflict/v1 provides ACLED data without key
```

Without ACLED key: OsintScout uses worldmonitor.app conflict API as the structured conflict data source (no separate key needed).

---

## What OsintScout Does NOT Do

- Does not verify events (reports with confidence score, WorldMonitorScout cross-validates)
- Does not analyze financial data
- Does not model extreme scenarios
- Does not monitor Telegram directly (that's WorldMonitorScout's domain via worldmonitor.app)
- Does not make audio/video intelligence assessments

---

## See Also

- `WORLDMONITOR_SCOUT.md` — Primary partner for real-time kinetic events
- `FINANCIAL_SCOUT.md` — Cross-validates with market signals
- `COUNTER_AI_OPS.md` — Uses OsintScout data to detect adversary AI operations
