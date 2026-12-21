#!/usr/bin/env python3
"""Acquire hourly ERA5 for the BTV tornado event-day cohort.

The manifest defines inclusive UTC date windows. Each UTC day is requested
separately so local-evening events crossing midnight UTC are handled correctly.
Raw downloads are retained by case and UTC date; no storm-scale inference is
made from ERA5.
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
import time
from datetime import date, timedelta, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "era5_tornado"
META = ROOT / "data" / "metadata"
MANIFEST = Path(__file__).with_name("tornado_era5_manifest.csv")
LOG = META / "tornado_era5_acquisition_log.csv"
AREA = [46.0, -76.5, 41.5, -70.5]
PRESSURE_LEVELS = [
    "1000", "975", "950", "925", "900", "875", "850", "825", "800",
    "775", "750", "700", "650", "600", "550", "500", "450", "400",
    "350", "300", "250", "200", "150", "100", "70", "50", "30", "20", "10",
]
PRESSURE_VARIABLES = [
    "geopotential", "temperature", "u_component_of_wind",
    "v_component_of_wind", "relative_humidity",
]
SINGLE_VARIABLES = [
    "2m_temperature", "2m_dewpoint_temperature",
    "10m_u_component_of_wind", "10m_v_component_of_wind",
    "mean_sea_level_pressure", "surface_pressure", "total_precipitation",
    "geopotential",  # surface geopotential for terrain-aware AGL heights
]


def days_between(start: str, end: str):
    current, final = date.fromisoformat(start), date.fromisoformat(end)
    if final < current:
        raise ValueError(f"end_date_utc {end} precedes start_date_utc {start}")
    while current <= final:
        yield current
        current += timedelta(days=1)


def log(log_path, case_id, utc_day, dataset, path, status, detail=""):
    log_path.parent.mkdir(parents=True, exist_ok=True)
    new_file = not log_path.exists()
    with log_path.open("a", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        if new_file:
            writer.writerow([
                "timestamp_utc", "case_id", "utc_date", "dataset",
                "file", "status", "detail",
            ])
        writer.writerow([
            datetime.now(timezone.utc).isoformat(timespec="seconds"),
            case_id, utc_day, dataset, str(path), status, detail,
        ])


def retrieve_day(client, dataset, variables, utc_day, target, extra=None):
    request = {
        "product_type": ["reanalysis"],
        "variable": variables,
        "year": [utc_day.strftime("%Y")],
        "month": [utc_day.strftime("%m")],
        "day": [utc_day.strftime("%d")],
        "time": [f"{hour:02d}:00" for hour in range(24)],
        "area": AREA,
        "data_format": "grib",
        "download_format": "unarchived",
    }
    if extra:
        request.update(extra)
    client.retrieve(dataset, request, str(target))


def main(manifest_path=MANIFEST, raw_root=RAW, metadata_root=META):
    key = os.getenv("CDS_API_KEY", "").strip()
    if not key:
        print("ERROR: CDS_API_KEY is not configured.", file=sys.stderr)
        return 2
    try:
        import cdsapi
    except ImportError:
        print("ERROR: cdsapi is not installed.", file=sys.stderr)
        return 2

    manifest_path = Path(manifest_path)
    raw_root = Path(raw_root)
    metadata_root = Path(metadata_root)
    log_path = metadata_root / "tornado_era5_acquisition_log.csv"
    with manifest_path.open(newline="", encoding="utf-8") as stream:
        cases = list(csv.DictReader(stream))

    client = cdsapi.Client(url="https://cds.climate.copernicus.eu/api", key=key)
    failures = 0
    requested_days = 0
    for case in cases:
        case_id = case["case_id"]
        for utc_day in days_between(case["start_date_utc"], case["end_date_utc"]):
            requested_days += 1
            day_key = utc_day.isoformat()
            output_dir = raw_root / case_id / day_key
            output_dir.mkdir(parents=True, exist_ok=True)
            jobs = [
                ("reanalysis-era5-pressure-levels", PRESSURE_VARIABLES,
                 "pressure_levels.grib", {"pressure_level": PRESSURE_LEVELS}),
                ("reanalysis-era5-single-levels", SINGLE_VARIABLES,
                 "single_levels.grib", None),
            ]
            for dataset, variables, filename, extra in jobs:
                target = output_dir / filename
                if target.exists() and target.stat().st_size > 0:
                    print(f"SKIP existing {target}")
                    log(log_path, case_id, day_key, dataset, target, "skipped-existing")
                    continue
                print(f"REQUEST {case_id} {day_key} {dataset}")
                try:
                    retrieve_day(client, dataset, variables, utc_day, target, extra)
                    if not target.exists() or target.stat().st_size == 0:
                        raise RuntimeError("CDS returned without a non-empty output file")
                    size = target.stat().st_size
                    print(f"OK {target} ({size:,} bytes)")
                    log(log_path, case_id, day_key, dataset, target, "success", f"{size} bytes")
                except Exception as exc:
                    failures += 1
                    print(f"FAIL {case_id} {day_key} {dataset}: {exc}", file=sys.stderr)
                    log(log_path, case_id, day_key, dataset, target, "failed", str(exc)[:1000])
                    time.sleep(4)

    print(f"Finished {len(cases)} event days; UTC daily requests={requested_days}; failures={failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    parser.add_argument("--raw-root", type=Path, default=RAW)
    parser.add_argument("--metadata-root", type=Path, default=META)
    args = parser.parse_args()
    raise SystemExit(main(args.manifest, args.raw_root, args.metadata_root))
