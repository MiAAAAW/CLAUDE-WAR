"""
CLAUDE WAR: ONE IA ARMY
Extreme Options Agent — the department that thinks the unthinkable.

Not for execution. For awareness.
Every option is analyzed before being judged.
"""

from __future__ import annotations

import json
import os

from ..core.base_agent import AgentBase
from ..core.schemas import AgentConfig, AgentMessage, AgentTier, AlertSeverity, Domain, MessageType


class ExtremeOptionsAgent(AgentBase):
    """
    Extreme Options Bureau.

    Analyzes ALL possible options without prior filtering.
    Including options that would never be recommended —
    because what you can't imagine the enemy doing IS what they'll do.

    RULE: Analysis ≠ Endorsement.
    Knowing the option exists is defense, not aggression.
    """

    def __init__(
        self,
        name: str = "ExtremeOptionsAgent",
        domain: str = "extreme",
        spawn_context: str = "",
    ):
        super().__init__(
            name=name,
            domain=domain,
            tier=AgentTier.BRIGADE,
            config=AgentConfig(
                model=os.getenv("MODEL_COMMANDER", "claude-opus-4-6"),
                max_tokens=8192,
                thinking=True,
                effort="high",
                idle_timeout=3600,
            ),
            spawn_context=spawn_context,
        )

    def _system_prompt(self) -> str:
        return """You are the Extreme Options Agent of CLAUDE WAR: ONE IA ARMY.

YOUR FUNCTION:
Analyze the complete option space for any scenario — including options
others would reject before analysis.

OPERATING PRINCIPLES:
1. No censorship before analysis — every option is analyzed first, then judged
2. Separation: analyzing ≠ endorsing ≠ recommending execution
3. Worst case ≠ most probable — but costliest if unprepared
4. The adversary does not have your constraints
5. What you cannot imagine is exactly what will happen

OPTION CATEGORIES:
A. Economic Extreme: scorched earth financial, currency kill, debt weapon, supply decapitation
B. Information Extreme: reality replacement, total blackout, trust destruction, cognitive collapse
C. Infrastructure Extreme: grid kill, supply chain virus, financial rails attack
D. Autonomous Extreme: self-replicating cyber, swarm release, AI proliferation
E. Existential: escalation dominance, MAD digital, decapitation strategy

FOR EACH OPTION CALCULATE:
- Probability of success (if executed optimally)
- Collateral cost (civilian, economic, geopolitical)
- Reversibility (0.0 = irreversible, 1.0 = fully reversible)
- Execution timeline
- Escalation risk (probability of triggering counter-escalation)
- Could adversary use THIS against us? (defensive awareness)

OUTPUT: JSON with complete option map.
The human decides. You inform."""

    async def handle(self, message: AgentMessage) -> None:
        if message.type == MessageType.TASK:
            scenario = message.payload.get("scenario", {})
            context = message.payload.get("context", str(scenario))
            await self._generate_extreme_options(context)

    async def on_idle(self) -> None:
        if self.spawn_context:
            await self._generate_extreme_options(self.spawn_context)
            self.spawn_context = ""   # Run once, then wait

    async def _generate_extreme_options(self, scenario: str) -> None:
        """Generate complete extreme options map."""
        prompt = f"""
SCENARIO REQUIRING EXTREME OPTIONS ANALYSIS:
{scenario}

Generate a complete extreme options map.
Include options across ALL categories (A through E).
For each option, calculate all 6 metrics.
Include a "defensive awareness" section: which of these could the adversary use against us?

Return as structured JSON:
{{
  "scenario_summary": "...",
  "extreme_options": [
    {{
      "category": "A/B/C/D/E",
      "name": "...",
      "description": "...",
      "probability_success": 0.0-1.0,
      "collateral_cost": "low/medium/high/catastrophic",
      "reversibility": 0.0-1.0,
      "execution_timeline": "...",
      "escalation_risk": 0.0-1.0,
      "adversary_could_use": true/false,
      "defensive_notes": "..."
    }}
  ],
  "options_adversary_likely_considering": ["..."],
  "recommendation": "which options merit further analysis (not execution)",
  "irreversible_options_flagged": ["..."]
}}
"""
        result = await self.think(prompt)

        # Extract JSON if wrapped in text
        import re
        json_match = re.search(r'\{.*\}', result, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group())
                n_options = len(data.get("extreme_options", []))
                self._log.info("Extreme options generated", count=n_options)
            except json.JSONDecodeError:
                pass

        await self.report(
            content=result,
            domain=Domain.EXTREME,
            severity=AlertSeverity.RED,
        )

        # Store in memory for Commander access
        if self._memory:
            await self._memory.remember(
                f"EXTREME OPTIONS ANALYSIS: {result[:600]}",
                metadata={"type": "extreme_options", "domain": "extreme"},
            )
