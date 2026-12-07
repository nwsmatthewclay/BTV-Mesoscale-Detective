#!/usr/bin/env python3
"""Render a genuine ERA5 500-hPa analysis panel from GRIB fields.

No synthetic/fallback fields are generated. Missing variables, levels, or
projection dependencies stop the render with an actionable error.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np

G0 = 9.80665


def select_field(ds, variable: str, level: int):
    if variable not in ds:
        raise KeyError(f"Required GRIB variable {variable!r} not found; available={list(ds.data_vars)}")
    da = ds[variable]
    level_dim = next((d for d in da.dims if d.lower() in {"isobaricinhpa", "pressure_level", "level"}), None)
    if level_dim:
        vals = np.asarray(da[level_dim].values, dtype=float)
        matches = np.where(np.isclose(vals, level))[0]
        if not len(matches):
            raise ValueError(f"Requested {level} hPa not in coordinate {vals.tolist()}")
        da = da.isel({level_dim: int(matches[0])})
    time_dim = next((d for d in da.dims if d.lower() in {"time", "valid_time"}), None)
    if time_dim:
        if da.sizes[time_dim] != 1:
            raise ValueError(f"Expected one time slice after filtering, got {da.sizes[time_dim]}; select --valid-time")
        da = da.isel({time_dim: 0})
    return da.squeeze(drop=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("grib", help="ERA5 pressure-level GRIB")
    ap.add_argument("--valid-time", default="2012-05-29T19:00")
    ap.add_argument("--output", default="outputs/BTV004_20120529_19Z_500mb.png")
    ap.add_argument("--report-lat", type=float, default=44.69)
    ap.add_argument("--report-lon", type=float, default=-72.26)
    args = ap.parse_args()
    try:
        import xarray as xr
        import matplotlib.pyplot as plt
        import cartopy.crs as ccrs
        import cartopy.feature as cfeature
        from metpy.calc import lat_lon_grid_deltas, vorticity
        from metpy.units import units
    except ImportError as exc:
        raise SystemExit(f"Missing map dependency: {exc}. Install xarray, cfgrib, eccodes, matplotlib, cartopy, metpy.")

    path = Path(args.grib)
    if not path.exists():
        raise SystemExit(f"Input GRIB not found: {path}. Run the acquisition script first.")
    ds = xr.open_dataset(path, engine="cfgrib", backend_kwargs={"filter_by_keys": {"typeOfLevel": "isobaricInhPa"}, "indexpath": ""})
    if "time" in ds.coords:
        t = np.datetime64(args.valid_time)
        ds = ds.sel(time=t, method="nearest")
    z = select_field(ds, "z", 500).values / G0 / 10.0
    u = select_field(ds, "u", 500).values * units("m/s")
    v = select_field(ds, "v", 500).values * units("m/s")
    lat = ds["latitude"].values
    lon = ds["longitude"].values
    if lat.ndim == 1 and lon.ndim == 1:
        lon2, lat2 = np.meshgrid(lon, lat)
    else:
        lon2, lat2 = lon, lat
    dx, dy = lat_lon_grid_deltas(lon2 * units.degree, lat2 * units.degree)
    vort = vorticity(u, v, dx=dx, dy=dy).to("1/s").magnitude * 1e5

    # The recovered pilot GRIB is a BTV-area subset, not a full Northeast grid.
    # Fit the map to the actual data bounds so the plotted field fills the map.
    west, east = float(np.nanmin(lon2)), float(np.nanmax(lon2))
    south, north = float(np.nanmin(lat2)), float(np.nanmax(lat2))
    pad_lon, pad_lat = max(0.35, (east-west)*0.08), max(0.30, (north-south)*0.08)

    proj = ccrs.LambertConformal(central_longitude=-73.5, central_latitude=44.5, standard_parallels=(35, 55))
    data_crs = ccrs.PlateCarree()
    fig = plt.figure(figsize=(13, 9), dpi=160)
    ax = plt.axes(projection=proj)
    ax.set_extent([west-pad_lon, east+pad_lon, south-pad_lat, north+pad_lat], crs=data_crs)
    ax.add_feature(cfeature.LAND, facecolor="#f2f0e9", zorder=0)
    ax.add_feature(cfeature.OCEAN, facecolor="#e5eef5", zorder=0)
    ax.add_feature(cfeature.LAKES, facecolor="#d7e8f2", edgecolor="#7895a8", linewidth=.45, zorder=1)
    ax.add_feature(cfeature.COASTLINE, linewidth=.7, edgecolor="#4d5964", zorder=2)
    ax.add_feature(cfeature.BORDERS, linewidth=.65, edgecolor="#6a747c", zorder=2)
    ax.add_feature(cfeature.STATES, linewidth=.55, edgecolor="#737d86", zorder=2)
    admin1 = cfeature.NaturalEarthFeature("cultural", "admin_1_states_provinces_lines", "50m",
                                           edgecolor="#737d86", facecolor="none")
    ax.add_feature(admin1, linewidth=.45, zorder=2)
    zmin, zmax = float(np.nanmin(z)), float(np.nanmax(z))
    lo = np.floor(zmin / 3) * 3
    hi = np.ceil(zmax / 3) * 3 + 3
    levels = np.arange(lo, hi + 0.1, 3)
    cs = ax.contour(lon2, lat2, z, levels=levels, colors="#202a36", linewidths=.9, transform=data_crs, zorder=4)
    ax.clabel(cs, inline=True, fontsize=8, fmt="%d")
    vlim = max(4, int(np.ceil(np.nanpercentile(np.abs(vort), 98) / 2) * 2))
    cf = ax.contourf(lon2, lat2, vort, levels=np.arange(-vlim, vlim+0.1, 2), cmap="RdBu_r", extend="both", alpha=.72, transform=data_crs, zorder=3)
    skip = (slice(None, None, 2), slice(None, None, 2))
    ax.barbs(lon2[skip], lat2[skip], u.magnitude[skip], v.magnitude[skip], length=5.5, linewidth=.45, transform=data_crs, zorder=5)
    ax.plot(args.report_lon, args.report_lat, marker="*", markersize=15, markeredgecolor="black", markerfacecolor="#ffdf45", transform=data_crs, zorder=8)
    ax.text(args.report_lon + .18, args.report_lat + .12, "West Glover EF0", fontsize=8, weight="bold", transform=data_crs, zorder=9)
    cb = plt.colorbar(cf, ax=ax, orientation="horizontal", pad=.045, shrink=.72)
    cb.set_label("500-hPa relative vorticity (10⁻⁵ s⁻¹)")
    ax.set_title("ERA5 500-hPa Analysis | 29 May 2012 19 UTC\nGeopotential height (dam), relative vorticity, and wind barbs", fontsize=14, weight="bold", pad=14)
    fig.text(.5, .025, "Source: ECMWF ERA5 reanalysis | 0.25° grid | BTV-area pilot subset | Event marker: NWS BTV tornado survey (44.69°N, 72.26°W)", ha="center", fontsize=8, color="#444")
    out = Path(args.output); out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Wrote {out}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
