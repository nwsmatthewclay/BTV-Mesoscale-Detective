# BTV Tornado vs. Strict Local Severe-Control ERA5 — Independent QA Review

**Review date:** December 21, 2026  
**Branch:** `feature/btv-tornado-lsr-acquisition`  
**Source workflow:** [Run 50856524535](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50856524535)  
**Artifact:** [btv-tornado-control-era5-profiles-135](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50856524535/artifacts/17462982072)

## 1. Acquisition and profile QA

The four strict-local control *candidates* completed the report-time ERA5 workflow:

- 85 NCEI severe wind/hail reports sampled across four candidate event days, using Thunderstorm Wind magnitudes >=50 kt and Hail >=1.00 in. NCEI documents Storm Events wind magnitudes in knots and hail magnitudes in inches ([bulk CSV format](https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/Storm-Data-Bulk-csv-Format.pdf)).
- 85 report point/time samples and 22,185 extracted vertical-profile rows.
- 12 unique GRIB files opened (six pressure-level/single-level pairs); zero extraction errors.
- All 85 points had a profile; 29 pressure levels were present at each point.
- 1,239 below-ground pressure-level rows were explicitly flagged.
- 85 primary report-context diagnostics and 680 separate 3x3-neighborhood sensitivity rows.
- Zero diagnostic calculation errors, zero kinematic review rows, and 100% valid coverage for all reported diagnostic fields.
- No negative exported CAPE/DCAPE values and no CAPE/DCAPE floor operations were needed in either the primary or neighborhood output.
- All 85 rows remain classified as `report_time_context_only`; none is a storm-initiation or tornado-touchdown sample.

The source workflow, metadata, profile extraction, diagnostics, and comparison steps all completed successfully.

## 2. Sampling structure and duplicate-grid sensitivity

| Candidate day | Reports | Unique nearest-gridpoint / ERA5-hour combinations |
|---|---:|---:|
| BTV002 — 2008-06-10 | 59 | 51 |
| BTV016 — 2022-08-30 | 8 | 6 |
| BTV020 — 2017-05-18 | 16 | 12 |
| BTV024 — 2004-05-18 | 2 | 2 |
| **Total** | **85** | **71** |

Fourteen report rows share a nearest ERA5 gridpoint and valid hour with another report. The primary event-day average gives each report equal weight within its day, then gives each of the four days equal overall weight. This preserves the intended report-sample design, but clustered reports can repeat the same analyzed environment.

A sensitivity calculation first deduplicated identical event-day / nearest-gridpoint / valid-hour combinations, averaged the remaining unique environments within each day, and then gave each day equal weight. The resulting control-group medians were close to the report-weighted medians:

| Parameter | Report-weighted control median | Unique grid-hour control median |
|---|---:|---:|
| SBCAPE (J/kg) | 1,304 | 1,296 |
| MLCAPE (J/kg) | 372 | 377 |
| MUCAPE (J/kg) | 1,318 | 1,344 |
| PWAT (mm) | 38.56 | 38.58 |
| DCAPE (J/kg) | 605 | 599 |
| 0–1 km shear (kt) | 22.14 | 22.18 |
| 0–3 km shear (kt) | 37.28 | 37.37 |
| 0–6 km shear (kt) | 38.98 | 39.03 |
| 0–1 km SRH (m²/s²) | 116.32 | 116.46 |
| 0–3 km SRH (m²/s²) | 194.88 | 193.80 |
| Surface LCL (m AGL) | 1,004 | 975 |

The duplicate-grid/hour sensitivity does not materially change the broad descriptive picture for these four candidate days. It does not address spatial clustering, report representativeness, or the small number of independent event days.

## 3. First descriptive tornado-versus-control comparison

The comparison uses 18 time-anchored tornado event days versus four strict-local severe-control candidate days. Tornado values are event-day composites from the track-hour workflow. Control values are report-time environmental context composites. Each event day receives equal weight in its group; control reports are averaged within their event day first.

| Parameter | Tornado median (IQR) | Control median (IQR) |
|---|---:|---:|
| SBCAPE (J/kg) | 710 (364–1,359) | 1,304 (1,164–1,353) |
| MLCAPE (J/kg) | 426 (245–600) | 372 (317–533) |
| MUCAPE (J/kg) | 831 (623–1,577) | 1,318 (1,164–1,445) |
| PWAT (mm) | 31.35 (26.82–39.71) | 38.56 (32.99–44.05) |
| DCAPE (J/kg) | 446 (359–649) | 605 (476–780) |
| 0–1 km shear (kt) | 17.51 (15.39–24.58) | 22.14 (20.94–23.46) |
| 0–3 km shear (kt) | 30.17 (24.69–40.35) | 37.28 (34.11–39.39) |
| 0–6 km shear (kt) | 39.78 (33.40–53.11) | 38.98 (35.24–41.84) |
| 0–1 km SRH (m²/s²) | 98 (82–148) | 116 (87–151) |
| 0–3 km SRH (m²/s²) | 174 (121–241) | 195 (134–253) |
| Surface LCL (m AGL) | 491 (332–666) | 1,004 (729–1,300) |
| 0–3 km lapse rate (°C/km) | 6.64 (5.87–7.02) | 7.09 (6.73–7.59) |
| 700–500 hPa lapse rate (°C/km) | 5.78 (5.43–6.21) | 5.83 (5.55–6.15) |

### Descriptive signals worth investigating

In this first small sample, the tornado event-day medians are lower for SBCAPE, MUCAPE, PWAT, DCAPE, 0–1/0–3 km shear, SRH, and surface LCL. MLCAPE is broadly similar, 0–6 km shear is nearly identical, and the 700–500 hPa lapse-rate medians are nearly identical. These contrasts are descriptive observations only; they are not tornado discriminators or thresholds.


## 3a. Control-sample neighborhood sensitivity

For each of the 85 report samples, the nearest gridpoint was compared with the mean of the full 3x3 grid neighborhood (nearest cell plus the eight surrounding cells). The neighborhood file stores the eight surrounding cells separately; the nearest-cell primary value was included when calculating the nine-cell mean.

| Parameter | Median absolute difference | 90th-percentile absolute difference | Median absolute difference (%) |
|---|---:|---:|---:|
| SBCAPE | 133 J/kg | 507 J/kg | 14.55% |
| MLCAPE | 35 J/kg | 98 J/kg | 7.50% |
| MUCAPE | 144 J/kg | 528 J/kg | 9.26% |
| PWAT | 0.43 mm | 1.09 mm | 1.10% |
| DCAPE | 21 J/kg | 45 J/kg | 2.42% |
| 0–1 km shear | 0.51 kt | 1.55 kt | 2.18% |
| 0–3 km shear | 0.42 kt | 1.27 kt | 1.18% |
| 0–6 km shear | 0.48 kt | 1.12 kt | 1.27% |
| 0–1 km SRH | 4.67 m²/s² | 11.02 m²/s² | 5.80% |
| 0–3 km SRH | 4.84 m²/s² | 14.46 m²/s² | 3.04% |
| Surface LCL | 57 m | 188 m | 5.11% |
| 0–3 km lapse rate | 0.13 °C/km | 0.42 °C/km | 1.65% |
| 700–500 hPa lapse rate | 0.03 °C/km | 0.07 °C/km | 0.51% |

The control-sample sensitivity has the same broad structure seen in the tornado sample: CAPE is more grid-sensitive than moisture-column, shear, or lapse-rate diagnostics. Relative CAPE differences can become large when the nearest-gridpoint value is small; both absolute and relative differences should be retained. This is a spatial-representativeness sensitivity, not an uncertainty interval or an estimate of forecast error.

## 4. Interpretation limits and required next checks

1. **Four control event days are not a robust control climatology.** The comparison is a pilot descriptive contrast, not a population-level result.
2. **The control days are candidates, not universally certified null events.** Their source review supports specific local non-tornadic severe-weather interpretations, but does not prove every storm or location on each date was tornado-free.
3. **The sample types are not perfectly symmetric.** Tornado samples are time-anchored to documented tornado occurrence windows; controls are NCEI severe-report locations/times. Report times are not storm initiation times, and a report may lag the event.
4. **The control days are spatially heterogeneous.** Reports span multiple counties and storms. ERA5 gridpoint environments at report locations are contextual samples, not a single storm's inflow sounding.
5. **ERA5 resolution remains a major limitation.** The 0.25-degree grid and pressure-level vertical spacing cannot resolve tornado-scale circulations or local terrain/channeling.
6. **No inferential statistics or predictive claims are justified.** Do not calculate operational thresholds, tornado probabilities, causal effects, or forecast skill from this comparison.

### Recommended next gate

Keep this 18-versus-4 comparison as a reproducible pilot baseline. Before promoting it as a scientific result, finish the historical track/time/source audit and decide whether the four candidate control days are sufficiently defensible for a narrowly scoped comparison. If retained, report both report-weighted and unique-grid/hour sensitivity results, and keep near-miss, organized-convection, and regional-tornado cases separate.

## Reproducible output files

The workflow artifact contains the control ERA5 manifest and acquisition log, 85-point spatial audit, 22,185-row vertical-profile file, primary and 3x3 diagnostic files, four event-day context composites, and the tornado-versus-control CSV/JSON/Markdown outputs.
