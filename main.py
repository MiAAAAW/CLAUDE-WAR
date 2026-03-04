"""
CLAUDE WAR: ONE IA ARMY
Main entry point.

Starts the army:
1. Infrastructure (Redis, PostgreSQL, ChromaDB)
2. War Room Commander (Opus — always on)
3. Auditor Agent (Sonnet — always on)
4. War Resources Agent / RH (Sonnet — always on)
5. Context Engine (monitoring feeds)
6. Initial scouts (Financial, OSINT, Prediction)
7. API server (optional — for dashboard)
"""

from __future__ import annotations

import asyncio
import os
import sys

import structlog
from dotenv import load_dotenv
from rich import print
from rich.console import Console
from rich.panel import Panel

load_dotenv()

from src.core.message_bus import MessageBus
from src.core.memory import VectorMemory, EpisodicMemory, AgentMemory
from src.core.agent_registry import AgentRegistry
from src.core.context_engine import ContextEngine
from src.core.schemas import AgentMessage, MessageType, AlertSeverity
from src.commander.war_room_commander import WarRoomCommander
from src.auditor.auditor_agent import AuditorAgent
from src.rh.war_resources_agent import WarResourcesAgent
from src.scouts.financial_scout import FinancialScout
from src.scouts.osint_scout import OsintScout
from src.scouts.prediction_scout import PredictionScout

console = Console()
logger = structlog.get_logger("claude_war")


async def banner() -> None:
    console.print(Panel(
        "[bold red]CLAUDE WAR: ONE IA ARMY[/bold red]\n"
        "[dim]Strategic Intelligence System — 2026[/dim]\n\n"
        "[yellow]Commander: claude-opus-4-6 (adaptive thinking)[/yellow]\n"
        "[blue]Brigade:   claude-sonnet-4-6[/blue]\n"
        "[green]Scouts:    claude-haiku-4-5[/green]",
        title="[bold white]WAR ROOM ONLINE[/bold white]",
        border_style="red",
    ))


async def build_memory(agent_id: str, vector: VectorMemory, episodic: EpisodicMemory) -> AgentMemory:
    return AgentMemory(agent_id=agent_id, vector=vector, episodic=episodic)


async def main() -> None:
    await banner()

    # ---- Infrastructure ----
    logger.info("Connecting infrastructure...")

    bus = MessageBus()
    await bus.connect()

    vector_mem   = VectorMemory()
    episodic_mem = EpisodicMemory()

    # Connect to DBs (fail gracefully if unavailable in dev)
    vector_mem.connect()
    await episodic_mem.connect()

    registry = AgentRegistry(bus=bus)

    # ---- Spawn Commander ----
    console.print("[bold red]► Spawning War Room Commander...[/bold red]")
    commander = WarRoomCommander()
    commander_memory = await build_memory(commander.id, vector_mem, episodic_mem)
    await commander.connect(bus=bus, memory=commander_memory)

    # ---- Spawn Auditor ----
    console.print("[bold blue]► Spawning Auditor Agent...[/bold blue]")
    auditor = AuditorAgent()
    auditor_memory = await build_memory(auditor.id, vector_mem, episodic_mem)
    await auditor.connect(bus=bus, memory=auditor_memory)

    # ---- Spawn RH Agent ----
    console.print("[bold blue]► Spawning War Resources Agent (RH)...[/bold blue]")
    rh = WarResourcesAgent(registry=registry)
    rh_memory = await build_memory(rh.id, vector_mem, episodic_mem)
    await rh.connect(bus=bus, memory=rh_memory)

    # RH subscribes to army management channel
    await bus.subscribe_army(rh._on_message)

    # ---- Spawn Initial Scouts ----
    console.print("[bold green]► Deploying initial scouts...[/bold green]")

    scouts = [
        FinancialScout(name="FinancialScout_Alpha", domain="financial", spawn_context="Monitor all financial war signals"),
        OsintScout(name="OsintScout_Alpha", domain="kinetic", spawn_context="Monitor military and geopolitical OSINT"),
        PredictionScout(name="PredictionScout_Alpha", domain="prediction", spawn_context="Monitor prediction markets for war signals"),
    ]

    for scout in scouts:
        scout_memory = await build_memory(scout.id, vector_mem, episodic_mem)
        await scout.connect(bus=bus, memory=scout_memory)

    # ---- Context Engine ----
    console.print("[bold yellow]► Starting Context Engine...[/bold yellow]")
    context_engine = ContextEngine(bus=bus, registry=registry)
    await context_engine.start()

    # ---- Launch all agent loops ----
    console.print("\n[bold white]► All agents online. War Room is active.[/bold white]\n")

    tasks = [
        asyncio.create_task(commander.run(), name="commander"),
        asyncio.create_task(auditor.run(),   name="auditor"),
        asyncio.create_task(rh.run(),        name="rh"),
        *[asyncio.create_task(s.run(), name=s.name) for s in scouts],
    ]

    # ---- Interactive console (basic) ----
    console.print("[dim]Type commands: 'briefing', 'army', 'quit'[/dim]\n")

    async def cli_loop():
        loop = asyncio.get_event_loop()
        while True:
            try:
                cmd = await loop.run_in_executor(None, lambda: input("WAR ROOM > "))
                cmd = cmd.strip().lower()

                if cmd == "quit":
                    console.print("[red]Shutting down...[/red]")
                    for t in tasks:
                        t.cancel()
                    break

                elif cmd == "briefing":
                    briefing = commander.get_latest_briefing()
                    if briefing:
                        console.print(Panel(
                            f"[bold]{briefing.severity.value}[/bold]\n\n{briefing.executive_summary}",
                            title="Latest Strategic Briefing",
                        ))
                    else:
                        console.print("[dim]No briefing generated yet. Collecting intelligence...[/dim]")

                elif cmd == "army":
                    await registry.refresh()
                    console.print(registry.army_summary())

                elif cmd.startswith("ask "):
                    query = cmd[4:]
                    await bus.publish(AgentMessage(
                        type=MessageType.TASK,
                        sender_id="cli",
                        sender_name="HumanOperator",
                        target_id=commander.id,
                        payload={"query": query},
                        severity=AlertSeverity.WHITE,
                    ))
                    console.print("[dim]Query sent to Commander. Check 'briefing' in 30s.[/dim]")

                elif cmd == "help":
                    console.print(
                        "Commands:\n"
                        "  briefing  — Latest strategic briefing\n"
                        "  army      — Army status\n"
                        "  ask <q>   — Send query to Commander\n"
                        "  quit      — Shutdown\n"
                    )
            except (EOFError, KeyboardInterrupt):
                break
            except Exception as exc:
                console.print(f"[red]CLI error: {exc}[/red]")

    # Run CLI + agents
    try:
        await asyncio.gather(cli_loop(), *tasks, return_exceptions=True)
    except KeyboardInterrupt:
        console.print("\n[red]War Room shutting down.[/red]")
    finally:
        # Cleanup
        await context_engine.stop()
        await bus.disconnect()
        await episodic_mem.disconnect()


if __name__ == "__main__":
    structlog.configure(
        processors=[
            structlog.processors.TimeStamper(fmt="%H:%M:%S"),
            structlog.dev.ConsoleRenderer(),
        ],
    )

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[red]CLAUDE WAR terminated.[/red]")
        sys.exit(0)
