#!/usr/bin/env python3
"""Phase 5: expanded 30-case distribution and group pilot evaluation."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PARAMS=["sbcape_jkg","mlcape_100hpa_jkg","mucape_300hpa_jkg","pwat_mm","lcl_pressure_hpa","lcl_temperature_c","lapse_0_3km_c_per_km","lapse_700_500_c_per_km","shear_0_1km_kt","shear_0_3km_kt","shear_0_6km_kt","bunkers_right_speed_kt","srh_1km_right_m2s2","srh_3km_right_m2s2"]

def load_classification(path):
    c=pd.read_csv(path).fillna("")
    required={"case_id","case_group","hazard_class","verification_status","control_eligibility"}
    if required-set(c.columns): raise SystemExit(f"Classification missing columns: {sorted(required-set(c.columns))}")
    if c.case_id.duplicated().any(): raise SystemExit("Duplicate case_id in classification")
    return c

def stats_table(df,group_cols,params):
    rows=[]
    for key,g in df.groupby(group_cols,dropna=False):
        if not isinstance(key,tuple): key=(key,)
        base=dict(zip(group_cols,key))
        for p in params:
            if p not in g: continue
            s=pd.to_numeric(g[p],errors="coerce").replace([np.inf,-np.inf],np.nan).dropna()
            if len(s): rows.append({**base,"parameter":p,"n_cases":int(g.case_id.nunique()),"n_values":len(s),"mean":s.mean(),"median":s.median(),"std":s.std(ddof=1) if len(s)>1 else None,"p10":s.quantile(.1),"p25":s.quantile(.25),"p75":s.quantile(.75),"p90":s.quantile(.9),"min":s.min(),"max":s.max()})
    return pd.DataFrame(rows)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",type=Path,required=True)
    ap.add_argument("--out-dir",type=Path,required=True)
    ap.add_argument("--classification",type=Path,default=Path("severe_weather_research/acquisition/case_classification.csv"))
    a=ap.parse_args(); a.out_dir.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(a.input); df["case_id"]=df.case_id.astype(str)
    c=load_classification(a.classification)
    missing=set(df.case_id)-set(c.case_id.astype(str))
    if missing: raise SystemExit(f"Unclassified cases: {sorted(missing)}")
    df["valid_time_utc"]=pd.to_datetime(df.valid_time_utc,utc=True,errors="coerce")
    df=df.merge(c,on="case_id",how="left",validate="many_to_one")
    df["hour_bin_utc"]=(df.valid_time_utc.dt.hour//3)*3
    params=[p for p in PARAMS if p in df.columns]
    stats_table(df,["case_id","case_group","hazard_class"],params).to_csv(a.out_dir/"phase5_case_distribution_stats.csv",index=False)
    stats_table(df,["case_id","site","case_group"],params).to_csv(a.out_dir/"phase5_site_distribution_stats.csv",index=False)
    stats_table(df,["case_id","site","hour_bin_utc","case_group"],params).to_csv(a.out_dir/"phase5_3hourly_distribution_stats.csv",index=False)
    case_means=df.groupby("case_id")[params].mean().reset_index().merge(c,on="case_id",validate="one_to_one")
    case_means.to_csv(a.out_dir/"phase5_case_means_equal_event_weight.csv",index=False)
    stats_table(case_means,["case_group"],params).to_csv(a.out_dir/"phase5_group_distribution_stats.csv",index=False)
    site_means=df.groupby(["case_id","site"])[params].mean().reset_index().merge(c,on="case_id",validate="many_to_one")
    stats_table(site_means,["site","case_group"],params).to_csv(a.out_dir/"phase5_site_group_distribution_stats.csv",index=False)
    zrows=[]
    for p in params:
        v=pd.to_numeric(case_means[p],errors="coerce"); sd=v.std(ddof=1)
        for idx,row in case_means.iterrows():
            z=(v.loc[idx]-v.mean())/sd if pd.notna(v.loc[idx]) and pd.notna(sd) and sd>0 else np.nan
            zrows.append({"case_id":row.case_id,"case_group":row.case_group,"parameter":p,"case_mean":row[p],"zscore":z})
    pd.DataFrame(zrows).to_csv(a.out_dir/"phase5_case_mean_zscores.csv",index=False)
    comp=[]
    for case,g in df.groupby("case_id"):
        m=g.iloc[0]
        for p in params:
            s=pd.to_numeric(g[p],errors="coerce")
            comp.append({"case_id":case,"case_group":m.case_group,"parameter":p,"rows":len(g),"valid_rows":int(s.notna().sum()),"coverage_pct":round(100*s.notna().mean(),2)})
    pd.DataFrame(comp).to_csv(a.out_dir/"phase5_data_completeness.csv",index=False)
    for p in [x for x in ("sbcape_jkg","shear_0_6km_kt","srh_1km_right_m2s2","pwat_mm") if x in case_means]:
        plot=case_means[["case_id",p]].dropna()
        if len(plot):
            fig,ax=plt.subplots(figsize=(12,5)); ax.bar(plot.case_id,plot[p]); ax.set_title(f"Equal-event-day mean {p}"); ax.set_ylabel(p); ax.tick_params(axis="x",rotation=75); fig.tight_layout(); fig.savefig(a.out_dir/f"phase5_{p}_case_means.png",dpi=140); plt.close(fig)
    report={"case_count":int(df.case_id.nunique()),"row_count":len(df),"site_count":int(df.site.nunique()),"group_counts":c.groupby("case_group").case_id.nunique().to_dict(),"parameters_present":params,"parameters_missing":[p for p in PARAMS if p not in df],"independent_unit":"event_day_case_id","interpretation":"Exploratory descriptive distributions only: four tornado event days, 24 provisional non-tornadic severe candidates, and two separate funnel-cloud candidates. Candidate groups are not source-verified controls. Hourly/site means describe environmental context, not touchdown-time matches; no inferential thresholds or probabilities are justified."}
    (a.out_dir/"phase5_report.json").write_text(json.dumps(report,indent=2,default=str))
    print(json.dumps(report,indent=2,default=str))

if __name__=="__main__": main()
