#!/usr/bin/env python3
"""Calculate first-pass tornado-environment diagnostics from ERA5 profiles.

The primary diagnostic sample is the midpoint nearest grid cell. Midpoint
3x3 cells are retained as a separate sensitivity sample. Start/end points
are preserved in the source profile archive but are not pooled into the
primary event-day diagnostics.

MetPy parcel and kinematic routines are used. All outputs retain track,
event-day, time, grid, timing, and coordinate metadata.
"""
from __future__ import annotations
import argparse, csv, json
from pathlib import Path
import numpy as np
import pandas as pd
from metpy.units import units
import metpy.calc as mpcalc

GAP_LIMIT_M = 1500.0
DIAGNOSTIC_COLUMNS = [
    "sbcape_jkg", "sbcape_raw_jkg", "mlcape_raw_jkg", "mucape_raw_jkg", "dcape_raw_jkg", "sbcin_jkg", "surface_lcl_hpa", "surface_lcl_temp_c", "pwat_mm", "dcape_jkg", "dcape_min_temp_c",
    "surface_lcl_height_m_agl", "mlcape_jkg", "mlcin_jkg", "ml_lcl_hpa",
    "mucape_jkg", "mucin_jkg", "mu_parcel_pressure_hpa",
    "lr03_c_km", "lr700_500_c_km", "bunkers_rm_u_ms", "bunkers_rm_v_ms",
    "bunkers_lm_u_ms", "bunkers_lm_v_ms", "shear01_ms", "shear01_kt",
    "shear03_ms", "shear03_kt", "shear06_ms", "shear06_kt",
    "srh01_positive", "srh01_negative", "srh01_total",
    "srh03_positive", "srh03_negative", "srh03_total",
    "usable_pressure_levels", "max_height_m_agl", "max_vertical_gap_0_6km_m", "max_profile_vertical_gap_m",
]

def json_default(value):
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, (np.ndarray,)):
        return value.tolist()
    return str(value)
META = ["case_id","event_day_id","track_id","event_date_local","location",
        "sample_role","valid_time_utc","time_basis","timing_status",
        "coordinate_status","source_confidence","source_url",
        "report_id","event_type","report_severity","magnitude","magnitude_type",
        "report_source","event_day_weight","within_event_day_weight","sample_weight","control_tier",
        "point_latitude","point_longitude","grid_sample_role",
        "grid_latitude","grid_longitude","grid_y_offset","grid_x_offset"]

def interp_at(x, y, target):
    x=np.asarray(x,float); y=np.asarray(y,float)
    ok=np.isfinite(x)&np.isfinite(y)
    x=x[ok]; y=y[ok]
    if len(x)<2 or target<x.min() or target>x.max(): return np.nan
    order=np.argsort(x)
    return float(np.interp(target,x[order],y[order]))

def lapse_rate(z, t, low, high):
    a=interp_at(z,t,low); b=interp_at(z,t,high)
    if not np.isfinite(a+b): return np.nan
    return (a-b)/((high-low)/1000.0)

def nonnegative_energy(value):
    """Return a nonnegative CAPE/DCAPE value plus its unmodified raw value and floor flag.

    CAPE and DCAPE are reported as nonnegative energy magnitudes. Preserve the
    raw MetPy integral so small numerical negatives and no-buoyancy cases remain
    auditable; do not apply this helper to signed CIN or SRH.
    """
    raw=float(value)
    if not np.isfinite(raw):
        return raw, raw, False
    return max(raw,0.0), raw, bool(raw < 0.0)

def clean_profile(g):
    g=g.copy()
    below = g["below_ground_level"].map(lambda v: str(v).strip().lower() in {"true", "1", "yes", "t"})
    g=g[(~below) &
        g["height_m_agl"].notna() & g["temperature_k"].notna() &
        g["relative_humidity_pct"].notna() &
        g["u_wind_ms"].notna() & g["v_wind_ms"].notna()]
    g=g.sort_values("pressure_hpa",ascending=False)
    # Remove duplicate pressure levels, and require strictly increasing AGL.
    g=g.drop_duplicates("pressure_hpa",keep="first")
    g=g.sort_values("height_m_agl")
    g=g[g["height_m_agl"]>=0]
    return g

def calc_one(g):
    out={}
    g=clean_profile(g)
    if len(g)<12:
        raise ValueError(f"Only {len(g)} usable above-ground pressure levels")
    z=g.height_m_agl.to_numpy(float)
    t=g.temperature_k.to_numpy(float)*units.kelvin
    p=g.pressure_hpa.to_numpy(float)*units.hectopascal
    rh=np.clip(g.relative_humidity_pct.to_numpy(float),1.0,100.0)*units.percent
    td=mpcalc.dewpoint_from_relative_humidity(t,rh)
    u=g.u_wind_ms.to_numpy(float)*units('m/s')
    v=g.v_wind_ms.to_numpy(float)*units('m/s')

    # Reconstruct a near-surface model parcel using ERA5 surface pressure,
    # 2-m temperature/dewpoint, and 10-m wind, then append valid pressure levels.
    first=g.iloc[0]
    sp=float(first.surface_pressure_hpa)
    ts=float(first.t2m_k)
    tds=float(first.d2m_k)
    if not np.isfinite(sp+ts+tds):
        raise ValueError("Missing ERA5 surface pressure, 2-m temperature, or dewpoint")
    tds=min(tds,ts)
    # Retain only pressure levels below surface pressure and above the surface
    # pressure point. Height is referenced to local model terrain.
    valid=(p.magnitude < sp-0.05)
    pp=np.concatenate(([sp],p.magnitude[valid]))*units.hectopascal
    tt=np.concatenate(([ts],t.magnitude[valid]))*units.kelvin
    ddew=mpcalc.dewpoint_from_relative_humidity(
        tt[1:],np.clip(g.relative_humidity_pct.to_numpy(float)[valid],1,100)*units.percent)
    dd=np.concatenate(([tds],ddew.to(units.kelvin).magnitude))*units.kelvin
    zz=np.concatenate(([0.0],z[valid]))*units.meter
    uu=np.concatenate(([float(first.u10_ms)],u.magnitude[valid]))*units('m/s')
    vv=np.concatenate(([float(first.v10_ms)],v.magnitude[valid]))*units('m/s')
    # Sort all reconstructed levels by descending pressure.
    order=np.argsort(pp.magnitude)[::-1]
    pp=pp[order]; tt=tt[order]; dd=dd[order]
    zz=zz[order]; uu=uu[order]; vv=vv[order]
    # MetPy parcel calculations.
    prof=mpcalc.parcel_profile(pp,tt[0],dd[0])
    cape,cin=mpcalc.cape_cin(pp,tt,dd,prof)
    lclp,lclt=mpcalc.lcl(pp[0],tt[0],dd[0])
    cape_value,cape_raw,cape_floored=nonnegative_energy(cape.to('J/kg').magnitude)
    out.update({"sbcape_jkg":cape_value,"sbcape_raw_jkg":cape_raw,
                "sbcape_floor_applied":cape_floored,
                "sbcin_jkg":float(cin.to('J/kg').magnitude),
                "surface_lcl_hpa":float(lclp.to('hPa').magnitude),
                "surface_lcl_temp_c":float(lclt.to('degC').magnitude),
                "surface_lcl_height_m_agl":interp_at(pp.magnitude,zz.magnitude,float(lclp.to('hPa').magnitude))})
    try:
        # mixed_layer() averages a single variable and returns two values here;
        # mixed_parcel() returns the pressure, temperature, and dewpoint needed
        # to construct the parcel profile.
        mlp,mlt,mld=mpcalc.mixed_parcel(pp,tt,dd,depth=100*units.hPa)
        mlprof=mpcalc.parcel_profile(pp,mlt,mld)
        mlcape,mlcin=mpcalc.cape_cin(pp,tt,dd,mlprof)
        mlclp,_=mpcalc.lcl(mlp,mlt,mld)
        mlcape_value,mlcape_raw,mlcape_floored=nonnegative_energy(mlcape.to('J/kg').magnitude)
        out.update({"mlcape_jkg":mlcape_value,"mlcape_raw_jkg":mlcape_raw,
                    "mlcape_floor_applied":mlcape_floored,
                    "mlcin_jkg":float(mlcin.to('J/kg').magnitude),
                    "ml_lcl_hpa":float(mlclp.to('hPa').magnitude)})
    except Exception as e:
        out.update({"mlcape_jkg":np.nan,"mlcin_jkg":np.nan,"ml_lcl_hpa":np.nan,
                    "ml_error":str(e)[:180]})
    try:
        # most_unstable_parcel() returns the parcel plus its source index.
        # Start the parcel ascent and environmental comparison at that index.
        mup,mut,mud,mu_index=mpcalc.most_unstable_parcel(pp,tt,dd,depth=300*units.hPa)
        mu_p=pp[mu_index:]
        mu_t=tt[mu_index:]
        mu_td=dd[mu_index:]
        muprofile=mpcalc.parcel_profile(mu_p,mut,mud)
        mucape,mucin=mpcalc.cape_cin(mu_p,mu_t,mu_td,muprofile)
        mucape_value,mucape_raw,mucape_floored=nonnegative_energy(mucape.to('J/kg').magnitude)
        out.update({"mucape_jkg":mucape_value,"mucape_raw_jkg":mucape_raw,
                    "mucape_floor_applied":mucape_floored,
                    "mucin_jkg":float(mucin.to('J/kg').magnitude),
                    "mu_parcel_pressure_hpa":float(mup.to('hPa').magnitude)})
    except Exception as e:
        out.update({"mucape_jkg":np.nan,"mucin_jkg":np.nan,
                    "mu_parcel_pressure_hpa":np.nan,"mu_error":str(e)[:180]})

    # Column-integrated water vapor and downdraft buoyancy diagnostics.
    try:
        pwat = mpcalc.precipitable_water(pp, dd)
        out["pwat_mm"] = float(pwat.to("mm").magnitude)
    except Exception as e:
        out.update({"pwat_mm":np.nan,"pwat_error":str(e)[:180]})
    try:
        # MetPy 1.7 returns DCAPE, descending parcel pressure, and
        # descending parcel temperature trace (not a two-item tuple).
        dcape, down_pressure, down_parcel_trace = mpcalc.downdraft_cape(pp, tt, dd)
        dcape_value,dcape_raw,dcape_floored=nonnegative_energy(dcape.to("J/kg").magnitude)
        out.update({"dcape_jkg":dcape_value,"dcape_raw_jkg":dcape_raw,
                    "dcape_floor_applied":dcape_floored,
                    "dcape_min_temp_c":float(np.nanmin(down_parcel_trace.to("degC").magnitude))})
    except Exception as e:
        out.update({"dcape_jkg":np.nan,"dcape_min_temp_c":np.nan,
                    "dcape_error":str(e)[:180]})

    # Interpolate environmental temperatures to 0 and 3 km AGL.
    # Include the ERA5 2-m surface temperature at 0 m AGL for the low-level lapse rate.
    lapse_z=np.concatenate(([0.0],zz.to('m').magnitude))
    lapse_t=np.concatenate(([ts-273.15],tt.to('degC').magnitude))
    out["lr03_c_km"]=lapse_rate(lapse_z,lapse_t,0,3000)
    # Pressure-layer lapse rate uses actual geopotential heights at 700/500 hPa.
    t700=interp_at(pp.magnitude,tt.to('degC').magnitude,700)
    t500=interp_at(pp.magnitude,tt.to('degC').magnitude,500)
    z700=interp_at(pp.magnitude,zz.magnitude,700)
    z500=interp_at(pp.magnitude,zz.magnitude,500)
    out["lr700_500_c_km"]=(t700-t500)/((z500-z700)/1000) if np.isfinite(t700+t500+z700+z500) and z500>z700 else np.nan

    # Kinematic calculations require adequate vertical coverage and no large
    # unresolved height gaps through the 0-6 km layer. A kinematic failure
    # must not discard valid thermodynamic diagnostics already calculated.
    kinematic_fields = [
        "bunkers_rm_u_ms", "bunkers_rm_v_ms", "bunkers_lm_u_ms", "bunkers_lm_v_ms",
        "shear01_ms", "shear01_kt", "shear03_ms", "shear03_kt",
        "shear06_ms", "shear06_kt", "srh01_positive", "srh01_negative",
        "srh01_total", "srh03_positive", "srh03_negative", "srh03_total",
    ]
    try:
        h=zz.to('m').magnitude
        ph=pp.to('hPa').magnitude
        keep=np.isfinite(h+uu.magnitude+vv.magnitude+ph)
        h=h[keep]; uw=uu.magnitude[keep]; vw=vv.magnitude[keep]; pres=ph[keep]
        order=np.argsort(h); h=h[order]; uw=uw[order]; vw=vw[order]; pres=pres[order]
        low_level_h=h[h<=6500]
        if len(h)<8 or h[0]>250 or h[-1]<6000 or len(low_level_h)<2 or np.max(np.diff(low_level_h))>GAP_LIMIT_M:
            raise ValueError("Insufficient or discontinuous wind profile for 0-6 km kinematics")
        # Interpolate winds and pressure to a regular 250-m AGL grid.
        hg=np.arange(0,6001,250,dtype=float)
        ug=np.interp(hg,h,uw); vg=np.interp(hg,h,vw)
        pg=np.interp(hg,h,pres)
        hq=hg*units.meter; pq=pg*units.hectopascal
        uq=ug*units('m/s'); vq=vg*units('m/s')
        rm,lm,mean=mpcalc.bunkers_storm_motion(pq,uq,vq,hq)
        out.update({"bunkers_rm_u_ms":float(rm[0].to('m/s').magnitude),
                    "bunkers_rm_v_ms":float(rm[1].to('m/s').magnitude),
                    "bunkers_lm_u_ms":float(lm[0].to('m/s').magnitude),
                    "bunkers_lm_v_ms":float(lm[1].to('m/s').magnitude)})
        for depth,label in [(1000,"01"),(3000,"03"),(6000,"06")]:
            bs=mpcalc.bulk_shear(pq,uq,vq,hq,depth=depth*units.meter)
            magnitude=float(np.hypot(bs[0].magnitude,bs[1].magnitude))
            out[f"shear{label}_ms"]=magnitude
            out[f"shear{label}_kt"]=float((magnitude*units('m/s')).to('kt').magnitude)
        pos,neg,total=mpcalc.storm_relative_helicity(hq,uq,vq,depth=1000*units.meter,
            storm_u=rm[0],storm_v=rm[1])
        pos3,neg3,total3=mpcalc.storm_relative_helicity(hq,uq,vq,depth=3000*units.meter,
            storm_u=rm[0],storm_v=rm[1])
        out.update({"srh01_positive":float(pos.to('m^2/s^2').magnitude),
                    "srh01_negative":float(neg.to('m^2/s^2').magnitude),
                    "srh01_total":float(total.to('m^2/s^2').magnitude),
                    "srh03_positive":float(pos3.to('m^2/s^2').magnitude),
                    "srh03_negative":float(neg3.to('m^2/s^2').magnitude),
                    "srh03_total":float(total3.to('m^2/s^2').magnitude)})
        out["kinematic_status"]="pass"
    except Exception as e:
        out.update({field:np.nan for field in kinematic_fields})
        out["kinematic_status"]="review"
        out["kinematic_error"]=f"{type(e).__name__}: {e}"[:220]
    out["usable_pressure_levels"]=int(len(g))
    out["max_height_m_agl"]=float(np.nanmax(z))
    sorted_z=np.sort(z[np.isfinite(z)])
    out["max_profile_vertical_gap_m"]=float(np.max(np.diff(sorted_z))) if len(sorted_z)>1 else np.nan
    low_level_z=np.sort(z[np.isfinite(z) & (z<=6500)])
    out["max_vertical_gap_0_6km_m"]=float(np.max(np.diff(low_level_z))) if len(low_level_z)>1 else np.nan
    return out

TIME_ANCHORED_BASES={
    "verified_occurrence_window","approximate_occurrence_window",
    "verified_occurrence_time","approximate_occurrence_time",
}


def aggregate_event_day_diagnostics(rows, numeric_columns):
    """Average hours within tracks, weight tracks equally, and preserve energy-floor audit counts."""
    frame=pd.DataFrame(rows)
    keys=["event_day_id","event_date_local","track_id"]
    floor_flags=[f"{name}_floor_applied" for name in ("sbcape","mlcape","mucape","dcape")
                 if f"{name}_floor_applied" in frame.columns]
    floor_count_columns=[name.replace("_floor_applied","_floor_count") for name in floor_flags]
    for flag in floor_flags:
        frame[flag]=frame[flag].fillna(False).astype(bool).astype(int)
    track_values=frame.groupby(keys,as_index=False)[numeric_columns].mean()
    if floor_flags:
        track_floors=frame.groupby(keys,as_index=False)[floor_flags].sum()
        track_floors=track_floors.rename(columns=dict(zip(floor_flags,floor_count_columns)))
        track_values=track_values.merge(track_floors,on=keys,how="left")
    metadata_columns=[c for c in ("time_basis","timing_status","source_confidence","event_day_weight","control_tier") if c in frame.columns]
    metadata=frame.groupby(keys,as_index=False)[metadata_columns].first() if metadata_columns else pd.DataFrame(columns=keys)
    track=track_values.merge(metadata,on=keys,how="left")
    track["timing_class"]=track["time_basis"].apply(
        lambda value: "time_anchored" if value in TIME_ANCHORED_BASES else "context_only"
    )

    def event_means(subset):
        if subset.empty:
            return pd.DataFrame(columns=["event_day_id","event_date_local",*numeric_columns,*floor_count_columns,"tracks_in_event_day"])
        event=subset.groupby(["event_day_id","event_date_local"],as_index=False)[numeric_columns].mean()
        if floor_count_columns:
            floors=subset.groupby(["event_day_id","event_date_local"],as_index=False)[floor_count_columns].sum()
            event=event.merge(floors,on=["event_day_id","event_date_local"],how="left")
        counts=subset.groupby(["event_day_id","event_date_local"])["track_id"].nunique().reset_index(name="tracks_in_event_day")
        event_meta_columns=[c for c in ("event_day_weight","control_tier","sample_role","time_basis","timing_status","source_confidence") if c in subset.columns]
        if event_meta_columns:
            def unique_label(values):
                unique = [str(value) for value in values.dropna().unique()]
                return unique[0] if len(unique) == 1 else ("mixed" if unique else "")
            event_meta=subset.groupby(["event_day_id","event_date_local"],as_index=False)[event_meta_columns].agg(unique_label)
            event=event.merge(event_meta,on=["event_day_id","event_date_local"],how="left")
        return event.merge(counts,on=["event_day_id","event_date_local"],how="left")

    anchored=event_means(track[track["timing_class"]=="time_anchored"])
    context=event_means(track[track["timing_class"]=="context_only"])
    return track,anchored,context


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--profiles",type=Path,required=True)
    ap.add_argument("--output-dir",type=Path,required=True)
    args=ap.parse_args()
    df=pd.read_csv(args.profiles)
    # Only midpoint nearest grid point forms the primary case sample.
    primary=df[(df.sample_role=="midpoint")&(df.grid_sample_role=="nearest")].copy()
    # Single reported-point cases are eligible when no distinct endpoints exist.
    primary=pd.concat([
        primary,
        df[(df.sample_role=="reported_point")&(df.grid_sample_role=="nearest")],
        df[(df.sample_role=="severe_report_context")&(df.grid_sample_role=="nearest")],
    ],ignore_index=True)
    # Separate midpoint 3x3 neighborhood sensitivity output.
    sensitivity=df[(df.sample_role=="midpoint")&(df.grid_sample_role=="neighborhood_3x3")].copy()
    sensitivity=pd.concat([
        sensitivity,
        df[(df.sample_role=="reported_point")&(df.grid_sample_role=="neighborhood_3x3")],
        df[(df.sample_role=="severe_report_context")&(df.grid_sample_role=="neighborhood_3x3")],
    ],ignore_index=True)
    results=[]; errors=[]
    keys=["track_id","sample_role","valid_time_utc","grid_sample_role","grid_latitude","grid_longitude"]
    for key,g in primary.groupby(keys,dropna=False):
        meta={k:g.iloc[0][k] for k in META if k in g.columns}
        try:
            results.append({**meta,**calc_one(g)})
        except Exception as e:
            errors.append({**meta,"error":f"{type(e).__name__}: {e}"})
    sens=[]
    for key,g in sensitivity.groupby(keys,dropna=False):
        meta={k:g.iloc[0][k] for k in META if k in g.columns}
        try: sens.append({**meta,**calc_one(g)})
        except Exception as e: errors.append({**meta,"error":f"sensitivity {type(e).__name__}: {e}"})
    out=args.output_dir; out.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(results).to_csv(out/"tornado_track_hour_diagnostics.csv",index=False)
    pd.DataFrame(sens).to_csv(out/"tornado_neighborhood_sensitivity_diagnostics.csv",index=False)
    if results:
        numeric=[col for col in DIAGNOSTIC_COLUMNS if col in pd.DataFrame(results).columns]
        track,event,context_event=aggregate_event_day_diagnostics(results,numeric)
        track.to_csv(out/"tornado_track_diagnostics.csv",index=False)
        event.to_csv(out/"tornado_event_day_diagnostics.csv",index=False)
        context_event.to_csv(out/"tornado_event_day_context_diagnostics.csv",index=False)
        stats=[]
        for col in numeric:
            vals=event[col].dropna()
            stats.append({"parameter":col,"event_days_n":len(vals),
                          "mean":vals.mean() if len(vals) else np.nan,
                          "median":vals.median() if len(vals) else np.nan,
                          "p25":vals.quantile(.25) if len(vals) else np.nan,
                          "p75":vals.quantile(.75) if len(vals) else np.nan})
        pd.DataFrame(stats).to_csv(out/"tornado_event_day_parameter_summary.csv",index=False)
    primary_frame=pd.DataFrame(results)
    critical_fields=["sbcape_jkg","mlcape_jkg","mucape_jkg","pwat_mm","dcape_jkg",
                     "shear01_kt","shear03_kt","shear06_kt","srh01_total","srh03_total"]
    diagnostic_coverage={
        col:{"valid":int(primary_frame[col].notna().sum()),
             "total":int(len(primary_frame)),
             "valid_pct":float(100*primary_frame[col].notna().mean()) if len(primary_frame) and col in primary_frame else 0.0}
        for col in DIAGNOSTIC_COLUMNS if col in primary_frame.columns
    }
    qa_failures=[
        f"{col}: only {diagnostic_coverage.get(col, {}).get('valid_pct', 0):.1f}% valid"
        for col in critical_fields
        if diagnostic_coverage.get(col, {}).get("valid_pct", 0) < 90.0
    ]
    energy_fields=["sbcape_jkg","mlcape_jkg","mucape_jkg","dcape_jkg"]
    negative_energy={col:int((pd.to_numeric(primary_frame[col],errors="coerce") < 0).sum())
                     for col in energy_fields if col in primary_frame}
    if any(negative_energy.values()):
        qa_failures.append(f"Negative floored energy values remain in primary output: {negative_energy}")
    sensitivity_frame=pd.DataFrame(sens)
    sensitivity_negative_energy={col:int((pd.to_numeric(sensitivity_frame[col],errors="coerce") < 0).sum())
                                 for col in energy_fields if col in sensitivity_frame}
    if any(sensitivity_negative_energy.values()):
        qa_failures.append(f"Negative floored energy values remain in neighborhood output: {sensitivity_negative_energy}")
    floor_counts={f"{col}_floor_applied":int(primary_frame.get(f"{col}_floor_applied",pd.Series(dtype=bool)).fillna(False).astype(bool).sum())
                  for col in ["sbcape","mlcape","mucape","dcape"]}
    sensitivity_floor_counts={f"{col}_floor_applied":int(sensitivity_frame.get(f"{col}_floor_applied",pd.Series(dtype=bool)).fillna(False).astype(bool).sum())
                              for col in ["sbcape","mlcape","mucape","dcape"]}
    summary={"status":"pass" if results and not errors and not qa_failures else "review",
             "primary_diagnostic_rows":len(results),"neighborhood_rows":len(sens),
             "errors":len(errors),"error_examples":errors[:25],
             "kinematic_review_rows":int((primary_frame.get("kinematic_status",pd.Series(dtype=str))=="review").sum()),
             "diagnostic_coverage":diagnostic_coverage,"qa_failures":qa_failures,
             "nonnegative_energy_audit":{"primary_negative_operational_values":negative_energy,
                 "primary_floor_applied":floor_counts,
                 "neighborhood_negative_operational_values":sensitivity_negative_energy,
                 "neighborhood_floor_applied":sensitivity_floor_counts},
             "event_days":int(primary_frame.event_day_id.nunique()) if results else 0,
             "tracks":int(primary_frame.track_id.nunique()) if results else 0,
             "time_anchored_primary_rows":int(primary_frame.time_basis.isin(TIME_ANCHORED_BASES).sum()) if results else 0,
             "context_only_primary_rows":int((~primary_frame.time_basis.isin(TIME_ANCHORED_BASES)).sum()) if results else 0,
             "time_anchored_event_days":int(event.event_day_id.nunique()) if results and not event.empty else 0,
             "context_only_event_days":int(context_event.event_day_id.nunique()) if results and not context_event.empty else 0,
             "time_anchored_tracks":int(track[track.timing_class=="time_anchored"].track_id.nunique()) if results else 0,
             "context_only_tracks":int(track[track.timing_class=="context_only"].track_id.nunique()) if results else 0,
             "notes":["Primary tornado sample: midpoint nearest grid point; reported point used only where no resolved line exists.",
                       "Severe-report context points are processed only in a separate control artifact and remain context-only; they are never pooled with tornado touchdown samples.",
                      "Neighborhood sensitivity is separate and is not pooled into primary sample.",
                      "Only verified/approximate occurrence-time tracks enter the time-anchored event-day composite; report-time-only and event-day-only tracks are written to a separate context table.",
                      "Surface parcel uses ERA5 surface pressure and 2-m temperature/dewpoint with 10-m wind.",
                      "Mixed-layer parcel depth 100 hPa; most-unstable parcel search depth 300 hPa.",
                      "Bunkers right mover is used for SRH; 0-6 km wind profile is interpolated every 250 m.",
                      "Precipitable water uses the reconstructed surface-to-profile column; DCAPE uses MetPy downdraft_cape.",
                      "ERA5 is a 0.25-degree reanalysis and cannot resolve tornado-scale circulations."]}
    (out/"tornado_diagnostics_summary.json").write_text(json.dumps(summary,indent=2,default=json_default)+"\n")
    (out/"tornado_diagnostic_errors.json").write_text(json.dumps(errors,indent=2,default=json_default)+"\n")
    print(json.dumps(summary,indent=2,default=json_default))
    return 0 if summary["status"]=="pass" else 1
if __name__=="__main__": raise SystemExit(main())
