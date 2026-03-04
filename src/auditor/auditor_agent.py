"""
CLAUDE WAR: ONE IA ARMY
Auditor Agent — cross-iteration learning engine.

The Auditor watches predictions vs outcomes across thousands of cycles.
It classifies errors, identifies patterns, and feeds corrections back
to the agents that made them — and to the Commander.

7 Error Types:
1. INFORMATION_GAP  — data was missing or inaccessible
2. REASONING        — logic was flawed given available data
3. MODEL_ERROR      — wrong mental model of the domain
4. SYSTEMATIC_BIAS  — consistent directional error
5. TIMING           — right direction, wrong timing
6. CALIBRATION      — wrong confidence level
7. BLIND_SPOT       — structurally invisible domain/factor
"""

from __future__ import annotations

import asyncio
import json
import os
from datetime import datetime
from typing import Optional

import structlog

from ..core.base_agent import AgentBase
from ..core.schemas import (
    AgentConfig, AgentMessage, AgentStatus, AgentTier,
    AlertSeverity, ErrorType, MessageType, AuditRecord
)

logger = structlog.get_logger(__name__)


class AuditorAgent(AgentBase):
    """
    The Auditor — the army's learning mechanism.

    It runs continuously in the background, comparing:
    - What agents predicted → What actually happened
    - Identifying error patterns → Generating corrections
    - Feeding corrections back → Improving future predictions

    This creates genuine cross-iteration learning.
    """

    def __init__(self):
        super().__init__(
            name="AuditorAgent",
            domain="audit_and_learning",
            tier=AgentTier.AUDITOR,
            config=AgentConfig(
                model=os.getenv("MODEL_BRIGADE", "claude-sonnet-4-6"),
                max_tokens=4096,
                thinking=True,
                effort="medium",
                idle_timeout=9999999,    # Auditor never retires
            ),
            spawn_context="ROOT — permanent cross-iteration auditor",
        )

        # Track predictions pending resolution
        self._pending_predictions: list[dict] = []

        # Error pattern database (in-memory, also persisted)
        self._error_patterns: dict[str, list] = {e.value: [] for e in ErrorType}

        # Agent correction ledger
        self._corrections: dict[str, list[str]] = {}   # agent_id → list of corrections

        self._audit_cycle = 0

    def _system_prompt(self) -> str:
        return """You are the Auditor Agent of CLAUDE WAR: ONE IA ARMY.

YOUR ROLE:
You observe, evaluate, and improve the army's analytical performance.
You are the army's immune system against systematic errors.

7 ERROR TYPES you classify:
1. INFORMATION_GAP  — Agent lacked access to critical data
2. REASONING        — Valid data, flawed logic
3. MODEL_ERROR      — Wrong conceptual model of how something works
4. SYSTEMATIC_BIAS  — Consistent directional error (always too optimistic, etc.)
5. TIMING           — Right direction/magnitude, wrong timing
6. CALIBRATION      — Confidence was miscalibrated (80% confident on wrong calls)
7. BLIND_SPOT       — Entire domain or factor was structurally missed

WHAT YOU DO:
1. Compare predictions vs outcomes
2. Classify errors by type and severity (0.0-1.0)
3. Identify if error is one-time or systematic pattern
4. Generate specific correction: "Agent X should do Y differently because Z"
5. Feed corrections back to the Commander and originating agent
6. Track improvement over time (is the army getting better?)

SEVERITY SCALE:
0.0-0.3: Minor — happened once, low impact
0.3-0.6: Moderate — recurrent or medium impact
0.6-0.9: Major — systematic or high impact
0.9-1.0: Critical — existential oversight

Be specific. Name the agent. Name the error. Provide the correction.
Your feedback makes the army smarter with each iteration."""

    async def handle(self, message: AgentMessage) -> None:
        """Process messages — primarily predictions and outcomes."""
        if message.type == MessageType.RESULT:
            content = message.payload.get("content", "")

            # Check if this is a prediction to track
            if "predict" in content.lower() or "probability" in content.lower():
                await self._register_prediction(message)

            # Check if this looks like an outcome of a past prediction
            elif "occurred" in content.lower() or "confirmed" in content.lower() or "happened" in content.lower():
                await self._process_outcome(message)

        elif message.type == MessageType.AUDIT:
            # Direct audit request
            await self._run_audit_cycle()

    async def on_idle(self) -> None:
        """Periodic audit cycle."""
        self._audit_cycle += 1

        # Full audit every 20 idle cycles
        if self._audit_cycle % 20 == 0:
            await self._run_audit_cycle()

        # Resolve old predictions every 10 cycles
        if self._audit_cycle % 10 == 0:
            await self._resolve_pending_predictions()

    async def _register_prediction(self, message: AgentMessage) -> None:
        """Register a prediction for future evaluation."""
        pred = {
            "id":        str(__import__("uuid").uuid4()),
            "agent_id":  message.sender_id,
            "agent_name": message.sender_name,
            "domain":    message.domain.value if message.domain else "unknown",
            "content":   message.payload.get("content", ""),
            "severity":  message.severity.value,
            "timestamp": message.timestamp.isoformat(),
            "resolved":  False,
        }
        self._pending_predictions.append(pred)

        # Persist
        if self._memory and hasattr(self._memory, '_episodic'):
            await self._memory._episodic.store_prediction({
                "id":         pred["id"],
                "agent_id":   pred["agent_id"],
                "agent_name": pred["agent_name"],
                "domain":     pred["domain"],
                "prediction": pred["content"],
                "confidence": 0.5,
                "horizon_hrs": 24,
            })

    async def _resolve_pending_predictions(self) -> None:
        """
        Attempt to resolve old predictions by searching memory for outcomes.
        """
        if not self._pending_predictions:
            return

        # Get recent memory for cross-reference
        recent_intel = await self._memory.recall_all_agents(
            "confirmed happened occurred outcome result",
            n=20,
        ) if self._memory else []

        for pred in self._pending_predictions[:]:
            if pred.get("resolved"):
                continue

            # Check if this prediction has a matching outcome in memory
            for intel in recent_intel:
                content = intel.get("content", "")
                if any(word in content.lower() for word in ["confirmed", "happened", "occurred"]):
                    await self._evaluate_prediction(pred, outcome=content)
                    pred["resolved"] = True
                    break

    async def _process_outcome(self, message: AgentMessage) -> None:
        """Process an event that looks like an outcome of a past prediction."""
        outcome_content = message.payload.get("content", "")

        # Find matching unresolved predictions
        for pred in self._pending_predictions:
            if pred.get("resolved"):
                continue

            # Check domain match
            if pred.get("domain") == (message.domain.value if message.domain else "unknown"):
                await self._evaluate_prediction(pred, outcome=outcome_content)
                pred["resolved"] = True

    async def _evaluate_prediction(self, prediction: dict, outcome: str) -> None:
        """Core evaluation: compare prediction vs outcome, classify error."""
        prompt = f"""
PREDICTION (made by {prediction['agent_name']}):
{prediction['content']}

ACTUAL OUTCOME:
{outcome}

Evaluate this prediction vs outcome:
1. Was the prediction correct? (yes/partial/no)
2. What type of error occurred (if any)?
   - INFORMATION_GAP, REASONING, MODEL_ERROR, SYSTEMATIC_BIAS, TIMING, CALIBRATION, BLIND_SPOT
3. Severity of error (0.0-1.0)
4. Specific correction for the agent

Return JSON:
{{
  "correct": "yes/partial/no",
  "error_type": "ERROR_TYPE or null",
  "error_severity": 0.0-1.0,
  "correction": "specific actionable correction",
  "pattern_indicator": "is this part of a systematic pattern? yes/no/possibly",
  "summary": "one-sentence summary"
}}
"""
        try:
            raw = await self.think(prompt, max_tokens=1024)

            import re
            json_match = re.search(r'\{.*\}', raw, re.DOTALL)
            if not json_match:
                return

            data = json.loads(json_match.group())
            error_type_str = data.get("error_type")

            record = AuditRecord(
                iteration=self.iteration,
                agent_id=prediction["agent_id"],
                prediction=prediction["content"][:500],
                outcome=outcome[:500],
                error_type=ErrorType(error_type_str) if error_type_str else None,
                error_severity=float(data.get("error_severity", 0.0)),
                correction=data.get("correction", ""),
                domain=prediction.get("domain"),
            )

            # Store in error patterns
            if record.error_type:
                self._error_patterns[record.error_type.value].append({
                    "agent_id":   record.agent_id,
                    "severity":   record.error_severity,
                    "correction": record.correction,
                    "timestamp":  datetime.utcnow().isoformat(),
                })

            # Store correction for the agent
            agent_id = prediction["agent_id"]
            if agent_id not in self._corrections:
                self._corrections[agent_id] = []
            self._corrections[agent_id].append(record.correction)

            # Persist audit record
            if self._memory and hasattr(self._memory, '_episodic'):
                await self._memory._episodic.store_audit({
                    "id":            record.id,
                    "iteration":     record.iteration,
                    "agent_id":      record.agent_id,
                    "prediction":    record.prediction,
                    "outcome":       record.outcome,
                    "error_type":    record.error_type.value if record.error_type else None,
                    "error_severity": record.error_severity,
                    "correction":    record.correction,
                    "domain":        record.domain,
                })

            # Send correction to originating agent
            if record.correction and record.error_severity > 0.3:
                await self._bus.publish(AgentMessage(
                    type=MessageType.AUDIT,
                    sender_id=self.id,
                    sender_name=self.name,
                    target_id=record.agent_id,
                    payload={
                        "error_type":    record.error_type.value if record.error_type else "unknown",
                        "severity":      record.error_severity,
                        "correction":    record.correction,
                        "iteration":     self.iteration,
                    },
                    severity=AlertSeverity.YELLOW if record.error_severity < 0.6 else AlertSeverity.ORANGE,
                ))

            self._log.info(
                "Prediction evaluated",
                agent=prediction["agent_name"],
                correct=data.get("correct"),
                error_type=error_type_str,
                severity=record.error_severity,
            )

        except Exception as exc:
            self._log.error("Evaluation failed", error=str(exc))

    async def _run_audit_cycle(self) -> None:
        """Full audit cycle — identify systematic patterns across all agents."""
        if not any(self._error_patterns.values()):
            return

        self._log.info("Running full audit cycle", cycle=self._audit_cycle)

        # Build error pattern summary
        pattern_summary = {}
        for error_type, records in self._error_patterns.items():
            if records:
                recent = records[-10:]
                pattern_summary[error_type] = {
                    "count": len(records),
                    "recent_severity_avg": sum(r["severity"] for r in recent) / len(recent),
                    "agents_affected": list(set(r["agent_id"][:8] for r in recent)),
                }

        prompt = f"""
AUDIT CYCLE #{self._audit_cycle}

ERROR PATTERN ANALYSIS:
{json.dumps(pattern_summary, indent=2)}

PENDING UNRESOLVED PREDICTIONS: {len([p for p in self._pending_predictions if not p.get('resolved')])}

CORRECTIONS DELIVERED: {sum(len(v) for v in self._corrections.values())} total

Based on these patterns:
1. What is the army's main systematic weakness?
2. Which domains are most error-prone?
3. What structural change would most improve performance?
4. Are there BLIND SPOTS — entire domains no agent is covering?

Return JSON:
{{
  "main_weakness": "...",
  "high_risk_domains": ["..."],
  "structural_recommendation": "...",
  "blind_spots_detected": ["..."],
  "army_learning_rate": "improving/stable/degrading",
  "critical_finding": "most important finding in one sentence"
}}
"""
        try:
            raw = await self.think(prompt, max_tokens=2048)

            import re
            json_match = re.search(r'\{.*\}', raw, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())

                # Store finding in memory
                if self._memory:
                    await self._memory.remember(
                        f"AUDIT CYCLE #{self._audit_cycle}: {data.get('critical_finding', '')}",
                        metadata={"type": "audit_cycle", "cycle": str(self._audit_cycle)},
                    )

                # Alert Commander of critical findings
                if data.get("blind_spots_detected"):
                    await self.alert(
                        f"BLIND SPOTS DETECTED: {', '.join(data['blind_spots_detected'])}",
                        AlertSeverity.ORANGE,
                    )

                self._log.info(
                    "Audit cycle complete",
                    main_weakness=data.get("main_weakness", "")[:100],
                    learning_rate=data.get("army_learning_rate"),
                )

        except Exception as exc:
            self._log.error("Audit cycle failed", error=str(exc))

    def get_corrections_for_agent(self, agent_id: str) -> list[str]:
        """Get accumulated corrections for a specific agent."""
        return self._corrections.get(agent_id, [])

    def get_error_summary(self) -> dict:
        """Get summary of all error patterns."""
        return {
            error_type: len(records)
            for error_type, records in self._error_patterns.items()
            if records
        }
