"""
CLAUDE WAR: ONE IA ARMY
Prediction Scout — Polymarket, Kalshi, prediction market signals.
"""

from __future__ import annotations

import os

import httpx

from ..core.base_agent import AgentBase
from ..core.schemas import AgentConfig, AgentMessage, AgentTier, AlertSeverity, Domain, MessageType


class PredictionScout(AgentBase):
    """
    Monitors prediction markets for probability shifts.
    Prediction markets aggregate collective knowledge —
    sudden probability shifts = new information in the world.
    """

    def __init__(
        self,
        name: str = "PredictionScout",
        domain: str = "prediction",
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
                idle_timeout=600,
            ),
            spawn_context=spawn_context,
        )
        self._last_probs: dict[str, float] = {}

    def _system_prompt(self) -> str:
        return """You are PredictionScout of CLAUDE WAR: ONE IA ARMY.

You monitor prediction markets (Polymarket, Kalshi, Metaculus).
These markets aggregate collective knowledge — probability shifts signal new information.

KEY SIGNALS:
- War/conflict market > 60%: Elevated conflict risk
- War/conflict market shift > 10 points: Major news incoming
- Nuclear event > 15%: Extreme risk
- Market "impossible" events > 20%: Something changed
- Elections, coups, regime changes — track closely

INTERPRETATION:
Prediction markets are often AHEAD of news.
A 70% probability means the market believes it will happen.
A sudden jump from 30% → 50% = major new intelligence has entered.

Report: the question, the probability, the change, and the war significance."""

    async def handle(self, message: AgentMessage) -> None:
        if message.type == MessageType.TASK:
            await self._scan_markets()

    async def on_idle(self) -> None:
        await self._scan_markets()

    async def _scan_markets(self) -> None:
        markets = await self._fetch_polymarket()
        if not markets:
            return

        # Find significant markets
        significant = []
        for market in markets:
            question = market.get("question", "")
            prob_str = market.get("outcomePrices", ["0.5"])[0]
            try:
                prob = float(prob_str)
            except (ValueError, TypeError):
                continue

            # Track probability changes
            market_id = market.get("conditionId", question[:30])
            prev_prob = self._last_probs.get(market_id, prob)
            change = abs(prob - prev_prob)
            self._last_probs[market_id] = prob

            # Flag if notable
            if prob > 0.60 or prob < 0.15 or change > 0.08:
                significant.append({
                    "question": question,
                    "probability": prob,
                    "change": change,
                    "direction": "UP" if prob > prev_prob else "DOWN",
                })

        if not significant:
            return

        summary = "\n".join([
            f"- [{s['probability']:.0%}{' ↑' if s['direction']=='UP' else ' ↓'} +{s['change']:.0%}]: {s['question']}"
            for s in significant[:10]
        ])

        interpretation = await self.think(
            f"Interpret these prediction market signals for geopolitical/war implications:\n{summary}"
        )

        severity = AlertSeverity.YELLOW
        for s in significant:
            if s["probability"] > 0.75 or s["change"] > 0.15:
                severity = AlertSeverity.ORANGE
                break

        await self.report(
            content=f"PREDICTION MARKETS:\n{summary}\n\nSIGNIFICANCE:\n{interpretation}",
            domain=Domain.PREDICTION,
            severity=severity,
        )

    async def _fetch_polymarket(self) -> list[dict]:
        """Fetch active Polymarket markets."""
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.get(
                    "https://clob.polymarket.com/markets",
                    params={
                        "active": "true",
                        "limit": 50,
                        "tag_slug": "politics,war,geopolitics",
                    },
                    headers={"User-Agent": "Mozilla/5.0"},
                )
                if resp.status_code == 200:
                    return resp.json().get("data", [])
        except Exception:
            pass
        return []
