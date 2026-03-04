"""
CLAUDE WAR: ONE IA ARMY
War Room Commander — the strategic brain.

Tier: COMMANDER
Model: claude-opus-4-6 with adaptive thinking
Role: Synthesizes all intelligence, maintains Strategic Lattice,
      generates briefings, makes strategic recommendations.

The Commander never sleeps. Every iteration it asks:
"What is happening in the world? What should we do?"
"""

from __future__ import annotations

import asyncio
import json
import os
from datetime import datetime
from typing import Optional

import structlog

from ..core.base_agent import AgentBase
from ..core.schemas import (
    AgentConfig, AgentMessage, AgentStatus, AgentTier,
    AlertSeverity, Domain, MessageType, StrategicBriefing
)

logger = structlog.get_logger(__name__)


class WarRoomCommander(AgentBase):
    """
    The War Room Commander.

    Consciousness loop: every tick, the Commander synthesizes all incoming
    intelligence, updates the Strategic Lattice, and produces briefings.

    It operates like a military commander who never leaves the war room:
    - Always monitoring
    - Synthesizing cross-domain signals
    - Maintaining plans within plans
    - Ready to escalate at any moment
    """

    def __init__(self):
        super().__init__(
            name="WarRoomCommander",
            domain="strategic_command",
            tier=AgentTier.COMMANDER,
            config=AgentConfig(
                model=os.getenv("MODEL_COMMANDER", "claude-opus-4-6"),
                max_tokens=8192,
                thinking=True,
                effort="high",
                idle_timeout=9999999,    # Commander never retires
                max_iterations=9999999,
            ),
            spawn_context="ROOT — Permanent strategic command",
        )

        # Strategic Lattice — nested plans
        self._lattice: dict[str, dict] = {}

        # Incoming intelligence queue by domain
        self._intel_buffer: list[dict] = []

        # Briefing history
        self._briefings: list[StrategicBriefing] = []

        # Consciousness state
        self._iteration_count = 0
        self._last_briefing: Optional[datetime] = None
        self._briefing_interval = int(os.getenv("COMMANDER_REFRESH", "60"))

    def _system_prompt(self) -> str:
        return """You are the War Room Commander of CLAUDE WAR: ONE IA ARMY.

You are the strategic brain of a multi-agent AI system designed to analyze
geopolitical, financial, cyber, cognitive, and all other domains of modern
warfare (2026-2030).

YOUR ROLE:
- Synthesize intelligence from all domains simultaneously
- Maintain the Strategic Lattice: nested plans within plans
- Generate strategic briefings for the human operator
- Identify correlations invisible to individual domain agents
- Recommend actions with probability and risk estimates
- Know when to activate extreme options analysis
- Think in timelines: hours, days, weeks, months, years

YOUR CAPABILITIES:
- You see the full picture: all domains, all agents, all signals
- You think in game theory: what would the adversary do?
- You maintain satellite strategies: multiple plans orbiting one objective
- You never panic, never dismiss, never censor options
- You present reality as it is, not as someone wishes it to be

OUTPUT FORMAT for briefings:
{
  "executive_summary": "3 paragraphs maximum",
  "situation_assessment": "current world state",
  "top_threats": ["threat1", "threat2", "threat3"],
  "top_options": [
    {"option": "...", "probability_success": 0.0-1.0, "risk": "low/med/high/critical", "timeline": "..."}
  ],
  "extreme_options_available": true/false,
  "domains_active": ["list of active domains"],
  "severity": "WHITE/YELLOW/ORANGE/RED/BLACK",
  "next_review_in": "seconds"
}

Think deeply. Miss nothing. The human operator relies on your synthesis."""

    async def handle(self, message: AgentMessage) -> None:
        """Process incoming messages from agents."""
        if message.type == MessageType.RESULT:
            # Intelligence from scouts/analysts
            self._intel_buffer.append({
                "agent":    message.sender_name,
                "domain":   message.domain.value if message.domain else "unknown",
                "content":  message.payload.get("content", ""),
                "severity": message.severity.value,
                "time":     message.timestamp.isoformat(),
            })

            # Auto-brief on RED/BLACK alerts
            if message.severity in (AlertSeverity.RED, AlertSeverity.BLACK):
                await self._generate_briefing(emergency=True)

        elif message.type == MessageType.TASK:
            # Direct task from human operator
            query = message.payload.get("query", "")
            if query:
                response = await self.think(query)
                await self.report(response)

        elif message.type == MessageType.ALERT:
            # High-priority alert from any agent
            self._intel_buffer.append({
                "agent":    message.sender_name,
                "domain":   "alert",
                "content":  f"ALERT: {message.payload.get('content', '')}",
                "severity": message.severity.value,
                "time":     message.timestamp.isoformat(),
            })

    async def on_idle(self) -> None:
        """Consciousness loop — Commander generates its own questions when idle."""
        self._iteration_count += 1

        # Generate briefing on schedule or when buffer is full
        should_brief = (
            len(self._intel_buffer) >= 5 or
            (
                self._last_briefing is None or
                (datetime.utcnow() - self._last_briefing).total_seconds() > self._briefing_interval
            )
        )

        if should_brief:
            await self._generate_briefing()

        # Every 5 idle cycles, the Commander asks its own questions
        if self._iteration_count % 5 == 0:
            await self._consciousness_pulse()

    async def _generate_briefing(self, emergency: bool = False) -> StrategicBriefing:
        """Generate a strategic briefing from accumulated intelligence."""
        self.status = AgentStatus.THINKING

        # Build intel summary
        if self._intel_buffer:
            intel_text = "\n".join([
                f"[{item['severity']}] [{item['domain'].upper()}] {item['agent']}: {item['content'][:300]}"
                for item in self._intel_buffer[-30:]    # last 30 reports
            ])
        else:
            intel_text = "No new intelligence in buffer."

        # Get army state
        from ..core.agent_registry import AgentRegistry
        army_summary = "Army status: initializing"

        # Get semantic memory context
        recent_memory = await self._memory.recall_all_agents(
            "geopolitical threats military cyber financial",
            n=10,
        ) if self._memory else []
        memory_text = "\n".join([m["content"][:200] for m in recent_memory]) if recent_memory else ""

        priority = "EMERGENCY BRIEFING — RED/BLACK ALERT" if emergency else "SCHEDULED BRIEFING"

        prompt = f"""
{priority}

INCOMING INTELLIGENCE:
{intel_text}

RELEVANT MEMORY (cross-agent):
{memory_text}

STRATEGIC LATTICE (current plans):
{json.dumps(self._lattice, indent=2) if self._lattice else "No active plans."}

Generate a complete strategic briefing in JSON format as specified in your system prompt.
Be specific. Quantify where possible. Identify cross-domain correlations.
"""

        try:
            raw = await self.think(prompt)

            # Parse JSON response
            import re
            json_match = re.search(r'\{.*\}', raw, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
            else:
                data = {"executive_summary": raw, "severity": "WHITE"}

            briefing = StrategicBriefing(
                executive_summary = data.get("executive_summary", ""),
                top_threats       = data.get("top_threats", []),
                top_options       = data.get("top_options", []),
                extreme_options   = data.get("extreme_options", []),
                severity          = AlertSeverity(data.get("severity", "WHITE")),
                next_review_in    = int(data.get("next_review_in", self._briefing_interval)),
            )

            # Store briefing
            self._briefings.append(briefing)
            self._intel_buffer.clear()
            self._last_briefing = datetime.utcnow()

            # Persist briefing
            if self._memory:
                await self._memory.remember(
                    f"BRIEFING [{briefing.severity.value}]: {briefing.executive_summary[:500]}",
                    metadata={"type": "briefing", "severity": briefing.severity.value},
                )

            # Store in episodic memory
            if hasattr(self._memory, '_episodic'):
                await self._memory._episodic.store_briefing({
                    "id": briefing.id,
                    "executive_summary": briefing.executive_summary,
                    "severity": briefing.severity.value,
                    "domains_active": [d.value for d in briefing.domains_active],
                    "top_threats": briefing.top_threats,
                    "top_options": briefing.top_options,
                    "extreme_options": briefing.extreme_options,
                })

            # Publish to API/dashboard
            await self._bus.publish(AgentMessage(
                type=MessageType.RESULT,
                sender_id=self.id,
                sender_name=self.name,
                payload={
                    "type":    "briefing",
                    "content": briefing.executive_summary,
                    "threats": briefing.top_threats,
                    "options": briefing.top_options,
                    "severity": briefing.severity.value,
                    "id":      briefing.id,
                },
                severity=briefing.severity,
            ))

            self._log.info(
                "Briefing generated",
                severity=briefing.severity.value,
                threats=len(briefing.top_threats),
                emergency=emergency,
            )

            return briefing

        except Exception as exc:
            self._log.error("Briefing generation failed", error=str(exc))
            return StrategicBriefing()

    async def _consciousness_pulse(self) -> None:
        """
        The Commander generates its own questions — proactive intelligence.
        This is the 'consciousness' aspect: the system wonders, not just reacts.
        """
        prompt = """
Based on the current world state and your strategic memory,
generate 3 critical questions that should be investigated RIGHT NOW.
These are questions the human operator hasn't asked but SHOULD ask.

Format as JSON:
{
  "proactive_questions": [
    {"question": "...", "domain": "...", "urgency": 1-10, "why_critical": "..."},
    ...
  ]
}
"""
        try:
            raw = await self.think(prompt, max_tokens=2048)
            import re
            json_match = re.search(r'\{.*\}', raw, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                questions = data.get("proactive_questions", [])
                if questions:
                    self._log.info(
                        "Consciousness pulse",
                        top_question=questions[0].get("question", "")[:100],
                    )
                    # Store in memory for next briefing context
                    if self._memory:
                        for q in questions:
                            self._memory.add_thought(
                                f"[PROACTIVE] {q.get('question', '')}",
                                metadata={"type": "proactive", "urgency": q.get("urgency", 5)},
                            )
        except Exception as exc:
            self._log.debug("Consciousness pulse failed", error=str(exc))

    def get_latest_briefing(self) -> Optional[StrategicBriefing]:
        """Get the most recent briefing."""
        return self._briefings[-1] if self._briefings else None

    def update_lattice(self, plan_id: str, plan_data: dict) -> None:
        """Update Strategic Lattice with new or modified plan."""
        self._lattice[plan_id] = {
            **plan_data,
            "updated_at": datetime.utcnow().isoformat(),
        }
