# Startup Killer v3

DAG駆動スタートアップ事業アイデア評価システム。4フェーズ＋自動リサーチ。

## 使い方

- **アイデア生成（デフォルト: マシンガンモード）**: 「アイデア出して」→ `ideagen.md` に従い20案弾幕→3秒キル→2-3案に絞って提示
- **アイデア評価（デフォルト: 並行評価）**: 2-3案を並行でPhase 1-2→Phase 2後に相互参照・合成→Phase 3以降は1案に絞る
- **狙撃モード**: ユーザーが特定のアイデアを持ち込んだ場合のみ、単体評価
- **仮想ヒアリング**: 「ヒアリングして」→ `evaluate/virtual_hearing.md` に従いペルソナ対話

## パイプライン

```
[IdeaGen] → [Phase 0: リサーチ] → [Phase 1: Fit] → [Phase 2: ビジネス] → [Phase 3: 実現性] → [Phase 4: 成長性]
```

| Phase | ファイル | 満点 | 通過 | CV |
|-------|---------|------|------|-----|
| 0 | `evaluate/phase0_research.md` | - | - | No |
| 1 | `evaluate/phase1_fit.md` | 50 | 40+ | No |
| 2 | `evaluate/phase2_business.md` | 60 | 48+ | No |
| 3 | `evaluate/phase3_feasibility.md` | 80 | 64+ | Yes (加重平均) |
| 4 | `evaluate/phase4_growth.md` | 50 | 40+ | Yes (加重平均) |

## CV方式

Phase 3-4: 加重平均（VC 40% / ドメイン専門家 35% / DA 25%）。DAに拒否権なし。

## ピボット

- メジャー2回（顧客/課題/解決策変更→Phase 1から）
- マイナー各Phase 1回（収益/チャネル変更→失敗Phaseから）
- 発動条件: 5 Whys＋改善予測＋質チェック。改善2点以下は却下
- 1点差ルール: 通過基準に1点不足はCONDITIONAL GOで次Phaseへ

## 結果保存（★重要）

評価結果は以下の3点セットで保存:

1. **JSON** (`output/evaluation_*.json`) — スキーマは `src/startup_evaluator/schema_template.json` に準拠
2. **Markdownレポート** (`output/evaluation_*.md` or `output/report_*.md`) — report.pyで生成
3. **セッションログ** (`output/logs/session_*.md`) — 評価中のチャット全文

### JSON必須項目
- 各項目のスコア＋reasoning（なぜその点数か）
- CVペルソナ個別reasoning（VC/専門家/DAそれぞれ）
- リサーチ→スコアの因果関係
- 前提条件・仮定一覧（検証状況: unverified/verified/disproved）
- キルクエスチョンへの具体的回答
- 評価者バイアスの自己申告

## ファイル構成

```
evaluate/
  _orchestrator.md        — パイプライン制御
  phase0_research.md      — WebSearchリサーチ手順
  phase1_fit.md           — Fit検証 50点
  phase2_business.md      — ビジネスモデル 60点
  phase3_feasibility.md   — 実現性 80点 ★CV
  phase4_growth.md        — 成長性 40点 ★CV
  virtual_hearing.md      — 仮想ヒアリング手順
  improvement_stock.md    — 改善策ストック（過去の評価から抽出した汎用改善策DB）
ideagen.md                — アイデア生成プロトコル
src/startup_evaluator/
  pipeline.py             — パイプライン定義
  models.py               — データモデル
  report.py               — Markdownレポート生成
  schema_template.json    — JSON保存スキーマテンプレート
output/                   — 評価結果(JSON+MD)
output/logs/              — セッションログ
```

## 評価姿勢

共感禁止。断定的。婉曲表現排除。5点は「辛うじて及第」。
リサーチ裏付けなし＝最大5点。
「死なない」×「ワクワクする」の交差点を狙え。
退屈な生存者はスケールしない。規制義務だけの動機はナラティブ最大4点。
