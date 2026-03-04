"""
CLAUDE WAR: ONE IA ARMY
War Resources Agent (RH) — Army Management.

The RH Agent is the HR department of the army.
When a scenario arrives, it decides:
- What agents are needed?
- Which already exist?
- Which to spawn?
- How many in parallel?
- Which model per task?
- When to retire them?
"""

from __future__ import annotations

import asyncio
import json
import os
from typing import Optional

import structlog

from ..core.base_agent import AgentBase
from ..core.schemas import (
    AgentConfig, AgentMessage, AgentStatus, AgentTier,
    AlertSeverity, Domain, MessageType
)
from ..core.agent_registry import AgentRegistry

logger = structlog.get_logger(__name__)


class WarResourcesAgent(AgentBase):
    """
    HR of the army. Manages composition and task dispatch.
    Operates between the Commander and the Brigades.
    Always active. Never retires.
    """

    def __init__(self, registry: AgentRegistry):
        super().__init__(
            name="WarResourcesAgent",
            domain="army_management",
            tier=AgentTier.BRIGADE,
            config=AgentConfig(
                model=os.getenv("MODEL_BRIGADE", "claude-sonnet-4-6"),
                max_tokens=4096,
                thinking=False,
                idle_timeout=9999999,   # RH never retires
            ),
            spawn_context="ROOT — permanent army management",
        )
        self._registry = registry
        self._task_queue: list[dict] = []
        self._agent_performance: dict[str, dict] = {}

    def _system_prompt(self) -> str:
        return """You are the War Resources Agent of CLAUDE WAR: ONE IA ARMY.
You manage the army's composition and capability.

When a scenario arrives, you determine:
1. Which domains are involved (kinetic, cyber, cognitive, financial, etc.)
2. Which agents are needed
3. Which already exist vs need spawning
4. Optimal model per task:
   - claude-opus-4-6    → critical synthesis, complex reasoning
   - claude-sonnet-4-6  → domain specialists, analysts
   - claude-haiku-4-5   → fast scouts, data collection, bulk processing
5. Parallel vs sequential execution
6. When to retire agents no longer needed

You think in terms of: capability gaps, load balancing, efficiency.
Every agent spawned costs resources. Every capability gap costs advantage.

Return dispatch plans as JSON. Be precise."""

    async def handle(self, message: AgentMessage) -> None:
        """Process incoming messages."""
        if message.type == MessageType.TASK:
            scenario = message.payload.get("scenario", {})
            if scenario:
                self._task_queue.append(scenario)

        elif message.type == MessageType.RESULT:
            # Track agent performance
            agent_id = message.sender_id
            if agent_id not in self._agent_performance:
                self._agent_performance[agent_id] = {"tasks": 0, "successes": 0}
            self._agent_performance[agent_id]["tasks"] += 1
            self._agent_performance[agent_id]["successes"] += 1

        elif message.type == MessageType.ERROR:
            agent_id = message.sender_id
            if agent_id in self._agent_performance:
                self._agent_performance[agent_id]["tasks"] += 1

        elif message.type == MessageType.RETIRE:
            self._log.info("Agent retired", agent=message.sender_name)

        elif message.type == MessageType.SPAWN_REQUEST:
            self._log.info(
                "New agent spawned",
                child=message.payload.get("child_name"),
                domain=message.payload.get("domain"),
            )

    async def on_idle(self) -> None:
        """Process task queue and audit army."""
        if self._task_queue:
            scenario = self._task_queue.pop(0)
            await self._assess_and_dispatch(scenario)
        else:
            await self._audit_army()

    async def _assess_and_dispatch(self, scenario: dict) -> None:
        """
        Central flow: scenario arrives → RH evaluates → dispatches.
        """
        # Refresh army state
        await self._registry.refresh()
        army_summary = self._registry.army_summary()

        prompt = f"""
WAR SCENARIO:
{json.dumps(scenario, indent=2)}

CURRENT ARMY:
{army_summary}

Assess this scenario and create a dispatch plan:
{{
  "scenario_type": "...",
  "domains_involved": ["kinetic", "cyber", "financial", ...],
  "agents_needed": [
    {{
      "name": "AgentName",
      "domain": "domain_name",
      "tier": "SCOUT|ANALYST|BRIGADE",
      "model": "haiku|sonnet|opus",
      "task": "specific task description",
      "parallel": true,
      "spawn_new": true,
      "urgency": 1-10
    }}
  ],
  "execution_order": "parallel|sequential|mixed",
  "extreme_options_needed": false,
  "estimated_resolution": "X minutes",
  "requires_humint": false,
  "severity_assessment": "WHITE|YELLOW|ORANGE|RED|BLACK"
}}
"""
        try:
            raw = await self.think(prompt)

            import re
            json_match = re.search(r'\{.*\}', raw, re.DOTALL)
            if not json_match:
                self._log.warning("No JSON in dispatch plan")
                return

            plan = json.loads(json_match.group())
            await self._execute_dispatch(plan, scenario)

        except Exception as exc:
            self._log.error("Dispatch failed", error=str(exc))

    async def _execute_dispatch(self, plan: dict, original_scenario: dict) -> None:
        """Execute the dispatch plan."""
        agents_needed = plan.get("agents_needed", [])
        severity = plan.get("severity_assessment", "WHITE")

        self._log.info(
            "Executing dispatch",
            scenario_type=plan.get("scenario_type"),
            agents=len(agents_needed),
            execution=plan.get("execution_order"),
            severity=severity,
        )

        spawn_tasks = [a for a in agents_needed if a.get("spawn_new", True)]
        use_existing = [a for a in agents_needed if not a.get("spawn_new", True)]

        # Spawn new agents
        for agent_spec in spawn_tasks:
            try:
                agent_class = self._resolve_agent_class(agent_spec)
                if agent_class:
                    context = (
                        f"Scenario: {original_scenario.get('title', 'unknown')}\n"
                        f"Task: {agent_spec.get('task', '')}\n"
                        f"Severity: {severity}"
                    )
                    await self.spawn_child(
                        agent_class=agent_class,
                        name=agent_spec["name"],
                        domain=agent_spec.get("domain", "general"),
                        context=context,
                    )
                    self._log.info(
                        "Agent spawned",
                        name=agent_spec["name"],
                        domain=agent_spec.get("domain"),
                        urgency=agent_spec.get("urgency"),
                    )
            except Exception as exc:
                self._log.error("Spawn failed", agent=agent_spec.get("name"), error=str(exc))

        # Route tasks to existing agents
        for agent_spec in use_existing:
            existing = self._registry.get_by_domain(agent_spec.get("domain", ""))
            if existing:
                target = existing[0]["id"]
                await self._bus.publish(AgentMessage(
                    type=MessageType.TASK,
                    sender_id=self.id,
                    sender_name=self.name,
                    target_id=target,
                    domain=Domain(agent_spec.get("domain", "information")) if agent_spec.get("domain") in [d.value for d in Domain] else None,
                    payload={
                        "task": agent_spec.get("task", ""),
                        "scenario": original_scenario,
                        "urgency": agent_spec.get("urgency", 5),
                    },
                    severity=AlertSeverity(severity) if severity in [s.value for s in AlertSeverity] else AlertSeverity.WHITE,
                ))

        # Activate Extreme Options Bureau if needed
        if plan.get("extreme_options_needed"):
            await self._activate_extreme_bureau(plan, original_scenario)

    def _resolve_agent_class(self, spec: dict):
        """
        Resolve agent class from spec. Returns the appropriate class.
        Dynamic import based on domain.
        """
        tier = spec.get("tier", "SCOUT").upper()
        domain = spec.get("domain", "general")

        # Try domain-specific agents first
        domain_agents = {
            "financial":    self._get_financial_scout,
            "kinetic":      self._get_osint_scout,
            "cyber":        self._get_cyber_scout,
            "cognitive":    self._get_narrative_scout,
            "prediction":   self._get_prediction_scout,
        }

        if domain in domain_agents:
            return domain_agents[domain]()

        # Fall back to generic agents by tier
        if tier == "SCOUT":
            return self._get_generic_scout()
        elif tier in ("ANALYST", "BRIGADE"):
            return self._get_generic_analyst()

        return self._get_generic_scout()

    def _get_generic_scout(self):
        from ..scouts.generic_scout import GenericScout
        return GenericScout

    def _get_generic_analyst(self):
        from ..analysts.generic_analyst import GenericAnalyst
        return GenericAnalyst

    def _get_financial_scout(self):
        from ..scouts.financial_scout import FinancialScout
        return FinancialScout

    def _get_osint_scout(self):
        from ..scouts.osint_scout import OsintScout
        return OsintScout

    def _get_cyber_scout(self):
        from ..scouts.generic_scout import GenericScout   # fallback
        return GenericScout

    def _get_narrative_scout(self):
        from ..scouts.generic_scout import GenericScout   # fallback
        return GenericScout

    def _get_prediction_scout(self):
        from ..scouts.prediction_scout import PredictionScout
        return PredictionScout

    async def _activate_extreme_bureau(self, plan: dict, scenario: dict) -> None:
        """Activate the Extreme Options Bureau for radical analysis."""
        self._log.warning("ACTIVATING EXTREME OPTIONS BUREAU", scenario=scenario.get("title", ""))
        try:
            from ..specialists.extreme_options_agent import ExtremeOptionsAgent
            await self.spawn_child(
                agent_class=ExtremeOptionsAgent,
                name="ExtremeOptionsAgent",
                domain="extreme",
                context=f"Scenario: {json.dumps(scenario)[:500]}\nPlan severity: {plan.get('severity_assessment')}",
            )
        except ImportError:
            self._log.warning("ExtremeOptionsAgent not yet implemented — using generic")

    async def _audit_army(self) -> None:
        """Periodic audit: retire idle agents, identify capability gaps."""
        await self._registry.refresh()
        all_agents = self._registry.get_all()

        if not all_agents:
            return

        idle = self._registry.get_idle_agents(idle_threshold_secs=300)
        gaps = self._registry.get_capability_gaps([d.value for d in Domain])
        overloaded = self._registry.get_overloaded_domains(threshold=5)

        if idle:
            self._log.info("Idle agents detected", count=len(idle))

        if gaps:
            self._log.info("Capability gaps detected", domains=gaps[:5])

        if overloaded:
            self._log.info("Overloaded domains", domains=overloaded)
