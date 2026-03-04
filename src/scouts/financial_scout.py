"""
CLAUDE WAR: ONE IA ARMY
Financial Scout — markets, commodities, crypto, forex signals.
"""

from __future__ import annotations

import asyncio
import os
from typing import Optional

import httpx

from ..core.base_agent import AgentBase
from ..core.schemas import AgentConfig, AgentMessage, AgentTier, AlertSeverity, Domain, MessageType


class FinancialScout(AgentBase):
    """
    Monitors financial markets for war signals.
    Gold spikes = fear. VIX spikes = market panic.
    Oil spikes = geopolitical risk. Crypto = capital flight.
    """

    WATCHLIST = {
        "^VIX":    "Volatility Index (Fear gauge)",
        "GC=F":    "Gold (Safe haven)",
        "CL=F":    "Crude Oil (Geopolitical risk)",
        "^GSPC":   "S&P 500 (Market confidence)",
        "DX-Y.NYB": "US Dollar Index (Reserve currency)",
        "BTC-USD": "Bitcoin (Capital flight / digital gold)",
    }

    def __init__(
        self,
        name: str = "FinancialScout",
        domain: str = "financial",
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
        self._last_prices: dict[str, float] = {}

    def _system_prompt(self) -> str:
        return """You are FinancialScout of CLAUDE WAR: ONE IA ARMY.

You monitor financial markets for geopolitical and war signals.

KEY SIGNALS:
- VIX > 30: High fear (ORANGE)
- VIX > 40: Crisis-level fear (RED)
- Gold > +3%/day: Safe haven demand (YELLOW+)
- Oil > +5%/day: Geopolitical supply shock (ORANGE)
- DXY > +2%: Flight to dollar (YELLOW)
- S&P -3%: Market stress (ORANGE)
- Bitcoin +10%: Capital flight / inflation hedge (YELLOW)

Cross-signal correlations:
- Gold UP + Oil UP + Stocks DOWN = War/conflict risk
- Gold UP + Dollar DOWN = Inflation/crisis
- All down simultaneously = Systemic shock

Be specific about numbers. Give the war interpretation, not just financial."""

    async def handle(self, message: AgentMessage) -> None:
        if message.type == MessageType.TASK:
            await self._scan_markets()

    async def on_idle(self) -> None:
        """Scan markets periodically."""
        await self._scan_markets()
        await asyncio.sleep(60)   # Don't spam Yahoo Finance

    async def _scan_markets(self) -> None:
        """Fetch and analyze market data."""
        prices = await self._fetch_prices()
        if not prices:
            return

        # Build signal summary
        signals = []
        max_severity = AlertSeverity.WHITE

        for symbol, price in prices.items():
            prev = self._last_prices.get(symbol, price)
            if prev == 0:
                continue
            change_pct = (price - prev) / prev * 100

            if abs(change_pct) > 1.5:
                severity = self._price_severity(symbol, change_pct, price)
                signals.append({
                    "symbol":   symbol,
                    "desc":     self.WATCHLIST.get(symbol, symbol),
                    "price":    price,
                    "change":   change_pct,
                    "severity": severity.value,
                })
                if self._severity_rank(severity) > self._severity_rank(max_severity):
                    max_severity = severity

        self._last_prices = prices

        if not signals:
            return

        # Ask Claude to interpret
        signals_text = "\n".join([
            f"- {s['desc']} ({s['symbol']}): ${s['price']:.2f} ({s['change']:+.1f}%) [{s['severity']}]"
            for s in signals
        ])

        interpretation = await self.think(
            f"Interpret these market signals from a geopolitical warfare perspective:\n{signals_text}"
        )

        await self.report(
            content=f"FINANCIAL SIGNALS:\n{signals_text}\n\nINTERPRETATION:\n{interpretation}",
            domain=Domain.FINANCIAL,
            severity=max_severity,
        )

    async def _fetch_prices(self) -> dict[str, float]:
        """Fetch current prices from Yahoo Finance."""
        prices = {}
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                tasks = []
                for symbol in self.WATCHLIST:
                    tasks.append(self._fetch_single(client, symbol))
                results = await asyncio.gather(*tasks, return_exceptions=True)
                for symbol, result in zip(self.WATCHLIST, results):
                    if isinstance(result, float):
                        prices[symbol] = result
        except Exception as exc:
            self._log.warning("Market fetch error", error=str(exc))
        return prices

    async def _fetch_single(self, client: httpx.AsyncClient, symbol: str) -> float:
        try:
            resp = await client.get(
                f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}",
                params={"interval": "1d", "range": "1d"},
                headers={"User-Agent": "Mozilla/5.0"},
            )
            if resp.status_code == 200:
                data = resp.json()
                meta = data.get("chart", {}).get("result", [{}])[0].get("meta", {})
                return float(meta.get("regularMarketPrice", 0))
        except Exception:
            pass
        return 0.0

    def _price_severity(self, symbol: str, change_pct: float, price: float) -> AlertSeverity:
        """Map price changes to severity."""
        abs_change = abs(change_pct)
        if symbol == "^VIX":
            if price > 40:   return AlertSeverity.RED
            if price > 30:   return AlertSeverity.ORANGE
            if price > 25:   return AlertSeverity.YELLOW
        elif symbol == "GC=F":
            if abs_change > 5: return AlertSeverity.ORANGE
            if abs_change > 3: return AlertSeverity.YELLOW
        elif symbol == "CL=F":
            if abs_change > 8: return AlertSeverity.RED
            if abs_change > 5: return AlertSeverity.ORANGE
            if abs_change > 3: return AlertSeverity.YELLOW
        else:
            if abs_change > 5: return AlertSeverity.ORANGE
            if abs_change > 3: return AlertSeverity.YELLOW
        return AlertSeverity.WHITE

    def _severity_rank(self, s: AlertSeverity) -> int:
        return {AlertSeverity.WHITE: 0, AlertSeverity.YELLOW: 1,
                AlertSeverity.ORANGE: 2, AlertSeverity.RED: 3, AlertSeverity.BLACK: 4}.get(s, 0)
