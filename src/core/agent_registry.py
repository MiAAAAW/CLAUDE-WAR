"""
CLAUDE WAR: ONE IA ARMY
Agent Registry — living directory of all active agents.
"""

from __future__ import annotations

import asyncio
from datetime import datetime
from typing import Optional

import structlog

from .schemas import AgentStatus, AgentTier, Domain
from .message_bus import MessageBus

logger = structlog.get_logger(__name__)


class AgentRegistry:
    """
    Tracks all active agents in the army.
    Uses Redis as backing store (via MessageBus) for cross-process visibility.
    Also maintains local in-memory index for fast lookups.
    """

    def __init__(self, bus: MessageBus):
        self._bus = bus
        self._local: dict[str, dict] = {}   # agent_id → info dict

    async def refresh(self) -> None:
        """Sync local index from Redis."""
        agents = await self._bus.get_active_agents()
        self._local = {a["id"]: a for a in agents}

    def get_all(self) -> list[dict]:
        return list(self._local.values())

    def get_by_tier(self, tier: AgentTier) -> list[dict]:
        return [a for a in self._local.values() if a.get("tier") == tier.value]

    def get_by_domain(self, domain: str) -> list[dict]:
        return [a for a in self._local.values() if a.get("domain") == domain]

    def get_by_status(self, status: AgentStatus) -> list[dict]:
        return [a for a in self._local.values() if a.get("status") == status.value]

    def get_by_id(self, agent_id: str) -> Optional[dict]:
        return self._local.get(agent_id)

    def count_active(self) -> int:
        return len(self._local)

    def has_domain_coverage(self, domain: str) -> bool:
        return bool(self.get_by_domain(domain))

    def get_capability_gaps(self, required_domains: list[str]) -> list[str]:
        """Return domains that have no agent coverage."""
        return [d for d in required_domains if not self.has_domain_coverage(d)]

    def get_overloaded_domains(self, threshold: int = 5) -> list[str]:
        """Return domains with too many agents (may need consolidation)."""
        domain_counts: dict[str, int] = {}
        for agent in self._local.values():
            d = agent.get("domain", "unknown")
            domain_counts[d] = domain_counts.get(d, 0) + 1
        return [d for d, count in domain_counts.items() if count >= threshold]

    def get_idle_agents(self, idle_threshold_secs: int = 120) -> list[dict]:
        """Return agents that have been idle too long."""
        now = datetime.utcnow()
        idle = []
        for agent in self._local.values():
            last = agent.get("last_active")
            if last:
                try:
                    dt = datetime.fromisoformat(last)
                    if (now - dt).total_seconds() > idle_threshold_secs:
                        idle.append(agent)
                except Exception:
                    pass
        return idle

    def army_summary(self) -> str:
        """Text summary of the army for prompts."""
        total = len(self._local)
        if total == 0:
            return "Army is empty."

        by_tier: dict[str, int] = {}
        by_domain: dict[str, int] = {}
        for agent in self._local.values():
            tier = agent.get("tier", "unknown")
            domain = agent.get("domain", "unknown")
            by_tier[tier] = by_tier.get(tier, 0) + 1
            by_domain[domain] = by_domain.get(domain, 0) + 1

        lines = [f"ACTIVE AGENTS: {total}"]
        lines.append("BY TIER: " + ", ".join(f"{t}:{n}" for t, n in by_tier.items()))
        lines.append("BY DOMAIN: " + ", ".join(f"{d}:{n}" for d, n in by_domain.items()))
        return "\n".join(lines)
