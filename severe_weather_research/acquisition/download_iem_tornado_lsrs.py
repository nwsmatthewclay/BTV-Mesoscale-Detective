#!/usr/bin/env python3
"""Download monthly IEM BTV LSRs for tornado event dates plus adjacent UTC days.

Raw CSV responses are preserved byte-for-byte. IEM's archive is incomplete and
unofficial; this is a candidate-report source, not a definitive event catalog.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

import pandas as pd
import requests

BASE = "https://mesonet.agron.iastate.edu/cgi-bin/request/gis/lsr.py"
REQUIRED = {"VALID", "TYPETEXT", "LAT", "LON", "WFO", "REMARK"}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", default="severe_weather_research/acquisition/tornado_event_days.csv")
    parser.add_argument("--out", default="tornado_lsr_output/raw")
    parser.add_argument("--wfo", default="BTV")
    parser.add_argument("--pause", type=float, default=0.5)
    parser.add_argument("--retries", type=int, default=4)
    parser.add_argument("--expected-count", type=int, default=18,
                        help="Expected number of unique event days in the case CSV")
    parser.add_argument("--allow-incomplete", action="store_true",
                        help="Continue with cached/downloaded months when a monthly request is unavailable; record gaps explicitly.")
    args = parser.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    cases = pd.read_csv(args.cases, dtype={"EVENT_DAY_ID": str})
    required_case_cols = {"EVENT_DAY_ID", "DATE", "TORNADO_REPORTS"}
    missing_case_cols = required_case_cols - set(cases.columns)
    if missing_case_cols:
        raise ValueError(f"Case file missing columns: {sorted(missing_case_cols)}")
    cases["DATE"] = pd.to_datetime(cases["DATE"], errors="raise")
    if len(cases) != args.expected_count or cases["EVENT_DAY_ID"].nunique() != args.expected_count:
        raise ValueError(f"Expected exactly {args.expected_count} unique event days; found {len(cases)} rows and {cases['EVENT_DAY_ID'].nunique()} IDs")

    # Include adjacent days so reports just across month boundaries are not omitted.
    requested_dates = set()
    for date in cases["DATE"]:
        requested_dates.update([date - pd.Timedelta(days=1), date, date + pd.Timedelta(days=1)])
    months = sorted({(d.year, d.month) for d in requested_dates})
    session = requests.Session()
    session.headers.update({"User-Agent": "BTV-Severe-Weather-Research/1.0 (IEM LSR archival research)"})

    manifest = {
        "source": BASE,
        "wfo": args.wfo,
        "case_days": cases.assign(DATE=cases["DATE"].dt.strftime("%Y-%m-%d")).to_dict(orient="records"),
        "date_window": "Each event day plus/minus one calendar day; LSR VALID is retained as source UTC timestamp and is not assumed to be tornado occurrence time.",
        "archive_caveat": "IEM states its LSR archive is incomplete and unofficial. Candidate source only; verify important reports against official NWS products and NOAA Storm Events.",
        "requested_months": [f"{year:04d}-{month:02d}" for year, month in months],
        "missing_months": [],
        "status": "in_progress",
        "files": [],
    }
    total_rows = 0
    for year, month in months:
        start = datetime(year, month, 1, tzinfo=timezone.utc)
        end = datetime(year + (month == 12), (month % 12) + 1, 1, tzinfo=timezone.utc)
        filename = f"iem_lsr_{args.wfo}_{year}{month:02d}.csv"
        target = out / filename
        params = {"wfo": args.wfo, "sts": start.strftime("%Y-%m-%dT%H:%MZ"),
                  "ets": end.strftime("%Y-%m-%dT%H:%MZ"), "fmt": "csv"}
        if target.exists() and target.stat().st_size > 0:
            try:
                cached_raw = target.read_bytes()
                cached_frame = pd.read_csv(BytesIO(cached_raw), low_memory=False)
                missing = REQUIRED - set(cached_frame.columns)
                if not missing:
                    manifest["files"].append({
                        "filename": filename, "url": BASE, "parameters": params,
                        "retrieved_utc": datetime.fromtimestamp(target.stat().st_mtime, timezone.utc).isoformat(),
                        "sha256": hashlib.sha256(cached_raw).hexdigest(), "bytes": len(cached_raw),
                        "rows": int(len(cached_frame)), "columns": list(cached_frame.columns),
                        "cache_reused": True,
                    })
                    total_rows += len(cached_frame)
                    print(f"REUSED {filename}: {len(cached_frame)} rows")
                    continue
                print(f"INVALID CACHE {filename}: missing columns {sorted(missing)}; redownloading")
            except Exception as exc:
                print(f"INVALID CACHE {filename}: {exc}; redownloading")
        last_error = None
        for attempt in range(1, args.retries + 1):
            try:
                response = session.get(BASE, params=params, timeout=120)
                response.raise_for_status()
                raw = response.content
                if not raw.strip() or raw.lstrip().lower().startswith((b"<html", b"<!doctype html")):
                    raise ValueError("Empty or HTML response; refusing to save as CSV")
                frame = pd.read_csv(BytesIO(raw), low_memory=False)
                missing = REQUIRED - set(frame.columns)
                if missing:
                    raise ValueError(f"CSV schema missing required columns: {sorted(missing)}")
                (out / filename).write_bytes(raw)
                manifest["files"].append({
                    "filename": filename, "url": response.url, "parameters": params,
                    "retrieved_utc": datetime.now(timezone.utc).isoformat(),
                    "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
                    "rows": int(len(frame)), "columns": list(frame.columns),
                    "cache_reused": False,
                })
                total_rows += len(frame)
                print(f"DOWNLOADED {filename}: {len(frame)} rows")
                last_error = None
                break
            except Exception as exc:
                last_error = exc
                print(f"RETRY {filename} {attempt}/{args.retries}: {exc}")
                if attempt < args.retries:
                    time.sleep(min(2 ** attempt, 20))
        if last_error:
            month_key = f"{year:04d}-{month:02d}"
            manifest["missing_months"].append(month_key)
            manifest["status"] = "partial" if args.allow_incomplete else "failed"
            manifest["last_error"] = f"{filename}: {last_error}"
            (out / "acquisition_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
            if not args.allow_incomplete:
                raise RuntimeError(f"Failed to download {filename}: {last_error}") from last_error
            print(f"MISSING {filename}: continuing with explicit archive-coverage gap")
            continue
        time.sleep(args.pause)

    manifest["status"] = "partial" if manifest["missing_months"] else "complete"
    manifest["completed_utc"] = datetime.now(timezone.utc).isoformat()
    summary = {"wfo": args.wfo, "event_days": len(cases), "months_requested": len(months),
               "files_downloaded": len(manifest["files"]), "rows_downloaded": int(total_rows),
               "missing_months": manifest["missing_months"], "status": manifest["status"],
               "completed_utc": datetime.now(timezone.utc).isoformat()}
    (out / "acquisition_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
