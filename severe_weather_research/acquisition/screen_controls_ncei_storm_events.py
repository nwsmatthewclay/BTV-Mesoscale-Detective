#!/usr/bin/env python3
"""Screen provisional BTV non-tornadic control days against NOAA/NCEI Storm Events.

This is a conservative state-wide +/-1 local-calendar-day screen. A match
triggers manual review; no match is not proof that no tornado occurred.
"""
from __future__ import annotations
import argparse
import re
from datetime import timedelta
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd

INDEX_URL = "https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/"
FILE_RE = re.compile(r"StormEvents_details-ftp_v1\.0_d(\d{4})_c(\d{8})\.csv\.gz")
STATES = {"VERMONT", "NEW YORK"}
# Broader Northeast screen used only to identify regional tornado-day confounding.
REGIONAL_STATES = {"CONNECTICUT", "MAINE", "MASSACHUSETTS", "NEW HAMPSHIRE", "NEW JERSEY", "NEW YORK", "PENNSYLVANIA", "RHODE ISLAND", "VERMONT"}
KBTV_REFERENCE = (44.4719, -73.1533)
NEAR_FIELD_RADIUS_KM = 250.0
REQUIRED = {"EVENT_ID", "STATE", "EVENT_TYPE", "BEGIN_DATE_TIME"}


def latest_annual_files(index_html: str, years: set[int]) -> dict[int, str]:
    found: dict[int, tuple[str, str]] = {}
    for filename in re.findall(r'href=["\']([^"\']+\.csv\.gz)["\']', index_html, flags=re.I):
        match = FILE_RE.fullmatch(filename.split("/")[-1])
        if not match:
            continue
        year, revision = int(match.group(1)), match.group(2)
        if year not in years:
            continue
        if year not in found or revision > found[year][0]:
            found[year] = (revision, filename.split("/")[-1])
    missing = years - set(found)
    if missing:
        raise RuntimeError(f"NCEI Storm Events annual details files not found for years: {sorted(missing)}")
    return {year: item[1] for year, item in found.items()}


def parse_local_event_date(values: pd.Series) -> pd.Series:
    """Parse NCEI local begin date/time fields without converting to UTC."""
    text = values.astype("string").str.strip()
    # Official NCEI bulk details format documents MM/DD/YYYY HH:MM:SS,
    # with local standard time for the county/zone. Keep this local calendar
    # date; do not shift it to UTC for the +/-1-day event screen.
    parsed = pd.to_datetime(text, format="%m/%d/%Y %H:%M:%S", errors="coerce")
    legacy = pd.to_datetime(text, format="%d-%b-%y %H:%M:%S", errors="coerce")
    fallback = pd.to_datetime(text, errors="coerce")
    return parsed.fillna(legacy).fillna(fallback).dt.normalize()


def read_controls(path: Path) -> pd.DataFrame:
    controls = pd.read_csv(path, dtype={"EVENT_DAY_ID": str})
    required = {"EVENT_DAY_ID", "DATE"}
    if not required.issubset(controls.columns):
        raise ValueError(f"Control manifest missing columns: {sorted(required - set(controls.columns))}")
    controls["DATE"] = pd.to_datetime(controls["DATE"], errors="raise").dt.normalize()
    return controls


def filter_tornado_events(frames: list[pd.DataFrame], states: set[str] | None = None) -> pd.DataFrame:
    if not frames:
        return pd.DataFrame()
    events = pd.concat(frames, ignore_index=True, sort=False)
    states = STATES if states is None else {state.upper().strip() for state in states}
    missing = REQUIRED - set(events.columns)
    if missing:
        raise ValueError(f"NCEI details data missing required fields: {sorted(missing)}")
    events["STATE"] = events["STATE"].fillna("").astype(str).str.upper().str.strip()
    events["EVENT_TYPE"] = events["EVENT_TYPE"].fillna("").astype(str).str.strip()
    events["BEGIN_DATE_LOCAL"] = parse_local_event_date(events["BEGIN_DATE_TIME"])
    events = events[
        events["STATE"].isin(states) &
        events["EVENT_TYPE"].str.casefold().eq("tornado") &
        events["BEGIN_DATE_LOCAL"].notna()
    ].copy()
    events["EVENT_ID"] = events["EVENT_ID"].astype(str)
    return events.drop_duplicates(subset=["EVENT_ID"], keep="last")


def distance_from_kbtv_km(latitude, longitude) -> float:
    """Great-circle distance from KBTV airport; a proximity aid, not a CWA boundary."""
    try:
        lat1, lon1 = map(float, KBTV_REFERENCE)
        lat2, lon2 = float(latitude), float(longitude)
    except (TypeError, ValueError):
        return float("nan")
    from math import asin, cos, radians, sin, sqrt
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 6371.0 * 2 * asin(sqrt(a))


def build_screen(controls: pd.DataFrame, tornadoes: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    event_rows = []
    summary_rows = []
    for _, control in controls.iterrows():
        event_date = control["DATE"]
        start, end = event_date - timedelta(days=1), event_date + timedelta(days=1)
        matched = tornadoes[
            tornadoes["BEGIN_DATE_LOCAL"].between(start, end, inclusive="both")
        ].copy()
        if not matched.empty:
            matched["DISTANCE_FROM_KBTV_KM"] = matched.apply(
                lambda event: distance_from_kbtv_km(event.get("BEGIN_LAT"), event.get("BEGIN_LON")),
                axis=1,
            )
        else:
            matched["DISTANCE_FROM_KBTV_KM"] = pd.Series(dtype=float)
        distance = pd.to_numeric(matched["DISTANCE_FROM_KBTV_KM"], errors="coerce")
        near_field_count = int((distance <= NEAR_FIELD_RADIUS_KM).sum())
        far_field_count = int((distance > NEAR_FIELD_RADIUS_KM).sum())
        no_coordinate_count = int(distance.isna().sum())
        for _, event in matched.iterrows():
            event_rows.append({
                "EVENT_DAY_ID": control["EVENT_DAY_ID"],
                "CONTROL_DATE_LOCAL": event_date.strftime("%Y-%m-%d"),
                "NCEI_EVENT_ID": event.get("EVENT_ID", ""),
                "NCEI_WFO": event.get("WFO", ""),
                "NCEI_CZ_FIPS": event.get("CZ_FIPS", ""),
                "NCEI_EVENT_DATE_TIME_LOCAL": event.get("BEGIN_DATE_TIME", ""),
                "NCEI_CZ_TIMEZONE": event.get("CZ_TIMEZONE", ""),
                "NCEI_EVENT_DATE_LOCAL": event["BEGIN_DATE_LOCAL"].strftime("%Y-%m-%d"),
                "NCEI_EVENT_TIME_LOCAL": event.get("BEGIN_TIME", ""),
                "DISTANCE_FROM_KBTV_KM": event.get("DISTANCE_FROM_KBTV_KM", ""),
                "STATE": event.get("STATE", ""),
                "CZ_NAME": event.get("CZ_NAME", ""),
                "CZ_TYPE": event.get("CZ_TYPE", ""),
                "BEGIN_LOCATION": event.get("BEGIN_LOCATION", ""),
                "END_LOCATION": event.get("END_LOCATION", ""),
                "BEGIN_LAT": event.get("BEGIN_LAT", ""),
                "BEGIN_LON": event.get("BEGIN_LON", ""),
                "END_LAT": event.get("END_LAT", ""),
                "END_LON": event.get("END_LON", ""),
                "TOR_F_SCALE": event.get("TOR_F_SCALE", ""),
                "MAGNITUDE": event.get("MAGNITUDE", ""),
                "EPISODE_ID": event.get("EPISODE_ID", ""),
                "EVENT_NARRATIVE": event.get("EVENT_NARRATIVE", ""),
                "EPISODE_NARRATIVE": event.get("EPISODE_NARRATIVE", ""),
                "SOURCE_FILE": event.get("SOURCE_FILE", ""),
            })
        wfo = matched.get("WFO", pd.Series("", index=matched.index)).fillna("").astype(str).str.upper().str.strip()
        btv_matches = matched[wfo == "BTV"]
        other_wfo_matches = matched[(wfo != "BTV") & (wfo != "")]
        unknown_wfo_matches = matched[wfo == ""]
        if len(btv_matches):
            status = "BTV_WFO_tornado_record_in_review_window"
        elif len(unknown_wfo_matches):
            status = "statewide_tornado_record_WFO_unknown_review_required"
        elif len(other_wfo_matches):
            status = "statewide_tornado_records_other_WFO_review_CWA"
        else:
            status = "no_statewide_tornado_record_in_SED_window_not_verified_control"
        summary_rows.append({
            "EVENT_DAY_ID": control["EVENT_DAY_ID"],
            "CONTROL_DATE": event_date.strftime("%Y-%m-%d"),
            "WINDOW_START_LOCAL_DATE": start.strftime("%Y-%m-%d"),
            "WINDOW_END_LOCAL_DATE": end.strftime("%Y-%m-%d"),
            "NCEI_STATEWIDE_TORNADO_EVENTS_IN_WINDOW": int(len(matched)),
            "NCEI_TORNADO_EVENTS_WITHIN_250KM_OF_KBTV": near_field_count,
            "NCEI_TORNADO_EVENTS_OVER_250KM_FROM_KBTV": far_field_count,
            "NCEI_TORNADO_EVENTS_WITHOUT_COORDINATES": no_coordinate_count,
            "NCEI_BTV_WFO_TORNADO_EVENTS_IN_WINDOW": int(len(btv_matches)),
            "NCEI_OTHER_WFO_TORNADO_EVENTS_IN_WINDOW": int(len(other_wfo_matches)),
            "NCEI_UNKNOWN_WFO_TORNADO_EVENTS_IN_WINDOW": int(len(unknown_wfo_matches)),
            "NCEI_TORNADO_EVENT_IDS": ";".join(matched["EVENT_ID"].astype(str).tolist()),
            "NCEI_TORNADO_WFO_CODES": ";".join(sorted(set(wfo[wfo != ""].tolist()))),
            "OFFICIAL_SCREEN_STATUS": status,
            "INTERPRETATION": (
                "NCEI assigns at least one tornado event to WFO BTV in this window; verify exact event and source."
                if len(btv_matches) else
                "Statewide tornado records are assigned to other WFOs; inspect county/track to confirm they are outside BTV CWA."
                if len(other_wfo_matches) else
                "A statewide tornado record has no WFO assignment; geographic review required."
                if len(unknown_wfo_matches) else
                "No matching statewide NCEI tornado record found in this date window; absence is not proof of no tornado."
            ),
        })
    return pd.DataFrame(summary_rows), pd.DataFrame(event_rows)


def download_year_file(year: int, filename: str, output_dir: Path) -> pd.DataFrame:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / filename
    if not path.exists():
        request = Request(INDEX_URL + filename, headers={"User-Agent": "BTV-Mesoscale-Detective/1.0"})
        with urlopen(request, timeout=180) as response, path.open("wb") as dest:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                dest.write(chunk)
    frame = pd.read_csv(path, compression="gzip", low_memory=False)
    frame["SOURCE_FILE"] = filename
    return frame


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--controls", type=Path, required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    args = ap.parse_args()
    controls = read_controls(args.controls)
    years = set(controls["DATE"].dt.year.astype(int))
    request = Request(INDEX_URL, headers={"User-Agent": "BTV-Mesoscale-Detective/1.0"})
    with urlopen(request, timeout=120) as response:
        index_html = response.read().decode("utf-8", errors="replace")
    annual_files = latest_annual_files(index_html, years)
    raw_dir = args.output_dir / "raw"
    frames = [download_year_file(year, filename, raw_dir)
              for year, filename in sorted(annual_files.items())]
    tornadoes = filter_tornado_events(frames)
    summary, details = build_screen(controls, tornadoes)
    regional_tornadoes = filter_tornado_events(frames, states=REGIONAL_STATES)
    regional_summary, regional_details = build_screen(controls, regional_tornadoes)
    regional_summary = regional_summary.rename(columns={
        "NCEI_STATEWIDE_TORNADO_EVENTS_IN_WINDOW": "NCEI_REGIONAL_TORNADO_EVENTS_IN_WINDOW",
        "NCEI_TORNADO_EVENTS_WITHIN_250KM_OF_KBTV": "NCEI_REGIONAL_TORNADO_EVENTS_WITHIN_250KM_OF_KBTV",
        "NCEI_TORNADO_EVENTS_OVER_250KM_FROM_KBTV": "NCEI_REGIONAL_TORNADO_EVENTS_OVER_250KM_FROM_KBTV",
        "NCEI_TORNADO_EVENTS_WITHOUT_COORDINATES": "NCEI_REGIONAL_TORNADO_EVENTS_WITHOUT_COORDINATES",
        "NCEI_BTV_WFO_TORNADO_EVENTS_IN_WINDOW": "NCEI_BTV_WFO_REGIONAL_TORNADO_EVENTS_IN_WINDOW",
        "NCEI_OTHER_WFO_TORNADO_EVENTS_IN_WINDOW": "NCEI_OTHER_WFO_REGIONAL_TORNADO_EVENTS_IN_WINDOW",
        "NCEI_UNKNOWN_WFO_TORNADO_EVENTS_IN_WINDOW": "NCEI_UNKNOWN_WFO_REGIONAL_TORNADO_EVENTS_IN_WINDOW",
    })
    regional_summary["OFFICIAL_SCREEN_STATUS"] = regional_summary["OFFICIAL_SCREEN_STATUS"].str.replace(
        "statewide", "regional", regex=False
    )
    regional_summary["REGIONAL_CONFOUNDING_TIER"] = regional_summary.apply(
        lambda row: (
            "near_field_tornado_activity_within_250km_hold_out_primary"
            if row["NCEI_REGIONAL_TORNADO_EVENTS_WITHIN_250KM_OF_KBTV"] > 0 else
            "broad_northeast_tornado_activity_over_250km_sensitivity_only"
            if row["NCEI_REGIONAL_TORNADO_EVENTS_IN_WINDOW"] > 0 else
            "no_northeast_tornado_record_in_window_not_verified_control"
        ), axis=1
    )
    regional_summary["INTERPRETATION"] = regional_summary["INTERPRETATION"].str.replace(
        "Statewide", "Northeast regional", regex=False
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary.to_csv(args.output_dir / "ncei_control_tornado_screen.csv", index=False)
    details.to_csv(args.output_dir / "ncei_control_tornado_matches.csv", index=False)
    regional_summary.to_csv(args.output_dir / "ncei_regional_tornado_screen.csv", index=False)
    regional_details.to_csv(args.output_dir / "ncei_regional_tornado_matches.csv", index=False)
    pd.DataFrame([{"YEAR": year, "FILENAME": filename}
                  for year, filename in sorted(annual_files.items())]).to_csv(
                      args.output_dir / "ncei_source_file_manifest.csv", index=False)
    print(summary.to_string(index=False))
    print(f"Downloaded {len(annual_files)} annual NCEI files; "
          f"{len(tornadoes)} VT/NY tornado events screened; "
          f"{len(details)} BTV-area control-window matches.")
    print(f"Northeast regional screen ({len(REGIONAL_STATES)} states): "
          f"{len(regional_tornadoes)} tornado events screened; "
          f"{len(regional_details)} control-window matches.")
    print(regional_summary.to_string(index=False))
    print(f"BTV-WFO matches: {int(summary['NCEI_BTV_WFO_TORNADO_EVENTS_IN_WINDOW'].sum())}; "
          f"other-WFO matches: {int(summary['NCEI_OTHER_WFO_TORNADO_EVENTS_IN_WINDOW'].sum())}; "
          f"unknown-WFO matches: {int(summary['NCEI_UNKNOWN_WFO_TORNADO_EVENTS_IN_WINDOW'].sum())}")


if __name__ == "__main__":
    main()
