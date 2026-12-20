#!/usr/bin/env python3
"""Download small-area ERA5 profiles at candidate IGRA station launch times."""
from __future__ import annotations
import csv
import os
from pathlib import Path
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Path(__file__).with_name("igra_era5_station_match_manifest.csv")
RAW = ROOT / "data" / "raw" / "era5_igra_station_match"
META = ROOT / "data" / "metadata"
AREA = [47.0, -77.0, 41.0, -69.0]
PRESSURE_LEVELS = [
    "1000", "975", "950", "925", "900", "875", "850", "825", "800",
    "775", "750", "700", "650", "600", "550", "500", "450", "400",
    "350", "300", "250", "200", "150", "100", "70", "50", "30", "20", "10",
]
PRESSURE_VARIABLES = ["geopotential", "temperature", "u_component_of_wind",
                      "v_component_of_wind", "relative_humidity"]
SINGLE_VARIABLES = ["2m_temperature", "2m_dewpoint_temperature",
                    "10m_u_component_of_wind", "10m_v_component_of_wind",
                    "surface_pressure", "geopotential"]


def main():
    key = os.getenv("CDS_API_KEY", "").strip()
    if not key:
        print("ERROR: CDS_API_KEY is not configured", file=sys.stderr)
        return 2
    try:
        import cdsapi
    except ImportError:
        print("ERROR: cdsapi is not installed", file=sys.stderr)
        return 2
    with MANIFEST.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    day_times = {}
    for row in rows:
        dt = datetime.fromisoformat(row["era5_valid_time_utc"].replace("Z", "+00:00")).astimezone(timezone.utc)
        day_times.setdefault(dt.date().isoformat(), set()).add(dt.strftime("%H:%M"))
    client = cdsapi.Client(url="https://cds.climate.copernicus.eu/api", key=key)
    failures = []
    log_rows = []
    for day, times in sorted(day_times.items()):
        dt = datetime.fromisoformat(day)
        target_dir = RAW / day
        target_dir.mkdir(parents=True, exist_ok=True)
        requests = [
            ("reanalysis-era5-pressure-levels", PRESSURE_VARIABLES, "pressure_levels.grib",
             {"pressure_level": PRESSURE_LEVELS}),
            ("reanalysis-era5-single-levels", SINGLE_VARIABLES, "single_levels.grib", {}),
        ]
        for dataset, variables, filename, extra in requests:
            target = target_dir / filename
            if target.exists() and target.stat().st_size > 0:
                log_rows.append([day, ";".join(sorted(times)), dataset, str(target), "skipped-existing", target.stat().st_size])
                continue
            request = {
                "product_type": ["reanalysis"], "variable": variables,
                "year": [dt.strftime("%Y")], "month": [dt.strftime("%m")],
                "day": [dt.strftime("%d")], "time": sorted(times), "area": AREA,
                "data_format": "grib", "download_format": "unarchived",
            }
            request.update(extra)
            try:
                print(f"REQUEST {day} {dataset} times={sorted(times)}")
                client.retrieve(dataset, request, str(target))
                if not target.exists() or target.stat().st_size == 0:
                    raise RuntimeError("CDS returned no non-empty file")
                log_rows.append([day, ";".join(sorted(times)), dataset, str(target), "success", target.stat().st_size])
            except Exception as exc:
                failures.append(f"{day} {dataset}: {type(exc).__name__}: {exc}")
                log_rows.append([day, ";".join(sorted(times)), dataset, str(target), "failed", str(exc)[:500]])
    META.mkdir(parents=True, exist_ok=True)
    with (META / "igra_era5_station_match_acquisition_log.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["utc_date", "requested_hours_utc", "dataset", "file", "status", "detail"])
        writer.writerows(log_rows)
    print(f"Requested {len(day_times)} UTC dates; failed requests={len(failures)}")
    for item in failures:
        print(item, file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
