"""
CLAUDE WAR: ONE IA ARMY
Redis-based async message bus for inter-agent communication.
"""

from __future__ import annotations

import asyncio
import json
import os
from datetime import datetime
from typing import Any, Callable, Optional

import redis.asyncio as aioredis
import structlog

from .schemas import AgentMessage, MessageType, AlertSeverity

logger = structlog.get_logger(__name__)


class MessageBus:
    """
    Redis pub/sub message bus.
    Each agent subscribes to its own channel + broadcast channel.
    Commander can publish to any agent or broadcast.
    """

    BROADCAST_CHANNEL = "claude_war:broadcast"
    ALERT_CHANNEL     = "claude_war:alerts"
    ARMY_CHANNEL      = "claude_war:army"       # RH agent listens here

    def __init__(self, redis_url: Optional[str] = None):
        self._redis_url = redis_url or os.getenv("REDIS_URL", "redis://localhost:6379")
        self._publisher: Optional[aioredis.Redis] = None
        self._subscriber: Optional[aioredis.client.PubSub] = None
        self._handlers: dict[str, list[Callable]] = {}
        self._running = False

    async def connect(self) -> None:
        self._publisher = await aioredis.from_url(
            self._redis_url,
            encoding="utf-8",
            decode_responses=True,
        )
        logger.info("MessageBus connected", url=self._redis_url)

    async def disconnect(self) -> None:
        self._running = False
        if self._publisher:
            await self._publisher.close()

    # ---- Publishing --------------------------------------------------------

    async def publish(self, message: AgentMessage) -> None:
        """Publish a message to a specific agent or broadcast."""
        if not self._publisher:
            raise RuntimeError("Bus not connected. Call connect() first.")

        payload = self._serialize(message)

        if message.target_id:
            channel = f"claude_war:agent:{message.target_id}"
        else:
            channel = self.BROADCAST_CHANNEL

        await self._publisher.publish(channel, payload)

        # High-severity alerts also go to the alerts channel
        if message.severity in (AlertSeverity.RED, AlertSeverity.BLACK):
            await self._publisher.publish(self.ALERT_CHANNEL, payload)

        logger.debug(
            "Message published",
            type=message.type,
            sender=message.sender_name,
            target=message.target_id or "broadcast",
            severity=message.severity,
        )

    async def publish_to_army(self, message: AgentMessage) -> None:
        """Publish to the RH army channel."""
        payload = self._serialize(message)
        await self._publisher.publish(self.ARMY_CHANNEL, payload)

    # ---- Subscribing -------------------------------------------------------

    async def subscribe(
        self,
        agent_id: str,
        handler: Callable[[AgentMessage], Any],
        also_broadcast: bool = True,
        also_alerts: bool = True,
    ) -> None:
        """Subscribe an agent to its personal channel (and optionally broadcast)."""
        channels = [f"claude_war:agent:{agent_id}"]
        if also_broadcast:
            channels.append(self.BROADCAST_CHANNEL)
        if also_alerts:
            channels.append(self.ALERT_CHANNEL)

        subscriber = self._publisher.pubsub()
        await subscriber.subscribe(*channels)

        for channel in channels:
            if channel not in self._handlers:
                self._handlers[channel] = []
            self._handlers[channel].append(handler)

        asyncio.create_task(self._listen(subscriber, handler))
        logger.info("Agent subscribed", agent_id=agent_id, channels=channels)

    async def subscribe_army(self, handler: Callable[[AgentMessage], Any]) -> None:
        """Subscribe to army management channel (RH agent)."""
        subscriber = self._publisher.pubsub()
        await subscriber.subscribe(self.ARMY_CHANNEL)
        asyncio.create_task(self._listen(subscriber, handler))

    async def _listen(
        self,
        pubsub: aioredis.client.PubSub,
        handler: Callable[[AgentMessage], Any],
    ) -> None:
        """Internal listen loop for a subscriber."""
        async for raw in pubsub.listen():
            if raw["type"] != "message":
                continue
            try:
                message = self._deserialize(raw["data"])
                await handler(message)
            except Exception as exc:
                logger.error("Message handler error", error=str(exc))

    # ---- Store / Retrieve (for persistence) --------------------------------

    async def store_result(self, key: str, value: dict, ttl: int = 3600) -> None:
        """Store a result in Redis with TTL."""
        await self._publisher.setex(
            f"claude_war:result:{key}",
            ttl,
            json.dumps(value, default=str),
        )

    async def get_active_agents(self) -> list[dict]:
        """Get list of active agents from Redis."""
        keys = await self._publisher.keys("claude_war:registry:*")
        agents = []
        for key in keys:
            raw = await self._publisher.get(key)
            if raw:
                agents.append(json.loads(raw))
        return agents

    async def register_agent(self, agent_id: str, info: dict, ttl: int = 60) -> None:
        """Register agent presence (refreshed via heartbeat)."""
        await self._publisher.setex(
            f"claude_war:registry:{agent_id}",
            ttl,
            json.dumps(info, default=str),
        )

    async def unregister_agent(self, agent_id: str) -> None:
        """Remove agent from registry."""
        await self._publisher.delete(f"claude_war:registry:{agent_id}")

    # ---- Serialization -----------------------------------------------------

    def _serialize(self, message: AgentMessage) -> str:
        return json.dumps({
            "id":          message.id,
            "type":        message.type.value,
            "sender_id":   message.sender_id,
            "sender_name": message.sender_name,
            "target_id":   message.target_id,
            "domain":      message.domain.value if message.domain else None,
            "payload":     message.payload,
            "severity":    message.severity.value,
            "timestamp":   message.timestamp.isoformat(),
            "trace_id":    message.trace_id,
        }, default=str)

    def _deserialize(self, raw: str) -> AgentMessage:
        from .schemas import Domain
        data = json.loads(raw)
        return AgentMessage(
            id=data["id"],
            type=MessageType(data["type"]),
            sender_id=data["sender_id"],
            sender_name=data["sender_name"],
            target_id=data.get("target_id"),
            domain=Domain(data["domain"]) if data.get("domain") else None,
            payload=data.get("payload", {}),
            severity=AlertSeverity(data["severity"]),
            timestamp=datetime.fromisoformat(data["timestamp"]),
            trace_id=data["trace_id"],
        )


# Singleton
_bus: Optional[MessageBus] = None


async def get_bus() -> MessageBus:
    global _bus
    if _bus is None:
        _bus = MessageBus()
        await _bus.connect()
    return _bus
