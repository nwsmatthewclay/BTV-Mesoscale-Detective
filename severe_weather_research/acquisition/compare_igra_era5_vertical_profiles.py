#!/usr/bin/env python3
"""Compare observed IGRA and ERA5 vertical profiles at matched station launches.

Thermodynamic variables are paired on ERA5 pressure levels using log-pressure
interpolation of IGRA observations. Wind components are also paired at fixed
AGL heights using both pressure and height-only IGRA wind reports. Interpolation
is bounded by observed coverage and a maximum vertical gap.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

PRESSURE_VARIABLES = (
    "temperature_c", "dewpoint_c", "relative_humidity_pct",
    "u_wind_ms", "v_wind_ms", "height_m_agl",
)
WIND_VARIABLES = ("u_wind_ms", "v_wind_ms")
WIND_HEIGHTS_M = (250, 500, 1000, 1500, 3000, 5000, 6000)
MAX_WIND_INTERPOLATION_GAP_M = 1500.0


def _finite(value):
    try:
        return bool(np.isfinite(float(value)))
    except (TypeError, ValueError):
        return False


def pressure_layer(pressure_hpa: float) -> str:
    p = float(pressure_hpa)
    if p >= 850:
        return "surface-850_hPa"
    if p >= 500:
        return "850-500_hPa"
    if p >= 300:
        return "500-300_hPa"
    return "300-100_hPa"


def interpolate_log_pressure(levels: pd.DataFrame, value_column: str, target_hpa: float) -> float:
    """Interpolate a variable in log-pressure space; never extrapolate."""
    d = levels[["pressure_hpa", value_column]].copy()
    d["pressure_hpa"] = pd.to_numeric(d["pressure_hpa"], errors="coerce")
    d[value_column] = pd.to_numeric(d[value_column], errors="coerce")
    d = d[np.isfinite(d["pressure_hpa"]) & np.isfinite(d[value_column]) & (d["pressure_hpa"] > 0)]
    if d.empty:
        return np.nan
    d = d.groupby("pressure_hpa", as_index=False)[value_column].mean().sort_values("pressure_hpa")
    p = d["pressure_hpa"].to_numpy(float)
    v = d[value_column].to_numpy(float)
    target = float(target_hpa)
    if len(p) < 2 or target < p.min() or target > p.max():
        return np.nan
    return float(np.interp(np.log(target), np.log(p), v))


def interpolate_height(levels: pd.DataFrame, value_column: str, target_m: float,
                       max_gap_m: float = MAX_WIND_INTERPOLATION_GAP_M) -> float:
    """Interpolate by AGL height only when bracketed and the local gap is acceptable."""
    d = levels[["height_m_agl", value_column]].copy()
    d["height_m_agl"] = pd.to_numeric(d["height_m_agl"], errors="coerce")
    d[value_column] = pd.to_numeric(d[value_column], errors="coerce")
    d = d[np.isfinite(d["height_m_agl"]) & np.isfinite(d[value_column])]
    if d.empty:
        return np.nan
    d = d.groupby("height_m_agl", as_index=False)[value_column].mean().sort_values("height_m_agl")
    z = d["height_m_agl"].to_numpy(float)
    v = d[value_column].to_numpy(float)
    target = float(target_m)
    if target < z.min() or target > z.max():
        return np.nan
    upper = int(np.searchsorted(z, target, side="left"))
    if upper < len(z) and np.isclose(z[upper], target, atol=1e-6):
        return float(v[upper])
    if upper == 0 or upper >= len(z):
        return np.nan
    lower = upper - 1
    gap = z[upper] - z[lower]
    if gap <= 0 or gap > max_gap_m:
        return np.nan
    fraction = (target - z[lower]) / gap
    return float(v[lower] + fraction * (v[upper] - v[lower]))


def apply_station_elevation(levels: pd.DataFrame, manifest_row: pd.Series) -> pd.DataFrame:
    """Re-reference IGRA heights only for explicitly marked history sensitivities."""
    out = levels.copy()
    if str(manifest_row.get("station_coordinate_basis", "")) == "historical_metadata_sensitivity_only":
        elevation = float(manifest_row["station_history_elevation_m"])
        out["height_m_agl"] = pd.to_numeric(out["height_m_msl"], errors="coerce") - elevation
        surface = ((pd.to_numeric(out["level_type_minor"], errors="coerce") == 1) &
                   (out["level_group"] == "pressure"))
        out.loc[surface, "height_m_agl"] = 0.0
    return out


def summarize_differences(frame: pd.DataFrame, group_columns: list[str],
                          difference_columns: dict[str, str]) -> pd.DataFrame:
    rows = []
    if frame.empty:
        return pd.DataFrame()
    grouped = frame.groupby(group_columns, dropna=False) if group_columns else [((), frame)]
    for keys, group in grouped:
        if not isinstance(keys, tuple):
            keys = (keys,)
        base = dict(zip(group_columns, keys))
        for metric, column in difference_columns.items():
            values = pd.to_numeric(group[column], errors="coerce").dropna().to_numpy(float)
            if not len(values):
                continue
            rows.append({
                **base, "metric": metric, "n_level_pairs": int(len(values)),
                "bias_era5_minus_igra": float(values.mean()),
                "mae": float(np.mean(np.abs(values))),
                "rmse": float(np.sqrt(np.mean(values**2))),
                "median_absolute_error": float(np.median(np.abs(values))),
            })
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--igra-levels", type=Path, required=True)
    ap.add_argument("--era5-profiles", type=Path, required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    args = ap.parse_args()

    manifest = pd.read_csv(args.manifest, keep_default_na=False)
    igra_all = pd.read_csv(args.igra_levels)
    era5_all = pd.read_csv(args.era5_profiles)
    pressure_pairs, wind_pairs, match_counts = [], [], []

    for _, match in manifest.iterrows():
        station = str(match["station_id"])
        nominal = pd.Timestamp(str(match["igra_nominal_time_utc"]).replace("Z", "+00:00")).isoformat()
        igra = igra_all[(igra_all.station_id == station) &
                        (igra_all.observation_time_utc == nominal)].copy()
        if igra.empty:
            raise RuntimeError(f"No IGRA profile for {station} {nominal}")
        igra = apply_station_elevation(igra, match)
        era5 = era5_all[(era5_all.event_day_id == match["event_day_id"]) &
                        (era5_all.station_id == station) &
                        (era5_all.match_role == match["match_role"]) &
                        (era5_all.era5_valid_time_utc == match["era5_valid_time_utc"])].copy()
        if era5.empty:
            raise RuntimeError(f"No ERA5 profile for {station} {match['era5_valid_time_utc']} ({match['match_role']})")
        metadata = {
            "event_day_id": match["event_day_id"], "station_id": station,
            "station_name": match["station_name"], "match_role": match["match_role"],
            "station_coordinate_basis": match.get("station_coordinate_basis", "current_igra_inventory"),
            "station_target_latitude": float(match["station_latitude"]),
            "station_target_longitude": float(match["station_longitude"]),
            "igra_nominal_time_utc": match["igra_nominal_time_utc"],
            "igra_release_time_utc": match.get("igra_release_time_utc", ""),
            "era5_valid_time_utc": match["era5_valid_time_utc"],
        }

        igra_pressure = igra[igra.level_group == "pressure"].copy()
        era5_pressure = era5[era5.level_group == "pressure"].copy()
        for _, e in era5_pressure.iterrows():
            target_p = float(e["pressure_hpa"])
            row = {**metadata, "pressure_hpa": target_p,
                   "pressure_layer": pressure_layer(target_p)}
            for variable in PRESSURE_VARIABLES:
                observed = interpolate_log_pressure(igra_pressure, variable, target_p)
                reanalysis = float(e[variable]) if _finite(e[variable]) else np.nan
                row[f"igra_{variable}"] = observed
                row[f"era5_{variable}"] = reanalysis
                row[f"era5_minus_igra_{variable}"] = (
                    reanalysis - observed if _finite(reanalysis) and _finite(observed) else np.nan)
            pressure_pairs.append(row)

        igra_wind = igra.dropna(subset=["height_m_agl", "u_wind_ms", "v_wind_ms"]).copy()
        era5_wind = era5.dropna(subset=["height_m_agl", "u_wind_ms", "v_wind_ms"]).copy()
        for height in WIND_HEIGHTS_M:
            row = {**metadata, "height_m_agl": float(height),
                   "max_igra_interpolation_gap_m": MAX_WIND_INTERPOLATION_GAP_M}
            for variable in WIND_VARIABLES:
                observed = interpolate_height(igra_wind, variable, height)
                reanalysis = interpolate_height(era5_wind, variable, height)
                row[f"igra_{variable}"] = observed
                row[f"era5_{variable}"] = reanalysis
                row[f"era5_minus_igra_{variable}"] = (
                    reanalysis - observed if _finite(reanalysis) and _finite(observed) else np.nan)
            wind_pairs.append(row)
        match_counts.append({
            **metadata,
            "igra_pressure_levels": int(len(igra_pressure)),
            "era5_pressure_levels": int(len(era5_pressure)),
            "pressure_level_pairs": int(len(era5_pressure)),
            "pressure_temperature_pairs": int(sum(_finite(r["era5_minus_igra_temperature_c"])
                                                   for r in pressure_pairs if r["event_day_id"] == match["event_day_id"]
                                                   and r["station_id"] == station and r["match_role"] == match["match_role"])),
            "igra_wind_levels": int(len(igra_wind)),
            "era5_wind_levels": int(len(era5_wind)),
        })

    pressure_df = pd.DataFrame(pressure_pairs)
    wind_df = pd.DataFrame(wind_pairs)
    counts_df = pd.DataFrame(match_counts)
    pressure_metrics = {v: f"era5_minus_igra_{v}" for v in PRESSURE_VARIABLES}
    wind_metrics = {v: f"era5_minus_igra_{v}" for v in WIND_VARIABLES}
    pressure_summary = summarize_differences(
        pressure_df, ["match_role", "pressure_layer"], pressure_metrics)
    wind_summary = summarize_differences(
        wind_df, ["match_role", "height_m_agl"], wind_metrics)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    pressure_df.to_csv(args.output_dir / "igra_era5_pressure_level_pairs.csv", index=False)
    wind_df.to_csv(args.output_dir / "igra_era5_wind_height_pairs.csv", index=False)
    counts_df.to_csv(args.output_dir / "igra_era5_profile_match_counts.csv", index=False)
    pressure_summary.to_csv(args.output_dir / "igra_era5_pressure_level_summary.csv", index=False)
    wind_summary.to_csv(args.output_dir / "igra_era5_wind_height_summary.csv", index=False)
    print(f"Pressure-level pairs: {len(pressure_df)}; fixed-height wind pairs: {len(wind_df)}")
    print(f"Matches: {len(counts_df)}; wrote profile-level pair and summary CSVs")


if __name__ == "__main__":
    main()
