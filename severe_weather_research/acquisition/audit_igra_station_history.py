#!/usr/bin/env python3
"""Audit historical IGRA station metadata for candidate sounding matches.

The audit deliberately does not rewrite station coordinates in the sounding
or ERA5 manifest. It exposes documented metadata events and the last dated
metadata record on/before each event for human review.
"""
from __future__ import annotations
import argparse
import csv
from datetime import date
from pathlib import Path

STATIONS = {"CAM00071722", "USM00072518", "USM00074389", "USM00072528"}


def _number(value: str):
    value = value.strip()
    if not value:
        return None
    try:
        number = float(value)
    except ValueError:
        return None
    return None if number >= 9999 else number


def parse_metadata_record(line: str) -> dict:
    s = line.rstrip("\r\n")
    if len(s) < 354:
        raise ValueError(f"Malformed IGRA metadata record ({len(s)} chars)")
    station_id = s[0:11].strip()
    year = int(s[84:88]) if s[84:88].strip().isdigit() else None
    month = int(s[89:91]) if s[89:91].strip().isdigit() else None
    day = int(s[92:94]) if s[92:94].strip().isdigit() else None
    hour = int(s[95:97]) if s[95:97].strip().isdigit() else None
    event_date = None
    if year and month and day and month != 99 and day != 99:
        try:
            event_date = date(year, month, day).isoformat()
        except ValueError:
            event_date = None
    return {
        "station_id": station_id,
        "wmo_id": s[12:17].strip(),
        "station_name": s[18:48].strip(),
        "latitude": _number(s[51:60]),
        "latitude_flag": s[61:62].strip(),
        "longitude": _number(s[63:72]),
        "longitude_flag": s[73:74].strip(),
        "elevation_m": _number(s[75:81]),
        "elevation_flag": s[82:83].strip(),
        "year": year,
        "month": month,
        "day": day,
        "hour_utc": hour,
        "date_uncertain": s[98:99].strip(),
        "event_type": s[100:119].strip(),
        "alternate_indicator": s[120:122].strip(),
        "before_info": s[123:163].strip(),
        "before_flag": s[163:164].strip(),
        "link": s[165:167].strip(),
        "after_info": s[168:208].strip(),
        "after_flag": s[208:209].strip(),
        "reference": s[210:235].strip(),
        "comment": s[235:315].strip(),
        "update_comment": s[315:346].strip(),
        "update_date": s[347:354].strip(),
        "event_date": event_date,
    }


def distance_km(lat1, lon1, lat2, lon2):
    from math import asin, cos, radians, sin, sqrt
    radius = 6371.0
    p1, p2 = radians(float(lat1)), radians(float(lat2))
    dp = radians(float(lat2) - float(lat1))
    dl = radians(float(lon2) - float(lon1))
    a = sin(dp/2)**2 + cos(p1)*cos(p2)*sin(dl/2)**2
    return 2.0 * radius * asin(sqrt(a))


def read_station_history(path: Path, stations=STATIONS) -> list[dict]:
    records = []
    with path.open(encoding="ascii", errors="replace") as stream:
        for line_number, line in enumerate(stream, 1):
            if line[:11].strip() not in stations:
                continue
            try:
                records.append(parse_metadata_record(line))
            except ValueError as exc:
                raise ValueError(f"{path}:{line_number}: {exc}") from exc
    return records


def build_match_audit(manifest_rows: list[dict], records: list[dict]) -> list[dict]:
    out = []
    for match in manifest_rows:
        station = match["station_id"]
        event_day = match["event_start_utc"][:10]
        station_records = [r for r in records if r["station_id"] == station and r["event_date"]]
        prior = [r for r in station_records if r["event_date"] <= event_day]
        selected = None
        if prior:
            latest_date = max(r["event_date"] for r in prior)
            latest_records = [r for r in prior if r["event_date"] == latest_date]
            # A documented move/open event is more directly relevant to location
            # history than an instrument or observing-practice event on the same day.
            location_events = [r for r in latest_records if r["event_type"] in {"STATION MOVED", "STATION OPENED"}]
            selected = location_events[0] if location_events else max(
                latest_records, key=lambda r: r["hour_utc"] if r["hour_utc"] is not None else -1)
        row = {
            "event_day_id": match["event_day_id"],
            "station_id": station,
            "station_name": match["station_name"],
            "event_date": event_day,
            "igra_nominal_time_utc": match["igra_nominal_time_utc"],
            "current_manifest_latitude": match["station_latitude"],
            "current_manifest_longitude": match["station_longitude"],
            "history_record_date": selected["event_date"] if selected else "",
            "history_event_type": selected["event_type"] if selected else "",
            "history_date_uncertain": selected["date_uncertain"] if selected else "",
            "history_latitude": selected["latitude"] if selected else None,
            "history_longitude": selected["longitude"] if selected else None,
            "history_elevation_m": selected["elevation_m"] if selected else None,
            "history_latitude_flag": selected["latitude_flag"] if selected else "",
            "history_longitude_flag": selected["longitude_flag"] if selected else "",
            "history_elevation_flag": selected["elevation_flag"] if selected else "",
            "history_before_info": selected["before_info"] if selected else "",
            "history_after_info": selected["after_info"] if selected else "",
            "history_reference": selected["reference"] if selected else "",
            "history_comment": selected["comment"] if selected else "",
            "history_record_selection": "latest_dated_metadata_record_on_or_before_event" if selected else "no_dated_record_on_or_before_event",
        }
        if selected and selected["latitude"] is not None and selected["longitude"] is not None:
            row["history_location_distance_from_current_km"] = distance_km(
                selected["latitude"], selected["longitude"],
                match["station_latitude"], match["station_longitude"])
            row["history_location_discrepancy"] = (
                "major_gt_20km" if row["history_location_distance_from_current_km"] > 20
                else "review_5_to_20km" if row["history_location_distance_from_current_km"] > 5
                else "within_5km")
        else:
            row["history_location_distance_from_current_km"] = None
            row["history_location_discrepancy"] = "no_dated_location_record"
        row["history_location_automatically_accepted"] = False
        out.append(row)
    return out


def build_location_consistency(manifest_rows: list[dict], records: list[dict]) -> list[dict]:
    """Compare every distinct historical metadata coordinate with current inventory coordinates."""
    stations = {}
    for match in manifest_rows:
        stations.setdefault(match["station_id"], match)
    out = []
    for station, match in stations.items():
        grouped = {}
        for record in records:
            if record["station_id"] != station:
                continue
            lat, lon = record["latitude"], record["longitude"]
            if lat is None or lon is None:
                continue
            key = (round(float(lat), 4), round(float(lon), 4), record["elevation_m"])
            grouped.setdefault(key, []).append(record)
        for (lat, lon, elev), group in grouped.items():
            dist = distance_km(lat, lon, match["station_latitude"], match["station_longitude"])
            out.append({
                "station_id": station,
                "station_name": match["station_name"],
                "current_inventory_latitude": match["station_latitude"],
                "current_inventory_longitude": match["station_longitude"],
                "history_latitude": lat,
                "history_longitude": lon,
                "history_elevation_m": elev,
                "distance_from_current_inventory_km": round(dist, 3),
                "history_record_count": len(group),
                "first_metadata_year": min(r["year"] for r in group if r["year"] is not None),
                "last_metadata_year": max(r["year"] for r in group if r["year"] is not None),
                "event_types": "; ".join(sorted({r["event_type"] for r in group if r["event_type"]})),
                "latitude_flags": "; ".join(sorted({r["latitude_flag"] for r in group if r["latitude_flag"]})),
                "longitude_flags": "; ".join(sorted({r["longitude_flag"] for r in group if r["longitude_flag"]})),
                "elevation_flags": "; ".join(sorted({r["elevation_flag"] for r in group if r["elevation_flag"]})),
                "location_consistency": (
                    "major_discrepancy_gt_20km" if dist > 20
                    else "review_discrepancy_5_to_20km" if dist > 5
                    else "within_5km_of_current_inventory"),
                "accepted_for_era5_matching": False,
            })
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--metadata", type=Path, required=True)
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    args = ap.parse_args()
    records = read_station_history(args.metadata)
    with args.manifest.open(newline="", encoding="utf-8") as stream:
        manifest = list(csv.DictReader(stream))
    audit = build_match_audit(manifest, records)
    consistency = build_location_consistency(manifest, records)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    event_path = args.output_dir / "igra_station_history_events.csv"
    audit_path = args.output_dir / "igra_station_history_match_audit.csv"
    consistency_path = args.output_dir / "igra_station_location_consistency.csv"
    if records:
        with event_path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)
    if audit:
        with audit_path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(audit[0]))
            writer.writeheader()
            writer.writerows(audit)
    if consistency:
        with consistency_path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(consistency[0]))
            writer.writeheader()
            writer.writerows(consistency)
    readme = (
        "IGRA station-history audit\n"
        "Source: NOAA/NCEI igra2-metadata.txt, fixed-width history records.\n"
        "The match table selects the latest dated metadata record on or before each event date.\n"
        "The location-consistency table compares all historical coordinate groups with the\n"
        "current station inventory. These are audit flags only; no historical coordinate\n"
        "is automatically accepted for ERA5 matching. NOAA cautions that metadata dates\n"
        "and sounding availability are not fully reconciled, and station-history\n"
        "completeness/precision varies. Review event type, date uncertainty, coordinate\n"
        "flags, before/after information, and source comments before changing any ERA5\n"
        "station coordinate or elevation.\n"
    )
    (args.output_dir / "README.txt").write_text(readme, encoding="utf-8")
    print(f"Retained {len(records)} station-history records; audited {len(audit)} manifest rows")
    print(f"Built {len(consistency)} historical coordinate consistency rows")
    print(f"Wrote {event_path}, {audit_path}, and {consistency_path}")


if __name__ == "__main__":
    main()
