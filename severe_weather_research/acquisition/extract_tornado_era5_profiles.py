#!/usr/bin/env python3
"""Extract terrain-aware ERA5 profiles at documented BTV tornado track points.

Outputs one row per pressure level, point, UTC hour, and grid-cell sample.
The nearest grid cell is retained separately from each cell in the 3x3
neighborhood. No location is invented for tracks without published endpoints.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from contextlib import ExitStack
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import xarray as xr

G = 9.80665
PRESSURE_VARS = {"z": "geopotential", "t": "temperature", "u": "u_wind",
                 "v": "v_wind", "r": "relative_humidity"}
SINGLE_CANDIDATES = {
    "t2m": ("t2m",), "d2m": ("d2m",), "u10": ("u10",),
    "v10": ("v10",), "msl": ("msl",), "sp": ("sp",),
    "surface_geopotential": ("z",),
}
PROFILE_FIELDS = [
    "case_id", "event_day_id", "track_id", "event_date_local", "location",
    "sample_role", "valid_time_utc", "temporal_method", "time_basis",
    "timing_status", "coordinate_status", "source_confidence", "source_url",
    "report_id", "event_type", "report_severity", "magnitude", "magnitude_type",
    "report_source", "event_day_weight", "within_event_day_weight", "sample_weight",
    "control_tier", "point_latitude", "point_longitude", "grid_sample_role",
    "grid_latitude", "grid_longitude", "grid_y_offset", "grid_x_offset",
    "pressure_hpa", "temperature_k", "temperature_c", "geopotential_m2s2",
    "height_m_msl", "height_m_agl", "u_wind_ms", "v_wind_ms",
    "relative_humidity_pct", "surface_pressure_pa", "surface_pressure_hpa",
    "surface_geopotential_m2s2", "surface_elevation_m",
    "below_ground_level", "t2m_k", "t2m_c", "d2m_k", "d2m_c",
    "u10_ms", "v10_ms", "mslp_pa", "mslp_hpa", "total_precip_m",
    "pressure_source_file", "single_source_file",
]

def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

def find_var(ds: xr.Dataset, names: tuple[str, ...]):
    for name in names:
        if name in ds.data_vars:
            return ds[name]
    raise KeyError(f"None of {names} found; available={list(ds.data_vars)}")

def time_indexed(ds: xr.Dataset) -> xr.Dataset:
    if "valid_time" not in ds.coords:
        if "time" not in ds.coords:
            raise ValueError("GRIB dataset has neither valid_time nor time coordinate")
        if "step" in ds.coords:
            ds = ds.assign_coords(valid_time=ds["time"] + ds["step"])
        else:
            ds = ds.assign_coords(valid_time=ds["time"])
    vt = ds["valid_time"]
    if vt.ndim == 0:
        return ds.expand_dims(sample_time=[vt.values]).assign_coords(valid_time=("sample_time", [vt.values])).swap_dims({"sample_time": "valid_time"})
    if vt.ndim > 1 or vt.dims != ("valid_time",):
        ds = ds.stack(sample_time=vt.dims)
        values = np.asarray(vt.values).reshape(-1)
        ds = ds.assign_coords(valid_time=("sample_time", values)).swap_dims({"sample_time": "valid_time"})
    return ds.sortby("valid_time")

def time_key(value) -> str:
    return np.datetime_as_string(np.datetime64(value, "s"), unit="s")

def locate_time(ds: xr.Dataset, target: str):
    wanted = np.datetime64(target.replace("Z", ""), "s")
    keys = np.asarray(ds["valid_time"].values).astype("datetime64[s]")
    matches = np.where(keys == wanted)[0]
    if len(matches) != 1:
        raise KeyError(f"Expected one exact valid-time match for {target}; found {len(matches)}")
    return ds.isel(valid_time=int(matches[0]))

def coord_names(ds: xr.Dataset):
    lat = "latitude" if "latitude" in ds.coords else "lat"
    lon = "longitude" if "longitude" in ds.coords else "lon"
    if lat not in ds.coords or lon not in ds.coords:
        raise ValueError(f"Missing lat/lon coordinates: {list(ds.coords)}")
    return lat, lon

def nearest_index(values: np.ndarray, target: float) -> int:
    return int(np.nanargmin(np.abs(np.asarray(values, dtype=float) - target)))

def scalar(da, y: int, x: int, lat_name: str, lon_name: str):
    selected = da.isel({lat_name: y, lon_name: x})
    value = np.asarray(selected.values).squeeze()
    return float(value) if value.size == 1 and np.isfinite(value).all() else None

def fmt(value):
    return "" if value is None or not np.isfinite(value) else round(float(value), 6)

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-root", type=Path, required=True)
    ap.add_argument("--metadata-dir", type=Path, required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    args = ap.parse_args()

    points = read_csv(args.metadata_dir / "tornado_era5_spatial_sample_points.csv")
    plan = read_csv(args.metadata_dir / "tornado_era5_sampling_plan.csv")
    by_track = defaultdict(list)
    for row in plan:
        by_track[row["track_id"]].append(row)

    file_index = {}
    for pfile in args.data_root.rglob("pressure_levels.grib"):
        key = (pfile.parent.parent.name, pfile.parent.name)
        sfile = pfile.with_name("single_levels.grib")
        if not sfile.exists():
            raise FileNotFoundError(f"Missing paired single-level file for {pfile}")
        file_index[key] = (pfile, sfile)

    profile_rows = []
    point_audit = []
    errors = []
    files_opened = set()
    dataset_stack = ExitStack()
    dataset_cache = {}
    for point in points:
        track_id = point["track_id"]
        track_hours = by_track.get(track_id, [])
        if not track_hours:
            errors.append(f"{track_id}: no temporal sampling rows")
            continue
        for plan_row in track_hours:
            valid = plan_row["valid_time_utc"]
            dt = datetime.fromisoformat(valid.replace("Z", "+00:00")).astimezone(timezone.utc)
            key = (plan_row["case_id"], dt.strftime("%Y-%m-%d"))
            if key not in file_index:
                errors.append(f"{track_id} {valid}: no GRIB pair for {key}")
                continue
            pfile, sfile = file_index[key]
            cache_key = (str(pfile), str(sfile))
            try:
                if cache_key not in dataset_cache:
                    pds0 = dataset_stack.enter_context(xr.open_dataset(pfile, engine="cfgrib",
                        backend_kwargs={"filter_by_keys": {"typeOfLevel": "isobaricInhPa"}, "indexpath": ""}))
                    sds0 = dataset_stack.enter_context(xr.open_dataset(sfile, engine="cfgrib",
                        backend_kwargs={"filter_by_keys": {"typeOfLevel": "surface"}, "indexpath": ""}))
                    dataset_cache[cache_key] = (time_indexed(pds0), time_indexed(sds0))
                pds, sds = dataset_cache[cache_key]
                pt = locate_time(pds, valid)
                st = locate_time(sds, valid)
                plat, plon = coord_names(pt)
                slat, slon = coord_names(st)
                lat_values = np.asarray(pt[plat].values, dtype=float)
                lon_values = np.asarray(pt[plon].values, dtype=float)
                y0 = nearest_index(lat_values, float(point["latitude"]))
                x0 = nearest_index(lon_values, float(point["longitude"]))
                sy = nearest_index(np.asarray(st[slat].values), float(point["latitude"]))
                sx = nearest_index(np.asarray(st[slon].values), float(point["longitude"]))
                if (y0, x0) != (sy, sx):
                    raise ValueError("Pressure and single-level grids select different nearest indices")

                pvar = {short: find_var(pt, (short,)) for short in PRESSURE_VARS}
                svar = {name: find_var(st, candidates) for name, candidates in SINGLE_CANDIDATES.items()}
                pressure_coord = "isobaricInhPa" if "isobaricInhPa" in pt.coords else "level"
                pressures = np.asarray(pt[pressure_coord].values, dtype=float)
                center_sp = scalar(svar["sp"], y0, x0, slat, slon)
                center_sphi = scalar(svar["surface_geopotential"], y0, x0, slat, slon)
                if center_sp is None or center_sphi is None:
                    raise ValueError("Missing surface pressure or surface geopotential at nearest grid point")

                # Endpoints retain only their nearest grid cell. The
                # midpoint (or a single reported point when endpoints are
                # coincident) also receives the 3x3 sensitivity sample.
                if point["sample_role"] in {"midpoint", "reported_point", "severe_report_context"}:
                    offsets = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)]
                else:
                    offsets = [(0, 0)]
                for dy, dx in offsets:
                    yy, xx = y0 + dy, x0 + dx
                    if yy < 0 or xx < 0 or yy >= len(lat_values) or xx >= len(lon_values):
                        continue
                    grid_role = "nearest" if (dy == 0 and dx == 0) else "neighborhood_3x3"
                    glat, glon = float(lat_values[yy]), float(lon_values[xx])
                    # Terrain and surface fields must be sampled at each
                    # neighborhood cell, not copied from the center cell.
                    sp = scalar(svar["sp"], yy, xx, slat, slon)
                    sphi = scalar(svar["surface_geopotential"], yy, xx, slat, slon)
                    if sp is None or sphi is None:
                        raise ValueError(f"Missing local surface fields at grid offset ({dy},{dx})")
                    surface_height = sphi / G
                    t2m = scalar(svar["t2m"], yy, xx, slat, slon)
                    d2m = scalar(svar["d2m"], yy, xx, slat, slon)
                    u10 = scalar(svar["u10"], yy, xx, slat, slon)
                    v10 = scalar(svar["v10"], yy, xx, slat, slon)
                    msl = scalar(svar["msl"], yy, xx, slat, slon)
                    # ERA5 total precipitation is an accumulated-step field,
                    # not part of the instantaneous surface-field dataset.
                    # Keep it blank here rather than failing or misreading it.
                    for k, pressure in enumerate(pressures):
                        def pv(short):
                            da = pvar[short].isel({pressure_coord: k})
                            return scalar(da, yy, xx, plat, plon)
                        z = pv("z")
                        temp = pv("t")
                        uw = pv("u")
                        vw = pv("v")
                        rh = pv("r")
                        height_msl = z / G if z is not None else None
                        height_agl = height_msl - surface_height if height_msl is not None else None
                        row = {
                            "case_id": plan_row["case_id"], "event_day_id": point["event_day_id"],
                            "track_id": track_id, "event_date_local": point["event_date_local"],
                            "location": point.get("location", ""), "sample_role": point["sample_role"],
                            "valid_time_utc": valid, "temporal_method": plan_row["temporal_method"],
                            "time_basis": plan_row["time_basis"], "timing_status": plan_row["timing_status"],
                            "coordinate_status": point["geometry_status"],
                            "source_confidence": point["source_confidence"], "source_url": point["source_url"],
                            "report_id": point.get("report_id", ""), "event_type": point.get("event_type", ""),
                            "report_severity": point.get("report_severity", ""), "magnitude": point.get("magnitude", ""),
                            "magnitude_type": point.get("magnitude_type", ""), "report_source": point.get("report_source", ""),
                            "event_day_weight": point.get("event_day_weight", ""),
                            "within_event_day_weight": point.get("within_event_day_weight", ""),
                            "sample_weight": point.get("sample_weight", ""), "control_tier": point.get("control_tier", ""),
                            "point_latitude": point["latitude"], "point_longitude": point["longitude"],
                            "grid_sample_role": grid_role, "grid_latitude": glat, "grid_longitude": glon,
                            "grid_y_offset": dy, "grid_x_offset": dx, "pressure_hpa": pressure,
                            "temperature_k": fmt(temp), "temperature_c": fmt(temp - 273.15 if temp is not None else None),
                            "geopotential_m2s2": fmt(z), "height_m_msl": fmt(height_msl),
                            "height_m_agl": fmt(height_agl), "u_wind_ms": fmt(uw), "v_wind_ms": fmt(vw),
                            "relative_humidity_pct": fmt(rh), "surface_pressure_pa": fmt(sp),
                            "surface_pressure_hpa": fmt(sp / 100), "surface_geopotential_m2s2": fmt(sphi),
                            "surface_elevation_m": fmt(surface_height),
                            "below_ground_level": bool(pressure * 100 > sp),
                            "t2m_k": fmt(t2m), "t2m_c": fmt(t2m - 273.15 if t2m is not None else None),
                            "d2m_k": fmt(d2m), "d2m_c": fmt(d2m - 273.15 if d2m is not None else None),
                            "u10_ms": fmt(u10), "v10_ms": fmt(v10), "mslp_pa": fmt(msl),
                            "mslp_hpa": fmt(msl / 100 if msl is not None else None),
                            "total_precip_m": "", "pressure_source_file": str(pfile),
                            "single_source_file": str(sfile),
                        }
                        profile_rows.append(row)
                point_audit.append({"track_id": track_id, "valid_time_utc": valid,
                    "sample_role": point["sample_role"], "nearest_grid_lat": float(lat_values[y0]),
                    "nearest_grid_lon": float(lon_values[x0]), "surface_pressure_pa": center_sp,
                    "surface_elevation_m": center_sphi / G, "pressure_levels": len(pressures),
                    "grid_cells_sampled": len(offsets)})
                files_opened.update((str(pfile), str(sfile)))
            except Exception as exc:
                errors.append(f"{track_id} {point['sample_role']} {valid}: {type(exc).__name__}: {exc}")

    dataset_stack.close()
    out = args.output_dir
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "tornado_era5_profiles.csv", profile_rows, PROFILE_FIELDS)
    write_csv(out / "tornado_era5_profile_point_audit.csv", point_audit,
        ["track_id", "valid_time_utc", "sample_role", "nearest_grid_lat", "nearest_grid_lon",
         "surface_pressure_pa", "surface_elevation_m", "pressure_levels", "grid_cells_sampled"])
    summary = {
        "status": "pass" if profile_rows and not errors else "fail",
        "profile_rows": len(profile_rows), "point_time_samples": len(point_audit),
        "unique_tracks_sampled": len({r["track_id"] for r in point_audit}),
        "unique_event_days_sampled": len({r["event_day_id"] for r in profile_rows}),
        "unique_grib_files_opened": len(files_opened),
        "unique_grib_file_pairs_cached": len(dataset_cache),
        "spatial_points_available": len(points),
        "spatial_points_without_time_rows": sum(not by_track.get(p["track_id"]) for p in points),
        "below_ground_rows": sum(r["below_ground_level"] for r in profile_rows),
        "errors": errors,
        "notes": [
            "Nearest-gridpoint values and 3x3 neighborhood cells are kept as separate rows.",
            "Below-ground pressure levels are flagged, not silently deleted.",
            "Heights are geopotential height (z/g), with surface geopotential height subtracted for AGL.",
            "ERA5 represents environmental conditions and cannot resolve tornado-scale circulations.",
        ],
    }
    (out / "tornado_era5_profile_extraction_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0 if summary["status"] == "pass" else 1

if __name__ == "__main__":
    raise SystemExit(main())
