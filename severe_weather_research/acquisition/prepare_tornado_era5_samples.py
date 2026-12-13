#!/usr/bin/env python3
"""Build a transparent ERA5 sampling plan from the BTV tornado registers.

This stage does not open GRIB files or calculate meteorological parameters.
It normalizes the two track-register schemas, preserves timing/coordinate
confidence, and emits one row per track-hour for reproducible downstream
sampling. Event-day-only cases remain explicitly flagged.
"""
from __future__ import annotations

import csv
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MANIFEST = HERE / "tornado_era5_manifest.csv"
TRACK_FILES = [
    HERE / "tornado_tracks_historical_verified.csv",
    HERE / "tornado_tracks_2026.csv",
]
OUT = ROOT / "data" / "metadata"
PLAN = OUT / "tornado_era5_sampling_plan.csv"
NORMALIZED = OUT / "tornado_tracks_normalized.csv"
SUMMARY = OUT / "tornado_sampling_plan_summary.json"


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        if not reader.fieldnames:
            raise ValueError(f"{path.name}: missing header")
        for n, row in enumerate(rows, 2):
            if None in row:
                raise ValueError(f"{path.name}:{n}: unexpected extra CSV columns")
        return rows


def first(row: dict[str, str], *keys: str) -> str:
    for key in keys:
        value = (row.get(key) or "").strip()
        if value:
            return value
    return ""


def parse_time(value: str) -> datetime | None:
    if not value:
        return None
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError(f"UTC timestamp lacks timezone: {value}")
    return dt.astimezone(timezone.utc)


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    manifest_rows = read_rows(MANIFEST)
    manifest = {}
    for row in manifest_rows:
        day = date.fromisoformat(row["event_date_local"])
        if day in manifest:
            raise ValueError(f"duplicate manifest event date: {day}")
        manifest[day] = row

    tracks: list[dict] = []
    seen = set()
    for path in TRACK_FILES:
        for source in read_rows(path):
            is_2026 = "track_id" in source
            track_id = first(source, "case_id", "track_id")
            if not track_id or track_id in seen:
                raise ValueError(f"missing or duplicate track identifier: {track_id!r}")
            seen.add(track_id)
            event_day_id = first(source, "event_day_id")
            event_date = date.fromisoformat(first(source, "event_date_local"))
            if event_date not in manifest:
                raise ValueError(f"{track_id}: {event_date} absent from ERA5 manifest")
            start = parse_time(first(source, "occurrence_start_utc", "start_time_utc"))
            end = parse_time(first(source, "occurrence_end_utc", "end_time_utc"))
            if start and end and end < start:
                raise ValueError(f"{track_id}: occurrence end precedes start")
            lat0 = first(source, "start_lat")
            lon0 = first(source, "start_lon")
            lat1 = first(source, "end_lat")
            lon1 = first(source, "end_lon")
            # Keep coordinates only when both endpoint pairs are complete.
            coords_complete = all((lat0, lon0, lat1, lon1))
            if any((lat0, lon0, lat1, lon1)) and not coords_complete:
                coord_status = "partial_coordinates_not_sampled"
            elif coords_complete:
                coord_status = "published_endpoints"
                for value, low, high, label in (
                    (lat0, -90, 90, "start_lat"), (lat1, -90, 90, "end_lat"),
                    (lon0, -180, 180, "start_lon"), (lon1, -180, 180, "end_lon"),
                ):
                    number = float(value)
                    if not low <= number <= high:
                        raise ValueError(f"{track_id}: {label} out of range")
            else:
                coord_status = "no_track_coordinates"
            if start and end:
                timing_status = "reported_occurrence_window"
            elif start or end:
                timing_status = "incomplete_occurrence_window"
            else:
                timing_status = "event_day_only"
            confidence = first(source, "time_location_confidence", "confidence") or "unspecified"
            tracks.append({
                "track_id": track_id,
                "event_day_id": event_day_id,
                "event_date_local": event_date.isoformat(),
                "case_id": manifest[event_date]["case_id"],
                "location": first(source, "location"),
                "county": first(source, "county"),
                "state": first(source, "state"),
                "rating": first(source, "rating"),
                "occurrence_start_utc": start.isoformat().replace("+00:00", "Z") if start else "",
                "occurrence_end_utc": end.isoformat().replace("+00:00", "Z") if end else "",
                "start_lat": lat0 if coords_complete else "",
                "start_lon": lon0 if coords_complete else "",
                "end_lat": lat1 if coords_complete else "",
                "end_lon": lon1 if coords_complete else "",
                "timing_status": timing_status,
                "coordinate_status": coord_status,
                "source_confidence": confidence,
                "source_url": first(source, "source", "source_url"),
                "source_notes": first(source, "notes"),
            })

    plan: list[dict] = []
    for track in tracks:
        event_day = date.fromisoformat(track["event_date_local"])
        manifest_row = manifest[event_day]
        utc_start = date.fromisoformat(manifest_row["start_date_utc"])
        utc_end = date.fromisoformat(manifest_row["end_date_utc"])
        if track["timing_status"] == "reported_occurrence_window":
            midpoint = parse_time(track["occurrence_start_utc"]) + (
                parse_time(track["occurrence_end_utc"]) -
                parse_time(track["occurrence_start_utc"])
            ) / 2
            nearest = midpoint.replace(minute=0, second=0, microsecond=0)
            if midpoint.minute >= 30:
                nearest += timedelta(hours=1)
            hours = [nearest + timedelta(hours=h) for h in range(-3, 2)]
            temporal_method = "nearest_hour_to_reported_window_midpoint_minus3_plus1"
        else:
            hours = []
            current = datetime.combine(utc_start, datetime.min.time(), tzinfo=timezone.utc)
            final = datetime.combine(utc_end, datetime.min.time(), tzinfo=timezone.utc)
            while current <= final:
                hours.extend(current + timedelta(hours=h) for h in range(24))
                current += timedelta(days=1)
            temporal_method = "full_manifest_utc_day_event_day_only"
        for valid in hours:
            if not utc_start <= valid.date() <= utc_end:
                continue
            plan.append({
                "case_id": track["case_id"],
                "event_day_id": track["event_day_id"],
                "track_id": track["track_id"],
                "event_date_local": track["event_date_local"],
                "valid_time_utc": valid.isoformat().replace("+00:00", "Z"),
                "temporal_method": temporal_method,
                "timing_status": track["timing_status"],
                "coordinate_status": track["coordinate_status"],
                "start_lat": track["start_lat"],
                "start_lon": track["start_lon"],
                "end_lat": track["end_lat"],
                "end_lon": track["end_lon"],
                "source_confidence": track["source_confidence"],
                "source_url": track["source_url"],
            })

    # Avoid repeated timestamps where multiple tracks on one event day overlap;
    # track-level rows are retained, and downstream event-day weighting is explicit.
    normalized_fields = list(tracks[0].keys()) if tracks else []
    plan_fields = list(plan[0].keys()) if plan else []
    write_csv(NORMALIZED, tracks, normalized_fields)
    write_csv(PLAN, plan, plan_fields)

    summary = {
        "manifest_event_days": len(manifest_rows),
        "normalized_tracks": len(tracks),
        "sampling_plan_rows": len(plan),
        "tracks_with_reported_time_window": sum(t["timing_status"] == "reported_occurrence_window" for t in tracks),
        "event_day_only_tracks": sum(t["timing_status"] != "reported_occurrence_window" for t in tracks),
        "tracks_with_complete_endpoints": sum(t["coordinate_status"] == "published_endpoints" for t in tracks),
        "tracks_without_complete_endpoints": sum(t["coordinate_status"] != "published_endpoints" for t in tracks),
        "unique_event_days_in_track_register": len({t["event_date_local"] for t in tracks}),
        "warning": "Sampling plan only; no GRIB sampling or meteorological diagnostics have been calculated.",
    }
    OUT.mkdir(parents=True, exist_ok=True)
    SUMMARY.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
