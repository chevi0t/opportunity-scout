"""Data models for the startup evaluation pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Verdict(Enum):
    """Node evaluation result."""

    GO = "GO"
    NO_GO = "NO_GO"
    CONDITIONAL_GO = "CONDITIONAL_GO"
    PIVOT = "PIVOT"


class Phase(Enum):
    """DAG phases in execution order (v3)."""

    PHASE_0 = "phase_0"   # Research (no scoring)
    PHASE_1 = "phase_1"   # Fit (50pt)
    PHASE_2 = "phase_2"   # Business Model (60pt)
    PHASE_3 = "phase_3"   # Feasibility (80pt, CV)
    PHASE_4 = "phase_4"   # Growth (50pt, CV)
    FINAL = "FINAL"       # Final synthesis


@dataclass
class ScoreItem:
    """Individual scoring item within a feasibility study."""

    name: str
    score: int
    max_score: int
    reasoning: str
    is_fatal: bool = False  # True if this item alone can kill the idea


@dataclass
class PivotSuggestion:
    """A suggested pivot direction."""

    description: str
    rationale: str
    modified_idea: str  # The idea rewritten with the pivot applied
    confidence: float   # 0.0 - 1.0


@dataclass
class PhaseResult:
    """Result of a single phase evaluation."""

    phase: Phase
    verdict: Verdict
    summary: str
    score: int | None = None
    max_score: int | None = None
    score_items: list[ScoreItem] = field(default_factory=list)
    fatal_flaws: list[str] = field(default_factory=list)
    strengths: list[str] = field(default_factory=list)
    weaknesses: list[str] = field(default_factory=list)
    pivot_suggestions: list[PivotSuggestion] = field(default_factory=list)
    raw_analysis: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return self.verdict in (Verdict.GO, Verdict.CONDITIONAL_GO)

    @property
    def score_pct(self) -> float | None:
        if self.score is not None and self.max_score:
            return self.score / self.max_score * 100
        return None


@dataclass
class IdeaState:
    """The evolving state of a business idea through the pipeline."""

    original_idea: str
    current_idea: str  # May be modified by pivots
    phase_results: list[PhaseResult] = field(default_factory=list)
    pivot_history: list[PivotSuggestion] = field(default_factory=list)
    is_alive: bool = True
    kill_phase: Phase | None = None
    kill_reason: str = ""
    iteration: int = 0  # How many times the idea has been pivoted

    def kill(self, phase: Phase, reason: str) -> None:
        self.is_alive = False
        self.kill_phase = phase
        self.kill_reason = reason

    def pivot(self, suggestion: PivotSuggestion) -> None:
        self.pivot_history.append(suggestion)
        self.current_idea = suggestion.modified_idea
        self.iteration += 1

    @property
    def latest_result(self) -> PhaseResult | None:
        return self.phase_results[-1] if self.phase_results else None

    @property
    def cumulative_context(self) -> str:
        """Build context string from all prior phase results for downstream nodes."""
        parts = [f"## 事業アイデア\n{self.current_idea}\n"]
        if self.pivot_history:
            parts.append(f"## ピボット履歴 ({len(self.pivot_history)}回)")
            for i, p in enumerate(self.pivot_history, 1):
                parts.append(f"### ピボット{i}: {p.description}\n{p.rationale}\n")
        for r in self.phase_results:
            score_str = f" ({r.score}/{r.max_score})" if r.score is not None else ""
            parts.append(
                f"## {r.phase.value}{score_str} → {r.verdict.value}\n{r.summary}\n"
            )
        return "\n".join(parts)
