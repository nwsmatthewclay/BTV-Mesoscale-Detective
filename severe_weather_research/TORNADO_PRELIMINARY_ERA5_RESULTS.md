# BTV Tornado Environment — Preliminary ERA5 Results

Updated: 2026-12-20  
Status: **pre-EFC first-pass diagnostics complete for eight time-anchored event days; the expanded 18-event-day cohort is now being reacquired and reprocessed**

## Executive status

The extraction and diagnostic pipeline completed successfully for the earlier coordinate-available subset. Since that run, the NOAA/NCEI Event Footprint Catalog crosswalk expanded the provisional register to 18 event days / 22 tracks and the spatial plan to 46 points across 16 tracks and 14 event days. The new 18-day ERA5 acquisition is in progress. **The numerical results below describe the earlier eight-event subset only and are superseded by the next expanded diagnostic run.**

- Provisional BTV tornado cohort: **16 event days / 20 track records**.
- Current spatial manifest: **24 points across 10 tracks and 9 event days**. Eight track records have published endpoint pairs (one coincident after rounding) and two have separately labeled report-location-only points.
- Expanded profile extraction: **19,082 vertical-profile rows**, 130 point/time samples, 10 tracks, 9 event days, 18 unique GRIB files, and zero extraction errors.
- Diagnostic output: **66 primary track-hour rows** and **528 separate 3x3-neighborhood sensitivity rows**.
- Core thermodynamic and kinematic fields: **100% valid coverage** across all 66 primary rows; zero diagnostic errors and no QA failures.
- The 1,199 below-ground pressure-level rows were flagged/excluded rather than silently included.
- Time quality is explicitly stratified: **8 time-anchored event days** enter the main environment composite; one report-time-only event day is retained in a separate context table.

## Event-day mean diagnostics — time-anchored cases only

Hourly samples are averaged within each track first, then track means are averaged equally within each event day. The cross-event summary gives each event day one row. Values are not instantaneous values at tornado touchdown.

| Event day | Tracks sampled | SBCAPE (J/kg) | MLCAPE (J/kg) | MUCAPE (J/kg) | 0–1 km shear (kt) | 0–3 km shear (kt) | 0–6 km shear (kt) | 0–1 km SRH | 0–3 km SRH |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2009-05-09 | 1 | 599 | 330 | 604 | 17.8 | 41.0 | 61.1 | 135 | 250 |
| 2009-07-16 | 1 | 1,413 | 1,044 | 1,605 | 15.3 | 25.8 | 33.3 | 94 | 125 |
| 2012-05-29 | 1 | 1,196 | 1,244 | 1,496 | 14.9 | 36.1 | 47.9 | 117 | 177 |
| 2021-03-26 | 1 | 228 | 232 | 426 | 35.1 | 43.5 | 64.1 | 250 | 265 |
| 2022-07-18 | 2 | 661 | 237 | 680 | 33.0 | 31.3 | 37.2 | 299 | 407 |
| 2024-08-11 | 1 | 899 | 229 | 899 | 16.6 | 18.7 | 42.4 | 87 | 91 |
| 2025-06-10 | 1 | 742 | 387 | 763 | 17.3 | 24.3 | 47.3 | 82 | 105 |
| 2026-06-18 | 1 | 215 | 246 | 368 | 38.3 | 51.1 | 65.3 | 392 | 482 |

SRH values are in m²/s². Storm motion for SRH is the ERA5-derived Bunkers right mover.

## Eight-event time-anchored subset distribution

| Parameter | Median | Interquartile range |
|---|---:|---:|
| SBCAPE | 701 J/kg | 506–973 J/kg |
| MLCAPE | 288 J/kg | 236–551 J/kg |
| MUCAPE | 721 J/kg | 559–1,048 J/kg |
| 0–1 km bulk shear | 17.5 kt | 16.3–33.5 kt |
| 0–3 km bulk shear | 33.7 kt | 25.4–41.6 kt |
| 0–6 km bulk shear | 47.6 kt | 41.1–61.9 kt |
| 0–1 km SRH | 126 m²/s² | 92–262 m²/s² |
| 0–3 km SRH | 214 m²/s² | 120–301 m²/s² |
| Surface LCL height | 456 m AGL | 231–684 m AGL |
| 0–3 km lapse rate | 6.6 °C/km | 5.6–6.9 °C/km |
| 700–500 hPa lapse rate | 6.1 °C/km | 5.8–6.3 °C/km |

## Context-only sample — not part of the touchdown-environment composite

**June 5, 2010 — Craftsbury, VT** has one source-backed LSR report location but only report-time temporal information. It is sampled across the full event day and kept separate:

| Event day | Tracks | SBCAPE | MLCAPE | MUCAPE | 0–1 km shear | 0–3 km shear | 0–6 km shear | 0–1 km SRH | 0–3 km SRH |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2010-06-05 | 1 | 464 J/kg | 143 J/kg | 547 J/kg | 16.6 kt | 31.2 kt | 48.2 kt | 97 m²/s² | 172 m²/s² |

These are full-day context means, not a time-matched tornado environment. They are excluded from the eight-event time-anchored distribution above.

## Early scientific interpretation — deliberately limited

The eight time-anchored cases show substantial environmental spread rather than one obvious tornado profile.

- **Higher-buoyancy examples:** May 29, 2012 and July 16, 2009 have MLCAPE around 1,000–1,250 J/kg with moderate low-level shear.
- **Lower-buoyancy/high-shear examples:** March 26, 2021 and June 18, 2026 have MLCAPE near 230–250 J/kg but 0–6 km shear above 60 kt and 0–1 km SRH around 250–390 m²/s².
- **Strong low-level helicity examples:** July 18, 2022 has MLCAPE near 237 J/kg with 0–1 km SRH near 299 m²/s² and 0–3 km SRH near 407 m²/s².

These contrasts support retaining multiple environment regimes in the analysis. They do **not** establish local thresholds, causal relationships, or predictive skill. Eight event days are far too few for that, and the current sample is selected by coordinate availability.

## Data and cohort limitations

1. **Spatial coverage is incomplete.** The earlier diagnostic run used 24 points across 10 tracks and 9 event days. The current expanded manifest has 46 points across 16 tracks and 14 event days; six of the 22 track records still have no defensible spatial sample point. The expanded profiles have not yet been processed.
2. **The earlier main composite has eight time-anchored event days.** The current 18-day register contains 18 time-anchored tracks and four context-only tracks (two radar-context-only, one report-time-only, one event-day-only). The new composite will be rebuilt from the expanded profile artifact.
3. **Timing quality varies.** The cohort contains verified/approximate occurrence windows, radar-context-only times, report-time-only records, and event-day-only records. Radar/report timestamps are not equivalent to tornado touchdown times.
4. **Cohort verification is not complete.** Structural integrity passes, but source-level event truth and some track georeferencing remain open. The IEM LSR archive is incomplete and is used as a screening aid, not as definitive event truth.
5. **ERA5 is a 0.25° reanalysis.** It describes the synoptic/mesoscale environment and cannot resolve tornado-scale circulations or damage-path intensity.
6. **The control cohort is not yet validated.** Twenty-six non-tornadic severe-weather candidates have been assembled from the 30-case severe manifest. The first IEM LSR screen found two matched funnel-cloud reports and zero matched explicit tornado-type LSR rows, but none is yet labeled a confirmed non-tornadic control. The corrected 30-case group comparison is in progress; the prior run is retained only as a processing artifact, not as comparative evidence.

## Processing corrections and QA

- Corrected the MetPy parcel API handling: use `mixed_parcel` for the 100-hPa mixed-layer parcel and capture the source index from `most_unstable_parcel`. This restored MLCAPE/MLCIN and MUCAPE/MUCIN.
- Added a regression test ensuring hourly samples are averaged within track, tracks are equally weighted within event day, and report-time-only/event-day-only samples are not pooled into the time-anchored composite.
- Added diagnostic coverage QA for core thermodynamic and kinematic fields.
- Added a cached ERA5 GRIB dataset reader keyed by case/day to avoid reopening the same pressure/surface GRIB pair for every point/time.

## Next work to close the tornado research phase

1. Query the NOAA/NCEI Event Footprint Catalog for 2010-current tracks. Its annual tornado GeoJSON outputs are based primarily on NWS Damage Assessment Toolkit surveys and supplemented by Storm Events Database records. Inspect each feature's source and geometry type before adding it. Documentation: https://www.ncei.noaa.gov/products/event-footprint-catalog.
2. Finish the IEM LSR screening for the 26 control candidates, then verify all potential tornado matches against NWS/NCEI source records.
3. Georeference remaining tracks only where official survey/PNS/Storm Data/EFC sources support a location; do not force complete spatial coverage.
4. Add PWAT and DCAPE to the diagnostic suite and independently validate a subset of ERA5 profiles against observed soundings.
5. Build the equal-event-day tornado vs. non-tornadic severe comparison only after the control labels and coverage audits pass.
6. Expand the historical sample beyond 16 event days before considering local climatological thresholds or real-time analog probabilities.

**Bottom line:** the first-pass ERA5 extraction and environmental calculations now work across the expanded spatial subset. The main remaining blockers are cohort completeness, georeferencing, control validation, and independent sounding validation—not the core calculation pipeline.
