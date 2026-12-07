#!/usr/bin/env python3
"""Download monthly IEM BTV Local Storm Reports for the 17 tornado event days.

Raw CSV responses are preserved byte-for-byte. The manifest records request
parameters, retrieval time, SHA-256, byte count, row count, and source URL.
IEM documents its archive as incomplete and unofficial; these are candidate
reports for manual case review, not definitive tornado-event assignments.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import time
from datetime import datetime, timezone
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
    args = parser.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    cases = pd.read_csv(args.cases, dtype={"EVENT_DAY_ID": str})
    required_case_cols = {"EVENT_DAY_ID", "DATE", "TORNADO_REPORTS"}
    missing_case_cols = required_case_cols - set(cases.columns)
    if missing_case_cols:
        raise ValueError(f"Case file missing columns: {sorted(missing_case_cols)}")
    cases["DATE"] = pd.to_datetime(cases["DATE"], errors="coerce")
    cases = cases[cases["DATE"].notna()].copy()
    if len(cases) != 17:
        raise ValueError(f"Expected 17 tornado event days, found {len(cases)}")
    months = sorted({(d.year, d.month) for d in cases["DATE"]})
    session = requests.Session()
    session.headers.update({"User-Agent": "BTV-Severe-Weather-Research/1.0 (IEM LSR archival research)"})

    manifest_path = out / "acquisition_manifest.json"
    manifest = {
        "source": BASE,
        "wfo": args.wfo,
        "case_days": cases[["EVENT_DAY_ID", "DATE", "TORNADO_REPORTS"]].assign(
            DATE=lambda frame: frame["DATE"].dt.strftime("%Y-%m-%d")
        ).to_dict(orient="records"),
        "archive_caveat": "IEM states its LSR archive is incomplete and unofficial. Candidate source only; verify important reports against official NWS products and NOAA Storm Events.",
        "files": [],
    }
    total_rows = 0

    for year, month in months:
        start = datetime(year, month, 1, tzinfo=timezone.utc)
        end = datetime(year + (month == 12), (month % 12) + 1, 1, tzinfo=timezone.utc)
        filename = f"iem_lsr_{args.wfo}_{year}{month:02d}.csv"
        target = out / filename
        params = {
            "wfo": args.wfo,
            "sts": start.strftime("%Y-%m-%dT%H:%MZ"),
            "ets": end.strftime("%Y-%m-%dT%H:%MZ"),
            "fmt": "csv",
        }
        last_error = None
        for attempt in range(1, args.retries + 1):
            try:
                response = session.get(BASE, params=params, timeout=120)
                response.raise_for_status()
                raw = response.content
                if not raw.strip() or raw.lstrip().lower().startswith((b"<html", b"<!doctype html")):
                    raise ValueError("Empty or HTML response; refusing to save as CSV")
                from io import BytesIO
                frame = pd.read_csv(BytesIO(raw), low_memory=False)
                missing = REQUIRED - set(frame.columns)
                if missing:
                    raise ValueError(f"CSV schema missing required columns: {sorted(missing)}")
                target.write_bytes(raw)
                entry = {
                    "filename": filename,
                    "url": response.url,
                    "parameters": params,
                    "retrieved_utc": datetime.now(timezone.utc).isoformat(),
                    "sha256": hashlib.sha256(raw).hexdigest(),
                    "bytes": len(raw),
                    "rows": int(len(frame)),
                    "columns": list(frame.columns),
                }
                manifest["files"].append(entry)
                total_rows += len(frame)
                manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
                print(f"DOWNLOADED {filename}: {len(frame)} rows, {len(raw):,} bytes")
                last_error = None
                break
            except Exception as exc:
                last_error = exc
                print(f"RETRY {filename} attempt {attempt}/{args.retries}: {exc}")
                if attempt < args.retries:
                    time.sleep(min(2 ** attempt, 20))
        if last_error is not None:
            manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            raise RuntimeError(f"Failed to download {filename}: {last_error}") from last_error
        time.sleep(args.pause)

    summary = {
        "wfo": args.wfo,
        "event_days": int(len(cases)),
        "months_requested": len(months),
        "files_downloaded": len(manifest["files"]),
        "rows_downloaded": int(total_rows),
        "completed_utc": datetime.now(timezone.utc).isoformat(),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
