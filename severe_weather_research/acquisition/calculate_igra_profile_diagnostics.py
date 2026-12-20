#!/usr/bin/env python3
"""Calculate independent thermodynamic and kinematic diagnostics from IGRA profiles."""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

try:
    import metpy.calc as mpcalc
    from metpy.units import units
except ImportError:
    mpcalc = None
    units = None

GAP_LIMIT_M = 1500.0


def _integral(values, coordinates):
    values = np.asarray(values, dtype=float)
    coordinates = np.asarray(coordinates, dtype=float)
    return float(np.sum((values[:-1] + values[1:]) * 0.5 * np.diff(coordinates)))


def _interp(z, values, target):
    z = np.asarray(z, dtype=float)
    values = np.asarray(values, dtype=float)
    ok = np.isfinite(z) & np.isfinite(values)
    z, values = z[ok], values[ok]
    if len(z) < 2 or target < z.min() or target > z.max():
        return np.nan
    order = np.argsort(z)
    return float(np.interp(target, z[order], values[order]))


def _layer_points(z, u, v, depth, base=0.0):
    inside = z[(z > base) & (z < depth)]
    heights = np.unique(np.concatenate(([float(base)], inside, [float(depth)])))
    return heights, np.interp(heights, z, u), np.interp(heights, z, v)


def _srh(z, u, v, storm_u, storm_v, depth, base=0.0):
    h, uu, vv = _layer_points(z, u, v, depth, base=base)
    du = np.diff(uu)
    dv = np.diff(vv)
    umid = (uu[:-1] + uu[1:]) / 2.0
    vmid = (vv[:-1] + vv[1:]) / 2.0
    contributions = (vmid - storm_v) * du - (umid - storm_u) * dv
    positive = float(contributions[contributions > 0].sum())
    negative = float(contributions[contributions < 0].sum())
    return positive, negative, positive + negative


def calculate_wind_diagnostics(levels: pd.DataFrame) -> dict:
    out = {}
    d = levels.copy()
    for c in ("height_m_agl", "u_wind_ms", "v_wind_ms"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d = d[np.isfinite(d.height_m_agl) & np.isfinite(d.u_wind_ms) & np.isfinite(d.v_wind_ms)]
    d = d[(d.height_m_agl >= 0) & (d.height_m_agl <= 12000)]
    if d.empty:
        return {"kinematic_status": "review", "kinematic_reason": "no_height_wind_levels"}
    # Average duplicate-height reports, preserving an explicitly identified surface level.
    d = d.groupby("height_m_agl", as_index=False)[["u_wind_ms", "v_wind_ms"]].mean().sort_values("height_m_agl")
    z = d.height_m_agl.to_numpy(float)
    u = d.u_wind_ms.to_numpy(float)
    v = d.v_wind_ms.to_numpy(float)
    z6 = z[(z >= 0) & (z <= 6000)]
    gaps = np.diff(z6)
    base = float(z.min())
    out.update({
        "wind_level_count_total": int(len(z)),
        "wind_level_count_0_6km": int(len(z6)),
        "lowest_wind_height_m_agl": base,
        "kinematic_base_height_m_agl": base,
        "highest_wind_height_m_agl": float(z.max()),
        "max_wind_gap_0_6km_m": float(gaps.max()) if len(gaps) else np.nan,
    })
    if base > 250 or z.max() < 6000 or len(z6) < 8 or (len(gaps) and gaps.max() > GAP_LIMIT_M):
        out.update({"kinematic_status": "review", "kinematic_reason": "insufficient_or_discontinuous_0_6km_wind_profile"})
        return out
    # Radiosondes rarely report an actual 10-m wind. Do not extrapolate to 0 m;
    # define low-level layers from the lowest observed wind height instead.
    for top, label in ((1000, "01"), (3000, "03"), (6000, "06")):
        if base >= top:
            out[f"shear{label}_base_to_top_ms"] = np.nan
            out[f"shear{label}_base_to_top_kt"] = np.nan
            continue
        du = _interp(z, u, top) - u[0]
        dv = _interp(z, v, top) - v[0]
        magnitude = float(np.hypot(du, dv))
        out[f"shear{label}_base_to_top_ms"] = magnitude
        out[f"shear{label}_base_to_top_kt"] = magnitude * 1.9438444924406
    # Bunkers storm motion: layer means begin at the lowest observed wind.
    zg = np.unique(np.concatenate((np.arange(base, 6000.0, 100.0), [6000.0])))
    ug = np.interp(zg, z, u)
    vg = np.interp(zg, z, v)
    mean_u = _integral(ug, zg) / (6000.0-base)
    mean_v = _integral(vg, zg) / (6000.0-base)
    low_top = min(base + 500.0, 6000.0)
    low_grid = np.unique(np.concatenate(([base], np.arange(base+100, low_top, 100), [low_top])))
    low_u = _integral(np.interp(low_grid, z, u), low_grid) / (low_top-base)
    low_v = _integral(np.interp(low_grid, z, v), low_grid) / (low_top-base)
    upper_grid = np.unique(np.concatenate(([5500.0], np.arange(5600.0, 6000.0, 100), [6000.0])))
    upper_u = _integral(np.interp(upper_grid, z, u), upper_grid) / 500.0
    upper_v = _integral(np.interp(upper_grid, z, v), upper_grid) / 500.0
    shear_u, shear_v = upper_u-low_u, upper_v-low_v
    shear_mag = float(np.hypot(shear_u, shear_v))
    if shear_mag < 1e-6:
        out.update({"kinematic_status": "review", "kinematic_reason": "undefined_bunkers_shear_vector"})
        return out
    dev_u = 7.5 * shear_v / shear_mag
    dev_v = -7.5 * shear_u / shear_mag
    rm_u, rm_v = mean_u+dev_u, mean_v+dev_v
    lm_u, lm_v = mean_u-dev_u, mean_v-dev_v
    out.update({"bunkers_rm_u_ms": rm_u, "bunkers_rm_v_ms": rm_v,
                "bunkers_lm_u_ms": lm_u, "bunkers_lm_v_ms": lm_v,
                "bunkers_rm_speed_ms": float(np.hypot(rm_u, rm_v)),
                "bunkers_lm_speed_ms": float(np.hypot(lm_u, lm_v))})
    for top, label in ((1000, "01"), (3000, "03")):
        if base >= top:
            out.update({f"srh{label}_positive": np.nan, f"srh{label}_negative": np.nan, f"srh{label}_total": np.nan})
        else:
            pos, neg, total = _srh(z, u, v, rm_u, rm_v, top, base=base)
            out[f"srh{label}_positive"] = pos
            out[f"srh{label}_negative"] = neg
            out[f"srh{label}_total"] = total
    out["kinematic_status"] = "pass"
    out["kinematic_reason"] = ""
    out["kinematic_layer_reference"] = "lowest_observed_wind_to_fixed_AGL_top"
    return out


def _floor_cape(raw_value: float):
    raw = float(raw_value)
    return max(0.0, raw), raw, bool(raw < 0.0)


def _cape_fields(prefix: str, cape_value) -> dict:
    floored, raw, applied = _floor_cape(cape_value.to("J/kg").magnitude)
    return {f"{prefix}cape_raw_jkg": raw,
            f"{prefix}cape_jkg": floored,
            f"{prefix}cape_floor_applied": applied}


def calculate_thermo_diagnostics(levels: pd.DataFrame) -> dict:
    if mpcalc is None:
        return {"thermo_status": "not_run_metpy_missing"}
    d = levels[levels.level_group == "pressure"].copy()
    for c in ("pressure_hpa", "temperature_c", "dewpoint_c", "relative_humidity_pct"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    # Use dewpoint depression where available; derive Td from RH only if needed.
    missing_td = d.dewpoint_c.isna() & d.temperature_c.notna() & d.relative_humidity_pct.notna()
    if missing_td.any():
        t = d.loc[missing_td, "temperature_c"].to_numpy() * units.degC
        rh = np.clip(d.loc[missing_td, "relative_humidity_pct"].to_numpy(), 1, 100) * units.percent
        d.loc[missing_td, "dewpoint_c"] = mpcalc.dewpoint_from_relative_humidity(t, rh).to("degC").magnitude
    d = d.dropna(subset=["pressure_hpa", "temperature_c", "dewpoint_c"])
    d = d[(d.pressure_hpa > 0) & (d.temperature_c >= -100) & (d.temperature_c <= 60)]
    d = d.sort_values("pressure_hpa", ascending=False).drop_duplicates("pressure_hpa")
    if len(d) < 12:
        return {"thermo_status": "review", "thermo_reason": f"only_{len(d)}_complete_pressure_levels"}
    p = d.pressure_hpa.to_numpy(float) * units.hPa
    t = d.temperature_c.to_numpy(float) * units.degC
    td = d.dewpoint_c.to_numpy(float) * units.degC
    out = {"thermo_pressure_level_count": int(len(d)),
           "thermo_surface_pressure_hpa": float(p[0].magnitude),
           "thermo_profile_top_pressure_hpa": float(p[-1].magnitude)}
    try:
        sbprof = mpcalc.parcel_profile(p, t[0], td[0])
        cape, cin = mpcalc.cape_cin(p, t, td, sbprof)
        lclp, lclt = mpcalc.lcl(p[0], t[0], td[0])
        out.update(_cape_fields("sb", cape))
        out.update({"sbcin_jkg": float(cin.to("J/kg").magnitude),
                    "surface_lcl_hpa": float(lclp.to("hPa").magnitude),
                    "surface_lcl_temp_c": float(lclt.to("degC").magnitude)})
    except Exception as exc:
        out.update({"sbcape_raw_jkg": np.nan, "sbcape_jkg": np.nan, "sbcape_floor_applied": False,
                    "sbcin_jkg": np.nan, "surface_lcl_hpa": np.nan,
                    "surface_lcl_temp_c": np.nan, "thermo_sb_error": str(exc)[:180]})
    try:
        mlp, mlt, mld = mpcalc.mixed_parcel(p, t, td, depth=100 * units.hPa)
        mlprof = mpcalc.parcel_profile(p, mlt, mld)
        mlcape, mlcin = mpcalc.cape_cin(p, t, td, mlprof)
        out.update(_cape_fields("ml", mlcape))
        out.update({"mlcin_jkg": float(mlcin.to("J/kg").magnitude)})
    except Exception as exc:
        out.update({"mlcape_raw_jkg": np.nan, "mlcape_jkg": np.nan, "mlcape_floor_applied": False,
                    "mlcin_jkg": np.nan, "thermo_ml_error": str(exc)[:180]})
    try:
        mup, mut, mud, _ = mpcalc.most_unstable_parcel(p, t, td, depth=300 * units.hPa)
        mu_index = int(np.nanargmin(np.abs(p.magnitude - mup.to("hPa").magnitude)))
        mu_p, mu_t, mu_td = p[mu_index:], t[mu_index:], td[mu_index:]
        muprofile = mpcalc.parcel_profile(mu_p, mut, mud)
        mucape, mucin = mpcalc.cape_cin(mu_p, mu_t, mu_td, muprofile)
        out.update(_cape_fields("mu", mucape))
        out.update({"mucin_jkg": float(mucin.to("J/kg").magnitude),
                    "mu_parcel_pressure_hpa": float(mup.to("hPa").magnitude)})
    except Exception as exc:
        out.update({"mucape_raw_jkg": np.nan, "mucape_jkg": np.nan, "mucape_floor_applied": False,
                    "mucin_jkg": np.nan, "mu_parcel_pressure_hpa": np.nan,
                    "thermo_mu_error": str(exc)[:180]})
    try:
        out["pwat_mm"] = float(mpcalc.precipitable_water(p, td).to("mm").magnitude)
    except Exception as exc:
        out.update({"pwat_mm": np.nan, "thermo_pwat_error": str(exc)[:180]})
    try:
        dcape, down_pressure, down_parcel_trace = mpcalc.downdraft_cape(p, t, td)
        dcape_raw = float(dcape.to("J/kg").magnitude)
        out.update({"dcape_raw_jkg": dcape_raw, "dcape_jkg": max(0.0, dcape_raw),
                    "dcape_floor_applied": bool(dcape_raw < 0.0),
                    "dcape_min_temp_c": float(np.nanmin(down_parcel_trace.to("degC").magnitude))})
    except Exception as exc:
        out.update({"dcape_raw_jkg": np.nan, "dcape_jkg": np.nan,
                    "dcape_floor_applied": False, "dcape_min_temp_c": np.nan,
                    "thermo_dcape_error": str(exc)[:180]})
    # Pressure-layer lapse rate uses only levels with reported geopotential height.
    zrows = d.dropna(subset=["height_m_agl", "temperature_c"]).sort_values("pressure_hpa", ascending=False)
    if len(zrows) >= 2:
        z700 = _interp(zrows.pressure_hpa.to_numpy(float), zrows.height_m_agl.to_numpy(float), 700.0)
        z500 = _interp(zrows.pressure_hpa.to_numpy(float), zrows.height_m_agl.to_numpy(float), 500.0)
        t700 = _interp(d.pressure_hpa.to_numpy(float), d.temperature_c.to_numpy(float), 700.0)
        t500 = _interp(d.pressure_hpa.to_numpy(float), d.temperature_c.to_numpy(float), 500.0)
        out["lr700_500_c_km"] = (t700-t500)/((z500-z700)/1000.0) if np.isfinite(z700+z500+t700+t500) and z500>z700 else np.nan
    else:
        out["lr700_500_c_km"] = np.nan
    out["thermo_status"] = "pass" if np.isfinite(out.get("sbcape_jkg", np.nan)) and np.isfinite(out.get("pwat_mm", np.nan)) else "review"
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--levels", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    df = pd.read_csv(args.levels)
    keys = ["station_id", "observation_time_utc"]
    rows = []
    for key, group in df.groupby(keys, dropna=False):
        first = group.iloc[0]
        row = {"station_id": key[0], "observation_time_utc": key[1],
               "release_time_utc": first.get("release_time_utc", ""),
               "latitude": first.get("latitude"), "longitude": first.get("longitude"),
               "station_elevation_m_used": first.get("station_elevation_m_used")}
        row.update(calculate_wind_diagnostics(group))
        row.update(calculate_thermo_diagnostics(group))
        rows.append(row)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(args.output, index=False)
    print(f"Calculated diagnostics for {len(rows)} soundings -> {args.output}")


if __name__ == "__main__":
    main()
