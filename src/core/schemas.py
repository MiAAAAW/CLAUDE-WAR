"""
CLAUDE WAR: ONE IA ARMY
Shared schemas, enums, and data types.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum, auto
from typing import Any, Optional
from dataclasses import dataclass, field


# ============================================================
# ENUMS
# ============================================================

class AgentTier(str, Enum):
    """Hierarchy tiers in the army."""
    COMMANDER = "COMMANDER"   # Opus — synthesis, strategic decisions
    BRIGADE   = "BRIGADE"     # Sonnet — coordination, domain specialists
    SCOUT     = "SCOUT"       # Haiku — fast data collection
    ANALYST   = "ANALYST"     # Haiku/Sonnet — pattern analysis
    AUDITOR   = "AUDITOR"     # Sonnet — cross-iteration learning


class AgentStatus(str, Enum):
    """Agent lifecycle status."""
    INITIALIZING = "INITIALIZING"
    IDLE         = "IDLE"
    THINKING     = "THINKING"
    EXECUTING    = "EXECUTING"
    SPAWNING     = "SPAWNING"
    REPORTING    = "REPORTING"
    RETIRING     = "RETIRING"
    DEAD         = "DEAD"


class MessageType(str, Enum):
    """Types of messages on the bus."""
    TASK          = "TASK"       # Assignment from above
    RESULT        = "RESULT"     # Output from agent
    ALERT         = "ALERT"      # Urgent notification
    SPAWN_REQUEST = "SPAWN_REQ"  # Request to create new agent
    RETIRE        = "RETIRE"     # Agent shutting down
    HEARTBEAT     = "HEARTBEAT"  # Consciousness pulse
    AUDIT         = "AUDIT"      # Auditor evaluation
    ERROR         = "ERROR"      # Failure notification


class AlertSeverity(str, Enum):
    """Alert severity levels (NATO-inspired)."""
    WHITE  = "WHITE"   # Routine information
    YELLOW = "YELLOW"  # Notable development
    ORANGE = "ORANGE"  # Significant event
    RED    = "RED"     # Critical — immediate action
    BLACK  = "BLACK"   # Existential — all resources


class Domain(str, Enum):
    """War domains the system covers."""
    KINETIC      = "kinetic"
    CYBER        = "cyber"
    COGNITIVE    = "cognitive"
    SPATIAL      = "spatial"
    ECONOMIC     = "economic"
    NUCLEAR      = "nuclear"
    QUANTUM      = "quantum"
    BIOLOGICAL   = "biological"
    AUTONOMOUS   = "autonomous"
    INFORMATION  = "information"
    ENERGY       = "energy"
    SUPPLY_CHAIN = "supply_chain"
    FINANCIAL    = "financial"
    PREDICTION   = "prediction"
    COUNTER_AI   = "counter_ai"
    FUTURES      = "futures"
    EXTREME      = "extreme"


class ErrorType(str, Enum):
    """Auditor error taxonomy — 7 types."""
    INFORMATION_GAP  = "information_gap"   # Missing data
    REASONING        = "reasoning"          # Logic error
    MODEL_ERROR      = "model_error"        # Wrong mental model
    SYSTEMATIC_BIAS  = "systematic_bias"    # Consistent directional error
    TIMING           = "timing"             # Right call, wrong time
    CALIBRATION      = "calibration"        # Wrong confidence level
    BLIND_SPOT       = "blind_spot"         # Structurally invisible domain


# ============================================================
# DATA CLASSES
# ============================================================

@dataclass
class AgentMessage:
    """Message flowing through the army bus."""
    id:          str            = field(default_factory=lambda: str(uuid.uuid4()))
    type:        MessageType    = MessageType.TASK
    sender_id:   str            = ""
    sender_name: str            = ""
    target_id:   Optional[str]  = None      # None = broadcast
    domain:      Optional[Domain] = None
    payload:     dict[str, Any] = field(default_factory=dict)
    severity:    AlertSeverity  = AlertSeverity.WHITE
    timestamp:   datetime       = field(default_factory=datetime.utcnow)
    trace_id:    str            = field(default_factory=lambda: str(uuid.uuid4()))


@dataclass
class AgentConfig:
    """Configuration for any agent."""
    model:         str   = "claude-haiku-4-5"
    max_tokens:    int   = 4096
    thinking:      bool  = False              # adaptive thinking (Opus/Sonnet only)
    effort:        str   = "medium"           # low | medium | high | max
    temperature:   float = 1.0
    max_iterations: int  = 100                # lifecycle iterations before audit
    idle_timeout:  int   = 300               # seconds before retiring if idle


@dataclass
class WorldEvent:
    """A detected event in the world."""
    id:          str           = field(default_factory=lambda: str(uuid.uuid4()))
    domain:      Domain        = Domain.INFORMATION
    title:       str           = ""
    summary:     str           = ""
    severity:    AlertSeverity = AlertSeverity.WHITE
    source:      str           = ""
    raw_data:    dict          = field(default_factory=dict)
    timestamp:   datetime      = field(default_factory=datetime.utcnow)
    confidence:  float         = 0.5


@dataclass
class AgentPerformance:
    """Track agent performance over time."""
    agent_id:         str           = ""
    agent_name:       str           = ""
    total_tasks:      int           = 0
    successful_tasks: int           = 0
    failed_tasks:     int           = 0
    avg_latency_ms:   float         = 0.0
    error_types:      dict[ErrorType, int] = field(default_factory=dict)
    last_active:      datetime      = field(default_factory=datetime.utcnow)

    @property
    def success_rate(self) -> float:
        if self.total_tasks == 0:
            return 0.0
        return self.successful_tasks / self.total_tasks


@dataclass
class AuditRecord:
    """Record of an auditor evaluation."""
    id:              str        = field(default_factory=lambda: str(uuid.uuid4()))
    iteration:       int        = 0
    agent_id:        str        = ""
    prediction:      str        = ""
    outcome:         str        = ""
    error_type:      Optional[ErrorType] = None
    error_severity:  float      = 0.0        # 0.0 - 1.0
    correction:      str        = ""
    timestamp:       datetime   = field(default_factory=datetime.utcnow)
    domain:          Optional[Domain] = None


@dataclass
class StrategicBriefing:
    """Output from War Room Commander."""
    id:               str             = field(default_factory=lambda: str(uuid.uuid4()))
    executive_summary: str            = ""
    top_threats:      list[str]       = field(default_factory=list)
    top_options:      list[dict]      = field(default_factory=list)
    extreme_options:  list[dict]      = field(default_factory=list)
    domains_active:   list[Domain]    = field(default_factory=list)
    severity:         AlertSeverity   = AlertSeverity.WHITE
    timestamp:        datetime        = field(default_factory=datetime.utcnow)
    next_review_in:   int             = 3600     # seconds
