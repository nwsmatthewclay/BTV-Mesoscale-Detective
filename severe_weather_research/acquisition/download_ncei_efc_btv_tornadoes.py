#!/usr/bin/env python3
"""Download and crosswalk NOAA/NCEI EFC tornado footprints for WFO BTV."""
from __future__ import annotations

import concurrent.futures
import csv
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

BUCKET = "noaa-ncei-ipg"
PREFIX = "datasets/event-catalog/"
YEARS = list(range(2010, 2027))
OUT = Path("ncei_efc_btv")
ANNUAL = OUT / "annual"
OUT.mkdir(parents=True, exist_ok=True)
ANNUAL.mkdir(parents=True, exist_ok=True)

FIELDS = [
    "objectid", "event_id", "stormdate", "starttime", "endtime",
    "startlat", "startlon", "endlat", "endlon", "length", "width",
    "efscale", "efnum", "qc", "source", "wfo", "globalid", "path_guid",
    "objectid_line", "event_id_line", "stormdate_line", "starttime_line",
    "endtime_line", "startlat_line", "startlon_line", "endlat_line",
    "endlon_line", "length_line", "width_line", "efscale_line", "efnum_line",
    "qc_line", "source_line", "globalid_line", "comments", "comments_line",
    "CZ_TIMEZONE", "Shape__Area", "Shape__Length", "area_acres",
]


def object_listing():
    url = f"https://storage.googleapis.com/storage/v1/b/{BUCKET}/o"
    token = None
    objects = []
    while True:
        params = {"prefix": f"{PREFIX}tornado/", "maxResults": 1000}
        if token:
            params["pageToken"] = token
        response = requests.get(url, params=params, timeout=60)
        response.raise_for_status()
        payload = response.json()
        objects.extend(payload.get("items", []))
        token = payload.get("nextPageToken")
        if not token:
            break
    return objects


def download_year(item):
    year = int(Path(item["name"]).name.split("_", 1)[0])
    target = ANNUAL / f"{year}_tornado_footprint.geojson"
    response = requests.get(item["mediaLink"], timeout=180)
    response.raise_for_status()
    target.write_bytes(response.content)
    return year, target, len(response.content)


def flatten_xy(coords):
    if isinstance(coords, (list, tuple)) and len(coords) >= 2 and all(isinstance(v, (int, float)) for v in coords[:2]):
        yield float(coords[0]), float(coords[1])
    elif isinstance(coords, (list, tuple)):
        for child in coords:
            yield from flatten_xy(child)


def geometry_bounds(geometry):
    if not geometry:
        return ""
    pairs = list(flatten_xy(geometry.get("coordinates", [])))
    if not pairs:
        return ""
    lons = [p[0] for p in pairs]
    lats = [p[1] for p in pairs]
    return f"{min(lons):.5f},{min(lats):.5f},{max(lons):.5f},{max(lats):.5f}"


def local_event_date(props):
    raw = props.get("stormdate") or props.get("stormdate_line") or props.get("starttime") or props.get("starttime_line")
    if not raw:
        return ""
    try:
        stamp = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=timezone.utc)
        zone = str(props.get("CZ_TIMEZONE", "")).strip()
        match = re.search(r"([A-Z]{2,5})([+-]\d{1,2})$", zone)
        if match:
            offset = int(match.group(2))
            stamp = stamp.astimezone(timezone(timedelta(hours=offset)))
        else:
            stamp = stamp.astimezone(timezone.utc)
        return stamp.date().isoformat()
    except Exception:
        return str(raw)[:10]


def load_cohort_dates():
    paths = [
        Path("severe_weather_research/acquisition/tornado_tracks_historical_verified.csv"),
        Path("severe_weather_research/acquisition/tornado_tracks_2026.csv"),
    ]
    dates = defaultdict(list)
    for path in paths:
        if not path.exists():
            continue
        with path.open(newline="", encoding="utf-8") as stream:
            for row in csv.DictReader(stream):
                day = (row.get("event_date_local") or row.get("DATE") or "").strip()
                track = (row.get("track_id") or row.get("case_id") or row.get("EVENT_DAY_ID") or "").strip()
                if day and track:
                    dates[day].append(track)
    return dates


def main():
    objects = object_listing()
    by_name = {item.get("name"): item for item in objects}
    wanted = {
        f"{PREFIX}tornado/{year}_tornado_footprint.geojson": year
        for year in YEARS
    }
    missing = [name for name in wanted if name not in by_name]
    if missing:
        raise RuntimeError(f"Missing annual EFC tornado files: {missing}")

    downloaded = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(download_year, by_name[name]) for name in wanted]
        for future in concurrent.futures.as_completed(futures):
            year, path, size = future.result()
            downloaded[year] = {"path": path, "bytes": size}

    features_out = []
    rows = []
    year_counts = Counter()
    source_counts = Counter()
    qc_counts = Counter()
    for year in YEARS:
        path = downloaded[year]["path"]
        data = json.loads(path.read_text(encoding="utf-8"))
        for feature in data.get("features", []):
            props = feature.get("properties") or {}
            wfo = str(props.get("wfo", "")).upper()
            wfo_line = str(props.get("wfo_line", "")).upper()
            if wfo != "BTV" and wfo_line != "BTV":
                continue
            geom = feature.get("geometry") or {}
            row = {field: props.get(field) for field in FIELDS}
            row.update({
                "catalog_year": year,
                "geometry_type": geom.get("type", ""),
                "geometry_bounds_lonlat": geometry_bounds(geom),
                "local_event_date_from_timezone": local_event_date(props),
                "has_valid_polygon_endpoints": all(
                    props.get(k) not in (None, "", -99, -99.0)
                    for k in ("startlat", "startlon", "endlat", "endlon")
                ),
                "has_valid_line_endpoints": all(
                    props.get(k) not in (None, "", -99, -99.0)
                    for k in ("startlat_line", "startlon_line", "endlat_line", "endlon_line")
                ),
            })
            rows.append(row)
            feature_copy = dict(feature)
            feature_copy["properties"] = {**props, **row}
            features_out.append(feature_copy)
            year_counts[year] += 1
            source_counts[str(props.get("source") or props.get("source_line") or "missing")] += 1
            qc_counts[str(props.get("qc") or props.get("qc_line") or "missing")] += 1

    cohort_dates = load_cohort_dates()
    crosswalk = []
    for row in rows:
        day = row["local_event_date_from_timezone"]
        matches = cohort_dates.get(day, [])
        status = ("multiple_tracks_same_date" if len(matches) > 1 else
                  "same_local_date_match" if len(matches) == 1 else
                  "not_in_current_cohort")
        crosswalk.append({
            "catalog_year": row["catalog_year"],
            "local_event_date": day,
            "stormdate": row.get("stormdate"),
            "event_id": row.get("event_id"),
            "event_id_line": row.get("event_id_line"),
            "efscale": row.get("efscale") or row.get("efscale_line"),
            "source": row.get("source") or row.get("source_line"),
            "qc": row.get("qc") or row.get("qc_line"),
            "wfo": row.get("wfo") or row.get("wfo_line"),
            "geometry_type": row.get("geometry_type"),
            "has_valid_polygon_endpoints": row.get("has_valid_polygon_endpoints"),
            "has_valid_line_endpoints": row.get("has_valid_line_endpoints"),
            "matched_track_ids": ";".join(matches),
            "match_status": status,
            "objectid": row.get("objectid"),
            "objectid_line": row.get("objectid_line"),
            "globalid": row.get("globalid") or row.get("globalid_line"),
            "path_guid": row.get("path_guid"),
        })

    def write_csv(path, records):
        if not records:
            path.write_text("", encoding="utf-8")
            return
        headers = list(records[0].keys())
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=headers, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(records)

    write_csv(OUT / "efc_btv_tornado_tracks.csv", rows)
    write_csv(OUT / "efc_btv_tornado_cohort_crosswalk.csv", crosswalk)
    (OUT / "efc_btv_tornado_features.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": features_out}),
        encoding="utf-8",
    )
    summary = {
        "status": "pass",
        "years": YEARS,
        "annual_files_downloaded": len(downloaded),
        "annual_bytes_downloaded": sum(x["bytes"] for x in downloaded.values()),
        "btv_feature_count": len(rows),
        "features_by_year": dict(sorted(year_counts.items())),
        "source_counts": dict(source_counts),
        "qc_counts": dict(qc_counts),
        "same_local_date_cohort_matches": sum(x["match_status"] == "same_local_date_match" for x in crosswalk),
        "new_or_unmatched_btv_features": sum(x["match_status"] == "not_in_current_cohort" for x in crosswalk),
        "important": "EFC polygons and line attributes must be source/QC reviewed before adding coordinates to the verified tornado register. SED-derived footprints and un-QC'd features are not equivalent to DAT survey tracks.",
    }
    (OUT / "efc_btv_tornado_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
