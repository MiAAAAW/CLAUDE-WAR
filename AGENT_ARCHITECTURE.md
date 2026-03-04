# AGENT ARCHITECTURE — CLAUDE WAR: ONE IA ARMY
> Arquitectura técnica pura. Sin conceptos. Solo estructura.
> Principio central: los agentes no son fijos — nacen, crecen y mueren con el contexto.

---

## PRINCIPIO DE DISEÑO FUNDAMENTAL

```
SISTEMA TRADICIONAL:          CLAUDE WAR:
Agentes fijos predefinidos    Agentes que nacen del contexto
Lista estática de roles       Registry dinámico y vivo
"Tenemos 24 agentes"          "Tenemos N agentes — N cambia"
Capacidades hardcodeadas      Capacidades que emergen
```

Si aparece un nuevo conflicto, una nueva tecnología, un nuevo mercado —
el sistema **detecta la necesidad y spawna el agente correspondiente**.
Sin intervención humana. Sin reconfiguración manual.

---

## JERARQUÍA DE CLASES DE AGENTES

```
AgentBase (abstracto)
│
├── CommanderAgent
│   └── WarRoomCommander (singleton)
│
├── BrigadeAgent
│   ├── IntelBrigadeLeader
│   ├── FinanceBrigadeLeader
│   ├── PredictionBrigadeLeader
│   ├── GuerrillaBrigadeLeader
│   ├── SurvivalBrigadeLeader
│   ├── CyberBrigadeLeader
│   ├── CognitiveBrigadeLeader
│   └── [spawned dynamically as needed]
│
├── ScoutAgent
│   ├── OsintScout
│   ├── MarketScout
│   ├── SentimentScout
│   └── [spawned dynamically as needed]
│
├── AnalystAgent
│   ├── CorrelationAnalyst
│   ├── RiskAnalyst
│   ├── ScenarioAnalyst
│   └── [spawned dynamically as needed]
│
└── SpecialistAgent
    ├── CounterAiAgent
    ├── FuturesAgent
    ├── ExtremeOptionsAgent
    └── [spawned dynamically as needed]
```

---

## BASE AGENT — CLASE RAÍZ

```python
# src/core/base_agent.py

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional
from uuid import UUID, uuid4
from datetime import datetime
import asyncio

class AgentStatus(Enum):
    SPAWNING   = "spawning"
    IDLE       = "idle"
    ACTIVE     = "active"
    THINKING   = "thinking"
    WAITING    = "waiting"
    MERGING    = "merging"
    RETIRING   = "retiring"
    DEAD       = "dead"

class AgentTier(Enum):
    COMMANDER  = 0   # WarRoomCommander — único
    BRIGADE    = 1   # Líderes de frente
    SCOUT      = 2   # Recolectores de datos
    ANALYST    = 3   # Procesadores de datos
    SPECIALIST = 4   # Capacidades únicas

@dataclass
class AgentConfig:
    model: str = "claude-haiku-4-5-20251001"   # default: haiku (eficiencia)
    max_tokens: int = 4096
    temperature: float = 0.3
    memory_limit: int = 50                      # mensajes en contexto
    spawn_threshold: float = 0.75               # confianza mínima para spawnar sub-agente
    retire_after_idle: int = 3600               # segundos idle antes de auto-retiro

@dataclass
class AgentMemory:
    short_term: list[dict] = field(default_factory=list)   # contexto inmediato
    working: dict = field(default_factory=dict)             # estado de trabajo actual
    episodic: list[dict] = field(default_factory=list)      # eventos importantes

class AgentBase(ABC):
    def __init__(
        self,
        name: str,
        domain: str,
        tier: AgentTier,
        config: AgentConfig = None,
        parent_id: Optional[UUID] = None,
        spawn_context: Optional[str] = None,   # POR QUÉ fue creado
    ):
        self.id = uuid4()
        self.name = name
        self.domain = domain
        self.tier = tier
        self.config = config or AgentConfig()
        self.parent_id = parent_id
        self.spawn_context = spawn_context      # contexto que lo hizo nacer
        self.status = AgentStatus.SPAWNING
        self.memory = AgentMemory()
        self.children: list[UUID] = []
        self.born_at = datetime.utcnow()
        self.last_active = datetime.utcnow()
        self.spawn_count = 0                    # cuántos sub-agentes ha creado
        self._bus = None                        # MessageBus — inyectado al registrar

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    async def initialize(self) -> None:
        """Preparación antes de operar. Override para lógica de inicio."""
        self.status = AgentStatus.IDLE

    async def run(self) -> None:
        """Bucle principal del agente."""
        await self.initialize()
        while self.status not in (AgentStatus.RETIRING, AgentStatus.DEAD):
            try:
                message = await self._bus.receive(self.id)
                if message:
                    await self.handle(message)
                else:
                    await self.on_idle()
                    await asyncio.sleep(1)
            except Exception as e:
                await self.on_error(e)

    async def retire(self) -> None:
        """Retiro limpio: persiste memoria importante, notifica al padre."""
        self.status = AgentStatus.RETIRING
        await self._persist_important_memory()
        if self.parent_id:
            await self._bus.publish(AgentMessage(
                sender_id=self.id,
                target_id=self.parent_id,
                type=MessageType.RETIREMENT_NOTICE,
                payload={"final_report": await self.generate_final_report()}
            ))
        self.status = AgentStatus.DEAD

    # ── Core Behavior ─────────────────────────────────────────────────────────

    @abstractmethod
    async def handle(self, message: "AgentMessage") -> None:
        """Procesa un mensaje entrante. Cada agente define su lógica."""
        pass

    @abstractmethod
    async def on_idle(self) -> None:
        """Qué hace el agente cuando no hay mensajes (monitoreo proactivo)."""
        pass

    async def think(self, prompt: str, context: list[dict] = None) -> str:
        """Llama a Claude con el contexto acumulado del agente."""
        from anthropic import AsyncAnthropic
        client = AsyncAnthropic()
        messages = (context or []) + self.memory.short_term + [
            {"role": "user", "content": prompt}
        ]
        self.status = AgentStatus.THINKING
        response = await client.messages.create(
            model=self.config.model,
            max_tokens=self.config.max_tokens,
            system=self._system_prompt(),
            messages=messages[-self.config.memory_limit:]  # ventana de contexto
        )
        self.status = AgentStatus.ACTIVE
        result = response.content[0].text
        self._update_short_term(prompt, result)
        return result

    # ── Spawning — el corazón del sistema dinámico ─────────────────────────────

    async def spawn_child(
        self,
        agent_class: type,
        name: str,
        domain: str,
        spawn_context: str,
        config: AgentConfig = None,
    ) -> "AgentBase":
        """
        Crea un sub-agente porque el contexto lo requiere.
        El agente hijo hereda el tier del padre - 1 (más especializado).
        """
        child = agent_class(
            name=name,
            domain=domain,
            tier=AgentTier(self.tier.value + 1),
            config=config or AgentConfig(),
            parent_id=self.id,
            spawn_context=spawn_context,
        )
        child._bus = self._bus
        self.children.append(child.id)
        self.spawn_count += 1
        await self._bus.register(child)
        await self._bus.publish(AgentMessage(
            sender_id=self.id,
            target_id=None,           # broadcast al Commander
            type=MessageType.SPAWN_NOTICE,
            payload={
                "child_id": str(child.id),
                "child_name": child.name,
                "spawn_context": spawn_context,
            }
        ))
        asyncio.create_task(child.run())
        return child

    async def should_spawn(self, context: str) -> bool:
        """
        Decide si el contexto actual justifica crear un nuevo sub-agente.
        Usa el propio LLM para decidir.
        """
        decision = await self.think(
            f"""Given this new context: "{context}"
            Do you need a specialized sub-agent to handle this properly?
            Answer with JSON: {{"spawn": true/false, "reason": "...", "agent_name": "...", "agent_domain": "..."}}
            Only spawn if truly necessary. Spawn threshold: {self.config.spawn_threshold}"""
        )
        import json
        try:
            parsed = json.loads(decision)
            return parsed.get("spawn", False), parsed
        except:
            return False, {}

    # ── Memory ────────────────────────────────────────────────────────────────

    def _update_short_term(self, prompt: str, response: str) -> None:
        self.memory.short_term.append({"role": "user", "content": prompt})
        self.memory.short_term.append({"role": "assistant", "content": response})
        # Mantener ventana de contexto
        if len(self.memory.short_term) > self.config.memory_limit * 2:
            self.memory.short_term = self.memory.short_term[-self.config.memory_limit * 2:]

    async def _persist_important_memory(self) -> None:
        """Override para persistir en vector DB lo que vale guardar."""
        pass

    async def generate_final_report(self) -> dict:
        return {"agent": self.name, "domain": self.domain, "summary": "retired"}

    # ── Helpers ───────────────────────────────────────────────────────────────

    @abstractmethod
    def _system_prompt(self) -> str:
        """Prompt de sistema que define la identidad del agente."""
        pass

    async def on_error(self, error: Exception) -> None:
        await self._bus.publish(AgentMessage(
            sender_id=self.id,
            target_id=None,
            type=MessageType.ERROR,
            payload={"error": str(error), "agent": self.name}
        ))
```

---

## MESSAGE BUS — COMUNICACIÓN ENTRE AGENTES

```python
# src/core/message_bus.py

from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Any
from uuid import UUID
import asyncio
import json

class MessageType(Enum):
    # Operacionales
    TASK           = "task"           # Asignar trabajo
    RESULT         = "result"         # Entregar resultado
    QUERY          = "query"          # Pedir información
    RESPONSE       = "response"       # Responder query
    # Eventos del sistema
    SPAWN_NOTICE   = "spawn_notice"   # Nuevo agente creado
    RETIREMENT_NOTICE = "retirement"  # Agente se retira
    ERROR          = "error"          # Error en agente
    # Alertas
    ALERT          = "alert"          # Alerta de dominio
    CRITICAL       = "critical"       # Alerta crítica — va directo al Commander
    # Coordinación
    BROADCAST      = "broadcast"      # A todos los agentes
    COALITION      = "coalition"      # A un grupo de agentes

class AlertSeverity(Enum):
    GREEN    = 1   # Informativo
    YELLOW   = 2   # Atención
    ORANGE   = 3   # Urgente
    RED      = 4   # Crítico
    BLACK    = 5   # Existencial

@dataclass
class AgentMessage:
    sender_id: UUID
    type: MessageType
    payload: dict
    target_id: Optional[UUID] = None    # None = Commander recibe
    severity: AlertSeverity = AlertSeverity.GREEN
    reply_to: Optional[UUID] = None     # Para threading de conversaciones
    ttl: int = 300                      # segundos antes de expirar

class MessageBus:
    """
    Bus central de mensajes. Redis bajo el capó para persistencia y distribución.
    """
    def __init__(self, redis_client):
        self._redis = redis_client
        self._registry: dict[UUID, AgentBase] = {}
        self._queues: dict[UUID, asyncio.Queue] = {}
        self._commander_id: Optional[UUID] = None

    async def register(self, agent: "AgentBase") -> None:
        agent._bus = self
        self._registry[agent.id] = agent
        self._queues[agent.id] = asyncio.Queue()
        if agent.tier == AgentTier.COMMANDER:
            self._commander_id = agent.id

    async def publish(self, message: AgentMessage) -> None:
        target = message.target_id or self._commander_id
        if target and target in self._queues:
            await self._queues[target].put(message)
        # Persistir en Redis para historial
        await self._redis.lpush(
            f"messages:{target}",
            json.dumps({**message.__dict__, "sender_id": str(message.sender_id)})
        )

    async def receive(self, agent_id: UUID, timeout: float = 1.0) -> Optional[AgentMessage]:
        try:
            return await asyncio.wait_for(
                self._queues[agent_id].get(),
                timeout=timeout
            )
        except asyncio.TimeoutError:
            return None

    async def broadcast(self, message: AgentMessage) -> None:
        for agent_id in self._queues:
            await self._queues[agent_id].put(message)

    def get_active_agents(self) -> list[dict]:
        return [
            {
                "id": str(a.id),
                "name": a.name,
                "domain": a.domain,
                "tier": a.tier.name,
                "status": a.status.name,
                "spawn_context": a.spawn_context,
                "children": len(a.children),
            }
            for a in self._registry.values()
            if a.status != AgentStatus.DEAD
        ]
```

---

## AGENT REGISTRY — REGISTRO VIVO DE AGENTES

```python
# src/core/agent_registry.py

class AgentRegistry:
    """
    El registro vivo del ejército.
    En cualquier momento refleja exactamente qué agentes existen y por qué.
    """
    def __init__(self, db, bus: MessageBus):
        self._db = db
        self._bus = bus
        self._agents: dict[UUID, AgentBase] = {}

    async def spawn(
        self,
        agent_class: type,
        name: str,
        domain: str,
        spawn_context: str,
        tier: AgentTier,
        parent_id: Optional[UUID] = None,
        model: str = "claude-haiku-4-5-20251001",
    ) -> AgentBase:
        agent = agent_class(
            name=name,
            domain=domain,
            tier=tier,
            config=AgentConfig(model=model),
            parent_id=parent_id,
            spawn_context=spawn_context,
        )
        await self._bus.register(agent)
        self._agents[agent.id] = agent
        await self._persist_spawn(agent)
        asyncio.create_task(agent.run())
        return agent

    async def retire(self, agent_id: UUID) -> None:
        if agent_id in self._agents:
            await self._agents[agent_id].retire()
            del self._agents[agent_id]

    def get_by_domain(self, domain: str) -> list[AgentBase]:
        return [a for a in self._agents.values() if a.domain == domain]

    def get_by_tier(self, tier: AgentTier) -> list[AgentBase]:
        return [a for a in self._agents.values() if a.tier == tier]

    def snapshot(self) -> dict:
        """Estado completo del ejército en este momento."""
        return {
            "total_agents": len(self._agents),
            "by_tier": {
                tier.name: len(self.get_by_tier(tier))
                for tier in AgentTier
            },
            "agents": [
                {
                    "name": a.name,
                    "domain": a.domain,
                    "tier": a.tier.name,
                    "status": a.status.name,
                    "born_at": a.born_at.isoformat(),
                    "spawn_context": a.spawn_context,
                }
                for a in self._agents.values()
            ]
        }

    async def _persist_spawn(self, agent: AgentBase) -> None:
        await self._db.execute(
            """INSERT INTO agents (id, name, domain, tier, spawn_context, parent_id, born_at)
               VALUES ($1,$2,$3,$4,$5,$6,$7)""",
            agent.id, agent.name, agent.domain,
            agent.tier.name, agent.spawn_context,
            agent.parent_id, agent.born_at
        )
```

---

## CONTEXT ENGINE — EL QUE DECIDE CUÁNDO NACER

```python
# src/core/context_engine.py

class ContextEngine:
    """
    Monitorea el contexto global y determina qué agentes
    deben nacer, crecer o retirarse.
    El sistema de evolución del ejército.
    """
    def __init__(self, registry: AgentRegistry, bus: MessageBus):
        self._registry = registry
        self._bus = bus
        self._known_domains: set[str] = set()

    async def evaluate(self, world_state: dict) -> None:
        """
        Llamado periódicamente. Evalúa si el estado del mundo
        justifica cambios en la composición del ejército.
        """
        new_domains = await self._detect_new_domains(world_state)
        for domain in new_domains:
            if domain not in self._known_domains:
                await self._spawn_domain_agent(domain, world_state)
                self._known_domains.add(domain)

        await self._evaluate_retirement(world_state)
        await self._evaluate_scaling(world_state)

    async def _detect_new_domains(self, world_state: dict) -> list[str]:
        """
        Usa Claude para detectar si hay dominios emergentes
        que ningún agente actual cubre.
        """
        from anthropic import AsyncAnthropic
        client = AsyncAnthropic()
        current_domains = list(self._known_domains)
        response = await client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1024,
            messages=[{
                "role": "user",
                "content": f"""Current world state: {world_state}
                Current agent domains covered: {current_domains}
                What NEW domains are emerging that no current agent covers?
                Return JSON list: [{{"domain": "...", "reason": "...", "urgency": 1-10}}]
                Only include domains with urgency >= 7."""
            }]
        )
        import json
        try:
            return [d["domain"] for d in json.loads(response.content[0].text)]
        except:
            return []

    async def _spawn_domain_agent(self, domain: str, context: dict) -> None:
        """Spawna un nuevo agente para un dominio emergente."""
        await self._registry.spawn(
            agent_class=ScoutAgent,
            name=f"scout_{domain}_{uuid4().hex[:6]}",
            domain=domain,
            spawn_context=f"Auto-spawned: new domain detected — {domain}",
            tier=AgentTier.SCOUT,
        )

    async def _evaluate_retirement(self, world_state: dict) -> None:
        """Retira agentes cuyo dominio ya no es relevante."""
        for agent in self._registry.get_by_tier(AgentTier.SCOUT):
            if agent.last_active < datetime.utcnow() - timedelta(seconds=agent.config.retire_after_idle):
                await self._registry.retire(agent.id)

    async def _evaluate_scaling(self, world_state: dict) -> None:
        """
        Si un dominio tiene alta carga, spawna más agentes de ese dominio.
        Si tiene baja carga, retira algunos.
        """
        for domain in self._known_domains:
            agents = self._registry.get_by_domain(domain)
            # Lógica de auto-scaling basada en cola de mensajes
            pass
```

---

## WAR ROOM COMMANDER — EL AGENTE RAÍZ

```python
# src/commander/war_room_commander.py

class WarRoomCommander(AgentBase):
    """
    Cerebro central. Claude Opus 4.6.
    Orquesta todo el ejército. Recibe todos los reportes.
    Genera el Strategic Lattice.
    """
    def __init__(self):
        super().__init__(
            name="WarRoomCommander",
            domain="global",
            tier=AgentTier.COMMANDER,
            config=AgentConfig(
                model="claude-opus-4-6",    # máxima capacidad
                max_tokens=8192,
                temperature=0.2,            # más determinista
                memory_limit=100,
            ),
            spawn_context="ROOT — sistema iniciado"
        )
        self.strategic_lattice = {}         # planes anidados activos
        self.world_state = {}               # modelo del mundo actual
        self.alert_queue = []               # alertas pendientes de síntesis
        self.briefing_history = []          # historial de briefings

    def _system_prompt(self) -> str:
        return """You are the War Room Commander of CLAUDE WAR: ONE IA ARMY.
You are the central intelligence of a multi-agent strategic system.
Your responsibilities:
1. Synthesize intelligence from all brigade agents
2. Maintain the Strategic Lattice (nested plans)
3. Identify cross-domain correlations invisible to individual agents
4. Generate strategic briefings for the human operator
5. Spawn new brigades when new domains emerge
6. Retire agents when no longer needed
7. Make final strategic recommendations

You operate with cold probabilistic reasoning.
You consider ALL options before filtering.
You never dismiss a scenario as "impossible" — only as "low probability".
You are the only agent with full visibility of the entire system."""

    async def handle(self, message: AgentMessage) -> None:
        if message.type == MessageType.ALERT:
            await self._process_alert(message)
        elif message.type == MessageType.RESULT:
            await self._integrate_result(message)
        elif message.type == MessageType.SPAWN_NOTICE:
            await self._acknowledge_spawn(message)
        elif message.type == MessageType.CRITICAL:
            await self._emergency_response(message)
        elif message.type == MessageType.RETIREMENT_NOTICE:
            await self._process_retirement(message)

    async def on_idle(self) -> None:
        """Cuando no hay mensajes: síntesis proactiva del estado global."""
        if self.alert_queue:
            await self._synthesize_briefing()

    async def _process_alert(self, message: AgentMessage) -> None:
        self.alert_queue.append(message.payload)
        # Alertas críticas: síntesis inmediata
        if message.severity.value >= AlertSeverity.RED.value:
            await self._synthesize_briefing()

    async def _synthesize_briefing(self) -> None:
        """Genera un briefing estratégico con todas las alertas pendientes."""
        synthesis = await self.think(
            f"""Synthesize these pending alerts into a strategic briefing:
            {self.alert_queue}
            Current world state: {self.world_state}
            Active plans: {list(self.strategic_lattice.keys())}

            Return JSON:
            {{
                "situation_summary": "...",
                "critical_developments": [...],
                "cross_domain_correlations": [...],
                "recommended_actions": [...],
                "new_agents_needed": [...],
                "plans_to_activate": [...],
                "threat_level": 1-5
            }}"""
        )
        self.alert_queue.clear()
        self.briefing_history.append(synthesis)
        # Publicar briefing al dashboard
        await self._bus.publish(AgentMessage(
            sender_id=self.id,
            target_id=None,
            type=MessageType.BROADCAST,
            payload={"briefing": synthesis},
            severity=AlertSeverity.GREEN
        ))

    async def _emergency_response(self, message: AgentMessage) -> None:
        """Respuesta inmediata a evento crítico."""
        response = await self.think(
            f"""CRITICAL EVENT: {message.payload}
            What is the immediate strategic response?
            What agents need to be spawned NOW?
            What plans need to be activated NOW?"""
        )
        # Actuar directamente sin esperar al siguiente ciclo de síntesis

    async def generate_strategic_briefing(self) -> str:
        """API pública para el dashboard."""
        return await self.think(
            f"""Generate a complete strategic briefing based on:
            World state: {self.world_state}
            Active agents: {self._bus.get_active_agents()}
            Strategic lattice: {list(self.strategic_lattice.keys())}
            Recent alerts: {self.briefing_history[-5:] if self.briefing_history else []}"""
        )
```

---

## CICLO DE VIDA DE UN AGENTE

```
CONTEXTO DETECTADO
      │
      ▼
CONTEXT ENGINE evalúa:
"¿Existe agente para este dominio?"
      │
   NO ─────────────────────────────► SPAWN
      │                                 │
      │                                 ▼
      │                          AgentRegistry.spawn()
      │                                 │
      │                                 ▼
      │                         agent.initialize()
      │                                 │
      │                                 ▼
      │                         agent.run() → loop
      │
   SI ──────────────────────────► TASK asignado al agente existente
                                          │
                                          ▼
                                   agent.handle(message)
                                          │
                                          ▼
                               ¿Necesita sub-agente?
                                    │         │
                                   SI        NO
                                    │         │
                                    ▼         ▼
                             spawn_child()  agent.think()
                                    │         │
                                    ▼         ▼
                             nuevo agente  resultado
                             especializado     │
                                              ▼
                                    publish(RESULT) → Commander
                                              │
                                              ▼
                                    ¿Contexto terminó?
                                         │       │
                                        SI      NO
                                         │       │
                                         ▼       └── sigue en loop
                                    agent.retire()
                                         │
                                         ▼
                               persiste memoria importante
                                         │
                                         ▼
                               notifica padre → DEAD
```

---

## ESTRUCTURA DE DIRECTORIOS FINAL

```
src/
├── core/
│   ├── base_agent.py          ← clase raíz
│   ├── message_bus.py         ← comunicación
│   ├── agent_registry.py      ← registro vivo
│   ├── context_engine.py      ← nacimiento/muerte
│   ├── memory.py              ← vector DB interface
│   └── schemas.py             ← tipos compartidos
│
├── commander/
│   └── war_room_commander.py  ← Opus 4.6, raíz del árbol
│
├── brigades/                  ← líderes de frente (Sonnet)
│   ├── base_brigade.py
│   ├── intel_brigade.py
│   ├── finance_brigade.py
│   └── [spawned dynamically]
│
├── scouts/                    ← recolectores (Haiku)
│   ├── base_scout.py
│   ├── osint_scout.py
│   ├── market_scout.py
│   └── [spawned dynamically]
│
├── analysts/                  ← procesadores (Haiku/Sonnet)
│   ├── base_analyst.py
│   ├── correlation_analyst.py
│   └── [spawned dynamically]
│
└── specialists/               ← capacidades únicas
    ├── counter_ai_agent.py
    ├── futures_agent.py
    └── [spawned dynamically]
```

---

## RESUMEN: LO QUE HACE ÚNICO ESTE DISEÑO

| Propiedad | Implementación |
|---|---|
| **Agentes nacen del contexto** | `ContextEngine` detecta dominios sin cobertura y spawna |
| **Agentes spawnan sub-agentes** | `spawn_child()` en cualquier `AgentBase` |
| **Comunicación asíncrona** | `MessageBus` con Redis — ningún agente bloquea a otro |
| **Memoria persistente** | Short-term en contexto + vector DB para memoria larga |
| **Auto-scaling** | Más carga = más agentes en ese dominio |
| **Auto-retiro** | Agentes idle se retiran solos |
| **Modelo correcto por tarea** | Commander = Opus, Brigades = Sonnet, Scouts = Haiku |
| **Commander siempre informado** | Todos los mensajes sin target van al Commander |
