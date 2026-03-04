# Auditor Agent — Agent Specification

## Role

The **AuditorAgent** is the army's self-correction engine. It tracks every prediction made by every agent, resolves them against real-world outcomes, classifies error types, and delivers targeted corrections to the agents that made them — including the Commander.

The Auditor doesn't predict. It measures and corrects.

This is what separates CLAUDE WAR from a system that confidently repeats the same mistakes. The Auditor creates **cross-iteration learning**: the army gets smarter every cycle.

---

## Identity

```
Name:       AuditorAgent
Tier:       AUDITOR
Model:      claude-sonnet-4-6
Thinking:   adaptive
Effort:     medium (audit cycles), high (blind spot analysis)
Cycle:      600 seconds (10 minutes)
Idle Mode:  Pattern analysis — finds systemic biases across all agents
```

---

## Core Responsibilities

### 1. Prediction Registration
Every time any agent makes a quantified prediction ("VIX will exceed 35 within 24 hours", "Iran-Israel escalation probability > 70% in 72 hours"), the Auditor captures it:

```
Prediction {
    id:           UUID
    agent_id:     string
    agent_name:   string
    domain:       Domain
    prediction:   string (natural language)
    confidence:   float 0.0-1.0
    horizon_hrs:  int
    timestamp:    datetime
    resolved:     bool = False
    outcome:      string | None
    accuracy:     float | None
}
```

### 2. Prediction Resolution
When a prediction's horizon passes, the Auditor checks the actual outcome against the WorldEvent record and PostgreSQL data:

```
RESOLUTION PROCESS:
1. Retrieve all unresolved predictions past their horizon
2. For each prediction → query world_events and current data sources
3. Call Claude to assess: was the prediction accurate, partially correct, or wrong?
4. Classify error type (see below)
5. Calculate accuracy score (0.0 = completely wrong, 1.0 = perfectly accurate)
6. Store in audit_records table
7. Deliver correction to the agent that made the prediction
```

### 3. Error Classification — 7 Types

| Error Type | Definition | Example |
|---|---|---|
| **INFORMATION_GAP** | Agent lacked data that existed | Missed Telegram OSINT that was publicly available |
| **REASONING** | Data was available but logic was flawed | Correct inputs, wrong conclusion |
| **MODEL_ERROR** | Claude's training bias produced wrong output | Systematic underestimation of Iranian capabilities |
| **SYSTEMATIC_BIAS** | Agent consistently wrong in one direction | Always underestimates escalation speed |
| **TIMING** | Direction correct but timing wrong | Escalation happened, but 72h late |
| **CALIBRATION** | Confidence was wrong regardless of outcome | Said 90% confident, was actually coin-flip |
| **BLIND_SPOT** | Entire category of threat not considered | Never thought about naval dimension |

### 4. Correction Delivery
After classifying an error, the Auditor sends a targeted correction directly to the agent:

```
CORRECTION FORMAT:
"[AUDIT — Agent: FinancialScout_Alpha]
Prediction: 'VIX will stay below 30 for 48 hours' (confidence: 0.75)
Outcome: VIX hit 34.2 within 22 hours
Error Type: TIMING + CALIBRATION
Confidence delta: -0.75 (you were wrong with high confidence)

Root cause analysis:
- You had access to OREF data showing active rocket attacks at time of prediction
- Historically, OREF activation correlates with VIX spike within 6-18 hours (not 48h)
- Recommendation: reduce VIX prediction horizons when OREF is active

Adjustment for next cycle:
When OREF active → VIX horizon max 18 hours
Confidence for VIX predictions during active conflict: cap at 0.60"
```

### 5. Pattern Analysis (Blind Spot Detection)
Every 10 minutes, the Auditor runs a meta-analysis across all agents:

```
PATTERN ANALYSIS:
- Which domains have the highest average error rates?
- Which agents are systematically overconfident?
- Which error types are increasing across cycles?
- Are there domains no agent has predicted in the last 24 hours? (→ blind spot)
- Is the Commander consistently missing a class of threats?

OUTPUT: BlindSpotReport → sent to Commander + WarResourcesAgent
```

---

## Audit Cycle Flow

```
Every 10 minutes:

1. RESOLUTION PASS
   ├── Query PostgreSQL: unresolved predictions past horizon
   ├── For each: assess outcome via current data
   ├── Classify error type
   └── Update audit_records table

2. CORRECTION DISPATCH
   ├── Generate targeted correction per agent
   └── Publish via MessageBus → agent's personal channel

3. PATTERN ANALYSIS
   ├── Aggregate last 50 audit records
   ├── Identify systemic patterns
   ├── Identify blind spots (domains with zero coverage)
   └── Generate BlindSpotReport

4. COMMANDER UPDATE
   ├── Error summary by domain and agent
   ├── Confidence calibration deltas
   ├── Blind spots requiring scout deployment
   └── Any anomalies in army prediction accuracy
```

---

## Blind Spot Report Structure

```
BlindSpotReport {
    timestamp:          datetime
    uncovered_domains:  list[Domain]   // no predictions in 24h
    biased_agents: [
        {
            agent_id:     string
            error_type:   ErrorType
            frequency:    int           // times this error in last 20 predictions
            correction:   string
        }
    ]
    systemic_patterns: [
        {
            pattern:      string
            affected:     list[agent_id]
            recommendation: string
        }
    ]
    confidence_drift:   dict[agent_id, float]  // accuracy trend last 10 predictions
    recommended_spawns: list[Domain]           // domains needing new scouts
}
```

---

## Self-Auditing

The Auditor also audits itself:

```
SELF-AUDIT:
- Did my error classifications turn out to be correct?
- Am I systematically misclassifying one error type as another?
- Is my confidence in resolutions well-calibrated?
- Am I resolving predictions fairly (not biased toward confirming or denying)?
```

Every 50 audit records, the Auditor runs a meta-evaluation: "How accurate am I at classifying other agents' errors?"

---

## Memory

```
Short-term:  In-memory dict[agent_id → list[prediction]]
             In-memory dict[ErrorType → count]
Vector:      ChromaDB — semantic search over past corrections
             ("Find all times FinancialScout was wrong about VIX during conflicts")
Episodic:    PostgreSQL audit_records table
Views:       error_summary (by type + count)
             prediction_accuracy (by agent, resolved count, avg accuracy)
```

---

## Communication Protocol

**Receives:**
- `MessageType.RESULT` from any agent containing quantified predictions
- `MessageType.TASK` from Commander requesting specific prediction evaluation

**Sends:**
- `MessageType.AUDIT` to specific agents (targeted corrections)
- `MessageType.RESULT` to Commander (BlindSpotReport, error summaries)
- `MessageType.ALERT` if army accuracy drops below 40% (systemic failure signal)

---

## What the Auditor Does NOT Do

- Does not predict world events
- Does not manage agents (RH does that)
- Does not collect data (scouts do that)
- Does not punish agents — only corrects and informs
- Does not generate strategic options

---

## Design Philosophy

> "The enemy of a good prediction system is not being wrong — it's being wrong without knowing why, and doing it again."

Most multi-agent systems have no feedback loop. Agents confidently produce wrong analysis and the system never learns. The Auditor closes this loop.

Every agent in CLAUDE WAR eventually becomes more accurate because the Auditor tells it exactly where, when, and why it failed — and what to do differently next cycle.

---

## See Also

- `WAR_ROOM_COMMANDER.md` — Primary recipient of BlindSpotReports
- `WAR_RESOURCES_AGENT.md` — Receives spawn recommendations from Auditor
- `AGENT_ARCHITECTURE.md` — Full army structure
