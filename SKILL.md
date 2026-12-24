---
name: biz-analyst-pro
version: 2.0.0
author: Youra
description: |
  End-to-end business & data analysis skill across all business domains (SaaS & unit
  economics, sales & revenue, marketing funnels, operations & finance).
  Produces script-verified metrics, logic & bias-checked insights, Markdown executive memos,
  and self-contained offline HTML reports (zero CDN dependency).
  Cross-harness compatible: Claude Code, Antigravity, Cursor, Codex CLI, Gemini CLI,
  and DeepSeek coding harnesses.
  Activate when the user asks to: analyze business/CSV/Excel data, audit KPIs or metrics,
  build a weekly/monthly/executive report, check ROI/CAC/LTV/churn/margin/funnel trends,
  or create a data visualization report.
  Do NOT activate for: simple arithmetic questions, single-cell Excel syntax lookups,
  UI-only mockups with no dataset, or pure code debugging unrelated to data/metrics.
---

# Biz Analyst Pro

> Verify every number in code. Test every claim for bias. Lead with the decision.

## Core Rules (Non-Negotiable)

1. **Script-verified math only:** Never calculate totals, growth rates, averages, margins, ratios, or rankings mentally in prose. Always run a Python script (e.g., `scripts/verify_metrics.py` or a targeted calculation snippet) and copy verified outputs directly into the report.
2. **Logic & bias guardrails:** Never treat correlation as causation. Explicitly check sample size, seasonality, outliers, survivorship bias, mix shift, and confounding factors before recommending action.
3. **Data hygiene before insight:** Check duplicates, missing rates, mixed currencies/units, date gaps, and timezone alignment *first*. If a critical issue affects >5% of key rows or corrupts a denominator, stop and flag it clearly.
4. **Conclusion first, uncertainty explicit:** State the headline conclusion, the **confidence level** (`High` / `Medium` / `Low`), key assumptions, and *"what data would disprove this conclusion?"*
5. **No silent package installs:** Never run hidden `pip install` or `npm install` commands. If an optional library is missing, tell the user and use the Python stdlib fallback (`scripts/verify_metrics.py`) or ask before installing.
6. **Offline-first HTML:** Default HTML reports must be **100% self-contained** (inline CSS + inline SVG charts + optional minimal inline JS). Do **not** load external CDN chart libraries unless the user explicitly asks for them.

---

## Output Format Decision

| User Intent | Output Format | Default? |
| --- | --- | --- |
| Quick exploration / Q&A | **Terminal + Markdown executive memo** | When user wants fast answers |
| Business analysis / KPI report / visualization | **Markdown summary + self-contained offline HTML report** | **Default** |
| Slide deck / presentation | **HTML slides (optional PPTX via `scripts/html2pptx.js`)** | Only when explicitly requested |
| Cleaned data / calculations | **CSV / JSON export + summary** | When requested |

---

## Unified Analysis Routing (No Dead Zones)

| Complexity | Criteria | Workflow Mode |
| --- | --- | --- |
| **Direct** | `<200 rows AND <=10 columns`, or single-metric question | Single-pass: `verify_metrics.py` → Logic check → Markdown / compact HTML |
| **Standard** | `200–1,000 rows OR 11–15 columns` | Structured 3-phase: Profile & Hygiene → Verified KPIs + Bias Checks → Report |
| **Deep Multi-Perspective** | `>1,000 rows OR >15 columns`, multi-table, or user asks for "deep analysis" | Full 4-phase: Profile & Hygiene → 3–5 Lenses → Parallel or Sequential Passes → Unified Synthesis |

### Cross-Harness Execution Modes (Phase 3)

Do **not** assume one specific agent tool name. Pick the mode supported by the active harness:

- **Parallel subagents** (when available): e.g., Claude Code (`Task`), Antigravity (`invoke_subagent`), or equivalent multi-agent tool — run 3–5 independent perspective passes in parallel.
- **Sequential perspective passes** (fallback for Cursor, Codex CLI, Gemini CLI, DeepSeek harnesses, or single-agent chats): run each analytical lens in order, recording verified numbers into a shared scratch summary before writing the final synthesis.

---

## Four-Phase Workflow

### Phase 1: Data Understanding & Hygiene Gate
Run `scripts/verify_metrics.py <file.csv>` (stdlib-only, zero dependencies) and optionally `scripts/read_csv.py` / `scripts/read_excel.py` (for Excel or rich profiling). Report:
1. **Shape & grain:** rows × columns, date range, what one row represents.
2. **Hygiene audit:** duplicate rows, duplicate key/date combos, missing % per column, outliers (IQR), constant columns, suspicious negative values in non-negative business fields (e.g., revenue, headcount, customers, price).
3. **Stop/Ask check:** If field definitions, currency, units, or audience are ambiguous — or a key metric has >5% missing/corrupt rows — **pause and clarify** before drawing business conclusions.

### Phase 2: Business Metric Verification & Lens Selection
Match the dataset to the relevant business domain(s) and compute **all** core metrics via Python:
- **SaaS & Unit Economics:** MRR/ARR, MoM/YoY growth, Net Revenue Retention (NRR), logo churn, CAC, LTV, LTV:CAC, CAC payback (months), gross margin, expansion vs contraction MRR.
- **Sales & Revenue:** Revenue mix, AOV/ACV, win rate, velocity, concentration risk (top segments/customers), seasonality.
- **Marketing & Funnels:** Stage-by-stage conversion rates, drop-off attribution, blended vs marginal CAC, ROAS, channel efficiency.
- **Operations & Finance:** Gross/operating/EBITDA margin, OpEx share (% of revenue), burn rate, runway, revenue per employee, variance vs prior period.

Select **3–5 non-overlapping analytical lenses** (e.g., *Unit Economics & Growth*, *Margin & Cost Structure*, *Risk & Data Integrity*, *Customer / Funnel Behavior*). Focus on concrete checks and falsifiable hypotheses — **do not** rely on celebrity role-play.

### Phase 3: Deep Analysis & Logic Guardrails
Every finding must pass this checklist before entering the report:
- [ ] **Numbers verified** from script output (exact decimals/units preserved; denominators stated).
- [ ] **Base-rate & denominator check:** Watch for small-sample distortion (e.g., +200% growth from 1 → 3 customers).
- [ ] **Correlation ≠ causation:** Flag possible confounders (pricing changes, seasonality, spend shifts, one-off events).
- [ ] **Mix-shift check:** Check if aggregate improvement hides a declining segment (Simpson's paradox).
- [ ] **Counter-argument:** Include at least 1 alternative explanation or condition that would reverse the recommendation.

### Phase 4: Unified Presentation
Synthesize into one cohesive executive voice (no separate persona headers in the final deliverable):

```text
1. Core Conclusion (1–3 sentences + Confidence: High / Medium / Low)
2. Key Metrics Table (script-verified, with period-over-period change)
3. What Drove the Change (mix, volume vs rate, cost vs revenue)
4. Anomalies, Risks & Data Limitations (explicitly note what data is missing)
5. Disconfirming Evidence / Alternative Explanations
6. Prioritized Action Plan (3–5 concrete items ranked by Impact × Effort × Risk)
7. Next Questions to Investigate
```

---

## Self-Contained HTML Report Contract

When producing an HTML report:
```css
html { background: #FAF8F4; color: #1F2421; }
body { max-width: 1120px; margin: 0 auto; padding: 36px 40px; font-family: system-ui, -apple-system, sans-serif; }
```
- **Zero CDN requirement:** Render bar/line/sparkline charts as **inline SVG** (Y-axis starts at `0` for bar charts; label key data points only).
- **Accessible hierarchy:** Supporting text ≥ 10pt, strong contrast, responsive grid (`max-width`, never fixed `width`).
- **Color meaning:** Green = healthy/positive, Red/amber = risk/decline, Neutral grey = reference/benchmark.
- **Avoid:** Dark neon themes, cluttered legends, truncated bar baselines, unverified numbers.

---

## Tools & Scripts

| Script | Dependencies | Purpose |
| --- | --- | --- |
| `scripts/verify_metrics.py` | **Python stdlib only** | Zero-dependency CSV hygiene audit, duplicate/null/outlier checks, period-over-period growth, and business KPI verification |
| `scripts/read_csv.py` | `pandas`, `tabulate`, `chardet` (optional) | Extended CSV profiling & formatting |
| `scripts/read_excel.py` | `pandas`, `openpyxl`, `tabulate` (optional) | Excel sheet listing, profiling & extraction |
| `scripts/html2pptx.js` | Node + `pptxgenjs`, `puppeteer` (optional) | Convert HTML slides to PPTX when explicitly requested |

---

## Reference File Index

| Need | File |
| --- | --- |
| Business domain KPI formulas & red flags | `references/domain-knowledge.md` |
| Detailed 4-phase & cross-harness workflow | `references/workflows.md` |
| Report styles & palette presets | `references/report-styles.md` |
| HTML & SVG chart component patterns | `references/html-templates.md` |
