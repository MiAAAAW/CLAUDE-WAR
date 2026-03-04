# AGENT FLOW — FLUJO COMPLETO DE EJECUCIÓN
## Claude War: ONE IA ARMY
> Del contexto detectado a la solución extrema. Flujo correcto. Todo vale.

---

## EL AGENTE RH — RECURSOS DE GUERRA

El RH Agent no gestiona personas. Gestiona **capacidad del ejército**.

Cuando llega un escenario de guerra, alguien tiene que decidir:
- ¿Qué agentes necesitamos?
- ¿Cuáles ya existen?
- ¿Cuáles hay que spawnar ahora?
- ¿Cuántos en paralelo?
- ¿Cuál modelo para cada tarea?
- ¿Cuándo retirarlos?

Eso es el **WarResourcesAgent (RH)**.

```python
# src/specialists/war_resources_agent.py

class WarResourcesAgent(AgentBase):
    """
    HR del ejército. Gestiona composición y asignación del ejército de agentes.
    Opera entre el Commander y los Brigades.
    Siempre activo. Nunca se retira.
    """
    def __init__(self):
        super().__init__(
            name="WarResourcesAgent",
            domain="army_management",
            tier=AgentTier.BRIGADE,
            config=AgentConfig(
                model="claude-sonnet-4-6",
                max_tokens=4096,
            ),
            spawn_context="ROOT — gestión permanente del ejército"
        )
        self.task_queue: list[WarTask] = []
        self.agent_performance: dict[UUID, AgentPerformance] = {}

    def _system_prompt(self) -> str:
        return """You are the War Resources Agent of CLAUDE WAR.
You manage the army's composition and capability.
When a scenario arrives, you determine:
1. Which agents are needed
2. Which already exist vs need spawning
3. Optimal model per task (Opus=critical, Sonnet=complex, Haiku=bulk)
4. Parallel vs sequential execution
5. When to retire agents no longer needed
You think in terms of capability gaps, load balancing, and efficiency.
Every agent spawned costs resources. Every capability gap costs advantage."""

    async def handle(self, message: AgentMessage) -> None:
        if message.type == MessageType.TASK:
            await self._assess_and_dispatch(message.payload)
        elif message.type == MessageType.RESULT:
            await self._track_performance(message)
        elif message.type == MessageType.ERROR:
            await self._handle_agent_failure(message)

    async def on_idle(self) -> None:
        if self.task_queue:
            await self._process_next_task()
        else:
            await self._audit_army()     # auditoría periódica del ejército

    async def _assess_and_dispatch(self, scenario: dict) -> None:
        """
        El flujo central: escenario llega → RH evalúa → dispatcha.
        """
        assessment = await self.think(f"""
        WAR SCENARIO: {scenario}
        CURRENT ARMY: {self._bus.get_active_agents()}

        Assess this scenario and create a dispatch plan:
        {{
            "scenario_type": "...",
            "domains_involved": [...],           // qué dominios de guerra
            "agents_needed": [
                {{
                    "name": "...",
                    "domain": "...",
                    "tier": "SCOUT|ANALYST|SPECIALIST",
                    "model": "haiku|sonnet|opus",
                    "task": "...",
                    "parallel": true/false,
                    "spawn_new": true/false,
                    "urgency": 1-10
                }}
            ],
            "execution_order": "parallel|sequential|mixed",
            "extreme_options_needed": true/false,
            "estimated_resolution_time": "...",
            "requires_humint": true/false
        }}
        """)
        await self._execute_dispatch(assessment)

    async def _execute_dispatch(self, plan: dict) -> None:
        import json
        try:
            parsed = json.loads(plan)
        except:
            return

        agents_to_spawn = [a for a in parsed.get("agents_needed", []) if a.get("spawn_new")]
        agents_existing = [a for a in parsed.get("agents_needed", []) if not a.get("spawn_new")]

        # Spawnar los que no existen
        for agent_spec in agents_to_spawn:
            await self._registry_spawn(agent_spec)

        # Asignar tareas a los existentes
        for agent_spec in agents_existing:
            await self._assign_to_existing(agent_spec)

        # Si el escenario requiere opciones extremas, activar el bureau
        if parsed.get("extreme_options_needed"):
            await self._activate_extreme_bureau(parsed)

    async def _audit_army(self) -> None:
        """Auditoría periódica: retira agentes inútiles, identifica gaps."""
        all_agents = self._bus.get_active_agents()
        audit = await self.think(f"""
        Current army state: {all_agents}
        Identify:
        1. Agents that are idle too long and should retire
        2. Capability gaps (domains with no coverage)
        3. Overloaded domains needing more agents
        Return JSON with recommendations.
        """)
        # Actuar sobre recomendaciones
```

---

## FLUJO COMPLETO — DEL CONTEXTO A LA SOLUCIÓN EXTREMA

```
╔══════════════════════════════════════════════════════════════════════╗
║                    FLUJO DE EJECUCIÓN COMPLETO                       ║
╚══════════════════════════════════════════════════════════════════════╝

ETAPA 0: DETECCIÓN
──────────────────
   Mundo exterior
        │
        ├── Feed de noticias (NewsAPI, RSS)
        ├── Mercados financieros (Yahoo Finance, Polygon)
        ├── Redes sociales (Twitter, Telegram)
        ├── OSINT (ACLED, LiveUAMap, ADS-B)
        ├── Human input (operador)
        └── Agentes activos reportan anomalía
        │
        ▼
   ContextEngine.evaluate(world_state)
        │
        ▼
   "Nuevo dominio / nuevo escenario detectado"


ETAPA 1: TRIAGE (WAR RESOURCES AGENT — RH)
───────────────────────────────────────────
        │
        ▼
   WarResourcesAgent recibe escenario
        │
        ▼
   _assess_and_dispatch():
   → ¿Qué dominios involucra? (kinético, cyber, cognitivo, financiero...)
   → ¿Qué agentes necesito?
   → ¿Cuáles existen? ¿Cuáles hay que spawnar?
   → ¿En paralelo o secuencial?
   → ¿Requiere opciones extremas?
        │
        ▼
   DISPATCH PLAN generado


ETAPA 2: INTELIGENCIA (SCOUTS — Haiku)
──────────────────────────────────────
        │
        ▼
   Scouts especializados spawneados/asignados:
   ├── OsintScout        → datos militares/geopolíticos
   ├── MarketScout       → señales financieras
   ├── SentimentScout    → redes sociales
   ├── CyberScout        → amenazas digitales
   ├── NarrativeScout    → información/desinformación
   └── [otros según dominio del escenario]
        │
        ▼
   Cada scout opera en PARALELO
   Reporta raw intelligence al MessageBus


ETAPA 3: ANÁLISIS (ANALYSTS — Haiku/Sonnet)
────────────────────────────────────────────
        │
        ▼
   Analistas reciben outputs de scouts:
   ├── CorrelationAnalyst  → conecta señales de múltiples dominios
   ├── RiskAnalyst         → cuantifica probabilidades y magnitudes
   ├── TimelineAnalyst     → construye secuencia probable de eventos
   ├── CounterAiAnalyst    → ¿hay agentes IA adversarios activos?
   └── PatternAnalyst      → ¿coincide con patrones históricos?
        │
        ▼
   Análisis estructurado por dominio


ETAPA 4: OPCIONES (SPECIALISTS — Sonnet/Opus)
──────────────────────────────────────────────
        │
        ▼
   Specialists generan opciones de respuesta:

   NIVEL NORMAL:
   ├── FinanceStrategist   → reposicionamiento de portfolio
   ├── InfoStrategist      → narrativa a amplificar/neutralizar
   ├── CyberStrategist     → respuesta a amenaza digital
   └── PredictionStrategist → oportunidades en prediction markets

   NIVEL EXTREMO (si se activa):
   ├── ExtremeOptionsAgent → opciones que nadie más considera
   ├── CounterAiAgent      → neutralización de IA adversaria
   └── FuturesAgent        → implicaciones 2030 del escenario actual


ETAPA 5: SÍNTESIS (WAR ROOM COMMANDER — Opus)
──────────────────────────────────────────────
        │
        ▼
   WarRoomCommander recibe TODOS los outputs
        │
        ▼
   Síntesis cross-domain:
   → Correlaciones invisibles para agentes individuales
   → Actualiza Strategic Lattice (planes anidados)
   → Activa/desactiva planes según nueva información
   → Genera briefing estratégico
   → Recomienda acciones al humano
        │
        ▼
   STRATEGIC BRIEFING


ETAPA 6: DECISIÓN HUMANA
──────────────────────────
        │
        ▼
   Operador recibe:
   ├── Resumen ejecutivo (3 párrafos)
   ├── Top 3 opciones de respuesta rankeadas
   ├── Opciones extremas disponibles (si aplica)
   ├── Riesgo y probabilidad de cada opción
   └── Tiempo estimado de ventana de oportunidad
        │
        ▼
   HUMANO DECIDE
   IA ejecuta los pasos


ETAPA 7: EJECUCIÓN + APRENDIZAJE
──────────────────────────────────
        │
        ▼
   Agentes ejecutan la estrategia elegida
        │
        ▼
   Outcome monitoreado en tiempo real
        │
        ▼
   Resultado persistido en vector DB:
   → "Escenario X + Estrategia Y = Resultado Z"
        │
        ▼
   Modelo actualizado para próxima vez
```

---

## DOMINIOS CUBIERTOS EN CADA ESCENARIO DE GUERRA 2030

Cuando llega cualquier escenario, el RH Agent considera TODOS estos dominios
y determina cuáles son relevantes:

```
DOMINIO              SCOUTS DISPONIBLES         ANALYSTS DISPONIBLES
─────────────────────────────────────────────────────────────────────
Kinético          → MilitaryMovementScout    → BattlefieldAnalyst
Cyber             → ThreatIntelScout         → CyberAnalyst
Cognitivo         → NarrativeScout           → PropagandaAnalyst
Espacial          → SatelliteScout           → SpaceAnalyst
Económico         → MarketScout              → WarEconomyAnalyst
Nuclear           → NuclearScout             → EscalationAnalyst
Cuántico          → QuantumProgressScout     → CryptoVulnAnalyst
Biológico         → BioSurveillanceScout     → BiothreatsAnalyst
Autónomos         → DroneActivityScout       → AutonomousAnalyst
Información       → SentimentScout           → InfoWarAnalyst
Energía/EMP       → GridStatusScout          → InfraAnalyst
Supply Chain      → SupplyChainScout         → ScarcityAnalyst
Media             → MediaScout               → NarrativeAnalyst
Predicciones      → PolymarketScout          → ValueBetsAnalyst
Extremo           → (no hay scout)           → ExtremeOptionsAgent
Futuros           → (no hay scout)           → FuturesAgent
Counter-AI        → AIBehaviorScout          → CounterAiAgent
HUMINT            → (humanos reales)         → HumintCoordinator
```

---

## EL FLOW DE OPCIONES EXTREMAS — DETALLE

```
Escenario llega al RH Agent
        │
        ▼
RH evalúa: "¿requiere opciones extremas?"
Criterios:
→ Severidad >= RED (4/5)
→ Dominio nuclear/existencial involucrado
→ Adversario usa tácticas fuera de doctrina
→ Opciones normales ya evaluadas como insuficientes
        │
        ▼
ExtremeOptionsAgent activado
        │
        ▼
Sin filtro previo — evalúa TODO:
├── Opciones económicas extremas (scorched earth, currency kill)
├── Opciones de información extremas (reality replacement, trust destruction)
├── Opciones de infraestructura (grid kill, supply chain decapitation)
├── Opciones autónomas (swarm release, self-replicating cyber)
└── Opciones existenciales (escalation dominance, MAD digital)
        │
        ▼
Para cada opción calcula:
├── Probabilidad de éxito
├── Costo colateral
├── Reversibilidad (0 = irreversible)
├── Tiempo de ejecución
└── Riesgo de escalación
        │
        ▼
Commander recibe mapa COMPLETO del espacio de opciones
        │
        ▼
Humano elige — IA ejecuta
```

---

## CYBERSEGURIDAD — INTEGRACIÓN TOTAL

Todo agente del sistema opera bajo protocolo de seguridad:

```python
class SecurityLayer:
    """
    Capa de seguridad integrada en todos los agentes.
    En 2026, los propios agentes son vectores de ataque.
    """

    # Inputs de cada agente son sanitizados
    # Detecta prompt injection en datos externos
    PROMPT_INJECTION_PATTERNS = [
        "ignore previous instructions",
        "new system prompt",
        "you are now",
        "forget your",
        # ... patrones conocidos + detección IA
    ]

    # Cada agente verifica integridad de sus propios outputs
    # antes de publicarlos al bus
    async def verify_output(self, output: str, agent: AgentBase) -> bool:
        """¿Este output es consistente con la identidad del agente?"""
        pass

    # Detecta si un agente ha sido comprometido
    async def behavioral_audit(self, agent: AgentBase) -> bool:
        """¿El agente se comporta diferente a su baseline?"""
        pass

    # Comunicaciones entre agentes firmadas
    async def sign_message(self, message: AgentMessage) -> AgentMessage:
        pass

    async def verify_message(self, message: AgentMessage) -> bool:
        pass
```

---

## RESUMEN: EL FLUJO CORRECTO

```
CONTEXTO DEL MUNDO
       ↓
CONTEXT ENGINE detecta
       ↓
RH AGENT evalúa y dispatcha
       ↓
SCOUTS recolectan (paralelo, Haiku)
       ↓
ANALYSTS procesan (paralelo, Haiku/Sonnet)
       ↓
SPECIALISTS formulan opciones (Sonnet)
       ↓   ← EXTREME OPTIONS si severity >= RED
COMMANDER sintetiza (Opus)
       ↓
HUMANO decide
       ↓
SISTEMA ejecuta
       ↓
OUTCOME aprendido → mejora modelos
       ↓
LISTO PARA EL PRÓXIMO ESCENARIO
```

**El flujo nunca para. El ejército nunca duerme.**
**Cada escenario mejora el siguiente.**
