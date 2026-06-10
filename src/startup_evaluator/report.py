"""Markdown report generator for evaluation results."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path


def generate_report(evaluation_json_path: str) -> Path:
    """Read an evaluation JSON and generate a readable markdown report."""
    with open(evaluation_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    md = _build_report(data)

    out_path = Path(evaluation_json_path).with_suffix(".md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(md)
    return out_path


def generate_report_from_dict(data: dict, output_dir: str = "output", slug: str = "") -> Path:
    """Generate a markdown report directly from evaluation data dict."""
    md = _build_report(data)

    path = Path(output_dir)
    path.mkdir(exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    slug_part = f"_{slug}" if slug else ""
    filename = path / f"report_{ts}{slug_part}.md"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(md)
    return filename


def _build_report(data: dict) -> str:
    """Build markdown string from evaluation data."""
    lines: list[str] = []
    w = lines.append

    # Header
    verdict_emoji = {"NO_GO": "🪦", "GO": "🏆", "CONDITIONAL_GO": "⚠️"}
    final = data.get("final_verdict", "NO_GO")
    emoji = verdict_emoji.get(final, "❓")

    w(f"# {emoji} 評価レポート: {data.get('idea', 'N/A')}")
    w("")
    w(f"**評価日時**: {data.get('started_at', datetime.now().isoformat())}")
    w(f"**プロトコルバージョン**: {data.get('protocol_version', 'N/A')}")
    w(f"**最終判定**: **{final}**")
    w(f"**推定成功確率**: {data.get('estimated_success_rate', 'N/A')}")
    w("")

    # Idea evolution
    w("---")
    w("## アイデアの変遷")
    w("")
    w(f"**元のアイデア**: {data.get('original_idea', 'N/A')}")
    w("")
    if data.get("final_idea") and data["final_idea"] != data.get("original_idea"):
        w(f"**最終形**: {data['final_idea']}")
        w("")
    w(f"**ピボット回数**: {data.get('pivot_count', 0)}")
    w("")

    # Pivot history (detailed)
    pivots = data.get("pivot_history", [])
    if pivots:
        w("### ピボット履歴")
        w("")
        for p in pivots:
            num = p.get("pivot_num", "?")
            ptype = p.get("type", "unknown")
            w(f"#### ピボット #{num}（{ptype}）")
            w("")
            w(f"- **変更前**: {p.get('change_before', p.get('from', 'N/A'))}")
            w(f"- **変更後**: {p.get('change_after', p.get('to', 'N/A'))}")
            w("")

            # Root cause analysis (5 Whys)
            rca = p.get("root_cause_analysis", [])
            if rca:
                w("**根本原因分析 (5 Whys):**")
                w("")
                for i, why in enumerate(rca, 1):
                    w(f"{i}. {why}")
                w("")

            if p.get("root_cause_summary"):
                w(f"**根本原因**: {p['root_cause_summary']}")
                w("")

            if p.get("why_fixes_root_cause"):
                w(f"**なぜこの変更が根本原因を解消するか**: {p['why_fixes_root_cause']}")
                w("")

            # Score simulation
            sim = p.get("score_simulation", {})
            if sim:
                w("**スコア改善シミュレーション:**")
                w("")
                w("| 項目 | 変更前 | 予測 | 差分 | 根拠 |")
                w("|------|--------|------|------|------|")
                for item_name, item_data in sim.items():
                    if isinstance(item_data, dict):
                        w(f"| {item_name} | {item_data.get('current', '?')} | {item_data.get('predicted', '?')} | +{item_data.get('delta', '?')} | {item_data.get('rationale', '')} |")
                w("")
                w(f"- **予測合計**: {p.get('predicted_total', '?')}")
                w(f"- **実際の合計**: {p.get('actual_total', '?')}")
                if p.get("prediction_accuracy"):
                    w(f"- **予測精度**: {p['prediction_accuracy']}")
                w("")

            # Quality checks
            qc = p.get("quality_checks", {})
            if qc:
                w("**質チェック:**")
                w("")
                for check, passed in qc.items():
                    mark = "✅" if passed else "❌"
                    w(f"- {mark} {check}")
                w("")

            if p.get("result"):
                w(f"**結果**: {p['result']}")
                w("")

    # Rejected pivots
    rejected = data.get("rejected_pivots", [])
    if rejected:
        w("### 却下されたピボット")
        w("")
        for rp in rejected:
            w(f"**{rp.get('type', '?')}ピボット案** ({rp.get('phase', '?')})")
            w("")
            if rp.get("proposal"):
                w(f"- 提案: {rp['proposal']}")
            w(f"- **却下理由**: {rp.get('rejection_reason', 'N/A')}")
            if rp.get("five_whys"):
                w("")
                w("5 Whys:")
                for i, why in enumerate(rp["five_whys"], 1):
                    w(f"  {i}. {why}")
            w("")

    # Phase results summary table
    phases = data.get("phases", [])
    if phases:
        w("---")
        w("## フェーズ別結果サマリー")
        w("")
        w("| フェーズ | スコア | 判定 |")
        w("|---------|--------|------|")
        for p in phases:
            phase_id = p.get("phase", p.get("phase_id", "?"))
            score = p.get("total_score", "-")
            max_s = p.get("max_score", "-")
            verdict = p.get("verdict", "?")
            verdict_mark = {
                "GO": "✅ GO",
                "NO_GO": "❌ NO-GO",
                "CONDITIONAL_GO": "⚠️ CONDITIONAL",
                "PIVOT": "🔄 PIVOT",
            }.get(verdict, verdict)
            w(f"| {phase_id} | {score}/{max_s} | {verdict_mark} |")
        w("")

    # Detailed phase results
    if phases:
        w("---")
        w("## フェーズ詳細")
        w("")
        for p in phases:
            phase_id = p.get("phase", p.get("phase_id", "?"))
            verdict = p.get("verdict", "?")
            score = p.get("total_score", "-")
            max_s = p.get("max_score", "-")

            w(f"### {phase_id} — {score}/{max_s} → {verdict}")
            w("")

            # Full analysis text (思考プロセスの転記)
            analysis = p.get("analysis")
            if analysis:
                w(analysis)
                w("")

            # Score items
            scores = p.get("scores", [])
            if scores:
                w("| 項目 | スコア | 致命 | 理由 |")
                w("|------|--------|------|------|")
                for s in scores:
                    name = s.get("name", "?")
                    sc = s.get("score", "?")
                    mx = s.get("max", s.get("max_score", 10))
                    fatal = " 💀" if s.get("is_fatal") else ""
                    reasoning = s.get("reasoning", "")
                    w(f"| {name} | {sc}/{mx}{fatal} | {'致命' if s.get('is_fatal') else '-'} | {reasoning} |")
                w("")

            # Cross validation
            cv = p.get("cross_validation")
            if cv:
                w("**クロスバリデーション**:")
                w("")
                for persona, pdata in cv.items():
                    if isinstance(pdata, dict):
                        total = pdata.get("total", "-")
                        w(f"- {persona}: {total}点")
                    else:
                        w(f"- {persona}: {pdata}点")
                w("")

            # Final min scores
            fmin = p.get("final_scores_min")
            if fmin:
                w("**最低点採用結果**: " + ", ".join(
                    f"{k}={v}" for k, v in fmin.items()
                ))
                w("")

    # Kill info
    if data.get("killed_at"):
        w("---")
        w("## 没判定")
        w("")
        w(f"**没フェーズ**: {data['killed_at']}")
        w(f"**理由**: {data.get('kill_reason', 'N/A')}")
        w("")

    # Rescue scenarios
    rescues = data.get("rescue_scenarios", [])
    if rescues:
        w("### 救済シナリオ")
        w("")
        for r in rescues:
            w(f"- {r}")
        w("")

    # Research notes
    research = data.get("research_notes", {})
    if research:
        w("---")
        w("## リサーチノート")
        w("")
        for category, content in research.items():
            w(f"### {category}")
            w("")
            if isinstance(content, dict):
                for k, v in content.items():
                    if isinstance(v, list):
                        w(f"**{k}**:")
                        for item in v:
                            if isinstance(item, dict):
                                w(f"- {', '.join(f'{ik}: {iv}' for ik, iv in item.items())}")
                            else:
                                w(f"- {item}")
                    else:
                        w(f"- **{k}**: {v}")
            elif isinstance(content, str):
                w(content)
            w("")

    # Virtual Hearing
    vh = data.get("virtual_hearing")
    if vh:
        w("---")
        w("## 仮想ヒアリング")
        w("")

        # Personas and their responses
        personas = vh.get("personas", [])
        for p in personas:
            name = p.get("name", "?")
            role = p.get("role", "")
            age = p.get("age", "")
            verdict = p.get("verdict", "")
            w(f"### {name}（{role}・{age}歳）→ **{verdict}**")
            w("")
            if p.get("profile"):
                w(f"*{p['profile']}*")
                w("")
            conditions = p.get("conditions", [])
            if conditions:
                w("**導入条件:**")
                for c in conditions:
                    w(f"- {c}")
                w("")
            quotes = p.get("key_quotes", [])
            if quotes:
                w("**主要発言:**")
                for q in quotes:
                    w(f"> {q}")
                    w("")

        # Common barriers
        barriers = vh.get("common_barriers", [])
        if barriers:
            w("### 共通する障壁")
            w("")
            w("| 障壁 | 言及者 | 深刻度 |")
            w("|------|--------|--------|")
            for b in barriers:
                mentioned = ", ".join(b.get("mentioned_by", []))
                w(f"| {b.get('barrier', '')} | {mentioned} | {b.get('severity', '')} |")
            w("")

        # Unexpected findings
        findings = vh.get("unexpected_findings", [])
        if findings:
            w("### 想定外の発見")
            w("")
            for f_item in findings:
                w(f"- **{f_item.get('finding', '')}**（{f_item.get('source', '')}）→ {f_item.get('impact', '')}")
            w("")

        # Product modifications
        mods = vh.get("product_modifications", [])
        if mods:
            w("### ヒアリングから得られた修正点")
            w("")
            for m in mods:
                w(f"- {m}")
            w("")

    # Sources
    sources = data.get("sources", [])
    if sources:
        w("---")
        w("## ソース")
        w("")
        for s in sources:
            w(f"- {s}")
        w("")

    # Narrative score
    if data.get("narrative_score"):
        w("---")
        w(f"**ナラティブスコア**: {data['narrative_score']}")
        w("")

    # Footer
    w("---")
    w(f"*Generated by Startup Killer v3 — {datetime.now().strftime('%Y-%m-%d %H:%M')}*")

    return "\n".join(lines)
