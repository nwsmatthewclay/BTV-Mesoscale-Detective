# Independent IGRA–ERA5 Validation Results

Updated: December 21, 2026

## Executive summary

The first independent observed-sounding comparison is complete. NOAA/NCEI IGRA v2.2 profiles were parsed and checked, ERA5 profiles were extracted at the candidate station coordinates and launch times, and both scalar diagnostics and vertical profiles were compared.

- **Expanded comparison completed:** 56 IGRA soundings (40 historical + 16 recent 2026) produced 16 matched station/coordinate/time rows across eight tornado event days. These comprise eight primary rows (six actual-release matches and two explicitly labeled timing proxies), plus timing, station, and historical-coordinate sensitivities.
- All 16 matched rows passed thermodynamic and kinematic status checks. The historical archive passed thermodynamic QA for 40/40 soundings and kinematic coverage for 39/40; Albany 2012-05-29 00Z remains a source-profile review because of a 2,119 m low-level wind gap.
- The eight primary event-day comparisons include June 1, June 9, and July 8, 2004; July 18, 2008; July 26, 2011; May 29, 2012; July 18, 2022; and May 29, 2026. June 1 and June 9, 2004 lack IGRA release minutes and use 23Z timing proxies.
- The candidate stations are approximately 93–151 miles from their associated tornado locations. These profiles support calculation validation and broad environmental consistency checks, not collocated storm-inflow validation.
- The candidate stations are approximately 93–151 miles from their associated tornado locations. These profiles support calculation validation and broad environmental consistency checks, not collocated storm-inflow validation.

The results are encouraging for profile temperature and wind calculations, but moisture and selected parcel diagnostics show larger differences. The sample is too small and too distant to establish operational accuracy or local tornado-environment thresholds.

## Data and matching design

### IGRA sample

- Updated historical archive: 40 soundings extracted from the full-period archives for Maniwaki, Gray, and Albany, including eight new Maniwaki launches across June 1–2 and July 8–9, 2004.
- Recent 2026 archive: 16 soundings parsed from the NOAA/NCEI recent-data archives for Maniwaki, Albany, Gray, and Buffalo.
- The completed 16-row comparison uses the 56-sounding source archive and includes eight primary event-day matches plus eight sensitivity/alternate-station rows.
- The fixed-width parser retains level types and quality flags, converts pressure/temperature/dewpoint/wind units, handles 00Z release-time rollover, anchors the surface level at 0 m AGL, and retains height-only wind levels for kinematic calculations.
- The expanded historical QA pass found 40/40 thermodynamic calculation passes and 39/40 kinematic coverage passes. Albany 2012-05-29 00Z is held from kinematic comparison because its largest low-level wind gap is 2,119 m; all eight new Maniwaki 2004 soundings passed both profile checks.

### ERA5 matching

The expanded station comparison now covers eight primary event days and 16 total match rows. The three added 2004 Maniwaki cases are represented with explicit timing proxies or actual launch times, and historical Maniwaki-coordinate sensitivities are retained for June 1, June 9, and July 8. The separate Albany historical-coordinate sensitivity and alternate-station comparison are also preserved.

| Event day | Primary station | Approx. station-to-event distance | ERA5 time offset |
|---|---|---:|---:|
| 2004-06-01 | Maniwaki | 121 mi | 23Z timing proxy; release minute missing |
| 2004-06-09 | Maniwaki | 124 mi | 23Z timing proxy; release minute missing |
| 2004-07-08 | Maniwaki | 147 mi | 15 min before actual 23:15Z release |
| 2008-07-18 | Gray | 143 mi | 8 min before launch |
| 2011-07-26 | Gray | 93 mi | 18 min before launch |
| 2012-05-29 | Gray | 113 mi | nominal ERA5 hour equals launch minute |
| 2022-07-18 | Gray | 151 mi | 19 min before launch |
| 2026-05-29 | Maniwaki | 115 mi | 17 min before launch |

Nearest ERA5 gridpoint offsets from the current inventory coordinates range from about 4.1 to 13.6 km. ERA5 gridpoint terrain differs from the listed station elevation by roughly -35 to +55 m in these matches.


### Added 2004 station matches — now included in the completed comparison

| Event day | Primary station | Distance | Event window (UTC) | Sounding / ERA5 match |
|---|---|---:|---|---|
| 2004-06-01 | Maniwaki | 121 mi | 22:05–22:08Z | RELTIME missing; 23Z proxy primary, 00Z sensitivity |
| 2004-06-09 | Maniwaki | 124 mi | 20:15–20:45Z | RELTIME missing; 23Z proxy primary, 00Z sensitivity |
| 2004-07-08 | Maniwaki | 147 mi | 19:15–19:20Z | Actual IGRA release 23:15Z July 8; 23Z primary (15 min before), 00Z sensitivity (45 min after) |

The current official IGRA station inventory lists Montreal CAM00071627 only through 1995, so it cannot supply 2004 soundings. The undated historical Maniwaki coordinate (46.3830 N, 75.9670 W; 170 m) is retained as a sensitivity for all three 2004 event days; no dated move record establishes when that location applied.

## Historical station-location audit

The IGRA station-history archive contains location records that do not always agree with the current station inventory. The audit deliberately does not overwrite station coordinates; it exposes the discrepancy and runs selected alternatives as sensitivity-only comparisons.

| Station | Current inventory location/elevation | Historical metadata location/elevation | Difference | Treatment |
|---|---|---|---:|---|
| Maniwaki | 46.1417, -76.0811; 199 m | 46.3830, -75.9670; 170 m | 28.2 km | No dated move record establishes when the historical coordinates applied; retained as a sensitivity for the 2004 June 1, June 9, and July 8 cases. |
| Albany | 42.7500, -73.8000; 88 m | 42.7000, -73.8333; 93 m | 6.2 km | A 1997 STATION MOVED record is retained as a sensitivity only; same-day metadata also contains a different coordinate record. |
| Gray | 43.8925, -70.2572; 124.5 m | 47.8925, about -70.2578; about 123 m | 444.8 km | Historical latitude is inconsistent with the current inventory; an opening record is flagged questionable. It is not used for ERA5 matching. |

The Albany historical coordinate snaps to the same 0.25-degree ERA5 grid cell as the current inventory coordinate, so its ERA5 profile is effectively unchanged. The Maniwaki alternative moves the ERA5 sample one grid row north; the refreshed comparison tests this sensitivity across all three 2004 event days.

For the 2004 Maniwaki case, switching from the current to the historical metadata coordinate changes the ERA5 diagnostics by approximately:

- PWAT: -2.79 mm
- 700–500 hPa lapse rate: -0.30 °C/km
- 0–3 km shear: +1.20 kt
- 0–6 km shear: +2.11 kt
- 0–1 km SRH: -2.57 m²/s²

This is why the historical-location scenario remains visible instead of silently replacing the current inventory location.

## Scalar diagnostic comparison

The following statistics use the **eight primary event-day rows** (six actual-release matches plus two timing-proxy matches). Timing-sensitivity, alternate-station, and historical-location rows are excluded. Bias is ERA5 minus IGRA.

| Diagnostic | Bias | MAE | RMSE |
|---|---:|---:|---:|
| SBCAPE | -31 J/kg | 100 J/kg | 141 J/kg |
| MLCAPE | -6 J/kg | 37 J/kg | 61 J/kg |
| MUCAPE | -141 J/kg | 218 J/kg | 416 J/kg |
| PWAT | +1.48 mm | 2.10 mm | 2.76 mm |
| DCAPE | -118 J/kg | 121 J/kg | 205 J/kg |
| 700–500 hPa lapse rate | +0.01 °C/km | 0.12 °C/km | 0.13 °C/km |
| 0–1 km bulk shear | -2.45 kt | 7.70 kt | 9.74 kt |
| 0–3 km bulk shear | -3.45 kt | 5.21 kt | 5.61 kt |
| 0–6 km bulk shear | -1.26 kt | 4.16 kt | 5.34 kt |
| 0–1 km SRH | -3 m²/s² | 52 m²/s² | 66 m²/s² |
| 0–3 km SRH | -1 m²/s² | 78 m²/s² | 91 m²/s² |

The 700–500 hPa lapse rate and PWAT agree relatively well in this small sample. MUCAPE and DCAPE show larger differences, as do SRH values. These differences can reflect the reanalysis grid, vertical resolution, parcel definition, station representativeness, and time matching; they should not be attributed to a single calculation error without further testing.

## Vertical profile comparison

A reproducible profile-level comparison now accompanies the scalar diagnostics.

- Temperature, dewpoint, relative humidity, U/V wind, and AGL height are paired at ERA5 pressure levels using linear interpolation in log-pressure space.
- No pressure extrapolation is performed.
- Wind components are also compared at 250, 500, 1,000, 1,500, 3,000, 5,000, and 6,000 m AGL.
- Height interpolation is rejected when the bracketing IGRA wind-level gap exceeds 1,500 m.
- Historical-location sensitivity rows re-reference IGRA heights using the corresponding historical metadata elevation before pairing.

For the eight primary event-day cases, the pressure-level comparison contains 232 attempted level pairs; the valid-pair count varies by variable:

| Variable | Valid level pairs | Bias | MAE | RMSE |
|---|---:|---:|---:|---:|
| Temperature | 215 | +0.05 °C | 0.79 °C | 1.14 °C |
| Dewpoint | 215 | +0.69 °C | 3.55 °C | 5.82 °C |
| Relative humidity | 72 | +6.36 percentage points | 15.08 points | 21.16 points |
| U wind | 215 | +0.06 m/s | 1.92 m/s | 2.57 m/s |
| V wind | 215 | +0.20 m/s | 2.02 m/s | 2.68 m/s |
| AGL height | 215 | +4 m | 37 m | 44 m |

At the seven fixed AGL heights, there are 56 paired wind levels across the eight primary cases:

| Component | Bias | MAE | RMSE |
|---|---:|---:|---:|
| U wind | +0.39 m/s | 2.09 m/s | 2.89 m/s |
| V wind | +0.14 m/s | 2.28 m/s | 2.89 m/s |

The exact-release-time subset contains six event days (July 8, 2004; July 18, 2008; July 26, 2011; May 29, 2012; July 18, 2022; and May 29, 2026). In this subset, temperature MAE is 0.82 °C, dewpoint MAE is 3.17 °C, pressure-level U/V wind MAE is 1.96/2.23 m/s, and fixed-height U/V wind MAE is 2.25/2.52 m/s.

Temperature agreement is strongest in the middle troposphere: across the eight primary cases, pressure-layer temperature MAE is 1.12 °C from the surface to 850 hPa, 0.65 °C from 850–500 hPa, 0.42 °C from 500–300 hPa, and 0.88 °C from 300–100 hPa. Dewpoint MAE increases aloft (1.45, 2.94, 3.57, and 5.94 °C across the same layers), which warrants attention in subsequent moisture-profile and parcel-diagnostic work.

These are level-pair statistics, not 232 independent atmospheric cases. Multiple levels from one sounding are vertically correlated, and only eight event days are represented.

## Interpretation and limitations

1. The profile calculations are behaving consistently enough to support continued research, particularly for temperature and wind components.
2. Moisture differences are larger than temperature differences. This is a plausible contributor to the larger CAPE/DCAPE discrepancies and deserves further scrutiny.
3. The historical location audit demonstrates that current station coordinates are not always a safe proxy for historical launch locations. The two location alternatives remain sensitivities, not verified relocations.
4. Stations are 93–151 miles from the associated tornadoes. This comparison does not validate the local storm inflow environment.
5. ERA5 is a 0.25-degree reanalysis with coarser vertical structure than an observed sounding. These comparisons are calculation and broad-environment checks, not a claim that ERA5 should reproduce every observed level exactly.
6. The sample is small and event-selected. There is no verified matched non-tornadic control sample in this analysis.
7. No operational thresholds, probabilities, or warning guidance are inferred.

## Reproducible outputs

The final workflow artifact contains:

- `igra_era5_station_comparison.csv` — scalar diagnostic comparisons and match metadata.
- `era5_station_profiles.csv` — extracted ERA5 station profiles.
- `igra_era5_pressure_level_pairs.csv` and `igra_era5_pressure_level_summary.csv`.
- `igra_era5_wind_height_pairs.csv` and `igra_era5_wind_height_summary.csv`.
- `igra_era5_profile_match_counts.csv`.

The separate station-history artifact contains the raw event records, match audit, and station-location consistency table.

### Successful workflow runs

- [Historical IGRA acquisition and diagnostic QA](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50676492382)
- [Recent 2026 IGRA acquisition and parser QA](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50676492384)
- [ERA5 station-profile acquisition](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50676872638)
- [IGRA station-history audit](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50678033447)
- [Final matched and vertical-profile comparison](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50678503528)
- [Expanded 56-sounding / 16-row station comparison](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50851263437) — [artifact 17459940903](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50851263437/artifacts/17459940903)

## Next research gates

1. Add more independent observed profiles and nearby stations where actual launches exist.
2. Investigate the Maniwaki historical coordinate discrepancy using independent station-history sources before assigning a definitive historical location.
3. Expand vertical moisture-profile review and determine whether CAPE/DCAPE differences are driven by moisture, parcel definition, or profile resolution.
4. Add further independent profiles only where a nearby station and defensible launch-time match exist; do not force distant or mismatched soundings into the validation sample.
5. Complete official source review of the severe-weather control candidates before any tornado-versus-control composite inference.


## Follow-on 2004 sounding targets added — December 21, 2026

The expanded tornado-track geolocation enables two additional event-day candidates for independent profile validation:

- **BTV-20040601 — Constable, NY:** NCEI event 5408506; point 44.93333 N, 74.28333 W; 22:05–22:08Z. The nearest usable current-inventory IGRA station is Maniwaki (CAM00071722), approximately 121 mi away. Target 23Z as the primary ERA5 timing proxy and 00Z the following day as sensitivity.
- **BTV-20040708 — Mooers, NY:** NCEI event 5413920; point 44.95000 N, 73.56667 W; 19:15–19:20Z. Maniwaki is approximately 147 mi away. Target 23Z as the primary timing proxy and 00Z the following day as sensitivity.
- **BTV-20040609:** update the event window to 20:15–20:45Z from NCEI events 5408602/5408603; Maniwaki is approximately 124 mi from the mean of the two track centers.
- **BTV-20080718:** existing Gray/Albany sounding comparisons remain applicable; NCEI events 128100/128102 now refine the two tornado-specific track locations and times.

The official IGRA station inventory lists Montreal CAM00071627 only through 1995, so it cannot provide a 2004 sounding. The station-history audit also identifies an undated alternate Maniwaki coordinate 28.2 km from the current inventory position; without a dated move record, that location should be retained as a sensitivity for 2004 comparisons. The historical IGRA acquisition workflow now includes Maniwaki target dates June 1–2 and July 8–9, 2004. Maniwaki RELTIME is missing for June 1 and June 9, so 23Z remains a timing proxy and 00Z a sensitivity point. The July 8 event has a usable 23:15Z release time for the nominal 00Z July 9 sounding; the 23Z ERA5 hour is 15 minutes before launch and 00Z is 45 minutes after. These follow-on comparisons are now complete in the expanded 56-sounding / 16-row station comparison; the earlier 48-sounding / 10-row artifact is retained as a prior baseline, not the current result.


## Historical IGRA archive expansion completed — December 21, 2026

The targeted historical IGRA acquisition completed successfully. The updated artifact contains **40 historical soundings**, including eight additional Maniwaki records for nominal launch dates June 1–2 and July 8–9, 2004. The eight new soundings all passed thermodynamic and kinematic profile QA.

Across all 40 historical soundings:
- Thermodynamic status: 40 pass.
- Kinematic status: 39 pass, 1 review.
- The single review is Albany (USM00072518), nominal 2012-05-29 00Z / actual release 2012-05-28 23:07Z, flagged for an insufficient/discontinuous 0–6 km wind profile (maximum gap 2,119 m). This is a source-profile limitation, not a calculation error.
- Maniwaki 2004-06-01 and 2004-06-09 have missing IGRA RELTIME; 23Z remains a timing proxy and 00Z a sensitivity point.
- Maniwaki's nominal 2004-07-09 00Z sounding has an actual release time of 2004-07-08 23:15Z. The 23Z ERA5 profile is 15 minutes before launch; 00Z is 45 minutes after. The nominal 2004-07-08 00Z sounding launched on July 7 and is not the event-adjacent profile.

The source artifact is [btv-igra-historical-sounding-qa](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50831874904/artifacts/17451582210). The station-coordinate ERA5 acquisition and updated matching/comparison workflow completed successfully. The expanded comparison is [run 50851263437](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50851263437), with [artifact 17459940903](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50851263437/artifacts/17459940903): 16 matched rows across eight event days, all with passing thermodynamic and kinematic status.
