#!/usr/bin/env python3
"""Inventory and validate the BTV tornado ERA5 GRIB cohort with ecCodes."""
from __future__ import annotations
import argparse, csv, json, sys
from collections import defaultdict
from pathlib import Path

LEVELS=[1000,975,950,925,900,875,850,825,800,775,750,700,650,600,550,500,450,400,350,300,250,200,150,100,70,50,30,20,10]
PRESSURE={"z","t","u","v","r"}
SINGLE={"2t","2d","10u","10v","msl","sp","tp","z"}

def read_messages(path, new_from_file, get, release):
    result=[]
    with path.open("rb") as stream:
        n=0
        while True:
            gid=new_from_file(stream)
            if gid is None: break
            n+=1
            try:
                def g(k):
                    try: return get(gid,k)
                    except Exception: return None
                result.append({"message":n,"shortName":g("shortName"),"typeOfLevel":g("typeOfLevel"),
                    "level":g("level"),"validityDate":g("validityDate"),"validityTime":g("validityTime"),
                    "Ni":g("Ni"),"Nj":g("Nj"),"first_lat":g("latitudeOfFirstGridPointInDegrees"),
                    "first_lon":g("longitudeOfFirstGridPointInDegrees"),"last_lat":g("latitudeOfLastGridPointInDegrees"),
                    "last_lon":g("longitudeOfLastGridPointInDegrees"),"i_increment":g("iDirectionIncrementInDegrees"),
                    "j_increment":g("jDirectionIncrementInDegrees")})
            finally: release(gid)
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--data-root",type=Path,required=True); p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args()
    try: from eccodes import codes_grib_new_from_file,codes_get,codes_release
    except ImportError:
        print("ERROR: ecCodes Python bindings unavailable",file=sys.stderr); return 2
    a.output_dir.mkdir(parents=True,exist_ok=True)
    files=sorted(a.data_root.glob("**/*.grib")); rows=[]; errors=[]; groups=defaultdict(set); total=0
    for path in files:
        rel=path.relative_to(a.data_root).as_posix()
        kind="pressure" if path.name=="pressure_levels.grib" else "single" if path.name=="single_levels.grib" else "unknown"
        try: msgs=read_messages(path,codes_grib_new_from_file,codes_get,codes_release)
        except Exception as exc:
            errors.append(f"{rel}: ecCodes decode error: {exc}"); continue
        if not msgs:
            errors.append(f"{rel}: no GRIB messages"); continue
        total+=len(msgs); names={m["shortName"] for m in msgs}; expected=PRESSURE if kind=="pressure" else SINGLE if kind=="single" else set()
        levels=sorted({int(m["level"]) for m in msgs if m["level"] is not None}) if kind=="pressure" else []
        hours=sorted({int(m["validityTime"])//100 for m in msgs if m["validityTime"] is not None})
        dates=sorted({str(m["validityDate"]) for m in msgs if m["validityDate"] is not None})
        first=msgs[0]; case_day=f"{path.parent.parent.name}/{path.parent.name}"; groups[case_day].add(kind)
        row={"file":rel,"kind":kind,"bytes":path.stat().st_size,"message_count":len(msgs),
             "short_names":";".join(sorted(names)),"pressure_levels_hpa":";".join(map(str,levels)),
             "valid_hours_utc":";".join(map(str,hours)),"valid_dates":";".join(dates),
             **{k:first[k] for k in ["Ni","Nj","first_lat","first_lon","last_lat","last_lon","i_increment","j_increment"]}}
        rows.append(row)
        if names!=expected: errors.append(f"{rel}: shortName set mismatch expected={sorted(expected)} found={sorted(names)}")
        if hours!=list(range(24)): errors.append(f"{rel}: expected valid hours 00-23 UTC, found {hours}")
        if len(dates)!=1: errors.append(f"{rel}: expected one valid date, found {dates}")
        if kind=="pressure" and levels!=sorted(LEVELS): errors.append(f"{rel}: pressure level mismatch {levels}")
        expected_count=3480 if kind=="pressure" else 192 if kind=="single" else -1
        if len(msgs)!=expected_count: errors.append(f"{rel}: expected {expected_count} messages, found {len(msgs)}")
        if row["Ni"] is None or row["Nj"] is None: errors.append(f"{rel}: missing grid dimensions")
    if len(files)!=36: errors.append(f"Expected 36 GRIB files, found {len(files)}")
    if len(groups)!=18: errors.append(f"Expected 18 case/UTC-date groups, found {len(groups)}")
    for k,v in groups.items():
        if v!={"pressure","single"}: errors.append(f"{k}: missing paired pressure/single-level file")
    gridkeys=["Ni","Nj","first_lat","first_lon","last_lat","last_lon","i_increment","j_increment"]
    for k in gridkeys:
        vals={str(r[k]) for r in rows}
        if len(vals)>1: errors.append(f"Inconsistent grid geometry {k}: {sorted(vals)}")
    with (a.output_dir/"tornado_era5_grib_inventory.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else ["file"]); w.writeheader(); w.writerows(rows)
    summary={"status":"pass" if not errors else "fail","files_found":len(files),"files_decoded":len(rows),
      "case_utc_date_groups":len(groups),"grib_messages_decoded":total,"expected_pressure_levels_hpa":LEVELS,
      "expected_pressure_short_names":sorted(PRESSURE),"expected_single_level_short_names":sorted(SINGLE),
      "expected_single_level_messages_per_file":192,
      "expected_valid_hours_utc":list(range(24)),
      "grid":{k:rows[0][k] for k in gridkeys} if rows else None,"errors":errors,
      "scientific_note":"Structural GRIB inventory only; does not assess meteorological plausibility or calculate diagnostics."}
    (a.output_dir/"tornado_era5_grib_inventory.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2)); return 0 if not errors else 1

if __name__=="__main__": raise SystemExit(main())
