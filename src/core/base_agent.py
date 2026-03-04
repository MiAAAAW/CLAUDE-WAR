"""
CLAUDE WAR: ONE IA ARMY
Abstract base agent. Every agent in the army inherits from this.

Architecture:
  - Each agent runs its own asyncio loop
  - think() calls Anthropic API with adaptive thinking
  - spawn_child() creates specialized sub-agents on demand
  - Messages arrive via MessageBus subscription
  - Memory persists across iterations
"""

from __future__ import annotations

import asyncio
import os
import uuid
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Optional

import anthropic
import structlog

from .schemas import (
    AgentConfig, AgentMessage, AgentStatus, AgentTier,
    AlertSeverity, Domain, MessageType
)
from .message_bus import MessageBus
from .memory import AgentMemory

logger = structlog.get_logger(__name__)

# Model mapping by tier
TIER_MODELS = {
    AgentTier.COMMANDER: os.getenv("MODEL_COMMANDER", "claude-opus-4-6"),
    AgentTier.BRIGADE:   os.getenv("MODEL_BRIGADE",   "claude-sonnet-4-6"),
    AgentTier.SCOUT:     os.getenv("MODEL_SCOUT",      "claude-haiku-4-5"),
    AgentTier.ANALYST:   os.getenv("MODEL_SCOUT",      "claude-haiku-4-5"),
    AgentTier.AUDITOR:   os.getenv("MODEL_BRIGADE",   "claude-sonnet-4-6"),
}


class AgentBase(ABC):
    """
    Base class for all CLAUDE WAR agents.

    Lifecycle:
      __init__ → connect() → run() [loop] → retire()

    Each iteration:
      1. Check inbox (messages from bus)
      2. Process pending tasks
      3. on_idle() if no tasks
      4. Heartbeat
      5. Sleep
    """

    def __init__(
        self,
        name: str,
        domain: str,
        tier: AgentTier,
        config: Optional[AgentConfig] = None,
        spawn_context: str = "",
    ):
        self.id            = str(uuid.uuid4())
        self.name          = name
        self.domain        = domain
        self.tier          = tier
        self.config        = config or AgentConfig(model=TIER_MODELS[tier])
        self.spawn_context = spawn_context

        self.status        = AgentStatus.INITIALIZING
        self.created_at    = datetime.utcnow()
        self.last_active   = datetime.utcnow()
        self.iteration     = 0
        self.children:     list[str] = []     # IDs of spawned children
        self.parent_id:    Optional[str] = None

        # Set by connect()
        self._bus:     Optional[MessageBus] = None
        self._memory:  Optional[AgentMemory] = None
        self._client:  Optional[anthropic.AsyncAnthropic] = None
        self._inbox:   asyncio.Queue = asyncio.Queue()
        self._running  = False

        self._log = logger.bind(
            agent_id=self.id,
            agent_name=self.name,
            tier=self.tier.value,
        )

    # ---- Setup -------------------------------------------------------------

    async def connect(
        self,
        bus: MessageBus,
        memory: AgentMemory,
    ) -> None:
        """Connect to infrastructure. Must call before run()."""
        self._bus    = bus
        self._memory = memory
        self._client = anthropic.AsyncAnthropic(
            api_key=os.getenv("ANTHROPIC_API_KEY"),
        )

        # Subscribe to personal channel + broadcast
        await self._bus.subscribe(
            agent_id=self.id,
            handler=self._on_message,
        )

        # Register in army registry
        await self._bus.register_agent(self.id, self._registry_info())

        self.status = AgentStatus.IDLE
        self._log.info("Agent connected and ready")

    # ---- Main Loop ---------------------------------------------------------

    async def run(self) -> None:
        """Main agent loop. Runs until retire() is called."""
        self._running = True
        self.status   = AgentStatus.IDLE
        self._log.info("Agent loop started")

        while self._running:
            try:
                self.iteration += 1
                self.last_active = datetime.utcnow()

                # Process all pending messages
                while not self._inbox.empty():
                    message = self._inbox.get_nowait()
                    await self._process_message(message)

                # Call idle handler if no messages came in
                if self._inbox.empty():
                    self.status = AgentStatus.IDLE
                    await self.on_idle()

                # Heartbeat every 10 iterations
                if self.iteration % 10 == 0:
                    await self._heartbeat()

                # Check if should retire
                idle_secs = (datetime.utcnow() - self.last_active).total_seconds()
                if idle_secs > self.config.idle_timeout:
                    self._log.info("Retiring — idle timeout", idle_secs=idle_secs)
                    await self.retire()
                    break

                await asyncio.sleep(1)

            except asyncio.CancelledError:
                break
            except Exception as exc:
                self._log.error("Agent loop error", error=str(exc))
                await asyncio.sleep(5)

        self._log.info("Agent loop ended", iterations=self.iteration)

    # ---- Abstract Interface ------------------------------------------------

    @abstractmethod
    async def handle(self, message: AgentMessage) -> None:
        """Handle an incoming message. Implemented by each agent."""
        ...

    @abstractmethod
    def _system_prompt(self) -> str:
        """Return this agent's system prompt."""
        ...

    async def on_idle(self) -> None:
        """Called when no messages are pending. Override for proactive behavior."""
        pass

    # ---- Thinking (Anthropic API) ------------------------------------------

    async def think(
        self,
        prompt: str,
        context: Optional[str] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Call Claude API with this agent's config.
        Returns the text response.
        """
        if not self._client:
            raise RuntimeError("Agent not connected. Call connect() first.")

        self.status = AgentStatus.THINKING

        # Build messages
        user_content = prompt
        if context:
            user_content = f"CONTEXT:\n{context}\n\n---\n\nTASK:\n{prompt}"

        # Include recent memory
        recent = self._memory.get_context_window() if self._memory else ""
        if recent and recent != "No recent context.":
            user_content = f"RECENT MEMORY:\n{recent}\n\n---\n\n{user_content}"

        params: dict[str, Any] = {
            "model":     self.config.model,
            "max_tokens": max_tokens or self.config.max_tokens,
            "system":    self._system_prompt(),
            "messages":  [{"role": "user", "content": user_content}],
        }

        # Adaptive thinking for Commander / Auditor
        if self.config.thinking or self.tier in (AgentTier.COMMANDER, AgentTier.AUDITOR):
            params["thinking"]     = {"type": "adaptive"}
            params["output_config"] = {"effort": self.config.effort}

        try:
            response = await self._client.messages.create(**params)
            result = ""
            for block in response.content:
                if hasattr(block, "text"):
                    result += block.text

            # Store thought in short-term memory
            if self._memory:
                self._memory.add_thought(
                    f"[THOUGHT] {prompt[:100]}... → {result[:200]}",
                    metadata={"type": "think", "model": self.config.model},
                )

            self.status = AgentStatus.IDLE
            return result

        except anthropic.RateLimitError:
            self._log.warning("Rate limited — backing off 30s")
            await asyncio.sleep(30)
            return await self.think(prompt, context, max_tokens)
        except Exception as exc:
            self._log.error("Think error", error=str(exc))
            self.status = AgentStatus.IDLE
            raise

    # ---- Spawning ----------------------------------------------------------

    async def spawn_child(
        self,
        agent_class: type,
        name: str,
        domain: str,
        context: str = "",
        **kwargs,
    ) -> str:
        """
        Spawn a child agent. Returns the child's ID.
        The child runs in its own asyncio task.
        """
        self.status = AgentStatus.SPAWNING
        self._log.info("Spawning child agent", child_name=name, domain=domain)

        child = agent_class(
            name=name,
            domain=domain,
            spawn_context=context,
            **kwargs,
        )
        child.parent_id = self.id

        # Connect child to same infrastructure
        from .memory import AgentMemory
        child_memory = AgentMemory(
            agent_id=child.id,
            vector=self._memory._vector,
            episodic=self._memory._episodic,
        )
        await child.connect(bus=self._bus, memory=child_memory)

        # Launch child's loop as background task
        asyncio.create_task(child.run(), name=f"agent:{child.name}")

        self.children.append(child.id)
        self.status = AgentStatus.IDLE

        # Notify RH agent about new spawn
        await self._bus.publish_to_army(AgentMessage(
            type=MessageType.SPAWN_REQUEST,
            sender_id=self.id,
            sender_name=self.name,
            payload={
                "child_id":   child.id,
                "child_name": child.name,
                "domain":     domain,
                "context":    context,
            },
        ))

        return child.id

    # ---- Reporting ---------------------------------------------------------

    async def report(
        self,
        content: str,
        domain: Optional[Domain] = None,
        severity: AlertSeverity = AlertSeverity.WHITE,
        target_id: Optional[str] = None,
    ) -> None:
        """Send a result back up the chain (or to specific target)."""
        self.status = AgentStatus.REPORTING

        # Store in vector memory for army-wide recall
        if self._memory:
            await self._memory.remember(content, metadata={
                "domain":   str(domain) if domain else self.domain,
                "severity": severity.value,
                "agent":    self.name,
            })

        await self._bus.publish(AgentMessage(
            type=MessageType.RESULT,
            sender_id=self.id,
            sender_name=self.name,
            target_id=target_id or self.parent_id,
            domain=domain,
            payload={"content": content, "agent": self.name},
            severity=severity,
        ))

        self.status = AgentStatus.IDLE

    async def alert(self, content: str, severity: AlertSeverity) -> None:
        """Broadcast an alert to the entire army."""
        self._log.warning("ALERT", severity=severity.value, content=content[:100])
        await self._bus.publish(AgentMessage(
            type=MessageType.ALERT,
            sender_id=self.id,
            sender_name=self.name,
            payload={"content": content},
            severity=severity,
        ))

    # ---- Internal ----------------------------------------------------------

    async def _on_message(self, message: AgentMessage) -> None:
        """Called by bus when a message arrives."""
        await self._inbox.put(message)

    async def _process_message(self, message: AgentMessage) -> None:
        """Route message to handler."""
        self.last_active = datetime.utcnow()
        try:
            await self.handle(message)
        except Exception as exc:
            self._log.error("Handle error", error=str(exc), message_type=message.type)

    async def _heartbeat(self) -> None:
        """Refresh registry presence."""
        if self._bus:
            await self._bus.register_agent(self.id, self._registry_info())

    async def retire(self) -> None:
        """Graceful shutdown."""
        self.status  = AgentStatus.RETIRING
        self._running = False
        if self._bus:
            await self._bus.unregister_agent(self.id)
            await self._bus.publish(AgentMessage(
                type=MessageType.RETIRE,
                sender_id=self.id,
                sender_name=self.name,
                payload={"reason": "lifecycle_end", "iterations": self.iteration},
            ))
        self.status = AgentStatus.DEAD
        self._log.info("Agent retired", iterations=self.iteration)

    def _registry_info(self) -> dict:
        return {
            "id":        self.id,
            "name":      self.name,
            "tier":      self.tier.value,
            "domain":    self.domain,
            "status":    self.status.value,
            "iteration": self.iteration,
            "parent_id": self.parent_id,
            "children":  self.children,
            "last_active": self.last_active.isoformat(),
        }
