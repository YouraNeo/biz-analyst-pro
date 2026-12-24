# Biz Analyst Pro (v2.0.0)

**Author (v2.0):** Youra

> Cross-harness business & data analysis skill with **script-verified math**, **logic & bias guardrails**, and **self-contained offline HTML reports**.

Works across **Claude Code**, **Antigravity**, **Cursor**, **Codex CLI**, **Gemini CLI**, and **DeepSeek** coding harnesses.

## What's New in v2.0
1. **Zero-dependency math verifier (`scripts/verify_metrics.py`)** — runs with Python stdlib only (no `pip install`, no network calls). Audits duplicates, missing data, outliers, negative values, period-over-period deltas, and accounting ratio parity (`ARR == MRR * 12`, margins, OpEx totals, `LTV:CAC`).
2. **All-domain business logic & bias guardrails** — covers SaaS/unit economics, sales/revenue, marketing funnels, and operations/finance with explicit checks for correlation vs causation, seasonality, sample-size distortion, mix shift, confidence levels, and counter-arguments.
3. **Cross-harness execution** — parallel subagents where supported, clean sequential lens passes everywhere else.
4. **Offline-first HTML reports** — inline CSS + inline SVG charts (zero CDN requirement).
5. **Safer packaging** — silent `pip install` calls removed from `read_csv.py` / `read_excel.py`; unified routing thresholds (no dead zones); synced `SKILL.md`.

## Quick Install

### Windows (PowerShell)
```powershell
.\install.ps1 -Target claude       # or: antigravity | cursor | codex | gemini | all
```

### macOS / Linux (Bash)
```bash
chmod +x install.sh
./install.sh claude                # or: antigravity | cursor | codex | gemini | all
```

## Quick Verification (Sample Data)
```bash
python .claude/skills/data-analysis/scripts/verify_metrics.py sample-data/example.csv
```

## License & Attribution
Distributed under the **MIT License** — see [LICENSE](LICENSE).
Derived from the MIT-licensed `data-analysis-skill` project (2025) with substantial v2.0 upgrades in `SKILL.md`, `references/workflows.md`, `scripts/verify_metrics.py`, `scripts/read_csv.py`, `scripts/read_excel.py`, installers, and documentation.
