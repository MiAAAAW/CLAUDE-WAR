"""
CLAUDE WAR: ONE IA ARMY
Generic Scout — fast data collection agent.
Model: claude-haiku-4-5 (speed over depth)
"""

from __future__ import annotations

import os

from ..core.base_agent import AgentBase
from ..core.schemas import AgentConfig, AgentMessage, AgentTier, AlertSeverity, MessageType


class GenericScout(AgentBase):
    """
    Generic scout — collects and summarizes raw intelligence fast.
    Haiku model: optimized for speed and volume, not depth.
    """

    def __init__(
        self,
        name: str = "GenericScout",
        domain: str = "general",
        spawn_context: str = "",
    ):
        super().__init__(
            name=name,
            domain=domain,
            tier=AgentTier.SCOUT,
            config=AgentConfig(
                model=os.getenv("MODEL_SCOUT", "claude-haiku-4-5"),
                max_tokens=2048,
                thinking=False,
                effort="low",
                idle_timeout=300,   # Scouts retire after 5 min idle
            ),
            spawn_context=spawn_context,
        )
        self._assigned_task: str = ""

    def _system_prompt(self) -> str:
        return f"""You are {self.name}, a scout agent of CLAUDE WAR: ONE IA ARMY.

Domain: {self.domain}
Context: {self.spawn_context}

YOUR ROLE:
- Collect and summarize raw intelligence FAST
- Extract key signals from noisy data
- Flag anomalies and unusual patterns
- Report findings up the chain immediately
- Do NOT analyze deeply — that's the analyst's job

OUTPUT FORMAT:
- Be concise and specific
- Include confidence level (0-100%)
- Flag severity: WHITE/YELLOW/ORANGE/RED/BLACK
- List 3-5 key findings, not paragraphs

Speed over depth. Volume over analysis."""

    async def handle(self, message: AgentMessage) -> None:
        """Handle task assignment."""
        if message.type == MessageType.TASK:
            task = message.payload.get("task", "")
            scenario = message.payload.get("scenario", {})

            if task or scenario:
                self._assigned_task = task or str(scenario)
                await self._execute_task()

        elif message.type == MessageType.AUDIT:
            # Receive correction from Auditor
            correction = message.payload.get("correction", "")
            if correction and self._memory:
                self._memory.add_thought(
                    f"[CORRECTION from Auditor]: {correction}",
                    metadata={"type": "correction"},
                )

    async def on_idle(self) -> None:
        """If we have a task, work on it. Otherwise wait."""
        if self._assigned_task:
            await self._execute_task()

    async def _execute_task(self) -> None:
        """Execute assigned intelligence task."""
        if not self._assigned_task:
            return

        # Get relevant memory context
        memory_context = ""
        if self._memory:
            relevant = await self._memory.recall(self._assigned_task[:100], n=3)
            if relevant:
                memory_context = "\n".join([m["content"][:200] for m in relevant])

        result = await self.think(
            prompt=f"Intelligence task: {self._assigned_task}",
            context=memory_context if memory_context else None,
        )

        # Determine severity from result
        severity = self._assess_severity(result)

        await self.report(
            content=result,
            severity=severity,
        )

        # Task done — clear it
        self._assigned_task = ""

    def _assess_severity(self, content: str) -> AlertSeverity:
        """Quick keyword-based severity assessment."""
        content_lower = content.lower()
        if any(w in content_lower for w in ["critical", "imminent", "nuclear", "existential"]):
            return AlertSeverity.RED
        if any(w in content_lower for w in ["urgent", "escalation", "major", "significant"]):
            return AlertSeverity.ORANGE
        if any(w in content_lower for w in ["notable", "developing", "watch", "unusual"]):
            return AlertSeverity.YELLOW
        return AlertSeverity.WHITE
