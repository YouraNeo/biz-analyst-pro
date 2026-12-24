# Changelog

## v2.0.0 — Business Logic, Verification & Cross-Harness Edition
- **Added `scripts/verify_metrics.py`** — zero-dependency (Python stdlib only) CSV hygiene audit, duplicate/null/outlier/negative-value checks, period-over-period growth, and automated accounting/ratio consistency checks (`ARR = MRR * 12`, gross/EBITDA margins, OpEx sum, LTV:CAC).
- **Added logic & bias guardrails** — mandatory checks for correlation vs causation, sample-size/base-rate distortion, mix shift (Simpson's paradox), seasonality, explicit confidence levels, and counter-arguments.
- **Unified routing thresholds** — removed dead zone between `<200`, `200–1,000`, and `>1,000` rows.
- **Cross-harness compatibility** — replaced Claude-only `Task` subagent calls with dual execution modes (parallel subagents when supported, sequential passes for Cursor/Codex/Gemini CLI/DeepSeek harnesses).
- **Offline-first HTML default** — self-contained inline SVG reports with zero external CDN dependencies.
- **Removed silent `pip install` calls** from `read_csv.py` and `read_excel.py` (safer for marketplace security scans).
- **Synced root `SKILL.md` and `.claude/skills/data-analysis/SKILL.md`** to eliminate drift.
- **Added cross-OS installers** (`install.ps1` and `install.sh`).
- **Updated `package.json`** metadata and preserved original MIT `LICENSE`.
