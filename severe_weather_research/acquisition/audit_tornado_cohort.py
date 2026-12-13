#!/usr/bin/env python3
"""Validate the BTV tornado event-day manifest and track-level registers.

This is a data-integrity audit, not a meteorological validation. It checks
referential integrity, date-window coverage, coordinate pairing/ranges, and
duplicate identifiers while preserving unknown values as warnings.
"""
from __future__ import annotations

import csv
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "tornado_era5_manifest.csv"
TRACK_FILES = [
    HERE / "tornado_tracks_historical_verified.csv",
    HERE / "tornado_tracks_2026.csv",
]
OUT = HERE.parent / "data" / "metadata" / "tornado_cohort_integrity_audit.json"


def read_csv(path: Path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.reader(stream)
        headers = next(reader, [])
        records = []
        for line_number, values in enumerate(reader, start=2):
            if len(values) != len(headers):
                raise ValueError(
                    f"{path.name}:{line_number}: {len(values)} columns; "
                    f"expected {len(headers)}"
                )
            records.append(dict(zip(headers, values)))
        return records


def parse_utc(value: str):
    if not value:
        return None
    normalized = value.strip().replace("Z", "+00:00")
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        raise ValueError(f"timestamp lacks timezone: {value}")
    return parsed.astimezone(timezone.utc)


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    manifest_rows = read_csv(MANIFEST)
    manifest_by_date = {}
    for row in manifest_rows:
        try:
            local_day = date.fromisoformat(row["event_date_local"])
            start = date.fromisoformat(row["start_date_utc"])
            end = date.fromisoformat(row["end_date_utc"])
            if end < start:
                errors.append(f"{row['case_id']}: UTC end precedes start")
            if local_day in manifest_by_date:
                errors.append(f"duplicate manifest event date: {local_day}")
            manifest_by_date[local_day] = (start, end, row["case_id"])
        except Exception as exc:
            errors.append(f"manifest row {row}: {exc}")

    all_tracks = []
    for path in TRACK_FILES:
        if not path.exists():
            warnings.append(f"track file not found: {path.name}")
            continue
        for row in read_csv(path):
            row["_source_file"] = path.name
            all_tracks.append(row)

    ids = set()
    for row in all_tracks:
        track_id = row.get("case_id") or row.get("track_id") or "<missing-id>"
        if track_id in ids:
            errors.append(f"duplicate track identifier: {track_id}")
        ids.add(track_id)

        try:
            local_day = date.fromisoformat(row["event_date_local"])
        except Exception:
            errors.append(f"{track_id}: invalid event_date_local")
            continue
        if local_day not in manifest_by_date:
            errors.append(f"{track_id}: event day {local_day} absent from ERA5 manifest")
            continue

        start_day, end_day, _ = manifest_by_date[local_day]
        start_value = row.get("occurrence_start_utc") or row.get("start_time_utc") or ""
        end_value = row.get("occurrence_end_utc") or row.get("end_time_utc") or ""
        for label, value in (("start", start_value), ("end", end_value)):
            if value:
                try:
                    stamp = parse_utc(value)
                    if not start_day <= stamp.date() <= end_day:
                        errors.append(
                            f"{track_id}: {label} time {stamp.isoformat()} outside "
                            f"manifest UTC window {start_day}..{end_day}"
                        )
                except Exception as exc:
                    errors.append(f"{track_id}: invalid {label} UTC time: {exc}")
        if not start_value or not end_value:
            warnings.append(f"{track_id}: incomplete occurrence time")

        lat_fields = ("start_lat", "start_lon", "end_lat", "end_lon")
        values = [row.get(key, "").strip() for key in lat_fields]
        if any(values) and not all(values):
            warnings.append(f"{track_id}: partial track coordinates")
        if all(values):
            try:
                slat, slon, elat, elon = map(float, values)
                if not (-90 <= slat <= 90 and -90 <= elat <= 90):
                    errors.append(f"{track_id}: latitude outside [-90, 90]")
                if not (-180 <= slon <= 180 and -180 <= elon <= 180):
                    errors.append(f"{track_id}: longitude outside [-180, 180]")
            except ValueError:
                errors.append(f"{track_id}: non-numeric track coordinates")

    report = {
        "manifest_event_days": len(manifest_rows),
        "track_records": len(all_tracks),
        "unique_track_ids": len(ids),
        "errors": errors,
        "warnings": warnings,
        "scope": "structural integrity only; does not verify event truth or meteorological validity",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
