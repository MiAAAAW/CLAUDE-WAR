# Domain Analysts — Sub-Agent Specifications

## Overview

Domain Analysts are **Sonnet 4.6 agents spawned on demand by WarResourcesAgent**. They are not running permanently — they activate when the Commander or Auditor identifies a domain requiring deep analysis beyond what scouts provide.

Scouts collect. Analysts reason.

Each analyst is a specialist in one domain. They receive WorldEvents tagged to their domain, apply domain-specific frameworks, and produce deep analysis reports for the Commander.

---

## Analyst Roster

```
SPAWNABLE ANALYSTS:
├── NuclearAnalyst          — Nuclear escalation, deterrence theory, IAEA anomalies
├── CyberAnalyst            — Cyber operations, attribution, infrastructure attacks
├── CognitiveWarfareAnalyst — Information warfare, narrative ops, psychological ops
├── EconomicWarfareAnalyst  — Sanctions, supply chain weapons, currency war
├── AutonomousSystemsAnalyst — Drones, AI weapons, swarm systems
├── EnergyAnalyst           — Grid attacks, energy as weapon, LNG chokepoints
├── SupplyChainAnalyst      — Logistics disruption, chokepoint analysis
├── BiologicalThreatAnalyst — Disease, bioweapon signals, pandemic risk
├── SpatialDomainAnalyst    — Space, satellite warfare, GPS denial
└── QuantumThreatAnalyst    — Quantum computing threats, cryptographic risk
```

---

## Common Analyst Architecture

All analysts share the same base architecture. Only the system prompt and domain differ.

```
Tier:       ANALYST
Model:      claude-sonnet-4-6
Thinking:   adaptive
Effort:     medium (standard), high (crisis mode)
Cycle:      Reports when buffer reaches 3 WorldEvents OR on timer (30 min)
Lifetime:   Until domain de-escalates (retired by RH)
Spawn:      By WarResourcesAgent on demand
```

### Processing Flow

```
Receive WorldEvents (domain-tagged)
         │
Buffer until 3 events OR 30 minutes
         │
         ▼
think(prompt) → Claude Sonnet 4.6 (adaptive)
         │
Produce AnalystReport:
  - Domain assessment
  - Threat vectors
  - Historical analogues
  - Probability estimates
  - Recommendations for Commander
  - Predictions (Auditor-tracked)
         │
report() → Commander via MessageBus
store() → ChromaDB + PostgreSQL
```

---

## NuclearAnalyst

```
Trigger: Nuclear anomaly detected, IAEA alert, nuclear-capable state alert
Domain:  NUCLEAR
```

**Expertise:**
- Deterrence theory (MAD, escalation ladders, no-first-use doctrines)
- Nuclear facility IAEA safeguards monitoring
- Delivery system capabilities: ICBMs, SLBMs, tactical nuclear weapons
- Dual-use detection: enrichment vs. weapons program
- Nuclear signaling: what does moving certain assets signal?
- Historical analogues: Cuban Missile Crisis, Kargil, North Korea cycles

**Key Questions It Answers:**
- Is this enrichment data consistent with weapons program progression?
- What escalation ladder step is this actor on?
- What would nuclear use look like for this actor given their doctrine?
- Is this a signal or operational preparation?
- What is the current nuclear balance in this theater?

**Unique Analysis Frameworks:**
```
ESCALATION LADDER (Kahn's 44 rungs adapted):
- Rung 1-5:  Subcrisis maneuvering (normal)
- Rung 6-15: Traditional crisis (YELLOW-ORANGE)
- Rung 16-21: Intense crisis (RED)
- Rung 22-28: Exemplary attacks (RED-BLACK)
- Rung 29-44: Military central war (BLACK)

NUCLEAR SIGNALING TAXONOMY:
- Rhetorical: verbal threats (lowest credibility)
- Force posture: moving assets (medium credibility)
- Operational: actual readiness changes (high credibility)
- Use: detonation (irreversible)
```

---

## CyberAnalyst

```
Trigger: Cyber attack detected, critical infrastructure alert, CISA/NCSC advisory
Domain:  CYBER
```

**Expertise:**
- Attribution methodology: TTPs, malware families, C2 infrastructure, IOCs
- APT actor profiles: APT28/29 (Russia), APT33/34 (Iran), APT41 (China), Lazarus (DPRK)
- Critical infrastructure attack vectors: SCADA, ICS, power grid, water
- Cyber as warfare preparation: pre-positioned malware, dead man's switch
- Financial system attacks: SWIFT, clearing houses, central bank systems

**Key Questions It Answers:**
- Is this attack consistent with State Actor X's known TTPs?
- Is this a standalone cyber operation or preparation for kinetic action?
- What critical infrastructure is vulnerable given this actor's known capabilities?
- What is the likely timeline from current intrusion activity to operational use?
- Is there pre-positioned malware in allied infrastructure?

**Unique Analysis Frameworks:**
```
CYBER KILL CHAIN for this incident:
Recon → Weaponize → Deliver → Exploit → Install → C2 → Act

IMPACT ASSESSMENT:
- Espionage: information collection (lowest escalation)
- Disruption: temporary service denial (medium)
- Destruction: physical damage via cyber (Stuxnet class) (high)
- Sabotage: infrastructure pre-positioned for wartime use (highest)
```

---

## CognitiveWarfareAnalyst

```
Trigger: Information operation detected, narrative anomaly, AI-generated content surge
Domain:  COGNITIVE (subset of INFORMATION)
```

**Expertise:**
- Disinformation campaign structure and attribution
- AI-generated content detection patterns
- Narrative warfare: building public support for operations
- Social media manipulation: bot networks, coordinated inauthentic behavior
- Cognitive bias exploitation: which biases is this campaign targeting?
- Historical psyops: Cold War operations, modern Russian active measures

**Key Questions It Answers:**
- Is this organic news or coordinated narrative operation?
- Who benefits from this specific narrative framing?
- What decision is this narrative trying to influence?
- Is there an AI-generated content signature in this media wave?
- What psychological operation is being run against which audience?

**Unique Analysis Frameworks:**
```
NARRATIVE OPERATION STRUCTURE:
1. Seed: inject false/misleading content into fringe channels
2. Amplify: bot networks push to mainstream
3. Launder: mainstream media reports on "claims circulating"
4. Crystallize: target audience accepts as fact
5. Exploit: decision-makers respond to manufactured reality

ATTRIBUTION INDICATORS:
- Temporal anomalies (coordinated posting times)
- Translation artifacts (non-native language patterns)
- Infrastructure reuse (same domains as known campaigns)
- Narrative alignment with known actor interests
```

---

## EconomicWarfareAnalyst

```
Trigger: New sanctions, currency attack, commodity weaponization, trade war escalation
Domain:  ECONOMIC
```

**Expertise:**
- Sanctions design and effectiveness analysis
- Currency warfare: reserve status threats, SWIFT exclusion
- Commodity weaponization: energy, food, rare earths as political weapons
- Supply chain as a weapon: chokepoint control, dependency exploitation
- Belt and Road as strategic leverage: debt trap analysis
- Dollar weaponization and de-dollarization accelerants

**Key Questions It Answers:**
- How long can this economy sustain current sanctions?
- What are the economic chokepoints available to each actor?
- Is this sanction package designed to coerce or destroy?
- What commodity weaponization would have maximum asymmetric impact?
- Is de-dollarization reaching a critical mass inflection point?

---

## AutonomousSystemsAnalyst

```
Trigger: Drone swarm report, AI weapons deployment, autonomous engagement
Domain:  AUTONOMOUS
```

**Expertise:**
- Drone swarm tactics: commercial-military conversion, saturation attacks
- Autonomous weapons systems: lethal autonomous weapons (LAWS), engagement rules
- AI in targeting: machine speed decision-making implications
- Electronic warfare against autonomous systems: jamming, spoofing, hacking
- Proliferation risk: who can build/buy what capability

**Key Questions It Answers:**
- What autonomous capabilities does this actor have based on known procurement?
- How would a drone swarm attack on this target unfold?
- What are the countermeasures and their effectiveness?
- Is this a military drone or commercial conversion?
- What is the decision timeline when autonomous systems engage at machine speed?

---

## EnergyAnalyst

```
Trigger: Power grid attack, energy infrastructure threat, LNG/pipeline disruption
Domain:  ENERGY
```

**Expertise:**
- Power grid vulnerabilities: SCADA attacks, physical attacks on substations
- LNG supply chain: liquefaction terminals, tanker routes, regasification
- Pipeline as warfare: Nord Stream analysis, leverage and denial
- Energy as a weapon: supply cutoff, price manipulation, infrastructure targeting
- Renewable energy security: solar/wind supply chain China dependency

---

## SupplyChainAnalyst

```
Trigger: Chokepoint closure, shipping disruption, critical component shortage
Domain:  SUPPLY_CHAIN
```

**Expertise:**
- Maritime chokepoints: Strait of Hormuz, Bab-el-Mandeb, Suez, Taiwan Strait, Malacca
- Semiconductor supply chain: TSMC dependency, export controls
- Food security: wheat, fertilizer, shipping route disruption
- Critical minerals: rare earth dependency, lithium, cobalt supply
- Just-in-time vulnerability: which industries collapse first in supply disruption?

---

## BiologicalThreatAnalyst

```
Trigger: Disease outbreak in conflict zone, BTWC anomaly, bioweapon allegation
Domain:  BIOLOGICAL
```

**Expertise:**
- Disease outbreak epidemiology vs. engineered pathogen signature analysis
- BTWC (Biological and Toxin Weapons Convention) violation indicators
- Dual-use research detection: legitimate vs. weapons-relevant research
- Pandemic preparedness gap analysis: which regions are most vulnerable?
- Historical bioweapons programs: Soviet Biopreparat, US program, attribution methods

**Note:** This analyst operates under the same principles as ExtremeOptionsBureau — analysis is not endorsement. Understanding bioweapon threats is defensive intelligence.

---

## SpatialDomainAnalyst

```
Trigger: Satellite attack, GPS jamming, launch detected, space-based asset threat
Domain:  SPATIAL
```

**Expertise:**
- Anti-satellite weapons (ASAT): kinetic kill, DEW, cyber, jamming
- GPS denial and spoofing: military vs. civilian impact
- Commercial satellite intelligence: planet labs, Maxar — detecting military buildup from imagery
- Space debris as weapon: Kessler syndrome risk
- Military space architecture: ISR satellites, early warning, communication

---

## QuantumThreatAnalyst

```
Trigger: Quantum computing milestone announcement, cryptographic system vulnerability
Domain:  QUANTUM
```

**Expertise:**
- Quantum computing progress: what capabilities exist now, what's coming
- "Harvest now, decrypt later": current traffic being stored for future decryption
- Post-quantum cryptography: which systems have migrated, which haven't
- Quantum sensing: ultra-precise sensors for submarine detection, etc.
- Timeline estimation: when does quantum actually break current encryption?

---

## Analyst Spawning Decision Matrix

WarResourcesAgent uses this matrix when deciding whether to spawn an analyst:

```
IF domain_event_count > 5 in last hour:
    spawn domain_analyst (immediate)

IF Commander_briefing contains domain AND no analyst active:
    spawn domain_analyst (normal priority)

IF AuditorAgent.blind_spots contains domain:
    spawn domain_analyst (recommended)

IF Consciousness_Loop question targets domain:
    spawn domain_analyst (directed research)

IF event_severity >= RED AND domain_analyst not active:
    spawn domain_analyst (emergency)
```

---

## Analyst Retirement

```
Retire analyst when:
- Domain events drop to zero for 2+ hours
- Commander explicitly requests retirement
- Budget pressure AND domain severity < YELLOW
- Analyst has been idle for > idle_timeout (default: 3600s)

Retirement process:
1. Complete current analysis report
2. Save state summary to memory
3. Unregister from AgentRegistry
4. Notify RH: "DomainAnalyst retired, last report available in memory"
```

---

## See Also

- `WAR_RESOURCES_AGENT.md` — Spawning authority
- `WAR_ROOM_COMMANDER.md` — Primary consumer of analyst reports
- `EXTREME_OPTIONS_BUREAU.md` — Separate specialist (not in this file)
- `COUNTER_AI_OPS.md` — GhostkillAgent (separate specialist)
- `FUTURES_COMMAND.md` — FuturesCommandAgent (separate specialist)
