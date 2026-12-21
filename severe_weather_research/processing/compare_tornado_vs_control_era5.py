#!/usr/bin/env python3
"""Create a descriptive, equal-event-day tornado vs severe-control comparison."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

METRICS = {
    "sbcape_jkg": ("SBCAPE", "J/kg"),
    "mlcape_jkg": ("MLCAPE", "J/kg"),
    "mucape_jkg": ("MUCAPE", "J/kg"),
    "pwat_mm": ("PWAT", "mm"),
    "dcape_jkg": ("DCAPE", "J/kg"),
    "shear01_kt": ("0–1 km bulk shear", "kt"),
    "shear03_kt": ("0–3 km bulk shear", "kt"),
    "shear06_kt": ("0–6 km bulk shear", "kt"),
    "srh01_total": ("0–1 km SRH", "m²/s²"),
    "srh03_total": ("0–3 km SRH", "m²/s²"),
    "surface_lcl_height_m_agl": ("Surface LCL height", "m AGL"),
    "lr03_c_km": ("0–3 km lapse rate", "°C/km"),
    "lr700_500_c_km": ("700–500 hPa lapse rate", "°C/km"),
}


def read_event_days(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    if "event_day_id" not in frame or "event_date_local" not in frame:
        raise ValueError(f"{path} must contain event_day_id and event_date_local")
    if frame.event_day_id.duplicated().any():
        duplicates = frame.loc[frame.event_day_id.duplicated(), "event_day_id"].astype(str).tolist()
        raise ValueError(f"{path} has duplicate event-day rows: {duplicates}")
    return frame


def summarize(values: pd.Series) -> dict:
    numeric = pd.to_numeric(values, errors="coerce").dropna()
    if numeric.empty:
        return {"n": 0, "mean": None, "median": None, "p25": None, "p75": None, "min": None, "max": None}
    return {
        "n": int(numeric.count()),
        "mean": float(numeric.mean()),
        "median": float(numeric.median()),
        "p25": float(numeric.quantile(0.25)),
        "p75": float(numeric.quantile(0.75)),
        "min": float(numeric.min()),
        "max": float(numeric.max()),
    }


def build_comparison(tornado: pd.DataFrame, control: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    if tornado.empty or control.empty:
        raise ValueError("both tornado and strict-control event-day datasets must be non-empty")
    if control.event_day_id.duplicated().any() or tornado.event_day_id.duplicated().any():
        raise ValueError("comparison requires one row per event day in each input")
    if "control_tier" not in control or not (control.control_tier == "strict_local_control_candidate").all():
        raise ValueError("control input must contain only strict_local_control_candidate event days")
    if "time_basis" not in control or not control.time_basis.astype(str).str.contains("NCEI").all():
        raise ValueError("control input must retain the NCEI report-time context basis")
    if "event_day_weight" in control:
        weights = pd.to_numeric(control.event_day_weight, errors="coerce")
        if weights.isna().any() or not np.isclose(weights.sum(), 1.0, atol=1e-8):
            raise ValueError("strict-control event-day weights must be present and sum to 1")

    combined = []
    rows = []
    for metric, (label, unit) in METRICS.items():
        t = summarize(tornado[metric]) if metric in tornado else summarize(pd.Series(dtype=float))
        c = summarize(control[metric]) if metric in control else summarize(pd.Series(dtype=float))
        difference = None
        if t["median"] is not None and c["median"] is not None:
            difference = t["median"] - c["median"]
        rows.append({
            "metric": metric,
            "label": label,
            "unit": unit,
            "tornado_event_days_n": t["n"],
            "tornado_median": t["median"],
            "tornado_p25": t["p25"],
            "tornado_p75": t["p75"],
            "tornado_mean": t["mean"],
            "control_event_days_n": c["n"],
            "control_median": c["median"],
            "control_p25": c["p25"],
            "control_p75": c["p75"],
            "control_mean": c["mean"],
            "median_difference_tornado_minus_control": difference,
            "comparison_type": "descriptive_only",
        })
    for group_name, frame in (("tornado", tornado), ("strict_local_control", control)):
        for _, row in frame.iterrows():
            item = {
                "group": group_name,
                "event_day_id": row["event_day_id"],
                "event_date_local": row["event_date_local"],
                "event_day_weight": 1.0 / len(frame),
                "control_tier": row.get("control_tier", ""),
                "time_basis": row.get("time_basis", ""),
                "report_points_in_event_day": row.get("tracks_in_event_day", np.nan),
            }
            for metric in METRICS:
                item[metric] = pd.to_numeric(pd.Series([row.get(metric, np.nan)]), errors="coerce").iloc[0]
            combined.append(item)
    comparison = pd.DataFrame(rows)
    event_values = pd.DataFrame(combined)
    warnings = []
    if len(control) < 4:
        warnings.append("Fewer than four strict local control event days are available.")
    if len(tornado) < 18:
        warnings.append("Fewer than 18 time-anchored tornado event days are available.")
    summary = {
        "status": "descriptive_only",
        "tornado_event_days": int(len(tornado)),
        "strict_local_control_event_days": int(len(control)),
        "control_event_day_weights_sum": float(pd.to_numeric(control.get("event_day_weight", pd.Series([1 / len(control)] * len(control))), errors="coerce").sum()),
        "tornado_event_day_weights": "equal weight per event day",
        "control_event_day_weights": "equal weight per event day; report points averaged within day before this comparison",
        "control_time_basis": "NCEI severe-report context time; not tornado touchdown or storm initiation time",
        "warnings": warnings,
        "prohibited_interpretations": [
            "No operational thresholds or tornado probabilities are derived.",
            "No predictive skill or causal relationship is evaluated.",
            "Four control days are too few for strong population-level inference.",
        ],
    }
    return comparison, event_values, summary


def write_markdown(comparison: pd.DataFrame, summary: dict, path: Path) -> None:
    lines = [
        "# BTV Tornado vs Strict Local Severe-Control ERA5 Comparison",
        "",
        f"- Time-anchored tornado event days: **{summary['tornado_event_days']}**",
        f"- Strict local severe-control event days: **{summary['strict_local_control_event_days']}**",
        "- Weighting: one equal contribution per event day in each group.",
        "- Control timing: NCEI severe-report time converted to UTC; report-time context only.",
        "",
        "## Descriptive distributions",
        "",
        "| Parameter | Tornado median (IQR) | Control median (IQR) | Median difference (tornado − control) |",
        "|---|---:|---:|---:|",
    ]
    for _, row in comparison.iterrows():
        if row.tornado_median is None or pd.isna(row.tornado_median) or row.control_median is None or pd.isna(row.control_median):
            continue
        t = f"{row.tornado_median:.2f} ({row.tornado_p25:.2f}–{row.tornado_p75:.2f})"
        c = f"{row.control_median:.2f} ({row.control_p25:.2f}–{row.control_p75:.2f})"
        d = f"{row.median_difference_tornado_minus_control:+.2f} {row.unit}"
        lines.append(f"| {row.label} ({row.unit}) | {t} | {c} | {d} |")
    lines.extend([
        "",
        "## Interpretation limits",
        "",
        "This is a descriptive comparison only. The tornado group uses time-anchored tornado-track samples; the control group uses severe wind/hail report locations and report times. The control sample is small (four event days), and report times are not storm initiation times. Do not interpret differences as local thresholds, probabilities, causal effects, or forecast skill.",
        "",
    ])
    if summary["warnings"]:
        lines.extend(["## QA warnings", ""] + [f"- {item}" for item in summary["warnings"]] + [""])
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tornado-event-days", type=Path, required=True)
    parser.add_argument("--control-event-days", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    tornado = read_event_days(args.tornado_event_days)
    control = read_event_days(args.control_event_days)
    comparison, event_values, summary = build_comparison(tornado, control)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    comparison.to_csv(args.out_dir / "tornado_vs_control_descriptive_comparison.csv", index=False)
    event_values.to_csv(args.out_dir / "tornado_vs_control_event_day_values.csv", index=False)
    (args.out_dir / "tornado_vs_control_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    write_markdown(comparison, summary, args.out_dir / "tornado_vs_control_descriptive_comparison.md")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
