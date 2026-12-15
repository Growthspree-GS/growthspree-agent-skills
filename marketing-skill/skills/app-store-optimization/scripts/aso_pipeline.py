#!/usr/bin/env python3
# GrowthSpree agent-skills library: app-store-optimization
# Original GrowthSpree addition (not derived from upstream). Copyright (c) 2026 GrowthSpree.
# Distributed under the same terms as the rest of this skill; see ../LICENSE and ../PROVENANCE.md.
"""
Store-funnel to pipeline calculator for App Store Optimization.

Connects app-store metrics (impressions, page views, installs) to the outcomes
that matter downstream (activated accounts, SQLs, opportunities, closed-won
revenue). Reports stage conversion, cost per stage, value-ladder weighted value,
period-over-period change, and data-quality flags such as funnel inversions or
installs growing while pipeline does not.

Standard library only; no API calls. Counts come from App Store Connect,
Google Play Console, your attribution/MMP tool and your CRM.
"""

import argparse
import json
import sys
from typing import Any, Dict, List, Optional, Tuple

TOOL_VERSION = "1.0.0"
EXIT_OK, EXIT_WARN, EXIT_INVALID = 0, 1, 2

# Ordered funnel. Every stage is optional; give at least two.
STAGES: List[Tuple[str, str]] = [
    ("impressions", "Store impressions"),
    ("product_page_views", "Product page views"),
    ("installs", "Installs / first opens"),
    ("signups", "Sign-ups / accounts created"),
    ("activated", "Activated accounts"),
    ("pqls", "Product-qualified leads"),
    ("sqls", "Sales-qualified leads"),
    ("opportunities", "Sales-accepted opportunities"),
    ("closed_won", "Closed-won deals"),
]
STAGE_KEYS = [key for key, _ in STAGES]
STORE_STAGES = ("impressions", "product_page_views", "installs")
PIPELINE_STAGES = ("sqls", "opportunities", "closed_won")

# Weights are relative to one sign-up. Only the opportunity multiple is a
# published GrowthSpree starting point; every other stage must be calibrated
# to the client's ACV and supplied via "value_ladder".
DEFAULT_VALUE_LADDER: Dict[str, float] = {"signups": 1.0, "opportunities": 300.0}

GROWTH_THRESHOLD = 0.10   # +10% period-over-period counts as "growing"
FLAT_THRESHOLD = 0.02     # within +/-2% counts as "flat"


def _rate(numerator: Optional[float], denominator: Optional[float]) -> Optional[float]:
    if numerator is None or not denominator:
        return None
    return round(numerator / denominator, 4)


def _change(current: Optional[float], previous: Optional[float]) -> Optional[float]:
    if current is None or previous is None or previous == 0:
        return None
    return round((current - previous) / previous, 4)


def _clean_funnel(raw: Any, label: str) -> Dict[str, Optional[float]]:
    if not isinstance(raw, dict):
        raise ValueError(f"'{label}' must be an object of stage counts")
    unknown = [k for k in raw if k not in STAGE_KEYS]
    if unknown:
        raise ValueError(f"unknown stage(s) in '{label}': {', '.join(unknown)}; "
                         f"valid stages: {', '.join(STAGE_KEYS)}")
    funnel: Dict[str, Optional[float]] = {}
    for key in STAGE_KEYS:
        value = raw.get(key)
        if value is None:
            funnel[key] = None
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            raise ValueError(f"'{label}.{key}' must be a non-negative number")
        funnel[key] = value
    return funnel


def analyze_pipeline(data: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
    """Compute funnel conversion, costs, value-ladder value, trends and flags."""
    if not isinstance(data, dict):
        raise ValueError("input must be a JSON object")
    funnel = _clean_funnel(data.get("funnel"), "funnel")
    measured = [k for k in STAGE_KEYS if funnel[k] is not None]
    if len(measured) < 2:
        raise ValueError("'funnel' needs counts for at least two stages")

    warnings: List[str] = []
    spend = data.get("spend")
    if spend is not None and (not isinstance(spend, (int, float)) or spend < 0):
        raise ValueError("'spend' must be a non-negative number")
    revenue = data.get("closed_won_revenue")
    deal_value = data.get("average_deal_value")
    top = funnel[measured[0]]

    # Stage table, with conversion measured against the previous *measured* stage.
    stages: List[Dict[str, Any]] = []
    previous_key: Optional[str] = None
    for key, label in STAGES:
        count = funnel[key]
        if count is None:
            continue
        row: Dict[str, Any] = {"stage": key, "label": label, "count": count,
                               "conversion_from_previous": None, "conversion_from_top": _rate(count, top)}
        if previous_key is not None:
            row["previous_stage"] = previous_key
            row["conversion_from_previous"] = _rate(count, funnel[previous_key])
            if count > funnel[previous_key]:
                warnings.append(
                    f"funnel inversion: {key} ({count:g}) exceeds {previous_key} ({funnel[previous_key]:g}); "
                    "usually a tracking or attribution gap (e.g. web sign-ups mixed with app sign-ups). "
                    "Fix measurement before optimising.")
        if spend:
            row["cost_per"] = round(spend / count, 2) if count else None
        stages.append(row)
        previous_key = key

    # Pipeline outcomes.
    pipeline: Dict[str, Any] = {k: funnel[k] for k in PIPELINE_STAGES if funnel[k] is not None}
    if funnel["opportunities"] is not None and deal_value is not None:
        pipeline["pipeline_value"] = round(funnel["opportunities"] * deal_value, 2)
    if revenue is not None:
        pipeline["closed_won_revenue"] = revenue
    if funnel["closed_won"] is not None and funnel["opportunities"]:
        pipeline["win_rate"] = _rate(funnel["closed_won"], funnel["opportunities"])
    if funnel["installs"] and funnel["sqls"] is not None:
        pipeline["install_to_sql"] = _rate(funnel["sqls"], funnel["installs"])
    if not any(funnel[k] is not None for k in PIPELINE_STAGES):
        warnings.append(
            "no pipeline stages (sqls, opportunities, closed_won) supplied; ASO impact on pipeline cannot be "
            "measured. Connect store attribution to the CRM and report those stages.")

    # Efficiency.
    efficiency: Dict[str, Any] = {}
    if spend:
        for key in ("installs", "signups", "sqls", "opportunities", "closed_won"):
            if funnel[key]:
                efficiency[f"cost_per_{key}"] = round(spend / funnel[key], 2)
        if "pipeline_value" in pipeline:
            efficiency["pipeline_to_spend"] = round(pipeline["pipeline_value"] / spend, 2)
        if revenue is not None:
            efficiency["revenue_to_spend"] = round(revenue / spend, 2)
    elif spend is None:
        warnings.append("no 'spend' supplied; cost-per-stage metrics are omitted")

    # Value ladder.
    ladder_input = data.get("value_ladder")
    if ladder_input is None:
        ladder = dict(DEFAULT_VALUE_LADDER)
        warnings.append(
            "using the default value ladder (sign-up 1x, opportunity 300x); calibrate weights for every "
            "stage to the client's ACV and pass them as 'value_ladder'")
    else:
        if not isinstance(ladder_input, dict):
            raise ValueError("'value_ladder' must be an object of stage: weight")
        bad = [k for k in ladder_input if k not in STAGE_KEYS]
        if bad:
            raise ValueError(f"unknown stage(s) in 'value_ladder': {', '.join(bad)}")
        ladder = {k: float(v) for k, v in ladder_input.items()}
    weighted_units = 0.0
    contributions: Dict[str, float] = {}
    for key, weight in ladder.items():
        if funnel.get(key) is not None:
            contributions[key] = round(funnel[key] * weight, 2)
            weighted_units += funnel[key] * weight
    value_ladder: Dict[str, Any] = {"weights": ladder, "contributions": contributions,
                                    "weighted_units": round(weighted_units, 2)}
    unit_value = data.get("signup_unit_value")
    if unit_value is not None:
        value_ladder["weighted_value"] = round(weighted_units * unit_value, 2)

    result: Dict[str, Any] = {
        "period": data.get("period"),
        "currency": data.get("currency", "USD"),
        "stages": stages,
        "pipeline": pipeline,
        "efficiency": efficiency,
        "value_ladder": value_ladder,
    }

    # Period-over-period comparison.
    if data.get("previous") is not None:
        previous = _clean_funnel(data["previous"], "previous")
        trend = {k: _change(funnel[k], previous[k]) for k in STAGE_KEYS
                 if funnel[k] is not None and previous[k] is not None}
        result["trend"] = trend
        store_growth = max((trend[k] for k in STORE_STAGES if trend.get(k) is not None), default=None)
        pipeline_changes = [trend[k] for k in PIPELINE_STAGES if trend.get(k) is not None]
        if store_growth is not None and store_growth >= GROWTH_THRESHOLD and pipeline_changes \
                and max(pipeline_changes) <= FLAT_THRESHOLD:
            warnings.append(
                f"store volume grew {store_growth:.0%} but pipeline stages were flat or down; "
                "ASO is adding volume without pipeline. Check keyword intent and listing qualification.")
        if trend.get("installs") is not None and trend["installs"] <= -GROWTH_THRESHOLD:
            warnings.append(f"installs fell {abs(trend['installs']):.0%} period over period")

    return result, warnings


# ===========================================================================
# Command-line interface (same contract as the other scripts in this skill)
# ===========================================================================

DEMO_INPUT = {
    "period": "2026-11",
    "currency": "USD",
    "funnel": {"impressions": 180000, "product_page_views": 24000, "installs": 3100, "signups": 1450,
               "activated": 620, "pqls": 140, "sqls": 46, "opportunities": 19, "closed_won": 5},
    "previous": {"impressions": 150000, "product_page_views": 20500, "installs": 2650, "signups": 1300,
                 "activated": 560, "pqls": 130, "sqls": 47, "opportunities": 18, "closed_won": 5},
    "spend": 12000,
    "average_deal_value": 18000,
    "closed_won_revenue": 92000,
    "value_ladder": {"signups": 1, "activated": 4, "pqls": 25, "sqls": 100, "opportunities": 300},
    "signup_unit_value": 20,
}


def _load_json(path: str) -> Any:
    if path == "-":
        return json.load(sys.stdin)
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def _print_human(result: Dict[str, Any], warnings: List[str]) -> None:
    for warning in warnings:
        print(f"WARNING: {warning}", file=sys.stderr)
    period = f" ({result['period']})" if result.get("period") else ""
    print(f"ASO funnel to pipeline{period}")
    print(f"{'stage':<30}{'count':>12}{'conv prev':>11}{'conv top':>10}{'cost per':>11}")
    for row in result["stages"]:
        prev = row["conversion_from_previous"]
        top = row["conversion_from_top"]
        cost = row.get("cost_per")
        print(f"{row['label']:<30}{row['count']:>12,.0f}"
              f"{(f'{prev:.1%}' if prev is not None else '-'):>11}"
              f"{(f'{top:.2%}' if top is not None else '-'):>10}"
              f"{(f'{cost:,.2f}' if cost is not None else '-'):>11}")
    for section in ("pipeline", "efficiency", "value_ladder", "trend"):
        if result.get(section):
            print(f"\n{section}:")
            for key, value in result[section].items():
                print(f"  {key}: {value}")


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Connect app-store funnel metrics to activation, SQLs, opportunities and revenue.",
        epilog=(
            "Input JSON:\n"
            '  {"period": "2026-11", "currency": "USD",\n'
            '   "funnel": {"impressions": 180000, "product_page_views": 24000, "installs": 3100,\n'
            '              "signups": 1450, "activated": 620, "pqls": 140, "sqls": 46,\n'
            '              "opportunities": 19, "closed_won": 5},\n'
            '   "previous": {same stages, optional: enables trend flags},\n'
            '   "spend": 12000, "average_deal_value": 18000, "closed_won_revenue": 92000,\n'
            '   "value_ladder": {"signups": 1, "activated": 4, "sqls": 100, "opportunities": 300},\n'
            '   "signup_unit_value": 20}\n\n'
            "All stages are optional (give at least two). Exit code 1 means data-quality or\n"
            "pipeline flags were raised; read the warnings.\n"
            "Example: python aso_pipeline.py --input funnel.json --json"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--input", metavar="FILE", help='JSON input file, or "-" to read stdin')
    parser.add_argument("--demo", action="store_true", help="run on the embedded sample input")
    parser.add_argument("--json", action="store_true", help="print a JSON envelope instead of text")
    args = parser.parse_args(argv)
    try:
        data = DEMO_INPUT if args.demo else _load_json(args.input) if args.input else None
        if data is None:
            parser.error("give --input FILE (or --demo)")
        result, warnings = analyze_pipeline(data)
    except (OSError, json.JSONDecodeError, ValueError, KeyError, TypeError) as exc:
        print(f"ERROR: invalid input: {exc}", file=sys.stderr)
        return EXIT_INVALID
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    if args.json:
        envelope = {"tool": "aso_pipeline", "version": TOOL_VERSION, "warnings": warnings, "result": result}
        print(json.dumps(envelope, indent=2, ensure_ascii=False))
    else:
        _print_human(result, warnings)
    return EXIT_WARN if warnings else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
