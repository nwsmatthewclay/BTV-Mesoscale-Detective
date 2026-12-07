#!/usr/bin/env python3
"""Render a four-level ERA5 synoptic snapshot for a BTV tornado case."""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np

LEVELS = (200, 500, 850, 925)
G = 9.80665


def main():
    p = argparse.ArgumentParser()
    p.add_argument("grib")
    p.add_argument("--valid-time", required=True, help="ISO UTC time, e.g. 2004-06-09T18:00")
    p.add_argument("--case-id", required=True)
    p.add_argument("--output", required=True)
    args = p.parse_args()

    try:
        import xarray as xr
        import matplotlib.pyplot as plt
        import cartopy.crs as ccrs
        import cartopy.feature as cfeature
        from metpy.calc import (
            lat_lon_grid_deltas, vorticity, divergence, advection,
            dewpoint_from_relative_humidity, specific_humidity_from_dewpoint,
        )
        from metpy.units import units
    except ImportError as exc:
        raise SystemExit(f"Missing dependency: {exc}")

    ds = xr.open_dataset(
        args.grib, engine="cfgrib",
        backend_kwargs={"filter_by_keys": {"typeOfLevel": "isobaricInhPa"}, "indexpath": ""},
    )
    # ERA5 GRIB commonly exposes time plus step/valid_time. Select the nearest
    # requested valid time explicitly, then verify the resulting timestamp.
    target = np.datetime64(args.valid_time)
    if "valid_time" in ds.coords:
        vt = ds["valid_time"]
        if vt.ndim:
            # valid_time may be indexed by time alone or by a combination of
            # time/step dimensions. Find the closest timestamp over the full
            # coordinate array, then select every dimension used by it.
            values = vt.values.astype("datetime64[ns]")
            if np.isnat(values).all():
                raise ValueError("valid_time contains no usable timestamps")
            delta = np.abs(values - target).astype("timedelta64[ns]").astype("int64")
            delta = np.where(np.isnat(values), np.iinfo(np.int64).max, delta)
            flat_index = int(np.argmin(delta))
            if delta.reshape(-1)[flat_index] == np.iinfo(np.int64).max:
                raise ValueError("valid_time contains no usable timestamps")
            selected = np.unravel_index(flat_index, delta.shape)
            for dim, index in zip(vt.dims, selected):
                ds = ds.isel({dim: int(index)})
            chosen = np.asarray(ds["valid_time"].values).astype("datetime64[ns]").reshape(-1)[0]
            offset_minutes = abs((chosen - target) / np.timedelta64(1, "m"))
            if offset_minutes > 90:
                raise ValueError(
                    f"Nearest valid_time {chosen} is {offset_minutes:.0f} minutes "
                    f"from requested {target}"
                )
    elif "time" in ds.coords:
        ds = ds.sel(time=target, method="nearest")
    else:
        raise ValueError("No time/valid_time coordinate in GRIB")

    lat = ds["latitude"].values
    lon = ds["longitude"].values
    if lat.ndim == 1 and lon.ndim == 1:
        lon2, lat2 = np.meshgrid(lon, lat)
    else:
        lon2, lat2 = lon, lat
    dx, dy = lat_lon_grid_deltas(lon2 * units.degree, lat2 * units.degree)

    def field(name, level):
        if name not in ds:
            raise KeyError(f"Missing required field {name}; found {list(ds.data_vars)}")
        da = ds[name]
        levdim = next((d for d in da.dims if d.lower() in {"isobaricinhpa", "pressure_level", "level"}), None)
        if levdim:
            vals = np.asarray(da[levdim].values, dtype=float)
            idx = np.where(np.isclose(vals, level))[0]
            if not len(idx):
                raise ValueError(f"{level} hPa missing; available levels={vals.tolist()}")
            da = da.isel({levdim: int(idx[0])})
        for d in list(da.dims):
            if d.lower() in {"time", "step", "valid_time"} and da.sizes[d] > 1:
                da = da.isel({d: 0})
        return np.asarray(da.squeeze(drop=True).values)

    proj = ccrs.LambertConformal(central_longitude=-73.5, central_latitude=44.5,
                                 standard_parallels=(35, 55))
    data_crs = ccrs.PlateCarree()
    west, east = float(np.nanmin(lon2)), float(np.nanmax(lon2))
    south, north = float(np.nanmin(lat2)), float(np.nanmax(lat2))
    pad_lon = max(0.35, (east-west)*0.08)
    pad_lat = max(0.30, (north-south)*0.08)

    fig, axes = plt.subplots(2, 2, figsize=(16, 12), subplot_kw={"projection": proj}, dpi=160)
    panels = []
    for ax, level in zip(axes.flat, LEVELS):
        t = field("t", level) * units.kelvin
        u = field("u", level) * units("m/s")
        v = field("v", level) * units("m/s")
        z = field("z", level) / G / 10.0
        temp_c = t.to("degC").magnitude
        vort = vorticity(u, v, dx=dx, dy=dy).to("1/s").magnitude * 1e5
        wspd = np.hypot(u.magnitude, v.magnitude)

        ax.set_extent([west-pad_lon, east+pad_lon, south-pad_lat, north+pad_lat], crs=data_crs)
        ax.add_feature(cfeature.LAND, facecolor="#f4f1e9", zorder=0)
        ax.add_feature(cfeature.OCEAN, facecolor="#e6eff6", zorder=0)
        ax.add_feature(cfeature.LAKES, facecolor="#d8e8f2", edgecolor="#7895a8", linewidth=.45, zorder=1)
        ax.add_feature(cfeature.COASTLINE, linewidth=.65, edgecolor="#59636b", zorder=2)
        ax.add_feature(cfeature.BORDERS, linewidth=.55, edgecolor="#68737b", zorder=2)
        ax.add_feature(cfeature.STATES, linewidth=.5, edgecolor="#737d86", zorder=2)

        # Temperature is shown at every level; height contours and wind barbs
        # provide the synoptic structure. Vorticity is a consistent fill field.
        vlim = max(4, int(np.ceil(np.nanpercentile(np.abs(vort), 98) / 2) * 2))
        cf = ax.contourf(lon2, lat2, vort, levels=np.arange(-vlim, vlim+0.1, 2),
                         cmap="RdBu_r", extend="both", alpha=.68, transform=data_crs, zorder=3)
        zstep = 3 if level == 500 else 6
        zlev = np.arange(np.floor(np.nanmin(z)/zstep)*zstep,
                         np.ceil(np.nanmax(z)/zstep)*zstep + zstep, zstep)
        cs = ax.contour(lon2, lat2, z, levels=zlev, colors="#202a36",
                        linewidths=.85, transform=data_crs, zorder=4)
        ax.clabel(cs, inline=True, fontsize=7, fmt="%d")
        tstep = 2 if level >= 500 else 3
        tlev = np.arange(np.floor(np.nanmin(temp_c)/tstep)*tstep,
                         np.ceil(np.nanmax(temp_c)/tstep)*tstep + tstep, tstep)
        tc = ax.contour(lon2, lat2, temp_c, levels=tlev, colors="#a33b22",
                        linewidths=.7, linestyles="dashed", transform=data_crs, zorder=4)
        ax.clabel(tc, inline=True, fontsize=6, fmt="%d°C")
        skip = (slice(None, None, 2), slice(None, None, 2))
        ax.barbs(lon2[skip], lat2[skip], u.magnitude[skip], v.magnitude[skip],
                 length=5, linewidth=.4, transform=data_crs, zorder=5)

        if level == 200:
            div = divergence(u, v, dx=dx, dy=dy).to("1/s").magnitude * 1e5
            dlev = np.arange(-20, 21, 5)
            dc = ax.contour(lon2, lat2, div, levels=dlev, colors="#5c287a",
                            linewidths=.8, transform=data_crs, zorder=6)
            ax.clabel(dc, inline=True, fontsize=6, fmt="%d")
            subtitle = "Heights (dam), temperature (°C), wind barbs, vorticity fill; divergence contours"
        elif level in (850, 925):
            if "r" in ds:
                rh = np.clip(field("r", level) / 100.0, 0.001, 1.0) * units.dimensionless
                td = dewpoint_from_relative_humidity(t, rh)
                q = specific_humidity_from_dewpoint((level * units.hPa), td)
                qu = (q * u).to("g/kg*m/s").magnitude
                qv = (q * v).to("g/kg*m/s").magnitude
                mflux = np.hypot(qu, qv)
                ml = np.nanpercentile(mflux, [50, 70, 85, 95])
                ax.contourf(lon2, lat2, mflux, levels=ml, cmap="YlGn",
                            alpha=.22, transform=data_crs, zorder=3)
            else:
                mflux = None
            adv = advection(t, u, v, dx=dx, dy=dy).to("K/hour").magnitude
            al = np.arange(-8, 9, 2)
            ac = ax.contour(lon2, lat2, adv, levels=al, colors="#087f8c",
                            linewidths=.7, transform=data_crs, zorder=6)
            ax.clabel(ac, inline=True, fontsize=6, fmt="%d")
            subtitle = "Heights (dam), temperature (°C), wind barbs, vorticity fill; temperature advection contours; moisture-flux tint when RH is available"
        else:
            subtitle = "Heights (dam), temperature (°C), wind barbs, relative vorticity fill"
        ax.set_title(f"{level} hPa\n{subtitle}", fontsize=9, weight="bold")
        panels.append(cf)

    fig.suptitle(f"{args.case_id} | ERA5 Four-Level Tornado Environment Snapshot\n{args.valid_time} UTC — daily synoptic snapshot, not report-time aligned",
                 fontsize=15, weight="bold", y=.985)
    cb = fig.colorbar(panels[1], ax=list(axes.flat), orientation="horizontal",
                      pad=.055, shrink=.72, aspect=45)
    cb.set_label("Relative vorticity (10⁻⁵ s⁻¹)")
    fig.text(.5, .018,
             "Source: ECMWF ERA5 pressure-level reanalysis | 0.25° | BTV-area pilot subset | "
             "Temperature contours in °C; purple 200-hPa contours: divergence (10⁻⁵ s⁻¹); "
             "teal 850/925-hPa contours: temperature advection (K h⁻¹).",
             ha="center", fontsize=8, color="#444")
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Rendered {args.case_id}: {out}")


if __name__ == "__main__":
    main()
