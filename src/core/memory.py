"""
CLAUDE WAR: ONE IA ARMY
Dual-layer memory system:
  - ChromaDB: semantic/vector memory (fuzzy recall)
  - Redis:    short-term working memory (fast, ephemeral)
  - PostgreSQL: episodic long-term memory (structured, persistent)
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any, Optional

import asyncpg
import chromadb
import structlog

logger = structlog.get_logger(__name__)


# ============================================================
# VECTOR MEMORY (ChromaDB)
# ============================================================

class VectorMemory:
    """
    Semantic memory using ChromaDB.
    Agents store insights, predictions, and intelligence here.
    Recall is fuzzy — 'find things related to X'.
    """

    def __init__(self, collection_name: str = "claude_war_memory"):
        host = os.getenv("CHROMA_HOST", "localhost")
        port = int(os.getenv("CHROMA_PORT", "8000"))
        self._client = chromadb.HttpClient(host=host, port=port)
        self._collection_name = collection_name
        self._collection = None

    def connect(self) -> None:
        try:
            self._collection = self._client.get_or_create_collection(
                name=self._collection_name,
                metadata={"hnsw:space": "cosine"},
            )
            logger.info("VectorMemory connected", collection=self._collection_name)
        except Exception as exc:
            logger.warning("VectorMemory unavailable (ChromaDB)", error=str(exc))

    async def store(
        self,
        agent_id: str,
        content: str,
        metadata: dict[str, Any],
        doc_id: Optional[str] = None,
    ) -> str:
        """Store a piece of intelligence/insight."""
        if not self._collection:
            return ""

        import uuid
        doc_id = doc_id or str(uuid.uuid4())
        meta = {
            "agent_id": agent_id,
            "timestamp": datetime.utcnow().isoformat(),
            **{k: str(v) for k, v in metadata.items()},
        }
        self._collection.add(
            documents=[content],
            metadatas=[meta],
            ids=[doc_id],
        )
        return doc_id

    async def recall(
        self,
        query: str,
        agent_id: Optional[str] = None,
        n_results: int = 5,
        domain: Optional[str] = None,
    ) -> list[dict]:
        """Semantic search — find related memories."""
        if not self._collection:
            return []

        where = {}
        if agent_id:
            where["agent_id"] = agent_id
        if domain:
            where["domain"] = domain

        results = self._collection.query(
            query_texts=[query],
            n_results=n_results,
            where=where if where else None,
        )

        memories = []
        for i, doc in enumerate(results["documents"][0]):
            memories.append({
                "content":  doc,
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i],
            })
        return memories

    async def recall_agent_history(self, agent_id: str, n: int = 20) -> list[dict]:
        """Get an agent's last N stored memories."""
        return await self.recall("", agent_id=agent_id, n_results=n)


# ============================================================
# EPISODIC MEMORY (PostgreSQL)
# ============================================================

class EpisodicMemory:
    """
    Long-term structured memory in PostgreSQL.
    Stores: events, predictions, outcomes, audit records.
    """

    def __init__(self, pg_url: Optional[str] = None):
        self._pg_url = pg_url or os.getenv("POSTGRES_URL", "postgresql://postgres:password@localhost:5432/claude_war")
        self._pool: Optional[asyncpg.Pool] = None

    async def connect(self) -> None:
        try:
            self._pool = await asyncpg.create_pool(
                self._pg_url,
                min_size=2,
                max_size=10,
            )
            await self._init_schema()
            logger.info("EpisodicMemory connected (PostgreSQL)")
        except Exception as exc:
            logger.warning("EpisodicMemory unavailable (PostgreSQL)", error=str(exc))

    async def disconnect(self) -> None:
        if self._pool:
            await self._pool.close()

    async def _init_schema(self) -> None:
        if not self._pool:
            return
        async with self._pool.acquire() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS world_events (
                    id          TEXT PRIMARY KEY,
                    domain      TEXT,
                    title       TEXT,
                    summary     TEXT,
                    severity    TEXT,
                    source      TEXT,
                    raw_data    JSONB,
                    confidence  FLOAT,
                    timestamp   TIMESTAMPTZ DEFAULT NOW()
                );

                CREATE TABLE IF NOT EXISTS predictions (
                    id          TEXT PRIMARY KEY,
                    agent_id    TEXT,
                    agent_name  TEXT,
                    domain      TEXT,
                    prediction  TEXT,
                    confidence  FLOAT,
                    horizon_hrs INTEGER,
                    resolved    BOOLEAN DEFAULT FALSE,
                    outcome     TEXT,
                    accuracy    FLOAT,
                    timestamp   TIMESTAMPTZ DEFAULT NOW(),
                    resolved_at TIMESTAMPTZ
                );

                CREATE TABLE IF NOT EXISTS audit_records (
                    id             TEXT PRIMARY KEY,
                    iteration      INTEGER,
                    agent_id       TEXT,
                    prediction     TEXT,
                    outcome        TEXT,
                    error_type     TEXT,
                    error_severity FLOAT,
                    correction     TEXT,
                    domain         TEXT,
                    timestamp      TIMESTAMPTZ DEFAULT NOW()
                );

                CREATE TABLE IF NOT EXISTS strategic_briefings (
                    id               TEXT PRIMARY KEY,
                    executive_summary TEXT,
                    severity         TEXT,
                    domains_active   TEXT[],
                    top_threats      JSONB,
                    top_options      JSONB,
                    extreme_options  JSONB,
                    timestamp        TIMESTAMPTZ DEFAULT NOW()
                );

                CREATE INDEX IF NOT EXISTS idx_events_domain    ON world_events(domain);
                CREATE INDEX IF NOT EXISTS idx_events_severity  ON world_events(severity);
                CREATE INDEX IF NOT EXISTS idx_predictions_agent ON predictions(agent_id);
                CREATE INDEX IF NOT EXISTS idx_audit_agent      ON audit_records(agent_id);
            """)

    async def store_event(self, event: dict) -> None:
        if not self._pool:
            return
        async with self._pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO world_events (id, domain, title, summary, severity, source, raw_data, confidence, timestamp)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                ON CONFLICT (id) DO NOTHING
            """,
                event.get("id"),
                event.get("domain"),
                event.get("title"),
                event.get("summary"),
                event.get("severity"),
                event.get("source"),
                json.dumps(event.get("raw_data", {})),
                event.get("confidence", 0.5),
                event.get("timestamp", datetime.utcnow()),
            )

    async def store_prediction(self, pred: dict) -> None:
        if not self._pool:
            return
        async with self._pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO predictions (id, agent_id, agent_name, domain, prediction, confidence, horizon_hrs)
                VALUES ($1, $2, $3, $4, $5, $6, $7)
                ON CONFLICT (id) DO NOTHING
            """,
                pred["id"], pred["agent_id"], pred.get("agent_name", ""),
                pred.get("domain"), pred["prediction"],
                pred.get("confidence", 0.5), pred.get("horizon_hrs", 24),
            )

    async def resolve_prediction(self, pred_id: str, outcome: str, accuracy: float) -> None:
        if not self._pool:
            return
        async with self._pool.acquire() as conn:
            await conn.execute("""
                UPDATE predictions SET resolved = TRUE, outcome = $2, accuracy = $3, resolved_at = NOW()
                WHERE id = $1
            """, pred_id, outcome, accuracy)

    async def store_audit(self, audit: dict) -> None:
        if not self._pool:
            return
        async with self._pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO audit_records (id, iteration, agent_id, prediction, outcome, error_type, error_severity, correction, domain)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
            """,
                audit["id"], audit.get("iteration", 0), audit["agent_id"],
                audit.get("prediction", ""), audit.get("outcome", ""),
                audit.get("error_type"), audit.get("error_severity", 0.0),
                audit.get("correction", ""), audit.get("domain"),
            )

    async def get_agent_errors(self, agent_id: str, limit: int = 50) -> list[dict]:
        if not self._pool:
            return []
        async with self._pool.acquire() as conn:
            rows = await conn.fetch("""
                SELECT * FROM audit_records WHERE agent_id = $1
                ORDER BY timestamp DESC LIMIT $2
            """, agent_id, limit)
            return [dict(r) for r in rows]

    async def get_unresolved_predictions(self, agent_id: Optional[str] = None) -> list[dict]:
        if not self._pool:
            return []
        async with self._pool.acquire() as conn:
            if agent_id:
                rows = await conn.fetch(
                    "SELECT * FROM predictions WHERE resolved = FALSE AND agent_id = $1", agent_id
                )
            else:
                rows = await conn.fetch("SELECT * FROM predictions WHERE resolved = FALSE")
            return [dict(r) for r in rows]

    async def store_briefing(self, briefing: dict) -> None:
        if not self._pool:
            return
        async with self._pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO strategic_briefings (id, executive_summary, severity, domains_active, top_threats, top_options, extreme_options)
                VALUES ($1, $2, $3, $4, $5, $6, $7)
            """,
                briefing["id"],
                briefing.get("executive_summary", ""),
                briefing.get("severity", "WHITE"),
                briefing.get("domains_active", []),
                json.dumps(briefing.get("top_threats", [])),
                json.dumps(briefing.get("top_options", [])),
                json.dumps(briefing.get("extreme_options", [])),
            )


# ============================================================
# UNIFIED MEMORY INTERFACE
# ============================================================

class AgentMemory:
    """
    Unified memory for an agent.
    Short-term: in-memory deque (fast, volatile)
    Medium-term: ChromaDB (semantic search)
    Long-term: PostgreSQL (structured history)
    """

    def __init__(self, agent_id: str, vector: VectorMemory, episodic: EpisodicMemory):
        self.agent_id    = agent_id
        self._vector     = vector
        self._episodic   = episodic
        self._short_term: list[dict] = []  # last N thoughts
        self._max_short  = 20

    def add_thought(self, thought: str, metadata: dict = None) -> None:
        """Add to short-term working memory."""
        entry = {
            "thought":   thought,
            "metadata":  metadata or {},
            "timestamp": datetime.utcnow().isoformat(),
        }
        self._short_term.append(entry)
        if len(self._short_term) > self._max_short:
            self._short_term.pop(0)

    def get_recent_thoughts(self, n: int = 5) -> list[dict]:
        return self._short_term[-n:]

    async def remember(self, content: str, metadata: dict = None) -> None:
        """Store in vector memory for later semantic recall."""
        await self._vector.store(
            agent_id=self.agent_id,
            content=content,
            metadata=metadata or {},
        )

    async def recall(self, query: str, n: int = 5) -> list[dict]:
        """Semantic recall from vector memory."""
        return await self._vector.recall(query, agent_id=self.agent_id, n_results=n)

    async def recall_all_agents(self, query: str, n: int = 10) -> list[dict]:
        """Cross-agent recall — what does the army know about X?"""
        return await self._vector.recall(query, n_results=n)

    def get_context_window(self) -> str:
        """Serialize recent memory for injection into prompt."""
        if not self._short_term:
            return "No recent context."
        lines = []
        for entry in self._short_term[-10:]:
            lines.append(f"[{entry['timestamp'][:19]}] {entry['thought']}")
        return "\n".join(lines)
