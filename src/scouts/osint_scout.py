"""
CLAUDE WAR: ONE IA ARMY
OSINT Scout — open-source intelligence collection (military/geopolitical).
"""

from __future__ import annotations

import os

import httpx

from ..core.base_agent import AgentBase
from ..core.schemas import AgentConfig, AgentMessage, AgentTier, AlertSeverity, Domain, MessageType


class OsintScout(AgentBase):
    """
    Open-source intelligence scout.
    Monitors conflict tracking, military movements, geopolitical news.
    """

    def __init__(
        self,
        name: str = "OsintScout",
        domain: str = "kinetic",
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

    def _system_prompt(self) -> str:
        return f"""You are OsintScout of CLAUDE WAR: ONE IA ARMY.

Domain: Military/Geopolitical OSINT
Context: {self.spawn_context}

YOUR SOURCES (public):
- ACLED (conflict data)
- Military movement reports
- Government announcements
- Satellite imagery reports (news)
- Official military statements

WHAT YOU FLAG:
- Troop movements and concentrations
- Artillery/missile activity
- Airspace closures
- Naval movements
- Ceasefire violations
- Nuclear/biological alerts
- Leadership changes (coup risk)

Be brief. Numbers > vague statements. Confirm sources when possible."""

    async def handle(self, message: AgentMessage) -> None:
        if message.type == MessageType.TASK:
            task = message.payload.get("task", "")
            scenario = message.payload.get("scenario", {})
            query = task or scenario.get("summary", "Scan for military movements and geopolitical conflicts")
            await self._scan_osint(query)

    async def on_idle(self) -> None:
        await self._scan_osint("Latest military movements, conflicts, and geopolitical tensions worldwide")

    async def _scan_osint(self, query: str) -> None:
        """Scan OSINT sources."""
        raw_intel = await self._fetch_from_sources()

        result = await self.think(
            prompt=f"Query: {query}\n\nAnalyze this OSINT and extract key military/geopolitical signals:\n{raw_intel}",
        )

        severity = self._classify_severity(result)
        await self.report(
            content=result,
            domain=Domain.KINETIC,
            severity=severity,
        )

    async def _fetch_from_sources(self) -> str:
        """Fetch from public OSINT sources."""
        sources = []

        # Try Reuters world news RSS
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                feeds = [
                    "https://feeds.reuters.com/reuters/worldNews",
                    "https://feeds.bbci.co.uk/news/world/rss.xml",
                ]
                for feed_url in feeds:
                    resp = await client.get(
                        feed_url,
                        headers={"User-Agent": "Mozilla/5.0"},
                    )
                    if resp.status_code == 200:
                        import re
                        items = re.findall(r'<item>(.*?)</item>', resp.text, re.DOTALL)
                        for item in items[:10]:
                            title = re.search(r'<title>(.*?)</title>', item)
                            if title:
                                text = re.sub(r'<[^>]+>|<!\[CDATA\[|\]\]>', '', title.group(1)).strip()
                                if text:
                                    sources.append(text)
        except Exception:
            pass

        # Try ACLED API if key available
        acled_key = os.getenv("ACLED_API_KEY", "")
        acled_email = os.getenv("ACLED_EMAIL", "")
        if acled_key and acled_email:
            try:
                async with httpx.AsyncClient(timeout=10) as client:
                    resp = await client.get(
                        "https://api.acleddata.com/acled/read/",
                        params={
                            "key":      acled_key,
                            "email":    acled_email,
                            "limit":    10,
                            "fields":   "country|event_type|actor1|notes|fatalities",
                        },
                    )
                    if resp.status_code == 200:
                        data = resp.json()
                        for event in data.get("data", []):
                            sources.append(
                                f"ACLED: {event.get('country')} — {event.get('event_type')}: "
                                f"{event.get('notes', '')[:100]} (fatalities: {event.get('fatalities', 0)})"
                            )
            except Exception:
                pass

        if sources:
            return "\n".join(sources[:20])
        return "No OSINT feeds available at this time."

    def _classify_severity(self, content: str) -> AlertSeverity:
        content_lower = content.lower()
        if any(w in content_lower for w in ["nuclear", "wmd", "mass casualty", "invasion"]):
            return AlertSeverity.RED
        if any(w in content_lower for w in ["missile", "airstrike", "escalation", "mobilization"]):
            return AlertSeverity.ORANGE
        if any(w in content_lower for w in ["tension", "troops", "exercise", "conflict"]):
            return AlertSeverity.YELLOW
        return AlertSeverity.WHITE
