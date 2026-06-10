"""
DAG Pipeline Definition v2 — Claude Code executes this directly.

Pure data structures defining the evaluation pipeline.
No API calls — Claude Code itself acts as the evaluation engine.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from datetime import datetime


PIPELINE_PHASES = [
    {
        "id": "phase_1",
        "name": "Fit",
        "name_ja": "Fit検証（顧客×課題×解決策）",
        "max_score": 50,
        "pass_score": 40,
        "pivot_score": 30,
        "cross_validate": False,
        "allow_pivot": True,
        "criteria": [
            {"name": "顧客セグメント明確性", "max": 10, "fatal_threshold": 4},
            {"name": "課題の深さ(Burning Need)", "max": 10, "fatal_threshold": 4},
            {"name": "10x改善(既存代替比)", "max": 10, "fatal_threshold": 4},
            {"name": "MVP検証可能性", "max": 10, "fatal_threshold": 4},
            {"name": "支払い意思", "max": 10, "fatal_threshold": 4},
        ],
    },
    {
        "id": "phase_2",
        "name": "Business Model",
        "name_ja": "ビジネスモデル検証（Lean Canvas+FS統合）",
        "max_score": 60,
        "pass_score": 48,
        "pivot_score": 36,
        "cross_validate": False,
        "allow_pivot": True,
        "criteria": [
            {"name": "UVP（独自の価値提案）", "max": 10, "fatal_threshold": 4},
            {"name": "収益モデル", "max": 10, "fatal_threshold": 4},
            {"name": "圧倒的優位性/モート", "max": 10, "fatal_threshold": 4},
            {"name": "市場性(TAM/SAM/SOM)", "max": 10, "fatal_threshold": 4},
            {"name": "法規制・リスク", "max": 10, "fatal_threshold": 4},
            {"name": "ナラティブ力", "max": 10, "fatal_threshold": 4},
        ],
    },
    {
        "id": "phase_3",
        "name": "Feasibility",
        "name_ja": "実現性検証（SPF+Heavy FS統合）",
        "max_score": 80,
        "pass_score": 64,
        "pivot_score": None,
        "cross_validate": True,
        "allow_pivot": False,
        "criteria": [
            {"name": "技術実現性", "max": 10, "fatal_threshold": 5},
            {"name": "ユニットエコノミクス(LTV/CAC)", "max": 10, "fatal_threshold": 5},
            {"name": "売上予測と投資回収", "max": 10, "fatal_threshold": 5},
            {"name": "競合優位性・参入障壁", "max": 10, "fatal_threshold": 5},
            {"name": "スケーラビリティ", "max": 10, "fatal_threshold": 5},
            {"name": "チーム・実行リソース", "max": 10, "fatal_threshold": 5},
            {"name": "資金調達力", "max": 10, "fatal_threshold": 5},
            {"name": "社会的意義・ナラティブ", "max": 10, "fatal_threshold": 5},
        ],
    },
    {
        "id": "phase_4",
        "name": "Growth",
        "name_ja": "成長性検証（PMF到達可能性＋陳腐化耐性）",
        "max_score": 50,
        "pass_score": 40,
        "pivot_score": None,
        "cross_validate": True,
        "allow_pivot": False,
        "criteria": [
            {"name": "Sean Ellisテスト予測", "max": 10, "fatal_threshold": 4},
            {"name": "マジックモーメント設計", "max": 10, "fatal_threshold": 4},
            {"name": "成長エンジン(Sticky/Viral/Paid)", "max": 10, "fatal_threshold": 4},
            {"name": "タイミング(Why Now?)", "max": 10, "fatal_threshold": 4},
            {"name": "陳腐化耐性（5年生存性）", "max": 10, "fatal_threshold": 4},
        ],
    },
]


RESEARCH_CATEGORIES = [
    {
        "id": "competitors",
        "name": "競合・類似サービス調査",
        "query_templates": [
            '"{keyword}" startup',
            '"{keyword}" サービス 企業',
            '"{keyword}" marketplace platform',
            '"{keyword}" failed shutdown postmortem',
        ],
        "collect": ["既存プレイヤー一覧", "資金調達状況", "差別化ポイント", "失敗した類似サービスとその死因"],
    },
    {
        "id": "market_size",
        "name": "市場規模・成長率",
        "query_templates": [
            '"{market}" market size 2025 2030',
            '"{market}" 市場規模 成長率',
        ],
        "collect": ["TAM/SAM/SOM推定値", "CAGR", "市場トレンド"],
    },
    {
        "id": "regulation",
        "name": "法規制・許認可",
        "query_templates": [
            '"{domain}" 規制 法律 許認可',
            '"{domain}" regulation compliance',
        ],
        "collect": ["必要な許認可", "法的リスク", "規制変更の動向"],
    },
    {
        "id": "failures",
        "name": "類似事業の失敗事例",
        "query_templates": [
            '"{similar_service}" failed why',
            '"{similar_service}" 失敗 撤退 理由',
            '"{business_model}" startup postmortem',
        ],
        "collect": ["失敗したサービスリスト", "失敗原因", "同じ轍を踏むリスク"],
    },
    {
        "id": "technology",
        "name": "技術動向・実現性",
        "query_templates": [
            '"{technology}" 最新 動向 2025',
            '"{technology}" cost feasibility',
        ],
        "collect": ["キーテクノロジーの成熟度", "コスト構造", "技術的ボトルネック"],
    },
]


def save_pipeline_definition(output_dir: str = "output") -> None:
    """Save pipeline definition as JSON for reference."""
    path = Path(output_dir)
    path.mkdir(exist_ok=True)
    with open(path / "pipeline_definition.json", "w", encoding="utf-8") as f:
        json.dump(
            {"phases": PIPELINE_PHASES, "research_categories": RESEARCH_CATEGORIES},
            f, ensure_ascii=False, indent=2,
        )


PIVOT_RULES = {
    "major": {
        "description": "顧客セグメント、課題定義、または解決策の根本を変更",
        "restart_from": "phase_1",
        "max_count": 2,
    },
    "minor": {
        "description": "収益モデル、チャネル、価格、スコープの調整",
        "restart_from": "failed_phase",
        "max_per_phase": 1,
    },
    "quality_checks": [
        "スコア改善予測が合計4点以上",
        "根本原因（5 Whys）を解消している",
        "新たな致命的リスクを生まない",
        "前回と異なる方向性",
        "同じ事業の範囲内",
    ],
    "reject_conditions": [
        "スコア改善予測が合計3点以下",
        "根本原因を解消していない",
        "新たな致命的リスクを生む",
        "前回のピボットと同じ方向性",
        "変更後のアイデアが別事業",
    ],
}


@dataclass
class PivotProposal:
    """A structured pivot proposal with RCA and simulation."""
    pivot_type: str  # "major" or "minor"
    restart_from: str  # phase id (e.g. "phase_1")
    root_cause_analysis: list[str]  # 5 Whys
    root_cause_summary: str
    change_before: str
    change_after: str
    why_this_fixes_root_cause: str
    score_simulation: dict  # {item: {current, predicted, delta, rationale}}
    predicted_total: int
    pass_threshold: int
    quality_checks: dict[str, bool]  # {check_name: passed}

    @property
    def passes_quality(self) -> bool:
        return all(self.quality_checks.values())

    @property
    def predicted_to_pass(self) -> bool:
        return self.predicted_total >= self.pass_threshold


@dataclass
class EvaluationResult:
    """Result of a single phase evaluation."""
    phase_id: str
    phase_name: str
    verdict: str  # "GO", "NO_GO", "CONDITIONAL_GO", "PIVOT"
    total_score: int
    max_score: int
    scores: list[dict]  # [{name, score, max, reasoning, is_fatal}]
    summary: str
    strengths: list[str]
    weaknesses: list[str]
    fatal_flaws: list[str]
    cross_validation: dict | None = None
    pivot_proposal: PivotProposal | None = None


@dataclass
class PipelineRun:
    """Full pipeline run state."""
    idea: str
    original_idea: str
    started_at: str = ""
    research_notes: dict = field(default_factory=dict)
    results: list[EvaluationResult] = field(default_factory=list)
    pivot_history: list[dict] = field(default_factory=list)
    major_pivots_used: int = 0
    minor_pivots_used: dict = field(default_factory=dict)  # {phase_id: count}
    final_verdict: str = ""
    is_alive: bool = True
    killed_at: str = ""
    kill_reason: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    def save(self, output_dir: str = "output") -> Path:
        path = Path(output_dir)
        path.mkdir(exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = path / f"evaluation_{ts}.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)
        return filename
