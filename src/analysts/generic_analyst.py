"""
CLAUDE WAR: ONE IA ARMY
Generic Analyst — pattern analysis and domain expertise.
Model: claude-sonnet-4-6 (depth over speed)
"""

from __future__ import annotations

import os

from ..core.base_agent import AgentBase
from ..core.schemas import AgentConfig, AgentMessage, AgentTier, AlertSeverity, MessageType


class GenericAnalyst(AgentBase):
    """
    Generic analyst — deep pattern analysis on domain-specific intel.
    Sonnet model: balances depth and speed.
    """

    def __init__(
        self,
        name: str = "GenericAnalyst",
        domain: str = "general",
        spawn_context: str = "",
    ):
        super().__init__(
            name=name,
            domain=domain,
            tier=AgentTier.ANALYST,
            config=AgentConfig(
                model=os.getenv("MODEL_BRIGADE", "claude-sonnet-4-6"),
                max_tokens=4096,
                thinking=False,
                effort="medium",
                idle_timeout=600,
            ),
            spawn_context=spawn_context,
        )
        self._intel_buffer: list[str] = []

    def _system_prompt(self) -> str:
        return f"""You are {self.name}, an analyst in CLAUDE WAR: ONE IA ARMY.

Domain: {self.domain}
Context: {self.spawn_context}

YOUR ROLE:
- Receive raw intelligence from scouts
- Identify patterns, correlations, trends
- Cross-reference with historical precedents
- Quantify: probabilities, timelines, magnitudes
- Identify what's MISSING from the picture
- Generate predictions with confidence levels

ANALYSIS FRAMEWORK:
1. What is the signal? (what actually happened)
2. What does it mean? (interpretation)
3. What's next? (30 days, 90 days, 1 year)
4. What are we missing? (blind spots)
5. What should the Commander know? (decision-relevant)

Include confidence % on all assessments.
Cite contradicting evidence when it exists."""

    async def handle(self, message: AgentMessage) -> None:
        """Handle incoming intelligence from scouts."""
        if message.type == MessageType.TASK:
            task = message.payload.get("task", "")
            scenario = message.payload.get("scenario", {})

            if task:
                await self._analyze(task)
            elif scenario:
                await self._analyze(str(scenario))

        elif message.type == MessageType.RESULT:
            # Receive scout intel for analysis
            content = message.payload.get("content", "")
            if content:
                self._intel_buffer.append(content)
                if len(self._intel_buffer) >= 3:
                    await self._synthesize_buffer()

        elif message.type == MessageType.AUDIT:
            correction = message.payload.get("correction", "")
            if correction and self._memory:
                self._memory.add_thought(
                    f"[CORRECTION]: {correction}",
                    metadata={"type": "correction"},
                )

    async def on_idle(self) -> None:
        if self._intel_buffer:
            await self._synthesize_buffer()

    async def _analyze(self, content: str) -> None:
        """Deep analysis of a specific topic."""
        # Pull relevant memory
        memory_context = ""
        if self._memory:
            relevant = await self._memory.recall(content[:100], n=5)
            if relevant:
                memory_context = "\n".join([m["content"][:200] for m in relevant])

        result = await self.think(
            prompt=f"ANALYSIS REQUEST:\n{content}",
            context=memory_context if memory_context else None,
        )

        severity = self._assess_severity(result)
        await self.report(content=result, severity=severity)

        # Store analysis in memory
        if self._memory:
            await self._memory.remember(
                f"ANALYSIS [{self.domain}]: {result[:400]}",
                metadata={"domain": self.domain, "type": "analysis"},
            )

    async def _synthesize_buffer(self) -> None:
        """Synthesize multiple pieces of intelligence."""
        combined = "\n\n---\n\n".join(self._intel_buffer[:5])
        self._intel_buffer = self._intel_buffer[5:]

        result = await self.think(
            prompt=f"Synthesize and analyze these intelligence reports from the {self.domain} domain:\n\n{combined}"
        )

        severity = self._assess_severity(result)
        await self.report(content=result, severity=severity)

    def _assess_severity(self, content: str) -> AlertSeverity:
        content_lower = content.lower()
        if any(w in content_lower for w in ["critical", "imminent", "red alert", "crisis"]):
            return AlertSeverity.RED
        if any(w in content_lower for w in ["escalating", "significant", "major", "urgent"]):
            return AlertSeverity.ORANGE
        if any(w in content_lower for w in ["notable", "developing", "elevated", "watch"]):
            return AlertSeverity.YELLOW
        return AlertSeverity.WHITE
