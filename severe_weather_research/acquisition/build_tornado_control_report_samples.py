#!/usr/bin/env python3
"""Build a report-time ERA5 sampling manifest for strict local tornado controls.

The output is a severe-report context sample, not a tornado-track or touchdown
sample. Each candidate event day receives equal total weight; reports within a
day share that day's weight equally.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import re
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

STRICT_CASES = {"BTV002", "BTV016", "BTV020", "BTV024"}
STATES = {"VERMONT", "NEW YORK"}
WFO = "BTV"
WIND_THRESHOLD_KT = 50.0
HAIL_THRESHOLD_IN = 1.0

SAMPLE_FIELDS = [
    "event_day_id", "event_date_local", "control_tier", "sample_role",
    "report_id", "state", "county", "location", "latitude", "longitude",
    "event_type", "report_severity", "magnitude", "magnitude_type",
    "report_source", "report_time_local_standard", "timezone_code",
    "report_time_utc", "era5_valid_time_utc", "era5_hour_offset_minutes",
    "time_basis", "event_day_weight", "within_event_day_weight", "sample_weight",
    "event_narrative", "ncei_source_file",
]


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def timezone_offset_hours(value: str) -> int:
    """Return the local timezone offset from UTC (e.g. EST-5 -> -5)."""
    token = (value or "").strip().upper()
    match = re.search(r"([+-]\d{1,2})$", token)
    if match:
        return int(match.group(1))
    fallback = {
        "UTC": 0, "GMT": 0,
        "EST": -5, "EDT": -4,
        "CST": -6, "CDT": -5,
        "MST": -7, "MDT": -6,
        "PST": -8, "PDT": -7,
    }
    if token in fallback:
        return fallback[token]
    raise ValueError(f"unrecognized NCEI CZ_TIMEZONE: {value!r}")


def parse_report_time(value: str) -> datetime:
    return datetime.strptime(value.strip().upper(), "%d-%b-%y %H:%M:%S")


def nearest_hour_utc(stamp: datetime) -> tuple[datetime, int]:
    floor = stamp.replace(minute=0, second=0, microsecond=0)
    nearest = floor + timedelta(hours=1) if stamp - floor >= timedelta(minutes=30) else floor
    offset_minutes = int((nearest - stamp).total_seconds() / 60)
    return nearest.replace(tzinfo=timezone.utc), offset_minutes


def is_severe_sample(row: dict[str, str]) -> tuple[bool, str]:
    event_type = (row.get("EVENT_TYPE") or "").strip()
    try:
        magnitude = float(row.get("MAGNITUDE") or "nan")
    except ValueError:
        magnitude = float("nan")
    if event_type == "Thunderstorm Wind" and magnitude >= WIND_THRESHOLD_KT:
        return True, "severe_wind_ge_50kt"
    if event_type == "Hail" and magnitude >= HAIL_THRESHOLD_IN:
        return True, "severe_hail_ge_1in"
    return False, ""


def find_annual_file(ncei_dir: Path, year: int) -> Path:
    matches = sorted(ncei_dir.glob(f"StormEvents_details-ftp_v1.0_d{year}_*.csv.gz"))
    if len(matches) != 1:
        raise FileNotFoundError(
            f"Expected one NCEI details file for {year} in {ncei_dir}; found {len(matches)}"
        )
    return matches[0]


def load_case_reports(ncei_file: Path, case_id: str, event_date: date) -> list[dict]:
    date_prefix = event_date.strftime("%d-%b-%y").upper()
    selected = []
    with gzip.open(ncei_file, "rt", encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if (row.get("WFO") or "").strip().upper() != WFO:
                continue
            if (row.get("STATE") or "").strip().upper() not in STATES:
                continue
            begin_time = (row.get("BEGIN_DATE_TIME") or "").strip().upper()
            if not begin_time.startswith(date_prefix):
                continue
            keep, severity = is_severe_sample(row)
            if not keep:
                continue
            selected.append((row, severity))
    if not selected:
        raise ValueError(f"{case_id}: no severe wind/hail NCEI reports found on {event_date}")
    return selected


def build_samples(dispositions: list[dict[str, str]], ncei_dir: Path) -> tuple[list[dict], list[dict], dict]:
    candidates = [
        row for row in dispositions
        if row.get("strict_local_control_candidate", "").strip().lower() in {"yes", "yes_candidate"}
    ]
    candidates = [row for row in candidates if row.get("event_day_id") in STRICT_CASES]
    by_id = {row["event_day_id"]: row for row in candidates}
    if set(by_id) != STRICT_CASES:
        raise ValueError(f"strict candidate register mismatch: found {sorted(by_id)}")

    all_samples: list[dict] = []
    summaries: list[dict] = []
    errors: list[str] = []
    for case_id in sorted(STRICT_CASES):
        disposition = by_id[case_id]
        event_date = date.fromisoformat(disposition["candidate_date"])
        ncei_file = find_annual_file(ncei_dir, event_date.year)
        reports = load_case_reports(ncei_file, case_id, event_date)
        case_samples = []
        for row, severity in reports:
            try:
                local_stamp = parse_report_time(row["BEGIN_DATE_TIME"])
                offset_hours = timezone_offset_hours(row.get("CZ_TIMEZONE", ""))
                utc_naive = local_stamp - timedelta(hours=offset_hours)
                utc_stamp = utc_naive.replace(tzinfo=timezone.utc)
                era5_hour, hour_offset = nearest_hour_utc(utc_naive)
                latitude = float(row["BEGIN_LAT"])
                longitude = float(row["BEGIN_LON"])
                if not (42.0 <= latitude <= 47.0 and -77.0 <= longitude <= -70.0):
                    raise ValueError(f"report coordinate outside broad BTV domain: {latitude},{longitude}")
                magnitude = float(row["MAGNITUDE"])
            except Exception as exc:
                errors.append(f"{case_id} event {row.get('EVENT_ID')}: {exc}")
                continue
            case_samples.append({
                "event_day_id": case_id,
                "event_date_local": event_date.isoformat(),
                "control_tier": "strict_local_control_candidate",
                "sample_role": "severe_report_context_only",
                "report_id": row.get("EVENT_ID", ""),
                "state": row.get("STATE", ""),
                "county": row.get("CZ_NAME", ""),
                "location": row.get("BEGIN_LOCATION", ""),
                "latitude": f"{latitude:.5f}",
                "longitude": f"{longitude:.5f}",
                "event_type": row.get("EVENT_TYPE", ""),
                "report_severity": severity,
                "magnitude": f"{magnitude:g}",
                "magnitude_type": row.get("MAGNITUDE_TYPE", ""),
                "report_source": row.get("SOURCE", ""),
                "report_time_local_standard": local_stamp.strftime("%Y-%m-%d %H:%M:%S"),
                "timezone_code": row.get("CZ_TIMEZONE", ""),
                "report_time_utc": utc_stamp.isoformat().replace("+00:00", "Z"),
                "era5_valid_time_utc": era5_hour.isoformat().replace("+00:00", "Z"),
                "era5_hour_offset_minutes": hour_offset,
                "time_basis": "NCEI_BEGIN_DATE_TIME_converted_with_CZ_TIMEZONE",
                "event_day_weight": "",
                "within_event_day_weight": "",
                "sample_weight": "",
                "event_narrative": row.get("EVENT_NARRATIVE", ""),
                "ncei_source_file": ncei_file.name,
            })
        if not case_samples:
            errors.append(f"{case_id}: no usable coordinate/time reports after QA")
            continue
        n = len(case_samples)
        for sample in case_samples:
            sample["event_day_weight"] = f"{1 / len(STRICT_CASES):.8f}"
            sample["within_event_day_weight"] = f"{1 / n:.8f}"
            sample["sample_weight"] = f"{1 / (len(STRICT_CASES) * n):.10f}"
        all_samples.extend(case_samples)
        report_times = [datetime.fromisoformat(s["report_time_utc"].replace("Z", "+00:00")) for s in case_samples]
        summaries.append({
            "event_day_id": case_id,
            "event_date_local": event_date.isoformat(),
            "control_tier": "strict_local_control_candidate",
            "sample_role": "severe_report_context_only",
            "ncei_severe_report_samples": n,
            "thunderstorm_wind_samples": sum(s["event_type"] == "Thunderstorm Wind" for s in case_samples),
            "severe_hail_samples": sum(s["event_type"] == "Hail" for s in case_samples),
            "unique_counties": len({s["county"] for s in case_samples}),
            "report_time_start_utc": min(report_times).isoformat().replace("+00:00", "Z"),
            "report_time_end_utc": max(report_times).isoformat().replace("+00:00", "Z"),
            "event_day_weight": f"{1 / len(STRICT_CASES):.8f}",
            "within_day_sample_weight": f"{1 / n:.8f}",
            "ncei_source_files": ncei_file.name,
            "time_interpretation": "NCEI local standard time converted to UTC using CZ_TIMEZONE; nearest ERA5 hour is a report-time context sample, not storm initiation time.",
        })

    duplicate_ids = [
        event_id for event_id, count in Counter(s["report_id"] for s in all_samples).items()
        if count > 1
    ]
    event_weight_sum = sum(float(row["event_day_weight"]) for row in summaries)
    sample_weight_sum = sum(float(row["sample_weight"]) for row in all_samples)
    qa = {
        "strict_candidate_days_expected": len(STRICT_CASES),
        "strict_candidate_days_sampled": len(summaries),
        "report_sample_rows": len(all_samples),
        "duplicate_ncei_event_ids": duplicate_ids,
        "event_day_weight_sum": round(event_weight_sum, 10),
        "sample_weight_sum": round(sample_weight_sum, 10),
        "event_day_weights": {row["event_day_id"]: float(row["event_day_weight"]) for row in summaries},
        "errors": errors,
        "sample_semantics": "severe-report context only; not a tornado-track, touchdown, or storm-initiation sample",
    }
    if len(summaries) != len(STRICT_CASES):
        qa["errors"].append("not all strict local control candidates produced a sampling summary")
    if duplicate_ids:
        qa["errors"].append("duplicate NCEI event IDs in the report sample")
    if abs(event_weight_sum - 1.0) > 1e-8:
        qa["errors"].append("event-day weights do not sum to 1")
    if abs(sample_weight_sum - 1.0) > 1e-8:
        qa["errors"].append("sample weights do not sum to 1")
    if any(not s["latitude"] or not s["longitude"] or not s["report_time_utc"] for s in all_samples):
        qa["errors"].append("missing report coordinate or time in sample output")
    return all_samples, summaries, qa


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ncei-dir", type=Path, required=True)
    parser.add_argument("--dispositions", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, default=Path("tornado_control_sampling"))
    args = parser.parse_args()

    dispositions = read_rows(args.dispositions)
    samples, summaries, qa = build_samples(dispositions, args.ncei_dir)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(args.out_dir / "tornado_control_report_samples.csv", samples, SAMPLE_FIELDS)
    write_csv(
        args.out_dir / "tornado_control_report_sampling_summary.csv",
        summaries,
        list(summaries[0].keys()) if summaries else [],
    )
    (args.out_dir / "tornado_control_report_sampling_qa.json").write_text(
        json.dumps(qa, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(qa, indent=2))
    return 1 if qa["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
