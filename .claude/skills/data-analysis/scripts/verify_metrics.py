#!/usr/bin/env python3
"""
verify_metrics.py — Zero-dependency CSV hygiene & business KPI verifier.

Uses Python standard library ONLY (no pip installs, no network access).
Outputs verified summary stats, data-quality warnings, period-over-period
changes, and automated accounting/ratio consistency checks.

Usage:
    python verify_metrics.py <file.csv> [--date-col <col>] [--format md|json]
"""

import argparse
import csv
import json
import math
import statistics
import sys
from pathlib import Path


NON_NEGATIVE_KEYWORDS = (
    "revenue", "mrr", "arr", "sales", "price", "cost", "cogs", "opex",
    "cac", "ltv", "customer", "headcount", "employee", "users", "orders",
    "sessions", "leads", "impressions", "clicks", "spend", "budget",
)


def parse_float(val):
    if val is None:
        return None
    s = str(val).strip()
    if s == "" or s.lower() in {"na", "n/a", "null", "none", "nan", "-"}:
        return None
    s = s.replace(",", "").replace("$", "").replace("€", "").replace("£", "").replace("₹", "").replace("%", "")
    try:
        num = float(s)
        return None if math.isnan(num) or math.isinf(num) else num
    except ValueError:
        return None


def iqr_outliers(values):
    if len(values) < 8:
        return []
    s = sorted(values)
    q1 = s[len(s) // 4]
    q3 = s[(3 * len(s)) // 4]
    iqr = q3 - q1
    if iqr == 0:
        return []
    lo = q1 - 1.5 * iqr
    hi = q3 + 1.5 * iqr
    return [v for v in values if v < lo or v > hi]


def pct_change(first, last):
    if first is None or last is None or first == 0:
        return None
    return ((last - first) / abs(first)) * 100.0


def detect_date_col(headers):
    for h in headers:
        hl = h.lower()
        if any(k in hl for k in ("date", "month", "period", "week", "quarter", "dt")):
            return h
    return None


def ratio_checks(rows, headers):
    """Cross-check common business identities against pre-computed columns."""
    hset = {h.lower(): h for h in headers}
    findings = []

    def check_formula(name, required_keys, calc_fn, target_key, tol_abs=0.15, tol_rel=0.01):
        if not all(k in hset for k in required_keys + [target_key]):
            return
        mismatches = 0
        checked = 0
        max_diff = 0.0
        for row in rows:
            vals = {k: parse_float(row.get(hset[k])) for k in required_keys}
            target = parse_float(row.get(hset[target_key]))
            if target is None or any(v is None for v in vals.values()):
                continue
            expected = calc_fn(vals)
            if expected is None:
                continue
            checked += 1
            diff = abs(expected - target)
            if diff > max_diff:
                max_diff = diff
            if diff > max(tol_abs, abs(target) * tol_rel):
                mismatches += 1
        if checked > 0:
            findings.append({
                "check": name,
                "rows_checked": checked,
                "mismatches": mismatches,
                "max_abs_diff": round(max_diff, 4),
                "status": "PASS" if mismatches == 0 else "WARN",
            })

    check_formula("arr == mrr * 12", ["mrr"], lambda v: v["mrr"] * 12, "arr", tol_abs=1.0, tol_rel=0.005)
    check_formula(
        "gross_profit == revenue - cogs",
        ["revenue", "cogs"],
        lambda v: v["revenue"] - v["cogs"],
        "gross_profit",
        tol_abs=1.0,
        tol_rel=0.005,
    )
    check_formula(
        "gross_margin_pct == (gross_profit / revenue) * 100",
        ["gross_profit", "revenue"],
        lambda v: (v["gross_profit"] / v["revenue"]) * 100.0 if v["revenue"] else None,
        "gross_margin_pct",
        tol_abs=0.15,
        tol_rel=0.005,
    )
    check_formula(
        "ebitda == gross_profit - total_opex",
        ["gross_profit", "total_opex"],
        lambda v: v["gross_profit"] - v["total_opex"],
        "ebitda",
        tol_abs=1.0,
        tol_rel=0.005,
    )
    check_formula(
        "ebitda_margin_pct == (ebitda / revenue) * 100",
        ["ebitda", "revenue"],
        lambda v: (v["ebitda"] / v["revenue"]) * 100.0 if v["revenue"] else None,
        "ebitda_margin_pct",
        tol_abs=0.15,
        tol_rel=0.005,
    )
    check_formula(
        "total_opex == S&M + R&D + G&A",
        ["sales_marketing", "research_development", "general_admin"],
        lambda v: v["sales_marketing"] + v["research_development"] + v["general_admin"],
        "total_opex",
        tol_abs=1.0,
        tol_rel=0.005,
    )
    check_formula(
        "ltv_cac_ratio == ltv / cac",
        ["ltv", "cac"],
        lambda v: (v["ltv"] / v["cac"]) if v["cac"] else None,
        "ltv_cac_ratio",
        tol_abs=0.05,
        tol_rel=0.01,
    )
    return findings


def analyze_csv(path: Path, date_col_arg=None):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        sample = f.read(4096)
        f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel
        reader = csv.DictReader(f, dialect=dialect)
        headers = list(reader.fieldnames or [])
        rows = list(reader)

    if not headers or not rows:
        return {"error": "CSV file is empty or missing headers."}

    date_col = date_col_arg or detect_date_col(headers)
    if date_col and date_col in headers:
        rows.sort(key=lambda r: (r.get(date_col) or ""))

    n_rows = len(rows)
    seen_rows = set()
    dup_rows = 0
    for r in rows:
        key = tuple(r.get(h, "") for h in headers)
        if key in seen_rows:
            dup_rows += 1
        seen_rows.add(key)

    dup_dates = 0
    date_range = None
    if date_col and date_col in headers:
        date_vals = [str(r.get(date_col, "")).strip() for r in rows if str(r.get(date_col, "")).strip()]
        if date_vals:
            date_range = f"{date_vals[0]} -> {date_vals[-1]}"
            dup_dates = len(date_vals) - len(set(date_vals))

    columns = []
    warnings = []
    if dup_rows > 0:
        warnings.append(f"Found {dup_rows} exact duplicate row(s).")
    if dup_dates > 0:
        warnings.append(f"Found {dup_dates} duplicate value(s) in date column '{date_col}'.")

    for col in headers:
        raw_vals = [r.get(col) for r in rows]
        missing = sum(1 for v in raw_vals if v is None or str(v).strip() == "")
        missing_pct = (missing / n_rows) * 100.0
        parsed_nums = [parse_float(v) for v in raw_vals]
        non_null_nums = [v for v in parsed_nums if v is not None]
        is_numeric = len(non_null_nums) >= max(1, int(0.8 * (n_rows - missing)))

        info = {
            "column": col,
            "type": "numeric" if is_numeric and col != date_col else "text/date",
            "missing": missing,
            "missing_pct": round(missing_pct, 2),
        }

        if missing_pct > 20:
            warnings.append(f"HIGH MISSINGNESS: '{col}' is {missing_pct:.1f}% empty.")
        elif missing_pct > 5:
            warnings.append(f"Missing data: '{col}' is {missing_pct:.1f}% empty.")

        if info["type"] == "numeric" and non_null_nums:
            first_v = non_null_nums[0]
            last_v = non_null_nums[-1]
            chg = pct_change(first_v, last_v)
            outliers = iqr_outliers(non_null_nums)
            neg_count = sum(1 for v in non_null_nums if v < 0)
            info.update({
                "first": round(first_v, 4),
                "last": round(last_v, 4),
                "pct_change": round(chg, 2) if chg is not None else None,
                "min": round(min(non_null_nums), 4),
                "max": round(max(non_null_nums), 4),
                "mean": round(statistics.mean(non_null_nums), 4),
                "median": round(statistics.median(non_null_nums), 4),
                "iqr_outliers": len(outliers),
                "negative_values": neg_count,
            })
            if neg_count > 0 and any(k in col.lower() for k in NON_NEGATIVE_KEYWORDS):
                warnings.append(f"Negative value check: '{col}' has {neg_count} negative row(s).")
            if len(outliers) > 0:
                warnings.append(f"Outlier check: '{col}' has {len(outliers)} IQR outlier(s).")

        columns.append(info)

    checks = ratio_checks(rows, headers)
    for c in checks:
        if c["status"] == "WARN":
            warnings.append(
                f"Formula mismatch: {c['check']} ({c['mismatches']}/{c['rows_checked']} rows, max diff {c['max_abs_diff']})."
            )

    return {
        "file": path.name,
        "rows": n_rows,
        "columns": len(headers),
        "date_column": date_col,
        "date_range": date_range,
        "duplicate_rows": dup_rows,
        "duplicate_dates": dup_dates,
        "warnings": warnings,
        "ratio_checks": checks,
        "metrics": columns,
    }


def render_markdown(res: dict) -> str:
    if "error" in res:
        return f"ERROR: {res['error']}"
    out = [
        f"# Verified Metrics Audit: {res['file']}",
        "",
        f"- **Dimensions:** {res['rows']:,} rows x {res['columns']} columns",
        f"- **Date column:** `{res['date_column']}` ({res['date_range'] or 'N/A'})",
        f"- **Duplicate rows:** {res['duplicate_rows']} | **Duplicate dates:** {res['duplicate_dates']}",
        "",
        "## Hygiene & Logic Warnings",
    ]
    if res["warnings"]:
        for w in res["warnings"]:
            out.append(f"- [WARN] {w}")
    else:
        out.append("- [PASS] No critical hygiene warnings detected.")

    if res["ratio_checks"]:
        out.extend(["", "## Accounting & Ratio Consistency Checks", "", "| Check | Rows | Mismatches | Max Diff | Status |", "| --- | ---: | ---: | ---: | --- |"])
        for c in res["ratio_checks"]:
            out.append(f"| `{c['check']}` | {c['rows_checked']} | {c['mismatches']} | {c['max_abs_diff']} | **{c['status']}** |")

    out.extend(["", "## Numeric Metrics Summary (Verified)", "", "| Column | First | Last | Change % | Mean | Median | Min | Max | Null % |", "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for m in res["metrics"]:
        if m["type"] != "numeric":
            continue
        chg = f"{m['pct_change']:+.2f}%" if m.get("pct_change") is not None else "N/A"
        out.append(
            f"| `{m['column']}` | {m['first']:,.2f} | {m['last']:,.2f} | {chg} | "
            f"{m['mean']:,.2f} | {m['median']:,.2f} | {m['min']:,.2f} | {m['max']:,.2f} | {m['missing_pct']:.1f}% |"
        )
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description="Zero-dependency CSV hygiene and business KPI verifier.")
    parser.add_argument("file", help="Path to CSV file")
    parser.add_argument("--date-col", help="Explicit date/period column name")
    parser.add_argument("--format", choices=["md", "json"], default="md", help="Output format")
    args = parser.parse_args()

    path = Path(args.file)
    if not path.exists():
        print(f"Error: File not found: {path}", file=sys.stderr)
        sys.exit(1)

    res = analyze_csv(path, args.date_col)
    if args.format == "json":
        print(json.dumps(res, indent=2))
    else:
        print(render_markdown(res))


if __name__ == "__main__":
    main()
