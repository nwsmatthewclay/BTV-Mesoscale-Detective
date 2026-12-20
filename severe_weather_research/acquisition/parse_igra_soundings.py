#!/usr/bin/env python3
"""Parse NOAA IGRA v2.2 station files into auditable sounding/level CSVs.

The parser preserves raw level types and QC flags. IGRA's -9999 (not
reported) and -8888 (removed by IGRA QC) values are represented as missing.
Pressure-level records are retained separately from height-only records.
"""
from __future__ import annotations
import argparse
import csv
import json
import math
from datetime import datetime, timezone, timedelta
from pathlib import Path

MISSING = {-9999, -8888}


def _int(field: str):
    value = field.strip()
    if not value:
        return None
    try:
        parsed = int(value)
    except ValueError:
        return None
    return None if parsed in MISSING else parsed


def parse_header(line: str) -> dict:
    if not line.startswith("#") or len(line.rstrip("\n")) < 71:
        raise ValueError(f"Malformed IGRA header: {line!r}")
    s = line.rstrip("\r\n")
    numlev = int(s[32:36])
    year, month, day, hour = (int(s[a:b]) for a, b in ((13,17),(18,20),(21,23),(24,26)))
    reltime = int(s[27:31])
    obs_dt = datetime(year, month, day, hour, tzinfo=timezone.utc) if hour <= 23 else None
    release_dt = None
    release_offset_minutes = None
    if reltime != 9999 and reltime % 100 < 60 and reltime // 100 < 24 and obs_dt is not None:
        # RELTIME is actual launch time; HOUR is nominal sounding hour.
        # Around 00Z, a 23xx release commonly belongs to the prior day.
        base = datetime(year, month, day, reltime // 100, reltime % 100, tzinfo=timezone.utc)
        candidates = [base - timedelta(days=1), base, base + timedelta(days=1)]
        release_dt = min(candidates, key=lambda candidate: abs((candidate - obs_dt).total_seconds()))
        release_offset_minutes = int((release_dt - obs_dt).total_seconds() / 60)
    return {
        "station_id": s[1:12].strip(), "year": year, "month": month, "day": day,
        "nominal_hour_utc": hour, "observation_time_utc": obs_dt.isoformat() if obs_dt else "",
        "release_time_hhmm": reltime,
        "release_time_utc": release_dt.isoformat() if release_dt else "",
        "release_minus_nominal_minutes": release_offset_minutes,
        "num_levels_reported": numlev, "pressure_source": s[37:45].strip(),
        "nonpressure_source": s[46:54].strip(),
        "latitude": int(s[55:62]) / 10000.0,
        "longitude": int(s[63:71]) / 10000.0,
    }


def parse_level(line: str, station_elevation_m: float | None = None) -> dict:
    s = line.rstrip("\r\n")
    if len(s) < 51:
        raise ValueError(f"Malformed IGRA level record ({len(s)} chars): {line!r}")
    lvl1 = _int(s[0:1]); lvl2 = _int(s[1:2]); etime = _int(s[3:8])
    p_raw = _int(s[9:15]); z_raw = _int(s[16:21]); t_raw = _int(s[22:27])
    rh_raw = _int(s[28:33]); dpdp_raw = _int(s[34:39])
    wdir_raw = _int(s[40:45]); wspd_raw = _int(s[46:51])
    pressure_hpa = p_raw / 100.0 if p_raw is not None else None
    height_m_msl = float(z_raw) if z_raw is not None else None
    temperature_c = t_raw / 10.0 if t_raw is not None else None
    rh_pct = rh_raw / 10.0 if rh_raw is not None else None
    dewpoint_depression_c = dpdp_raw / 10.0 if dpdp_raw is not None else None
    dewpoint_c = (temperature_c - dewpoint_depression_c
                  if temperature_c is not None and dewpoint_depression_c is not None else None)
    wind_speed_ms = wspd_raw / 10.0 if wspd_raw is not None else None
    wind_direction_deg = float(wdir_raw) if wdir_raw is not None and 0 <= wdir_raw <= 360 else None
    u_wind_ms = v_wind_ms = None
    if wind_speed_ms is not None and wind_direction_deg is not None:
        angle = math.radians(wind_direction_deg)
        u_wind_ms = -wind_speed_ms * math.sin(angle)
        v_wind_ms = -wind_speed_ms * math.cos(angle)
    height_agl = (height_m_msl - station_elevation_m
                  if height_m_msl is not None and station_elevation_m is not None else None)
    height_source = "reported_gph" if height_m_msl is not None else "missing"
    # IGRA minor level type 1 explicitly identifies the surface. Assign 0 m
    # AGL for this level only; keep missing MSL geopotential height as missing.
    if lvl2 == 1 and pressure_hpa is not None:
        # Minor level type 1 is the station surface. Anchor it at 0 m AGL
        # even if its reported MSL geopotential differs slightly from the
        # inventory elevation; preserve that original MSL value separately.
        height_agl = 0.0
        height_source = "surface_level_assigned_zero_agl"
    return {
        "level_type_major": lvl1, "level_type_minor": lvl2,
        "level_group": "pressure" if lvl1 in (1,2) else "nonpressure" if lvl1 == 3 else "unknown",
        "elapsed_time_minsec": etime,
        "pressure_hpa": pressure_hpa, "pressure_flag": s[15:16].strip(),
        "height_m_msl": height_m_msl, "height_flag": s[21:22].strip(),
        "height_m_agl": height_agl, "height_source": height_source,
        "temperature_c": temperature_c, "temperature_flag": s[27:28].strip(),
        "relative_humidity_pct": rh_pct, "dewpoint_depression_c": dewpoint_depression_c,
        "dewpoint_c": dewpoint_c, "wind_direction_deg": wind_direction_deg,
        "wind_speed_ms": wind_speed_ms, "u_wind_ms": u_wind_ms, "v_wind_ms": v_wind_ms,
        "has_pressure": pressure_hpa is not None,
        "has_temperature": temperature_c is not None,
        "has_dewpoint": dewpoint_c is not None,
        "has_humidity_any": rh_pct is not None or dewpoint_c is not None,
        "has_height": height_m_msl is not None,
        "has_wind": u_wind_ms is not None and v_wind_ms is not None,
    }


def iter_soundings(path: Path, station_elevation_m: float | None = None):
    with path.open("r", encoding="ascii", errors="replace") as f:
        line_no = 0
        while True:
            line = f.readline()
            if not line:
                break
            line_no += 1
            if not line.startswith("#"):
                raise ValueError(f"Expected header at {path}:{line_no}")
            header = parse_header(line)
            levels = []
            for _ in range(header["num_levels_reported"]):
                raw = f.readline()
                if not raw:
                    raise ValueError(f"Truncated sounding {header['station_id']} {header['observation_time_utc']} at line {line_no}")
                line_no += 1
                if raw.startswith("#"):
                    raise ValueError(f"Header encountered before {header['num_levels_reported']} levels at {path}:{line_no}")
                levels.append(parse_level(raw, station_elevation_m))
            yield header, levels


def summarize(header: dict, levels: list[dict], station_elevation_m: float | None):
    pressure = [x for x in levels if x["level_group"] == "pressure"]
    def count(key): return sum(bool(x[key]) for x in pressure)
    heights = [x["height_m_agl"] for x in pressure if x["height_m_agl"] is not None]
    low = [x for x in pressure if x["height_m_agl"] is not None and 0 <= x["height_m_agl"] <= 6000]
    wind_heights = sorted(x["height_m_agl"] for x in levels
                          if x["has_wind"] and x["height_m_agl"] is not None
                          and 0 <= x["height_m_agl"] <= 6000)
    wind_all_heights = [x["height_m_agl"] for x in levels
                        if x["has_wind"] and x["height_m_agl"] is not None]
    return {
        **header, "station_elevation_m_used": station_elevation_m,
        "pressure_level_records": len(pressure),
        "nonpressure_level_records": len(levels)-len(pressure),
        "pressure_levels_with_pressure": count("has_pressure"),
        "pressure_levels_with_temperature": count("has_temperature"),
        "pressure_levels_with_dewpoint_from_dpdp": count("has_dewpoint"),
        "pressure_levels_with_rh": sum(x["relative_humidity_pct"] is not None for x in pressure),
        "pressure_levels_with_height": count("has_height"),
        "pressure_levels_with_wind": count("has_wind"),
        "pressure_levels_with_complete_thermo_wind": sum(x["has_pressure"] and x["has_temperature"] and x["has_humidity_any"] and x["has_wind"] for x in pressure),
        "pressure_levels_with_complete_thermo_wind_and_height": sum(x["has_pressure"] and x["has_temperature"] and x["has_humidity_any"] and x["has_wind"] and x["has_height"] for x in pressure),
        "level_type_1_records": sum(x["level_type_major"] == 1 for x in levels),
        "level_type_2_records": sum(x["level_type_major"] == 2 for x in levels),
        "level_type_3_records": sum(x["level_type_major"] == 3 for x in levels),
        "pressure_levels_with_reported_height_0_6km_agl": sum(x["has_height"] and x["height_m_agl"] is not None and 0 <= x["height_m_agl"] <= 6000 for x in pressure),
        "max_pressure_height_m_agl": max(heights) if heights else None,
        "wind_levels_with_agl_coordinate": len(wind_all_heights),
        "wind_levels_0_6km_agl": len(wind_heights),
        "max_wind_vertical_gap_0_6km_m": max((b-a for a,b in zip(wind_heights, wind_heights[1:])), default=None),
        "max_wind_height_m_agl": max(wind_all_heights) if wind_all_heights else None,
        "thermo_levels_with_reported_height_0_6km_agl": sum(x["has_temperature"] and x["has_humidity_any"] and x["has_height"] and x["height_m_agl"] is not None and 0 <= x["height_m_agl"] <= 6000 for x in pressure),
        "pressure_levels_with_temperature_and_moisture": sum(x["has_temperature"] and x["has_humidity_any"] for x in pressure),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", nargs="+", type=Path, required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    ap.add_argument("--station-elevations", type=Path, help="JSON object mapping IGRA station IDs to metres MSL")
    ap.add_argument("--dates", nargs="*", help="Optional YYYY-MM-DD sounding dates to retain")
    args = ap.parse_args()
    elevations = json.loads(args.station_elevations.read_text()) if args.station_elevations else {}
    wanted = set(args.dates or [])
    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary_path = args.output_dir / "igra_sounding_qa.csv"
    levels_path = args.output_dir / "igra_levels.csv"
    summaries = []
    level_fields = ["station_id", "observation_time_utc", "release_time_utc", "latitude", "longitude", "station_elevation_m_used", "level_index"]
    level_fields += ["level_type_major", "level_type_minor", "level_group", "elapsed_time_minsec",
                     "pressure_hpa", "pressure_flag", "height_m_msl", "height_flag", "height_m_agl", "height_source",
                     "temperature_c", "temperature_flag", "relative_humidity_pct",
                     "dewpoint_depression_c", "dewpoint_c", "wind_direction_deg",
                     "wind_speed_ms", "u_wind_ms", "v_wind_ms", "has_pressure",
                     "has_temperature", "has_dewpoint", "has_humidity_any", "has_height", "has_wind"]
    with summary_path.open("w", newline="", encoding="utf-8") as sf, levels_path.open("w", newline="", encoding="utf-8") as lf:
        sw = None
        lw = csv.DictWriter(lf, fieldnames=level_fields, extrasaction="ignore")
        lw.writeheader()
        for path in args.input:
            for header, levels in iter_soundings(path, elevations.get(path.name[:11])):
                date = f"{header['year']:04d}-{header['month']:02d}-{header['day']:02d}"
                if wanted and date not in wanted:
                    continue
                elev = elevations.get(header["station_id"])
                row = summarize(header, levels, elev)
                summaries.append(row)
                if sw is None:
                    sw = csv.DictWriter(sf, fieldnames=list(row.keys()))
                    sw.writeheader()
                sw.writerow(row)
                for idx, level in enumerate(levels):
                    lw.writerow({"station_id": header["station_id"], "observation_time_utc": header["observation_time_utc"],
                                 "release_time_utc": header["release_time_utc"], "latitude": header["latitude"],
                                 "longitude": header["longitude"], "station_elevation_m_used": elev,
                                 "level_index": idx, **level})
    if not summaries:
        raise SystemExit("No soundings matched the requested date filter")
    print(f"Parsed {len(summaries):,} soundings; wrote {summary_path} and {levels_path}")


if __name__ == "__main__":
    main()
