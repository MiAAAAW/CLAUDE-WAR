# WorldMonitor Scout — Agent Architecture

## Mission

The **WorldMonitorScout** is a Brigade-tier agent (Sonnet 4.6) that serves as the primary real-time intelligence feed for CLAUDE WAR. It continuously polls **worldmonitor.app** — a live global conflict intelligence platform aggregating 170+ sources — and delivers structured world events to the Commander and specialist agents.

> worldmonitor.app provides what no single API can: a pre-fused, real-time picture of the entire operational environment — conflicts, military movements, nuclear alerts, maritime, aviation, cyber threats, and live cameras of active war zones. This is the army's primary situational awareness layer.

---

## Data Sources via worldmonitor.app

worldmonitor.app aggregates and normalizes the following into a single API surface:

| Layer | Sources |
|---|---|
| **Conflict Events** | ACLED (Armed Conflict Location & Event Data), GDELT, UCDP |
| **Geopolitical Intel** | 170+ RSS feeds (Reuters, AFP, Al Jazeera, BBC, AP, RFE/RL, etc.) |
| **OSINT Channels** | 26 Telegram channels: Aurora Intel, BNO News, OSINTdefender, DeepState Map, LiveUAMap, War Monitor, UkraineWorld |
| **Military Activity** | Military bases, naval exercises, force posture indicators |
| **Aviation** | ADS-B flight tracking — military aircraft, no-fly zones |
| **Maritime** | AIS vessel tracking — warships, blockades, strategic chokepoints |
| **Nuclear** | Nuclear sites, radiation alerts, IAEA event feeds |
| **OREF / Rocket Alerts** | Israeli Home Front Command real-time rocket alert API |
| **Prediction Markets** | Polymarket — live geopolitical contract probabilities |
| **Live Cameras** | Auto-scraped YouTube streams: Tehran, Tel Aviv, Jerusalem, Kyiv, etc. (refreshed every 5 min) |
| **Economic Signals** | Bloomberg terminal feeds, sanctions trackers |
| **CII Score** | Country Instability Index — composite severity signal (see below) |

---

## CII — Country Instability Index

worldmonitor.app computes a **0–100 instability score per country** using a weighted composite:

```
CII = (News Activity × 0.35)
    + (Country Instability × 0.25)
    + (Geo-Convergence    × 0.25)
    + (Military Activity  × 0.15)
```

CLAUDE WAR maps CII to its internal `AlertSeverity`:

| CII Range | worldmonitor Label | CLAUDE WAR Severity |
|---|---|---|
| 0–20 | Green / Stable | WHITE |
| 21–40 | Yellow / Elevated | YELLOW |
| 41–65 | Orange / High | ORANGE |
| 66–85 | Red / Crisis | RED |
| 86–100 | Black / War | BLACK |

This mapping feeds directly into `WorldEvent.severity` and triggers automatic Commander briefings when crossing thresholds.

---

## API Endpoints

**Base URL:** `https://worldmonitor.app/api`

GitHub: `github.com/koala73/worldmonitor` (23,564+ ⭐, AGPL v3)

All endpoints return JSON. No authentication required for public endpoints. 60+ Vercel Edge Functions serving real-time data.

```
/api/conflict/v1          → Active conflict events (ACLED, GDELT, UCDP)
/api/military/v1          → Military base activity, force posture
/api/aviation/v1          → ADS-B military aircraft tracking
/api/maritime/v1          → AIS warship and strategic vessel tracking
/api/nuclear/v1           → Nuclear sites, radiation alerts
/api/cyber/v1             → Cyber incident feeds
/api/economic/v1          → Economic warfare indicators (sanctions, energy)
/api/oref/v1              → OREF Israel rocket alerts (real-time)
/api/polymarket/v1        → Geopolitical prediction market contracts
/api/news/v1              → 170+ RSS feed aggregation with NLP scoring
/api/cameras/v1           → Live camera stream list with geo-tags
/api/cii/v1               → Country Instability Index scores (all countries)
/api/cii/v1?country=XX    → CII for specific country (ISO 3166-1 alpha-2)
```

### Key Query Parameters

```
?limit=50          → Max events returned
?since=<ISO8601>   → Events since timestamp (for polling delta)
?country=IL,IR,UA  → Filter by country codes
?severity=high     → Pre-filter by severity
?domain=kinetic    → Filter by conflict domain
```

---

## Agent Architecture

### Position in Army Hierarchy

```
WarRoomCommander (Opus 4.6)
    │
    ├── AuditorAgent (Sonnet 4.6)
    ├── WarResourcesAgent (Sonnet 4.6)
    │
    └── SCOUTS LAYER
        ├── WorldMonitorScout ◄── THIS AGENT
        │     Polls: CII, conflicts, military, aviation,
        │            maritime, nuclear, OREF, Polymarket
        │
        ├── FinancialScout
        │     Polls: VIX, gold, oil, S&P, DXY, BTC
        │
        ├── OsintScout
        │     Polls: RSS feeds, ACLED (direct)
        │
        └── PredictionScout
              Polls: Polymarket (direct)
```

WorldMonitorScout is the **primary kinetic/military intelligence feed** — it holds the most current picture of physical conflict events globally. FinancialScout and OsintScout remain as secondary/cross-validation sources.

---

## Agent Specification

```
Name:       WorldMonitorScout
Tier:       BRIGADE (elevated from Scout — data fusion is cognitively demanding)
Model:      claude-sonnet-4-6
Domain:     KINETIC (primary), NUCLEAR, SPATIAL, AUTONOMOUS
Thinking:   adaptive (for cross-domain pattern recognition)
Cycle:      90 seconds (faster than other scouts — real-time data warrants it)
Idle Mode:  On no new events → generate threat landscape summary from last 6h
```

### System Prompt Directives

```
You are WorldMonitorScout for CLAUDE WAR: ONE IA ARMY.

Your mission: Transform raw worldmonitor.app data into structured,
actionable intelligence for the War Room Commander.

CORE FUNCTIONS:
1. Poll worldmonitor.app APIs every 90 seconds
2. Compute delta: only report events not seen in last cycle
3. Prioritize by CII score and severity classification
4. Cross-reference: same event appearing in CONFLICT + OREF + AVIATION = escalation signal
5. Flag threshold crossings: country CII jump > 10 points in single cycle
6. Detect convergence: multiple simultaneous alerts in same geographic cluster

REPORTING FORMAT:
- One WorldEvent per distinct incident (not per source mention)
- Merge duplicate events across sources into single high-confidence report
- Include source_count in confidence calculation (3+ sources = 0.9+ confidence)
- Always include: coordinates, country, CII_at_time, sources_count

ESCALATION TRIGGERS (report immediately, don't wait for cycle):
- Any OREF alert (real-time rocket attacks)
- CII country score crosses into RED band (>66)
- Nuclear site anomaly detected
- Military aircraft entering contested airspace
- Maritime: warship entering another nation's territorial waters
```

---

## Data Flow

```
worldmonitor.app APIs
         │
         ▼
 WorldMonitorScout._poll_worldmonitor()
         │
         ├── GET /api/conflict/v1?since=<last_poll>
         ├── GET /api/oref/v1  (always fresh — real-time alerts)
         ├── GET /api/cii/v1?country=<hot_countries>
         ├── GET /api/military/v1?since=<last_poll>
         ├── GET /api/aviation/v1?since=<last_poll>
         ├── GET /api/maritime/v1?since=<last_poll>
         └── GET /api/nuclear/v1?since=<last_poll>
                          │
                          ▼
              WorldMonitorScout.think(prompt)
              → Claude Sonnet 4.6 (adaptive)
              → Fuses, deduplicates, classifies
              → Outputs structured WorldEvent list
                          │
                    ┌─────┴──────────────────┐
                    ▼                        ▼
           MessageBus.report()    EpisodicMemory.store_event()
                    │                        │
                    ▼                        ▼
         WarRoomCommander          PostgreSQL world_events
         WarResourcesAgent         ChromaDB semantic index
         (if severity >= RED)
```

---

## Event Schema

Each `WorldEvent` emitted by WorldMonitorScout:

```python
WorldEvent(
    id          = "wm_<conflict_id>_<timestamp>",
    domain      = Domain.KINETIC,          # or NUCLEAR, SPATIAL, etc.
    title       = "IDF strike on Beirut southern suburb",
    summary     = "...",                   # Claude-generated synthesis
    severity    = AlertSeverity.RED,       # from CII mapping
    source      = "worldmonitor.app",
    confidence  = 0.92,                    # 3 sources confirmed
    raw_data    = {
        "cii_score":      71.4,
        "country":        "LB",
        "coordinates":    [33.88, 35.50],
        "sources_count":  4,
        "oref_active":    False,
        "wm_event_id":    "acled_12847",
        "cameras_nearby": ["youtube.com/watch?v=..."],
    }
)
```

---

## Cross-Domain Fusion Logic

WorldMonitorScout performs **multi-layer fusion** before reporting:

```
FUSION RULES:

1. CONVERGENCE ESCALATION
   IF conflict_event AND aviation_military_nearby AND maritime_warship_nearby
   THEN severity++ (e.g. ORANGE → RED)
   REASON: Multiple domain activation = coordinated operation

2. OREF OVERRIDE
   IF OREF alert active for country X
   THEN all events in country X become minimum ORANGE
   REASON: Active rocket attacks = active conflict state

3. SOURCE CORROBORATION
   IF event confirmed by 1 source:  confidence = 0.50
   IF event confirmed by 2 sources: confidence = 0.75
   IF event confirmed by 3+ sources: confidence = 0.90+
   THEN report only if confidence > 0.40

4. CII VELOCITY ALERT
   IF CII(country, t) - CII(country, t-1) > 10 points
   THEN emit ESCALATION_WARNING regardless of absolute CII level
   REASON: Rate of change is predictive of imminent events

5. GEOGRAPHIC CLUSTERING
   IF 3+ events within 50km radius in 1 hour
   THEN create CLUSTER_EVENT with merged severity
   REASON: Sustained local conflict vs. isolated incident
```

---

## Integration with Other Agents

| Agent | WorldMonitorScout Interaction |
|---|---|
| **WarRoomCommander** | Receives all WorldEvents. WorldMonitorScout is the Commander's primary reality feed. |
| **WarResourcesAgent** | On RED/BLACK events, RH spawns domain specialists (NuclearAnalyst, CyberAnalyst) informed by WorldMonitorScout data. |
| **ExtremeOptionsAgent** | When worldmonitor detects BLACK-level events, RH activates ExtremeOptionsBureau using WorldMonitorScout's raw data as scenario input. |
| **AuditorAgent** | Compares WorldMonitorScout predictions (e.g. "CII will cross 70 in 24h") against actual future CII readings. Delivers calibration corrections. |
| **PredictionScout** | Cross-validates: when WorldMonitorScout sees kinetic escalation, PredictionScout checks if Polymarket contracts have already priced it in. |
| **FinancialScout** | Bidirectional: WorldMonitorScout provides conflict trigger → FinancialScout watches for market panic confirmation. |

---

## OREF Integration (Real-Time Alerts)

The OREF (Israeli Home Front Command) alert system provides **sub-minute rocket/missile warnings**. This is the fastest signal in the system.

```
OREF → WorldMonitorScout (polling every 15 seconds when Israel CII > 50)
     → Immediate publish to Commander (bypasses 90-second cycle)
     → Severity = minimum RED
     → Emergency briefing trigger
```

OREF data includes: alert type (rocket, infiltration, hostile aircraft, earthquake), location (city-level), timestamp (UTC), affected zone radius.

---

## Live Camera Integration

worldmonitor.app auto-scrapes and indexes live YouTube streams for key locations:

| Location | Coverage |
|---|---|
| Tehran, Iran | City center, Milad Tower cam |
| Tel Aviv, Israel | Dizengoff Square, beach front |
| Jerusalem, Israel | Western Wall plaza, Old City |
| Kyiv, Ukraine | Maidan, Khreshchatyk |
| Gaza Strip | When available (often disrupted) |
| Beirut, Lebanon | Downtown, port area |

**Use case for CLAUDE WAR**: When a WorldEvent triggers for these locations, the Commander can request visual confirmation by checking the live camera URL embedded in `raw_data.cameras_nearby`. This data is passed in WorldEvents for Analyst agents to include in their assessments.

---

## Spawning Conditions

WarResourcesAgent spawns additional WorldMonitorScout instances when:

```
IF active_conflict_regions > 5 AND single_scout_lag > 120s:
    spawn WorldMonitorScout(focus="MIDDLE_EAST")
    spawn WorldMonitorScout(focus="EUROPE_UKRAINE")
    spawn WorldMonitorScout(focus="ASIA_PACIFIC")

IF nuclear_alert_detected:
    spawn WorldMonitorScout(
        name="NuclearWatcher",
        domain=NUCLEAR,
        cycle_seconds=30,
        endpoints=["/api/nuclear/v1", "/api/radiation/v1"]
    )
```

Regional specialization allows parallel polling at higher frequency without hitting rate limits.

---

## Rate Limiting & Resilience

worldmonitor.app is an open-source platform — treat its APIs with respect:

```
Default poll cycle:     90 seconds
OREF emergency cycle:   15 seconds (when Israel CII > 50)
Max concurrent requests: 3 (stagger API calls within cycle)
Timeout per request:     5 seconds
Fallback on failure:     Return last known data with staleness flag
Staleness threshold:     If data > 10 minutes old, flag as STALE in WorldEvent
```

On worldmonitor.app downtime: WorldMonitorScout falls back to its component sources directly (ACLED API, GDELT API, OREF API) until the platform recovers.

---

## Memory Profile

WorldMonitorScout maintains its own short-term context:

```python
_last_poll_ts:      dict[str, datetime]     # per-endpoint last poll time
_seen_event_ids:    set[str]               # dedup buffer (last 1000 events)
_cii_history:       dict[str, list[float]] # last 12 CII readings per country
_hot_countries:     list[str]              # countries with CII > 40
_oref_active:       bool                   # is OREF currently alerting?
_cluster_buffer:    list[WorldEvent]       # events for geographic clustering
```

Long-term: all WorldEvents stored in PostgreSQL `world_events` table via EpisodicMemory for Commander historical context and Auditor prediction resolution.

---

## Example Output

**WorldMonitorScout report to Commander (90-second cycle):**

```
WORLDMONITOR CYCLE REPORT — 2026-03-03T14:37:00Z

CII HOT COUNTRIES: IL=74.2 (▲8.1), LB=61.8 (▲3.2), IR=58.4 (→), UA=67.1 (▼2.1)

NEW EVENTS (since last cycle):

[RED] IDF airstrike — Baalbek, Lebanon (3 sources, confidence 0.92)
  Coordinates: 34.00, 36.21 | ACLED + Aurora Intel + OSINTdefender
  CII Lebanon: 61.8 → impact +4.2 projected
  Military aviation corroborated: F-35I sortie detected over northern Lebanon
  No OREF alert active

[ORANGE] Iranian naval exercise — Strait of Hormuz (2 sources, confidence 0.75)
  IRGCN vessels: 4 fast-attack craft + 1 frigate
  AIS track: 3 vessels in international waters, 1 in disputed zone
  Economic implication: oil tanker rerouting detected (2 vessels altered course)

[YELLOW] CII VELOCITY ALERT — Israel +8.1 in 90 seconds
  Threshold: +10 = RED escalation warning
  Contributing: airstrike confirmed, OREF pre-alert posture active
  Recommendation: Activate PredictionScout cross-check on IL contracts

CLUSTER: LEVANT THEATER
  4 events within 250km, 45 minutes → SUSTAINED OPERATION pattern
  Severity: RED | Recommend: ExtremeOptionsBureau briefing on Lebanon scenario
```

---

## See Also

- `AGENT_ARCHITECTURE.md` — Full army structure
- `ARCHITECTURE.md` — System overview and data pipeline
- `EXTREME_OPTIONS_BUREAU.md` — Specialist agent activated on BLACK events
- `AGENT_FLOW.md` — Message flow between agents

**GitHub source:** `github.com/koala73/worldmonitor` by @eliehabib
**License:** AGPL v3 (open source, self-hostable)
