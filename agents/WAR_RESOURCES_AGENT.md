# War Resources Agent (RH) — Agent Specification

## Role

The **WarResourcesAgent** (RH — Recursos Humanos del ejército) is the army's operational manager. It reads the strategic situation and dynamically deploys, repositions, and retires agents to match the threat landscape. It is the only agent with authority to spawn and retire other agents.

If the Commander is the brain, RH is the nervous system.

---

## Identity

```
Name:       WarResourcesAgent
Tier:       BRIGADE
Model:      claude-sonnet-4-6
Thinking:   adaptive
Effort:     medium (standard operations), high (emergency redeployment)
Cycle:      120 seconds (army audit)
Idle Mode:  Capability gap analysis — identifies uncovered domains
```

---

## Core Responsibilities

### 1. Army Situation Assessment
Every 2 minutes, RH evaluates the current army composition against the strategic situation:

```
ASSESSMENT INPUTS:
- AgentRegistry: who is alive, what domain, what status, last heartbeat
- Commander's latest briefing: active domains, severity, top threats
- AuditorAgent's last BlindSpotReport: uncovered domains
- Consciousness Loop questions from Commander: "who can answer this?"

ASSESSMENT OUTPUTS:
- Coverage map: domain → agent count
- Gap list: domains with zero coverage
- Overload list: domains with queued messages > 10
- Idle list: agents inactive > idle_timeout seconds
- Recommended actions: spawn, retire, reassign
```

### 2. Dynamic Agent Spawning
RH spawns new agents when:
- A domain has no coverage (gap detected)
- Commander's Consciousness Loop question requires a specialist
- Auditor's BlindSpotReport flags an uncovered domain
- Active conflict requires dedicated regional scout
- Emergency requires ExtremeOptionsBureau activation

```
SPAWN DECISION:
Input:  Strategic scenario + coverage gaps
Claude: "Given this scenario and these gaps, what agents should I spawn?"
Output: [
    { class: "WorldMonitorScout", name: "LevantScout", domain: "KINETIC", focus: "Lebanon-Israel-Iran" },
    { class: "DomainAnalyst", name: "NuclearAnalyst", domain: "NUCLEAR" },
    { class: "ExtremeOptionsAgent", name: "ExtremeOptionsBureau", domain: "EXTREME" }
]
```

### 3. Agent Retirement
RH retires agents when:
- Situation no longer requires that domain (conflict de-escalates)
- Agent has been idle for more than idle_timeout
- Army is over-resourced in a domain while another is uncovered
- API budget pressure requires reducing active agents

Retirement is graceful: agent completes current task, saves state to memory, unregisters from Redis.

### 4. Emergency Redeployment
On BLACK-level events, RH executes an emergency redeployment:

```
BLACK EVENT PROTOCOL:
1. Spawn regional WorldMonitorScout (focused on crisis zone)
2. Spawn domain analyst for primary threat domain
3. Activate ExtremeOptionsBureau
4. Activate FuturesCommand (long-range scenario modeling)
5. Reduce cycles of non-critical scouts (free up API budget)
6. Route all new intel directly to Commander (bypass normal queue)
7. Notify Commander: "Emergency deployment complete — N agents active"
```

---

## Agent Class Registry

RH knows which Python class to instantiate for each domain:

| Domain | Default Agent | Tier |
|---|---|---|
| KINETIC | WorldMonitorScout | BRIGADE |
| FINANCIAL | FinancialScout | SCOUT |
| PREDICTION | PredictionScout | SCOUT |
| INFORMATION (OSINT) | OsintScout | SCOUT |
| NUCLEAR | NuclearAnalyst | ANALYST |
| CYBER | CyberAnalyst | ANALYST |
| COGNITIVE | CognitiveWarfareAnalyst | ANALYST |
| ECONOMIC | EconomicWarfareAnalyst | ANALYST |
| AUTONOMOUS | AutonomousSystemsAnalyst | ANALYST |
| ENERGY | EnergyInfrastructureAnalyst | ANALYST |
| SUPPLY_CHAIN | SupplyChainAnalyst | ANALYST |
| BIOLOGICAL | BiologicalThreatAnalyst | ANALYST |
| SPATIAL | SpatialDomainAnalyst | ANALYST |
| QUANTUM | QuantumThreatAnalyst | ANALYST |
| COUNTER_AI | GhostkillAgent | BRIGADE |
| FUTURES | FuturesCommandAgent | BRIGADE |
| EXTREME | ExtremeOptionsAgent | BRIGADE |

---

## Army Audit Cycle

```
Every 120 seconds:

1. REGISTRY REFRESH
   ├── Pull all active agents from Redis
   ├── Check last heartbeat (dead if > 300s ago)
   └── Update local coverage map

2. GAP ANALYSIS
   ├── Domains with zero agents → CRITICAL GAP
   ├── Domains with all agents idle → SOFT GAP
   └── Domains with queued messages > 10 → OVERLOAD

3. SPAWN DECISIONS
   ├── For each CRITICAL GAP: spawn default agent for that domain
   ├── For each Consciousness Loop question: spawn specialist if needed
   └── For each Auditor recommendation: spawn if endorsed by Commander

4. RETIREMENT DECISIONS
   ├── Agents idle > timeout → retire gracefully
   ├── Domains with 3+ agents and zero recent output → reduce by 1
   └── Agents with repeated DEAD heartbeats → force retire

5. REPORT TO COMMANDER
   └── ArmyStatus: active count, domain coverage, actions taken
```

---

## Dispatch Protocol

When RH receives a new strategic scenario from Commander, it follows this dispatch flow:

```
SCENARIO → RH

1. Parse scenario: extract domains, urgency, required capabilities
2. Check registry: who is available and capable?
3. Route to existing agents if coverage exists
4. Spawn new agents if coverage gap detected
5. Confirm dispatch to Commander: "Routed to N agents, spawned M new"
```

---

## Spawning Sub-Agents

RH is the only agent with spawn authority. To spawn a new agent:

```
SpawnRequest {
    requested_by:   agent_id (usually Commander or Auditor)
    agent_class:    string
    name:           string
    domain:         Domain
    spawn_context:  string (what should this agent focus on)
    priority:       low | normal | high | emergency
    max_lifetime:   int (seconds, None = indefinite)
}
```

RH evaluates each spawn request:
- Is the domain already covered? (if yes, skip unless overloaded)
- Is there budget for another Opus/Sonnet agent?
- Does the spawn_context match an existing agent's capability?
- Is the request coming from Commander or Auditor (trusted) or from a scout (requires validation)?

---

## Budget Awareness

RH tracks estimated API cost per active agent:

```
COST ESTIMATES (per hour active):
Commander (Opus 4.6, high effort):    ~$2.50/hr
Brigade (Sonnet 4.6, adaptive):       ~$0.80/hr
Scout (Haiku 4.5, low effort):        ~$0.15/hr

BUDGET RULES:
- Always maintain: Commander + Auditor + RH (core trio)
- Maximum Opus agents: 1 (Commander only, unless BLACK event)
- Maximum Sonnet agents: 8 (Brigade + Analysts)
- Maximum Haiku agents: unlimited (cheap)
- On budget pressure: retire analysts before scouts
```

---

## Communication Protocol

**Receives:**
- `MessageType.SPAWN_REQUEST` from Commander, Auditor, or any agent
- `MessageType.TASK` from Commander (scenario assessment requests)
- `MessageType.HEARTBEAT` from all agents (army health check)
- `MessageType.RETIRE` from agents requesting graceful shutdown

**Sends:**
- `MessageType.TASK` to newly spawned agents (initial context)
- `MessageType.RETIRE` to agents being decommissioned
- `MessageType.RESULT` to Commander (ArmyStatus reports)

**Subscribes to:** `army_channel` — receives all army-wide messages

---

## What RH Does NOT Do

- Does not analyze strategic situations (Commander does that)
- Does not collect intelligence (scouts do that)
- Does not validate predictions (Auditor does that)
- Does not think about extreme options (ExtremeOptionsBureau does that)
- Does not directly interact with external APIs

---

## Design Philosophy

> "The right agent, in the right domain, at the right moment. Nothing more. Nothing less."

RH is not strategic. It is operational. Given a strategic direction from the Commander and a ground truth from the registry, RH computes the optimal agent configuration and executes it. Claude's reasoning in RH is used purely for the spawn/retire decision when the situation is ambiguous — for clear gaps, RH acts deterministically.

---

## See Also

- `WAR_ROOM_COMMANDER.md` — Issues strategic direction to RH
- `AUDITOR_AGENT.md` — Issues blind spot reports that trigger RH spawning
- `AGENT_FLOW.md` — Full message flow diagram
- `AGENT_ARCHITECTURE.md` — Technical architecture of all agents
