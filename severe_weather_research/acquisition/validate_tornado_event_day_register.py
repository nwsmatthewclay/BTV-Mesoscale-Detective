#!/usr/bin/env python3
"""Validate that the event-day LSR register matches the current track cohort."""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def validate_register(
    event_rows: list[dict[str, str]],
    manifest_rows: list[dict[str, str]],
    track_rows: list[dict[str, str]],
    expected_event_days: int | None = None,
    expected_tracks: int | None = None,
) -> dict:
    register = {}
    register_dates = {}
    for row in event_rows:
        event_id = (row.get("EVENT_DAY_ID") or "").strip()
        event_date = (row.get("DATE") or "").strip()
        try:
            count = int(row.get("TORNADO_REPORTS") or "")
        except ValueError as exc:
            raise ValueError(f"{event_id}: TORNADO_REPORTS must be an integer") from exc
        if not event_id or not event_date or count < 1:
            raise ValueError(f"invalid event-day row: {row}")
        if event_id in register:
            raise ValueError(f"duplicate event-day ID in register: {event_id}")
        if event_date in register_dates:
            raise ValueError(f"duplicate event date in register: {event_date}")
        register[event_id] = (event_date, count)
        register_dates[event_date] = event_id

    manifest_dates = {}
    for row in manifest_rows:
        event_date = (row.get("event_date_local") or "").strip()
        case_id = (row.get("case_id") or "").strip()
        if not event_date or not case_id:
            raise ValueError(f"invalid ERA5 manifest row: {row}")
        if event_date in manifest_dates:
            raise ValueError(f"duplicate event date in ERA5 manifest: {event_date}")
        manifest_dates[event_date] = case_id

    by_event: dict[str, dict] = {}
    seen_tracks = set()
    date_to_event = {}
    for row in track_rows:
        track_id = (row.get("case_id") or row.get("track_id") or "").strip()
        event_id = (row.get("event_day_id") or "").strip()
        event_date = (row.get("event_date_local") or "").strip()
        if not track_id or not event_id or not event_date:
            raise ValueError(f"track missing ID, event-day ID, or date: {row}")
        if track_id in seen_tracks:
            raise ValueError(f"duplicate track ID across source registers: {track_id}")
        seen_tracks.add(track_id)
        prior = by_event.setdefault(event_id, {"date": event_date, "tracks": 0})
        if prior["date"] != event_date:
            raise ValueError(f"{event_id}: track register contains multiple local dates")
        if event_date in date_to_event and date_to_event[event_date] != event_id:
            raise ValueError(f"{event_date}: multiple event-day IDs in track registers")
        date_to_event[event_date] = event_id
        prior["tracks"] += 1

    expected = {
        event_id: (item["date"], item["tracks"])
        for event_id, item in by_event.items()
    }
    if set(register) != set(expected):
        missing = sorted(set(expected) - set(register))
        extra = sorted(set(register) - set(expected))
        raise ValueError(f"event-day register IDs do not match track cohort; missing={missing}; extra={extra}")
    for event_id, (event_date, track_count) in expected.items():
        if register[event_id] != (event_date, track_count):
            raise ValueError(
                f"{event_id}: register has {register[event_id]}, "
                f"track cohort requires {(event_date, track_count)}"
            )
    if set(manifest_dates) != set(register_dates):
        missing = sorted(set(register_dates) - set(manifest_dates))
        extra = sorted(set(manifest_dates) - set(register_dates))
        raise ValueError(f"ERA5 manifest dates do not match event-day register; missing={missing}; extra={extra}")
    if expected_event_days is not None and len(register) != expected_event_days:
        raise ValueError(f"expected {expected_event_days} event days, found {len(register)}")
    total_tracks = sum(item[1] for item in expected.values())
    if expected_tracks is not None and total_tracks != expected_tracks:
        raise ValueError(f"expected {expected_tracks} tracks, found {total_tracks}")
    return {
        "status": "pass",
        "event_days": len(register),
        "tracks": total_tracks,
        "manifest_dates": len(manifest_dates),
        "tracks_by_event_day": {key: value[1] for key, value in sorted(expected.items())},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    root = Path(__file__).resolve().parent
    parser.add_argument("--event-days", type=Path, default=root / "tornado_event_days.csv")
    parser.add_argument("--manifest", type=Path, default=root / "tornado_era5_manifest.csv")
    parser.add_argument("--historical-tracks", type=Path, default=root / "tornado_tracks_historical_verified.csv")
    parser.add_argument("--tracks-2026", type=Path, default=root / "tornado_tracks_2026.csv")
    parser.add_argument("--expected-event-days", type=int, default=18)
    parser.add_argument("--expected-tracks", type=int, default=22)
    args = parser.parse_args()
    tracks = read_csv(args.historical_tracks) + read_csv(args.tracks_2026)
    result = validate_register(
        read_csv(args.event_days), read_csv(args.manifest), tracks,
        expected_event_days=args.expected_event_days,
        expected_tracks=args.expected_tracks,
    )
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
