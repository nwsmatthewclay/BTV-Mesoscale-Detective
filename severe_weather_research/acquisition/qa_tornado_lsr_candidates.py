#!/usr/bin/env python3
"""Create a conservative, auditable IEM LSR-to-tornado-event candidate crosswalk.

No report is automatically declared a confirmed match. VALID is treated as the
archive timestamp (normally UTC), not necessarily tornado occurrence time.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import pandas as pd

TORNADO_RE = re.compile(r"\b(tornado|tornadic|funnel cloud|twister)\b", re.I)
TEXT_COLS = ["VALID", "TYPETEXT", "LAT", "LON", "MAG", "WFO", "TYPECODE",
             "CITY", "COUNTY", "STATE", "SOURCE", "REMARK", "UGC", "UGCNAME", "QUALIFIER"]


def missing_months_for_window(event_date: pd.Timestamp, missing_months: set[str] | list[str]) -> list[str]:
    """Return unavailable YYYY-MM months intersecting an event +/-1-day window."""
    window_months = {
        (event_date + pd.Timedelta(days=offset)).strftime("%Y-%m")
        for offset in (-1, 0, 1)
    }
    return sorted(window_months.intersection(set(missing_months)))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", default="severe_weather_research/acquisition/tornado_event_days.csv")
    parser.add_argument("--raw", default="tornado_lsr_output/raw")
    parser.add_argument("--out", default="tornado_lsr_output/qa")
    args = parser.parse_args()

    raw_dir, out_dir = Path(args.raw), Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    cases = pd.read_csv(args.cases, dtype={"EVENT_DAY_ID": str})
    cases["DATE"] = pd.to_datetime(cases["DATE"], errors="raise").dt.normalize()
    files = sorted(raw_dir.glob("iem_lsr_*.csv"))
    acquisition_manifest = raw_dir / "acquisition_manifest.json"
    missing_months = []
    if acquisition_manifest.exists():
        manifest_data = json.loads(acquisition_manifest.read_text())
        missing_months = sorted(set(manifest_data.get("missing_months", [])))
    if not files:
        raise FileNotFoundError(f"No monthly IEM CSVs found in {raw_dir}")

    frames = []
    for path in files:
        frame = pd.read_csv(path, low_memory=False)
        missing = {"VALID", "TYPETEXT", "REMARK"} - set(frame.columns)
        if missing:
            raise ValueError(f"{path.name} missing columns: {sorted(missing)}")
        frame["SOURCE_FILE"] = path.name
        frames.append(frame)
    reports = pd.concat(frames, ignore_index=True, sort=False)
    # IEM's VALID values are compact YYYYMMDDHHMM strings, not Unix timestamps.
    valid_text = reports["VALID"].astype("string").str.replace(r"\\.0$", "", regex=True).str.strip()
    reports["VALID_UTC"] = pd.to_datetime(valid_text, format="%Y%m%d%H%M", errors="coerce", utc=True)
    reports["VALID_DATE_UTC"] = reports["VALID_UTC"].dt.tz_convert(None).dt.normalize()
    reports["TYPETEXT"] = reports["TYPETEXT"].fillna("").astype(str)
    reports["REMARK"] = reports["REMARK"].fillna("").astype(str)
    reports["EXPLICIT_TORNADO_TYPE"] = reports["TYPETEXT"].str.contains(r"\bTORNADO\b", case=False, regex=True)
    reports["TORNADO_MENTION_IN_REMARK"] = reports["REMARK"].str.contains(TORNADO_RE, na=False)

    candidates = reports[reports["EXPLICIT_TORNADO_TYPE"] | reports["TORNADO_MENTION_IN_REMARK"]].copy()
    candidates["MATCH_EVENT_DAY_ID"] = ""
    candidates["MATCH_DATE_OFFSET_DAYS"] = pd.NA
    candidates["MATCH_STATUS"] = "outside_event_windows"
    for idx, report in candidates.iterrows():
        if pd.isna(report["VALID_DATE_UTC"]):
            candidates.at[idx, "MATCH_STATUS"] = "unparseable_valid_time"
            continue
        deltas = (cases["DATE"] - report["VALID_DATE_UTC"]).dt.days
        eligible = deltas.abs() <= 1
        if eligible.any():
            choices = cases.loc[eligible].copy()
            choices["ABS_OFFSET"] = deltas.loc[eligible].abs()
            nearest = choices[choices["ABS_OFFSET"] == choices["ABS_OFFSET"].min()]
            if len(nearest) == 1:
                case = nearest.iloc[0]
                candidates.at[idx, "MATCH_EVENT_DAY_ID"] = case["EVENT_DAY_ID"]
                candidates.at[idx, "MATCH_DATE_OFFSET_DAYS"] = int((case["DATE"] - report["VALID_DATE_UTC"]).days)
                candidates.at[idx, "MATCH_STATUS"] = "date_window_candidate"
            else:
                candidates.at[idx, "MATCH_STATUS"] = "ambiguous_multiple_event_days"

    # Stable de-duplication key for repeated monthly/source rows; preserve all rows in raw archive.
    key_cols = [c for c in ["VALID", "TYPETEXT", "LAT", "LON", "WFO", "REMARK"] if c in candidates]
    candidates["DUPLICATE_SOURCE_ROW"] = candidates.duplicated(subset=key_cols, keep="first")
    keep_cols = [c for c in TEXT_COLS + ["SOURCE_FILE", "VALID_UTC", "EXPLICIT_TORNADO_TYPE",
                                         "TORNADO_MENTION_IN_REMARK", "MATCH_EVENT_DAY_ID",
                                         "MATCH_DATE_OFFSET_DAYS", "MATCH_STATUS",
                                         "DUPLICATE_SOURCE_ROW"] if c in candidates.columns]
    candidates[keep_cols].sort_values(["VALID_UTC", "CITY"], na_position="last").to_csv(
        out_dir / "tornado_lsr_candidates.csv", index=False
    )

    rows = []
    for _, case in cases.iterrows():
        matched = candidates[candidates["MATCH_EVENT_DAY_ID"] == case["EVENT_DAY_ID"]]
        explicit = matched[matched["EXPLICIT_TORNADO_TYPE"]]
        missing_for_window = missing_months_for_window(case["DATE"], missing_months)
        rows.append({
            "EVENT_DAY_ID": case["EVENT_DAY_ID"],
            "EVENT_DATE": case["DATE"].strftime("%Y-%m-%d"),
            "CATALOG_TORNADO_REPORTS": int(case["TORNADO_REPORTS"]),
            "IEM_DATE_WINDOW_CANDIDATES": int(len(matched)),
            "IEM_EXPLICIT_TORNADO_TYPE_ROWS": int(len(explicit)),
            "IEM_REMARK_ONLY_ROWS": int((~matched["EXPLICIT_TORNADO_TYPE"]).sum()),
            "IEM_UNIQUE_EXPLICIT_TORNADO_ROWS": int((~explicit["DUPLICATE_SOURCE_ROW"]).sum()),
            "IEM_ARCHIVE_COVERAGE": "INCOMPLETE" if missing_for_window else "available_months_present",
            "IEM_MISSING_MONTHS_FOR_WINDOW": ";".join(missing_for_window),
            "ASSESSMENT": ("SOURCE_GAP; do not interpret absent candidates" if missing_for_window else "REVIEW_REQUIRED; IEM archive is incomplete and VALID may be survey/report time"),
        })
    summary = pd.DataFrame(rows)
    summary.to_csv(out_dir / "event_day_crosswalk_summary.csv", index=False)

    counts = {
        "monthly_files_read": len(files),
        "raw_rows_read": int(len(reports)),
        "candidate_rows": int(len(candidates)),
        "explicit_tornado_type_rows": int(candidates["EXPLICIT_TORNADO_TYPE"].sum()),
        "remark_mention_rows": int(candidates["TORNADO_MENTION_IN_REMARK"].sum()),
        "date_window_candidate_rows": int((candidates["MATCH_STATUS"] == "date_window_candidate").sum()),
        "unmatched_or_ambiguous_rows": int(candidates["MATCH_STATUS"].isin(
            ["outside_event_windows", "ambiguous_multiple_event_days", "unparseable_valid_time"]).sum()),
        "event_days": int(len(cases)),
        "missing_archive_months": missing_months,
        "event_days_with_incomplete_window_coverage": int(summary["IEM_ARCHIVE_COVERAGE"].eq("INCOMPLETE").sum()),
        "important_caveat": "IEM LSR archive is incomplete and unofficial. No automatic match is confirmation; verify occurrence time and event identity with official NWS products and NOAA Storm Events.",
    }
    (out_dir / "qa_summary.json").write_text(json.dumps(counts, indent=2) + "\n")
    print(json.dumps(counts, indent=2))
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
