#!/usr/bin/env python3
"""Extract matched ERA5 profiles at IGRA station coordinates and compare diagnostics."""
from __future__ import annotations
import argparse
from contextlib import ExitStack
from pathlib import Path
import sys

# Direct script execution sets sys.path[0] to this acquisition directory.
# Add the repository root so sibling research modules are importable in CI.
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import numpy as np
import pandas as pd
import xarray as xr
import metpy.calc as mpcalc
from metpy.units import units

from severe_weather_research.acquisition.extract_tornado_era5_profiles import (
    time_indexed, locate_time, coord_names, nearest_index, scalar, find_var,
)
from severe_weather_research.acquisition.calculate_igra_profile_diagnostics import (
    calculate_wind_diagnostics, calculate_thermo_diagnostics,
)
G = 9.80665
METRICS = ["sbcape_jkg", "sbcin_jkg", "mlcape_jkg", "mlcin_jkg", "mucape_jkg", "mucin_jkg",
           "pwat_mm", "dcape_jkg", "lr700_500_c_km", "shear01_base_to_top_kt",
           "shear03_base_to_top_kt", "shear06_base_to_top_kt", "srh01_total", "srh03_total",
           "bunkers_rm_u_ms", "bunkers_rm_v_ms", "bunkers_rm_speed_ms"]


def distance_km(lat1, lon1, lat2, lon2):
    radius = 6371.0
    p1, p2 = np.radians([lat1, lat2])
    dp = np.radians(lat2-lat1)
    dl = np.radians(lon2-lon1)
    a = np.sin(dp/2)**2 + np.cos(p1)*np.cos(p2)*np.sin(dl/2)**2
    return float(2*radius*np.arcsin(np.sqrt(a)))


def _finite(v):
    try:
        return np.isfinite(float(v))
    except (TypeError, ValueError):
        return False


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-root", type=Path, required=True)
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--igra-levels", type=Path, required=True)
    ap.add_argument("--igra-diagnostics", type=Path, required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    args = ap.parse_args()

    manifest = pd.read_csv(args.manifest, keep_default_na=False)
    igra_levels = pd.read_csv(args.igra_levels)
    igra_diagnostics_df = pd.read_csv(args.igra_diagnostics)
    profiles_out = []
    comparison_out = []
    cache = {}
    with ExitStack() as stack:
        for _, match in manifest.iterrows():
            station = str(match.station_id)
            nominal = pd.Timestamp(str(match.igra_nominal_time_utc).replace("Z", "+00:00")).isoformat()
            igra_g = igra_levels[(igra_levels.station_id == station) & (igra_levels.observation_time_utc == nominal)].copy()
            if igra_g.empty:
                raise RuntimeError(f"No IGRA profile for {station} at {nominal}")
            igra_row = igra_diagnostics_df[(igra_diagnostics_df.station_id == station) & (igra_diagnostics_df.observation_time_utc == nominal)]
            if len(igra_row) != 1:
                raise RuntimeError(f"Expected one IGRA diagnostic row for {station} {nominal}; got {len(igra_row)}")
            igra_row = igra_row.iloc[0]
            if str(match.igra_release_time_utc):
                if pd.Timestamp(str(igra_row.release_time_utc)) != pd.Timestamp(str(match.igra_release_time_utc)):
                    raise ValueError(f"Manifest/IGRA release-time mismatch for {station} {nominal}")
            coordinate_basis = str(match.get("station_coordinate_basis", "current_igra_inventory"))
            history_elevation = match.get("station_history_elevation_m", "")
            if coordinate_basis == "historical_metadata_sensitivity_only":
                if not _finite(history_elevation):
                    raise ValueError(f"Historical coordinate sensitivity lacks station elevation for {station} {nominal}")
                history_elevation = float(history_elevation)
                igra_g["height_m_agl"] = pd.to_numeric(igra_g["height_m_msl"], errors="coerce") - history_elevation
                surface_mask = (pd.to_numeric(igra_g["level_type_minor"], errors="coerce") == 1) & (igra_g["level_group"] == "pressure")
                igra_g.loc[surface_mask, "height_m_agl"] = 0.0
                igra_thermo_diag = calculate_thermo_diagnostics(igra_g)
                igra_wind_diag = calculate_wind_diagnostics(igra_g)
                igra_diag = {**igra_thermo_diag, **igra_wind_diag}
                base = float(igra_wind_diag.get("kinematic_base_height_m_agl", np.nan))
                if not _finite(base):
                    raise ValueError(f"Historical coordinate sensitivity has no valid kinematic base for {station} {nominal}")
            else:
                base = float(igra_row.kinematic_base_height_m_agl)
                igra_diag = {col: igra_row.get(col, np.nan) for col in METRICS}
                for field in ("kinematic_status", "thermo_status", "kinematic_base_height_m_agl",
                              "wind_level_count_0_6km", "max_wind_gap_0_6km_m"):
                    igra_diag[field] = igra_row.get(field, np.nan)
            surface_candidates = igra_g[pd.to_numeric(igra_g["level_type_minor"], errors="coerce") == 1]
            if surface_candidates.empty:
                surface_candidates = igra_g.sort_values("pressure_hpa", ascending=False).head(1)
            igra_surface = surface_candidates.iloc[0]
            valid = str(match.era5_valid_time_utc)
            day = valid[:10]
            pfile = args.data_root / day / "pressure_levels.grib"
            sfile = args.data_root / day / "single_levels.grib"
            if not pfile.exists() or not sfile.exists():
                raise FileNotFoundError(f"Missing ERA5 pair for {day}: {pfile} {sfile}")
            key = (str(pfile), str(sfile))
            if key not in cache:
                pds0 = stack.enter_context(xr.open_dataset(pfile, engine="cfgrib",
                    backend_kwargs={"filter_by_keys": {"typeOfLevel": "isobaricInhPa"}, "indexpath": ""}))
                sds0 = stack.enter_context(xr.open_dataset(sfile, engine="cfgrib",
                    backend_kwargs={"filter_by_keys": {"typeOfLevel": "surface"}, "indexpath": ""}))
                cache[key] = (time_indexed(pds0), time_indexed(sds0))
            pds, sds = cache[key]
            pt, st = locate_time(pds, valid), locate_time(sds, valid)
            plat, plon = coord_names(pt)
            slat, slon = coord_names(st)
            lat_values = np.asarray(pt[plat].values, dtype=float)
            lon_values = np.asarray(pt[plon].values, dtype=float)
            target_lon = float(match.station_longitude)
            if np.nanmin(lon_values) >= 0 and target_lon < 0:
                target_lon = target_lon % 360
            yi = nearest_index(lat_values, float(match.station_latitude))
            xi = nearest_index(lon_values, target_lon)
            syi = nearest_index(np.asarray(st[slat].values, dtype=float), float(match.station_latitude))
            sxi = nearest_index(np.asarray(st[slon].values, dtype=float), target_lon)
            if (yi, xi) != (syi, sxi):
                raise ValueError(f"Pressure/surface gridpoint mismatch for {station} {valid}")
            grid_lat, grid_lon = float(lat_values[yi]), float(lon_values[xi])
            if grid_lon > 180:
                grid_lon -= 360
            grid_dist = distance_km(float(match.station_latitude), float(match.station_longitude), grid_lat, grid_lon)

            pv = {k: find_var(pt, (k,)) for k in ("z", "t", "u", "v", "r")}
            sv = {k: find_var(st, (k,)) for k in ("sp", "z", "t2m", "d2m", "u10", "v10")}
            sp = scalar(sv["sp"], yi, xi, slat, slon)
            sphi = scalar(sv["z"], yi, xi, slat, slon)
            t2m = scalar(sv["t2m"], yi, xi, slat, slon)
            d2m = scalar(sv["d2m"], yi, xi, slat, slon)
            u10 = scalar(sv["u10"], yi, xi, slat, slon)
            v10 = scalar(sv["v10"], yi, xi, slat, slon)
            if any(v is None for v in (sp, sphi, t2m, d2m, u10, v10)):
                raise RuntimeError(f"Missing required ERA5 surface field at {station} {valid}")
            surface_elevation = sphi / G
            pcoord = "isobaricInhPa" if "isobaricInhPa" in pt.coords else "level"
            pressures = np.asarray(pt[pcoord].values, dtype=float)
            rows = []
            rh2m = float(mpcalc.relative_humidity_from_dewpoint(
                t2m*units.kelvin, d2m*units.kelvin).to("percent").magnitude)
            rows.append({"level_group": "pressure", "pressure_hpa": sp/100.0,
                         "temperature_c": t2m-273.15, "dewpoint_c": d2m-273.15,
                         "relative_humidity_pct": rh2m, "height_m_agl": 0.0,
                         "u_wind_ms": u10, "v_wind_ms": v10,
                         "height_source": "ERA5_surface_10m_wind_2m_thermo"})
            for k, pressure in enumerate(pressures):
                if pressure*100.0 >= sp-0.05:
                    continue
                def val(name):
                    return scalar(pv[name].isel({pcoord: k}), yi, xi, plat, plon)
                z, temp, uw, vw, rh = (val(name) for name in ("z", "t", "u", "v", "r"))
                if any(v is None for v in (z, temp, uw, vw, rh)):
                    continue
                td = float(mpcalc.dewpoint_from_relative_humidity(
                    temp*units.kelvin, np.clip(rh, 1, 100)*units.percent).to("degC").magnitude)
                rows.append({"level_group": "pressure", "pressure_hpa": float(pressure),
                             "temperature_c": temp-273.15, "dewpoint_c": td,
                             "relative_humidity_pct": rh, "height_m_agl": z/G-surface_elevation,
                             "u_wind_ms": uw, "v_wind_ms": vw,
                             "height_source": "ERA5_pressure_level_geopotential"})
            prof = pd.DataFrame(rows)
            # Keep thermodynamic pressure levels even when geopotential height
            # is absent; only the kinematic wind subset requires a height.
            prof = prof[(prof.pressure_hpa > 0) & (prof.height_m_agl.isna() | (prof.height_m_agl >= 0))].copy()
            prof = prof.sort_values("pressure_hpa", ascending=False).drop_duplicates("pressure_hpa")
            wind = prof.dropna(subset=["height_m_agl", "u_wind_ms", "v_wind_ms"]).sort_values("height_m_agl")
            z = wind.height_m_agl.to_numpy(float)
            uu = wind.u_wind_ms.to_numpy(float)
            vv = wind.v_wind_ms.to_numpy(float)
            if base < z.min() or base > z.max():
                raise ValueError(f"IGRA base height {base:.1f} m is outside ERA5 wind profile")
            base_row = pd.DataFrame([{"height_m_agl": base, "u_wind_ms": np.interp(base, z, uu),
                                      "v_wind_ms": np.interp(base, z, vv)}])
            wind = pd.concat([wind[wind.height_m_agl > base], base_row], ignore_index=True)
            wind_diag = calculate_wind_diagnostics(wind)
            thermo_diag = calculate_thermo_diagnostics(prof)
            release = str(match.igra_release_time_utc)
            reference_time = release if release else str(match.igra_nominal_time_utc)
            offset = (pd.Timestamp(valid) - pd.Timestamp(reference_time)).total_seconds()/60.0
            station_elevation = (float(history_elevation) if coordinate_basis == "historical_metadata_sensitivity_only"
                                 else float(igra_row.get("station_elevation_m_used", np.nan)))
            prefix = {"event_day_id": match.event_day_id, "station_id": station,
                      "station_name": match.station_name, "distance_to_event_mi": match.distance_to_event_mi,
                      "station_target_latitude": float(match.station_latitude),
                      "station_target_longitude": float(match.station_longitude),
                      "station_coordinate_basis": coordinate_basis,
                      "station_history_elevation_m": history_elevation if coordinate_basis == "historical_metadata_sensitivity_only" else np.nan,
                      "match_role": match.match_role, "match_note": match.match_note,
                      "igra_nominal_time_utc": match.igra_nominal_time_utc,
                      "igra_release_time_utc": release, "era5_valid_time_utc": valid,
                      "era5_minus_igra_minutes": offset,
                      "time_reference_used": "actual_release" if release else "nominal_header_time_release_missing",
                      "grid_latitude": grid_lat, "grid_longitude": grid_lon, "grid_offset_km": grid_dist,
                      "igra_station_elevation_m": station_elevation,
                      "era5_surface_elevation_m": surface_elevation,
                      "era5_minus_igra_station_elevation_m": surface_elevation-station_elevation,
                      "igra_kinematic_base_height_m_agl": base,
                      "igra_surface_pressure_hpa": float(igra_surface.get("pressure_hpa", np.nan)),
                      "igra_surface_temperature_c": float(igra_surface.get("temperature_c", np.nan)),
                      "igra_surface_dewpoint_c": float(igra_surface.get("dewpoint_c", np.nan)),
                      "igra_surface_relative_humidity_pct": float(igra_surface.get("relative_humidity_pct", np.nan)),
                      "igra_surface_u_wind_ms": float(igra_surface.get("u_wind_ms", np.nan)),
                      "igra_surface_v_wind_ms": float(igra_surface.get("v_wind_ms", np.nan)),
                      "era5_surface_pressure_hpa": sp/100.0,
                      "era5_surface_temperature_c": t2m-273.15,
                      "era5_surface_dewpoint_c": d2m-273.15,
                      "era5_surface_relative_humidity_pct": rh2m,
                      "era5_surface_u10_ms": u10, "era5_surface_v10_ms": v10,
                      "era5_profile_level_count": len(prof)}
            for field in ("surface_pressure_hpa", "surface_temperature_c", "surface_dewpoint_c",
                          "surface_relative_humidity_pct"):
                left = prefix.get("igra_" + field, np.nan)
                right = prefix.get("era5_" + field, np.nan)
                prefix["era5_minus_igra_" + field] = right-left if _finite(left) and _finite(right) else np.nan
            for field in ("u_wind_ms", "v_wind_ms"):
                left = prefix.get("igra_surface_" + field, np.nan)
                right = prefix.get("era5_surface_" + field.replace("_wind", "10"), np.nan)
                prefix["era5_minus_igra_surface_" + field] = right-left if _finite(left) and _finite(right) else np.nan
            row = dict(prefix)
            for col in METRICS:
                row[f"igra_{col}"] = igra_diag.get(col, igra_row.get(col, np.nan))
                row[f"era5_{col}"] = thermo_diag.get(col, wind_diag.get(col, np.nan))
                if _finite(row[f"igra_{col}"]) and _finite(row[f"era5_{col}"]):
                    row[f"era5_minus_igra_{col}"] = float(row[f"era5_{col}"])-float(row[f"igra_{col}"])
                else:
                    row[f"era5_minus_igra_{col}"] = np.nan
            row["igra_kinematic_status"] = igra_diag.get("kinematic_status", igra_row.get("kinematic_status", ""))
            row["era5_kinematic_status"] = wind_diag.get("kinematic_status", "")
            row["igra_thermo_status"] = igra_diag.get("thermo_status", igra_row.get("thermo_status", ""))
            row["era5_thermo_status"] = thermo_diag.get("thermo_status", "")
            row["era5_kinematic_base_height_m_agl"] = wind_diag.get("kinematic_base_height_m_agl", np.nan)
            row["igra_wind_level_count_0_6km"] = igra_diag.get("wind_level_count_0_6km", igra_row.get("wind_level_count_0_6km", np.nan))
            row["era5_wind_level_count_0_6km"] = wind_diag.get("wind_level_count_0_6km", np.nan)
            row["igra_max_wind_gap_0_6km_m"] = igra_diag.get("max_wind_gap_0_6km_m", igra_row.get("max_wind_gap_0_6km_m", np.nan))
            row["era5_max_wind_gap_0_6km_m"] = wind_diag.get("max_wind_gap_0_6km_m", np.nan)
            comparison_out.append(row)
            for i, level in prof.iterrows():
                profiles_out.append({**prefix, "level_index": int(i), **level.to_dict()})

    args.output_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(profiles_out).to_csv(args.output_dir / "era5_station_profiles.csv", index=False)
    pd.DataFrame(comparison_out).to_csv(args.output_dir / "igra_era5_station_comparison.csv", index=False)
    print(f"Matched {len(comparison_out)} station/time profiles; wrote station profiles and comparisons")


if __name__ == "__main__":
    main()
