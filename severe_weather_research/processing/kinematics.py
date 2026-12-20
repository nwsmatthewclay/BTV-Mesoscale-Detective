"""Terrain-relative kinematic diagnostics for ERA5 pressure-level profiles.

Requires pressure-level geopotential and single-level surface geopotential,
surface pressure, and 10-m wind. Heights are derived from geopotential and
referenced to model terrain; below-ground pressure levels are excluded.
"""
from __future__ import annotations

import numpy as np

G = 9.80665
MS_TO_KT = 1.9438444924406
BUNKERS_DEVIATION_MS = 7.5


def _finite_profile(group):
    required = ("pressure_hpa", "u_ms", "v_ms", "geopotential_m2_s2")
    missing = [name for name in required if name not in group]
    if missing:
        raise ValueError(f"Missing kinematic profile fields: {missing}")
    p = np.asarray(group["pressure_hpa"], dtype=float)
    u = np.asarray(group["u_ms"], dtype=float)
    v = np.asarray(group["v_ms"], dtype=float)
    z = np.asarray(group["geopotential_m2_s2"], dtype=float) / G
    sp = np.asarray(group["surface_pressure_hpa"], dtype=float)
    zs = np.asarray(group["surface_geopotential_m2_s2"], dtype=float) / G
    u10 = np.asarray(group["u10_ms"], dtype=float)
    v10 = np.asarray(group["v10_ms"], dtype=float)
    sp = sp[np.isfinite(sp)]
    zs = zs[np.isfinite(zs)]
    u10 = u10[np.isfinite(u10)]
    v10 = v10[np.isfinite(v10)]
    if not (len(sp) and len(zs) and len(u10) and len(v10)):
        raise ValueError("Missing surface pressure, surface geopotential, or 10-m wind")
    surface_p, terrain_msl, su, sv = sp[0], zs[0], u10[0], v10[0]
    valid = (np.isfinite(p) & np.isfinite(u) & np.isfinite(v) & np.isfinite(z)
             & (p <= surface_p + 0.5))
    agl = z[valid] - terrain_msl
    u, v, p = u[valid], v[valid], p[valid]
    valid_height = np.isfinite(agl) & (agl >= -25.0)
    agl, u, v, p = agl[valid_height], u[valid_height], v[valid_height], p[valid_height]
    if len(agl) < 3:
        raise ValueError("Fewer than three above-ground pressure levels remain")
    order = np.argsort(agl)
    agl, u, v, p = agl[order], u[order], v[order], p[order]
    # Use the 10-m model wind as the lowest-level anchor; pressure-level winds
    # below 10 m AGL are not used in layer integrations.
    keep = agl >= 10.0
    agl, u, v, p = agl[keep], u[keep], v[keep], p[keep]
    agl = np.concatenate(([10.0], agl))
    u = np.concatenate(([su], u))
    v = np.concatenate(([sv], v))
    p = np.concatenate(([surface_p], p))
    unique = np.concatenate(([True], np.diff(agl) > 0.1))
    return agl[unique], u[unique], v[unique], p[unique], terrain_msl, surface_p


def _wind_at(height, agl, u, v):
    if height < agl[0] or height > agl[-1]:
        raise ValueError(f"Profile does not cover {height:.0f} m AGL")
    return (float(np.interp(height, agl, u)),
            float(np.interp(height, agl, v)))


def _layer_samples(top_m, agl, u, v):
    if agl[-1] < top_m:
        raise ValueError(f"Profile top {agl[-1]:.0f} m is below {top_m:.0f} m")
    interior = (agl > agl[0]) & (agl < top_m)
    heights = np.concatenate(([agl[0]], agl[interior], [float(top_m)]))
    return heights, np.interp(heights, agl, u), np.interp(heights, agl, v)


def _srh(top_m, storm_u, storm_v, agl, u, v):
    h, uu, vv = _layer_samples(top_m, agl, u, v)
    ur, vr = uu - storm_u, vv - storm_v
    # Match MetPy storm_relative_helicity sign convention:
    # u_next_rel * v_prev_rel - u_prev_rel * v_next_rel.
    contributions = (0.5 * (vr[1:] + vr[:-1]) * np.diff(uu)
                     - 0.5 * (ur[1:] + ur[:-1]) * np.diff(vv))
    positive = float(np.sum(contributions[contributions > 0]))
    negative = float(np.sum(contributions[contributions < 0]))
    return positive, negative, positive + negative


def calculate_kinematics(group):
    """Return terrain-relative shear, Bunkers motion, and SRH (SI units + kt)."""
    agl, u, v, pressure, terrain_msl, surface_p = _finite_profile(group)
    out = {
        "kinematic_terrain_height_m_msl": float(terrain_msl),
        "kinematic_surface_pressure_hpa": float(surface_p),
        "kinematic_profile_top_agl_m": float(agl[-1]),
    }
    for depth_km in (1, 3, 6):
        depth = depth_km * 1000.0
        u0, v0 = _wind_at(agl[0], agl, u, v)
        ut, vt = _wind_at(depth, agl, u, v)
        du, dv = ut - u0, vt - v0
        out[f"shear_0_{depth_km}km_u_ms"] = du
        out[f"shear_0_{depth_km}km_v_ms"] = dv
        out[f"shear_0_{depth_km}km_kt"] = float(np.hypot(du, dv) * MS_TO_KT)

    # Bunkers right mover: 0-6-km mean wind plus 7.5 m/s rightward
    # deviation perpendicular to the 0-6-km bulk-shear vector.
    h, uu, vv = _layer_samples(6000.0, agl, u, v)
    depth = h[-1] - h[0]
    mean_u = float(np.trapezoid(uu, h) / depth)
    mean_v = float(np.trapezoid(vv, h) / depth)
    shear_u = uu[-1] - uu[0]
    shear_v = vv[-1] - vv[0]
    shear_mag = float(np.hypot(shear_u, shear_v))
    if shear_mag < 1e-6:
        raise ValueError("Cannot calculate Bunkers motion with near-zero 0-6-km shear")
    right_u = mean_u + BUNKERS_DEVIATION_MS * shear_v / shear_mag
    right_v = mean_v - BUNKERS_DEVIATION_MS * shear_u / shear_mag
    left_u = mean_u - BUNKERS_DEVIATION_MS * shear_v / shear_mag
    left_v = mean_v + BUNKERS_DEVIATION_MS * shear_u / shear_mag
    out.update({
        "mean_wind_0_6km_u_ms": mean_u, "mean_wind_0_6km_v_ms": mean_v,
        "bunkers_right_u_ms": right_u, "bunkers_right_v_ms": right_v,
        "bunkers_right_speed_kt": float(np.hypot(right_u, right_v) * MS_TO_KT),
        "bunkers_right_direction_deg": float((270 - np.degrees(np.arctan2(right_v, right_u))) % 360),
        "bunkers_left_u_ms": left_u, "bunkers_left_v_ms": left_v,
        "bunkers_left_speed_kt": float(np.hypot(left_u, left_v) * MS_TO_KT),
        "bunkers_left_direction_deg": float((270 - np.degrees(np.arctan2(left_v, left_u))) % 360),
    })
    for depth_km in (1, 3):
        top = depth_km * 1000.0
        for mover, storm_u, storm_v in (("right", right_u, right_v), ("left", left_u, left_v)):
            positive, negative, total = _srh(top, storm_u, storm_v, agl, u, v)
            out[f"srh_{depth_km}km_{mover}_positive_m2s2"] = positive
            out[f"srh_{depth_km}km_{mover}_negative_m2s2"] = negative
            out[f"srh_{depth_km}km_{mover}_m2s2"] = total
    return out
