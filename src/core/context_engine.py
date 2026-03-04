"""
CLAUDE WAR: ONE IA ARMY
Context Engine — detects world state changes and triggers agent spawning.

The engine continuously monitors world state and determines when
new scenarios require new agents or when existing ones should be retired.
"""

from __future__ import annotations

import asyncio
import os
from datetime import datetime
from typing import Optional

import httpx
import structlog

from .schemas import (
    AlertSeverity, Domain, WorldEvent, AgentMessage, MessageType
)
from .message_bus import MessageBus
from .agent_registry import AgentRegistry

logger = structlog.get_logger(__name__)


class ContextEngine:
    """
    The eyes and ears of the system.

    Responsibilities:
    1. Monitor real-world feeds (news, markets, OSINT)
    2. Detect new scenarios and domain shifts
    3. Calculate severity levels
    4. Notify RH Agent when new deployments are needed
    5. Track world state for Commander briefings
    """

    def __init__(self, bus: MessageBus, registry: AgentRegistry):
        self._bus      = bus
        self._registry = registry
        self._world_state: dict[str, WorldEvent] = {}
        self._running  = False
        self._interval = int(os.getenv("HEARTBEAT_INTERVAL", "30"))

    async def start(self) -> None:
        """Start the monitoring loop."""
        self._running = True
        logger.info("ContextEngine started", interval=self._interval)
        asyncio.create_task(self._monitor_loop())

    async def stop(self) -> None:
        self._running = False

    async def _monitor_loop(self) -> None:
        """Main monitoring loop."""
        while self._running:
            try:
                events = await self._gather_world_state()
                for event in events:
                    await self._process_event(event)

                await self._registry.refresh()
                await asyncio.sleep(self._interval)
            except Exception as exc:
                logger.error("ContextEngine error", error=str(exc))
                await asyncio.sleep(self._interval)

    async def _gather_world_state(self) -> list[WorldEvent]:
        """
        Gather intelligence from all available feeds.
        Returns list of WorldEvent objects.
        """
        events = []

        # Gather from each feed concurrently
        tasks = [
            self._fetch_news(),
            self._fetch_markets(),
            self._fetch_polymarket(),
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        for result in results:
            if isinstance(result, list):
                events.extend(result)
            elif isinstance(result, Exception):
                logger.warning("Feed fetch error", error=str(result))

        return events

    async def _fetch_news(self) -> list[WorldEvent]:
        """Fetch news headlines (NewsAPI or RSS fallback)."""
        api_key = os.getenv("NEWS_API_KEY", "")
        events = []

        if not api_key:
            # Use free RSS feeds as fallback
            rss_sources = [
                "https://feeds.reuters.com/reuters/topNews",
                "https://rss.cnn.com/rss/edition.rss",
            ]
            for url in rss_sources:
                try:
                    async with httpx.AsyncClient(timeout=10) as client:
                        resp = await client.get(url)
                        if resp.status_code == 200:
                            events.extend(self._parse_rss(resp.text))
                except Exception:
                    pass
            return events

        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.get(
                    "https://newsapi.org/v2/top-headlines",
                    params={
                        "apiKey": api_key,
                        "language": "en",
                        "pageSize": 20,
                    },
                )
                if resp.status_code == 200:
                    data = resp.json()
                    for article in data.get("articles", []):
                        severity = self._classify_severity(
                            article.get("title", "") + " " + article.get("description", "")
                        )
                        events.append(WorldEvent(
                            domain=self._classify_domain(article.get("title", "")),
                            title=article.get("title", ""),
                            summary=article.get("description", ""),
                            severity=severity,
                            source=article.get("source", {}).get("name", "NewsAPI"),
                            raw_data=article,
                            confidence=0.7,
                        ))
        except Exception as exc:
            logger.warning("NewsAPI fetch failed", error=str(exc))

        return events

    async def _fetch_markets(self) -> list[WorldEvent]:
        """Fetch market data for anomaly detection."""
        events = []
        try:
            # Yahoo Finance (no API key needed)
            symbols = ["^VIX", "GC=F", "CL=F", "^GSPC", "DX-Y.NYB"]
            async with httpx.AsyncClient(timeout=10) as client:
                for symbol in symbols:
                    resp = await client.get(
                        f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}",
                        params={"interval": "1d", "range": "1d"},
                        headers={"User-Agent": "Mozilla/5.0"},
                    )
                    if resp.status_code == 200:
                        data = resp.json()
                        meta = data.get("chart", {}).get("result", [{}])[0].get("meta", {})
                        price = meta.get("regularMarketPrice", 0)
                        prev  = meta.get("previousClose", price)
                        change_pct = ((price - prev) / prev * 100) if prev else 0

                        if abs(change_pct) > 3:  # >3% move is notable
                            severity = AlertSeverity.ORANGE if abs(change_pct) > 5 else AlertSeverity.YELLOW
                            events.append(WorldEvent(
                                domain=Domain.FINANCIAL,
                                title=f"{symbol} moved {change_pct:+.1f}%",
                                summary=f"{symbol}: ${price:.2f} ({change_pct:+.1f}% from ${prev:.2f})",
                                severity=severity,
                                source="Yahoo Finance",
                                raw_data={"symbol": symbol, "price": price, "change_pct": change_pct},
                                confidence=0.95,
                            ))
        except Exception as exc:
            logger.warning("Markets fetch failed", error=str(exc))
        return events

    async def _fetch_polymarket(self) -> list[WorldEvent]:
        """Fetch prediction market signals from Polymarket."""
        events = []
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.get(
                    "https://clob.polymarket.com/markets",
                    params={"active": "true", "limit": 20},
                    headers={"User-Agent": "Mozilla/5.0"},
                )
                if resp.status_code == 200:
                    markets = resp.json()
                    for market in markets.get("data", []):
                        question = market.get("question", "")
                        prob = float(market.get("outcomePrices", ["0.5"])[0])

                        # Extreme probabilities (>80% or <20%) are signal-worthy
                        if prob > 0.80 or prob < 0.20:
                            events.append(WorldEvent(
                                domain=Domain.PREDICTION,
                                title=f"Polymarket: {question}",
                                summary=f"Market probability: {prob:.0%}",
                                severity=AlertSeverity.YELLOW,
                                source="Polymarket",
                                raw_data=market,
                                confidence=0.85,
                            ))
        except Exception as exc:
            logger.debug("Polymarket fetch failed (may be normal)", error=str(exc))
        return events

    def _parse_rss(self, content: str) -> list[WorldEvent]:
        """Parse RSS feed to WorldEvents."""
        import re
        events = []
        items = re.findall(r'<item>(.*?)</item>', content, re.DOTALL)
        for item in items[:10]:
            title_match = re.search(r'<title>(.*?)</title>', item)
            desc_match  = re.search(r'<description>(.*?)</description>', item)
            title = title_match.group(1) if title_match else ""
            desc  = desc_match.group(1) if desc_match else ""
            title = re.sub(r'<[^>]+>|<!\[CDATA\[|\]\]>', '', title).strip()
            desc  = re.sub(r'<[^>]+>|<!\[CDATA\[|\]\]>', '', desc).strip()
            if title:
                events.append(WorldEvent(
                    domain=self._classify_domain(title),
                    title=title,
                    summary=desc,
                    severity=self._classify_severity(title + " " + desc),
                    source="RSS",
                    confidence=0.6,
                ))
        return events

    def _classify_domain(self, text: str) -> Domain:
        """Keyword-based domain classification."""
        text_lower = text.lower()
        keywords = {
            Domain.KINETIC:      ["military", "missile", "strike", "troops", "war", "attack", "bomb"],
            Domain.CYBER:        ["hack", "cyber", "ransomware", "malware", "breach", "vulnerability"],
            Domain.COGNITIVE:    ["disinformation", "propaganda", "narrative", "deepfake", "influence"],
            Domain.ECONOMIC:     ["sanctions", "tariff", "trade war", "recession", "gdp", "economy"],
            Domain.FINANCIAL:    ["market", "stock", "crypto", "bitcoin", "gold", "dollar", "fed"],
            Domain.NUCLEAR:      ["nuclear", "nuke", "radiation", "enrichment", "warhead"],
            Domain.BIOLOGICAL:   ["bioweapon", "pandemic", "outbreak", "virus", "pathogen"],
            Domain.AUTONOMOUS:   ["drone", "autonomous", "robot", "swarm", "uav"],
            Domain.SPATIAL:      ["satellite", "space", "orbit", "gps", "starlink"],
            Domain.PREDICTION:   ["polymarket", "prediction", "forecast", "odds", "probability"],
        }
        for domain, words in keywords.items():
            if any(w in text_lower for w in words):
                return domain
        return Domain.INFORMATION

    def _classify_severity(self, text: str) -> AlertSeverity:
        """Keyword-based severity classification."""
        text_lower = text.lower()
        black_words  = ["nuclear launch", "world war", "existential", "extinction"]
        red_words    = ["missile strike", "invasion", "nuclear threat", "biological attack", "power grid"]
        orange_words = ["military escalation", "assassination", "coup", "market crash", "cyber attack"]
        yellow_words = ["tension", "conflict", "protest", "sanction", "recession risk"]

        if any(w in text_lower for w in black_words):  return AlertSeverity.BLACK
        if any(w in text_lower for w in red_words):    return AlertSeverity.RED
        if any(w in text_lower for w in orange_words): return AlertSeverity.ORANGE
        if any(w in text_lower for w in yellow_words): return AlertSeverity.YELLOW
        return AlertSeverity.WHITE

    async def _process_event(self, event: WorldEvent) -> None:
        """Process a detected event and notify the army."""
        event_key = f"{event.domain}:{event.title[:50]}"

        # Deduplicate — don't re-process same event
        if event_key in self._world_state:
            return

        self._world_state[event_key] = event

        # Only notify for meaningful events
        if event.severity == AlertSeverity.WHITE:
            return

        logger.info(
            "New world event detected",
            domain=event.domain,
            severity=event.severity,
            title=event.title[:80],
        )

        # Notify RH Agent to assess and dispatch
        await self._bus.publish_to_army(AgentMessage(
            type=MessageType.TASK,
            sender_id="context_engine",
            sender_name="ContextEngine",
            domain=event.domain,
            payload={
                "scenario": {
                    "type":        "world_event",
                    "domain":      event.domain.value if hasattr(event.domain, 'value') else str(event.domain),
                    "title":       event.title,
                    "summary":     event.summary,
                    "severity":    event.severity.value,
                    "confidence":  event.confidence,
                    "source":      event.source,
                    "timestamp":   event.timestamp.isoformat(),
                }
            },
            severity=event.severity,
        ))

    def get_world_state(self) -> dict:
        """Get current world state summary."""
        return {
            "total_events":   len(self._world_state),
            "by_domain":      {},
            "by_severity":    {},
            "latest_events":  [
                {
                    "title":    e.title,
                    "domain":   e.domain.value if hasattr(e.domain, 'value') else str(e.domain),
                    "severity": e.severity.value,
                }
                for e in list(self._world_state.values())[-10:]
            ],
        }
