# Workflows Reference

> Cross-harness operational guide for **Biz Analyst Pro**.
> Works identically in Claude Code, Antigravity, Cursor, Codex CLI, Gemini CLI, and DeepSeek harnesses.

---

## 1. Unified Routing Rules (Zero Dead Zones)

| Mode | Trigger Criteria | Execution Path |
| --- | --- | --- |
| **Direct** | `<200 rows AND <=10 columns`, or single-metric lookup | `verify_metrics.py` → Logic check → Markdown / compact HTML |
| **Standard** | `200–1,000 rows OR 11–15 columns` | Phases 1 → 2 → 3 (sequential passes) → 4 |
| **Deep** | `>1,000 rows OR >15 columns`, multi-table, or user explicitly asks for "deep analysis" / "board report" | Phases 1 → 2 → 3 (parallel subagents if supported, else sequential) → 4 |

Do **not** trigger full workflow for:
- Simple Excel formula syntax questions
- Pure code debugging unrelated to data/metrics
- Mockups with no real dataset

---

## 2. Phase 1: Data Understanding & Hygiene Gate

1. **Run zero-dependency audit first:**
   ```bash
   python scripts/verify_metrics.py <file.csv> --format json
   ```
   *(For `.xlsx` files, use `python scripts/read_excel.py <file.xlsx> --all-sheets` first.)*
2. **Verify and report:**
   - Dimensions (rows × columns) & exact grain (what one row represents)
   - Date column coverage, gaps, duplicate dates/keys
   - Missing value % per column (**warn >5%, halt >20% on key metric**)
   - IQR outliers & negative values in non-negative fields (revenue, customers, headcount, price, spend)
3. **Clarification Gate — ask the user before proceeding if:**
   - Currency, unit, or fiscal-calendar definitions are ambiguous
   - Key column meaning is unclear (e.g., gross vs net revenue, blended vs paid CAC)
   - Target audience is unspecified (exec/board vs operator vs investor)

---

## 3. Phase 2: Business Metric Verification & Analytical Lenses

Select **3–5 non-overlapping lenses** matching the dataset's actual columns:

| Lens | Focus Areas | Required Script Checks |
| --- | --- | --- |
| **Growth & Demand** | MRR/ARR/Revenue trend, MoM/YoY, volume vs price/ACV, seasonality | Period deltas, CAGR/MoM %, start-vs-end ratio |
| **Unit Economics & Retention** | CAC, LTV, LTV:CAC, payback months, churn, NRR, expansion vs contraction | Derived ratios compared against reported columns |
| **Margins & Cost Structure** | Gross margin, OpEx % of revenue (S&M, R&D, G&A), EBITDA, rev/employee | Cost share shifts, margin bps change |
| **Funnel & Conversion** | Stage conversion rates, drop-off drivers, channel efficiency, ROAS | Step-to-step conversion %, sample size per stage |
| **Risk & Data Integrity** | Outliers, anomalies, concentration, missing fields, metric inconsistencies | Reported vs recomputed delta flags |

*(Write concrete questions and falsifiable hypotheses — no celebrity role-play required.)*

---

## 4. Phase 3: Cross-Harness Execution Modes

### Mode A — Parallel Subagents (When Available)
Use when the active harness supports parallel agent delegation (e.g., Claude Code `Task`, Antigravity `invoke_subagent`). Launch 1 subagent per lens with:
1. Exact lens scope & hypotheses to test
2. Dataset path + output of `verify_metrics.py`
3. Strict rule: *run Python to verify every calculation; return numbers + limitations + confidence level*

### Mode B — Sequential Perspective Passes (Universal Fallback)
Use in Cursor, Codex CLI, Gemini CLI, DeepSeek harnesses, or single-agent sessions. Execute each lens sequentially, appending verified findings to a short scratch checklist before synthesizing.

### Mandatory Logic & Bias Audit (Before Writing Report)
1. **Arithmetic parity:** Do recomputed ratios match the dataset's pre-computed columns (e.g., `ltv / cac` vs `ltv_cac_ratio`, `gross_profit / revenue` vs `gross_margin_pct`)? Flag mismatches.
2. **Sample size / base-rate:** Note small denominators that inflate % changes.
3. **Causation check:** Label observed relationships as *correlated* unless a controlled test or direct accounting identity proves causation.
4. **Confounders & seasonality:** Check month-end spikes, holiday effects, pricing shifts, or headcount lags.
5. **Counter-hypothesis:** Write at least 1 plausible alternative explanation or disconfirming signal.

---

## 5. Phase 4: Unified Presentation

Structure the final output in one consistent senior-analyst voice (no persona headers):

1. **Core Conclusion** — 1–3 sentences, verdict first, plus **Confidence: High / Medium / Low**
2. **Verified KPI Scorecard** — exact start/end/min/max/delta numbers from script output
3. **Key Drivers** — volume vs rate, revenue vs cost, expansion vs churn
4. **Risks, Anomalies & Data Gaps** — include every hygiene warning from Phase 1
5. **Alternative Explanations / Disconfirming Evidence**
6. **Prioritized Recommendations** — 3–5 concrete actions ranked by Impact × Effort × Risk
7. **Follow-Up Questions** — what additional data would sharpen the decision

Default deliverable: **Markdown summary + self-contained offline HTML report** (inline SVG charts, zero CDN dependencies).
