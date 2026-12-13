#!/usr/bin/env python3
"""Build conservative spatial sample points from published tornado endpoints.

No county centroids, report locations, or inferred endpoints are substituted.
Tracks with coincident rounded endpoints are represented by one point, not a
zero-length track line. The output is a sampling specification, not GRIB data.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "metadata" / "tornado_tracks_normalized.csv"
OUT = ROOT / "data" / "metadata"
POINTS = OUT / "tornado_era5_spatial_sample_points.csv"
SUMMARY = OUT / "tornado_spatial_sampling_summary.json"

FIELDS = [
    "track_id", "event_day_id", "event_date_local", "location",
    "sample_role", "latitude", "longitude", "geometry_status",
    "grid_method", "source_confidence", "source_url",
]


def build_points(tracks: list[dict[str, str]]) -> list[dict[str, str]]:
    points: list[dict[str, str]] = []
    for track in tracks:
        if track.get("coordinate_status") != "published_endpoints":
            continue
        lat0, lon0 = float(track["start_lat"]), float(track["start_lon"])
        lat1, lon1 = float(track["end_lat"]), float(track["end_lon"])
        coincident = abs(lat1 - lat0) < 1e-6 and abs(lon1 - lon0) < 1e-6
        if coincident:
            locations = [("reported_point", lat0, lon0)]
            geometry_status = "coincident_rounded_endpoints_single_point"
        else:
            locations = [
                ("start", lat0, lon0),
                ("midpoint", (lat0 + lat1) / 2.0, (lon0 + lon1) / 2.0),
                ("end", lat1, lon1),
            ]
            geometry_status = "published_endpoint_pair"
        for role, lat, lon in locations:
            points.append({
                "track_id": track["track_id"],
                "event_day_id": track["event_day_id"],
                "event_date_local": track["event_date_local"],
                "location": track.get("location", ""),
                "sample_role": role,
                "latitude": f"{lat:.6f}",
                "longitude": f"{lon:.6f}",
                "geometry_status": geometry_status,
                "grid_method": "nearest_ERA5_gridpoint_and_3x3_neighborhood",
                "source_confidence": track.get("source_confidence", ""),
                "source_url": track.get("source_url", ""),
            })
    return points


def main() -> int:
    with INPUT.open(newline="", encoding="utf-8-sig") as stream:
        tracks = list(csv.DictReader(stream))
    points = build_points(tracks)
    OUT.mkdir(parents=True, exist_ok=True)
    with POINTS.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(points)
    summary = {
        "normalized_track_count": len(tracks),
        "tracks_with_complete_endpoint_pairs": sum(
            row.get("coordinate_status") == "published_endpoints" for row in tracks
        ),
        "tracks_with_no_spatial_sample_points": len(tracks) - len({
            row["track_id"] for row in points
        }),
        "spatial_sample_point_count": len(points),
        "point_roles": {},
        "geometry_status_counts": {},
        "note": (
            "Points are based only on published coordinates. Coincident rounded "
            "endpoints are retained as one reported point and are not interpreted "
            "as a resolved track line. ERA5 grid sampling has not yet occurred."
        ),
    }
    for row in points:
        summary["point_roles"][row["sample_role"]] = summary["point_roles"].get(row["sample_role"], 0) + 1
        summary["geometry_status_counts"][row["geometry_status"]] = summary["geometry_status_counts"].get(row["geometry_status"], 0) + 1
    SUMMARY.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
