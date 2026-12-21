#!/usr/bin/env python3
"""Adapt severe-report context samples to the ERA5 profile extractor inputs."""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path

STRICT_CASES = {"BTV002", "BTV016", "BTV020", "BTV024"}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def build_metadata(samples: list[dict[str, str]]) -> tuple[list[dict], list[dict], list[dict], dict]:
    points, plan = [], []
    dates_by_case: dict[str, list[str]] = defaultdict(list)
    seen_track_ids = set()
    errors = []
    for row in samples:
        case_id = row["event_day_id"]
        if case_id not in STRICT_CASES:
            errors.append(f"unexpected control event day: {case_id}")
            continue
        report_id = row["report_id"]
        track_id = f"{case_id}-NCEI-{report_id}"
        if track_id in seen_track_ids:
            errors.append(f"duplicate control report track_id: {track_id}")
            continue
        seen_track_ids.add(track_id)
        valid_time = row["era5_valid_time_utc"]
        try:
            valid_date = datetime.fromisoformat(valid_time.replace("Z", "+00:00")).date().isoformat()
            latitude = float(row["latitude"])
            longitude = float(row["longitude"])
            weight = float(row["sample_weight"])
        except Exception as exc:
            errors.append(f"{track_id}: invalid time/coordinate/weight: {exc}")
            continue
        dates_by_case[case_id].append(valid_date)
        points.append({
            "track_id": track_id,
            "event_day_id": case_id,
            "event_date_local": row["event_date_local"],
            "location": row.get("location") or row.get("county", ""),
            "sample_role": "severe_report_context",
            "geometry_status": "NCEI_report_point",
            "source_confidence": "NCEI_Storm_Events_report_record",
            "source_url": f"https://www.ncei.noaa.gov/stormevents/eventdetails.jsp?id={report_id}",
            "latitude": f"{latitude:.5f}",
            "longitude": f"{longitude:.5f}",
            "report_id": report_id,
            "event_type": row.get("event_type", ""),
            "report_severity": row.get("report_severity", ""),
            "magnitude": row.get("magnitude", ""),
            "magnitude_type": row.get("magnitude_type", ""),
            "report_source": row.get("report_source", ""),
            "event_day_weight": row.get("event_day_weight", ""),
            "within_event_day_weight": row.get("within_event_day_weight", ""),
            "sample_weight": f"{weight:.10f}",
            "control_tier": row.get("control_tier", "strict_local_control_candidate"),
        })
        plan.append({
            "track_id": track_id,
            "case_id": case_id,
            "valid_time_utc": valid_time,
            "temporal_method": "nearest_ERA5_hour_to_NCEI_report_time",
            "time_basis": row.get("time_basis", "NCEI_report_time_standard_time_converted_to_UTC"),
            "timing_status": "report_time_context_only",
            "event_day_weight": row.get("event_day_weight", ""),
            "within_event_day_weight": row.get("within_event_day_weight", ""),
            "sample_weight": f"{weight:.10f}",
            "report_id": report_id,
        })

    manifest = []
    for case_id in sorted(dates_by_case):
        dates = sorted(set(dates_by_case[case_id]))
        manifest.append({
            "case_id": case_id,
            "start_date_utc": dates[0],
            "end_date_utc": dates[-1],
            "n_report_samples": sum(row["case_id"] == case_id for row in plan),
            "utc_dates": ";".join(dates),
            "sample_semantics": "severe_report_context_only",
        })
    qa = {
        "expected_control_days": len(STRICT_CASES),
        "sampled_control_days": len(dates_by_case),
        "sample_rows": len(points),
        "plan_rows": len(plan),
        "unique_track_ids": len(seen_track_ids),
        "event_days": sorted(dates_by_case),
        "manifest": manifest,
        "errors": errors,
        "semantics": "report-time severe-weather context; not a tornado touchdown or storm-initiation sample",
    }
    if set(dates_by_case) != STRICT_CASES:
        qa["errors"].append(f"control-day coverage mismatch: expected {sorted(STRICT_CASES)}")
    if len(points) != len(plan):
        qa["errors"].append("point and sampling-plan row counts differ")
    return points, plan, manifest, qa


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--samples", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, default=Path("tornado_control_era5_metadata"))
    args = parser.parse_args()
    samples = read_csv(args.samples)
    points, plan, manifest, qa = build_metadata(samples)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(args.out_dir / "tornado_era5_spatial_sample_points.csv", points, list(points[0].keys()) if points else [])
    write_csv(args.out_dir / "tornado_era5_sampling_plan.csv", plan, list(plan[0].keys()) if plan else [])
    write_csv(args.out_dir / "tornado_control_era5_manifest.csv", manifest, list(manifest[0].keys()) if manifest else [])
    (args.out_dir / "tornado_control_era5_metadata_qa.json").write_text(
        json.dumps(qa, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(qa, indent=2))
    return 1 if qa["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
