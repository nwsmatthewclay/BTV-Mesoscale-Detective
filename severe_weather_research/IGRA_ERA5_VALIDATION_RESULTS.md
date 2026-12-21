# Independent IGRA–ERA5 Validation Results

Updated: December 21, 2026

## Executive summary

The first independent observed-sounding comparison is complete. NOAA/NCEI IGRA v2.2 profiles were parsed and checked, ERA5 profiles were extracted at the candidate station coordinates and launch times, and both scalar diagnostics and vertical profiles were compared.

- **Prior completed comparison baseline:** 48 soundings (32 historical + 16 recent 2026) and 10 matched comparison rows.
- **Expanded historical archive:** 40 soundings, including eight additional Maniwaki records for June 1–2 and July 8–9, 2004. Combined with the 16 recent 2026 profiles, the updated source set contains 56 soundings; the expanded station-match comparison is still running.
- **Historical profile QA:** 40/40 thermodynamic passes and 39/40 kinematic passes. The single kinematic review is the existing Albany 2012-05-29 00Z sounding with a 2,119 m low-level wind gap.
- Five primary event-day comparisons have actual IGRA release times within 19 minutes of the ERA5 analysis time. The 2004 Maniwaki release minute is missing, so its 23Z analysis is explicitly treated as a timing proxy, not an exact launch match.
- The candidate stations are approximately 93–151 miles from their associated tornado locations. These profiles support calculation validation and broad environmental consistency checks, not collocated storm-inflow validation.

The results are encouraging for profile temperature and wind calculations, but moisture and selected parcel diagnostics show larger differences. The sample is too small and too distant to establish operational accuracy or local tornado-environment thresholds.

## Data and matching design

### IGRA sample

- Updated historical archive: 40 soundings extracted from the full-period archives for Maniwaki, Gray, and Albany, including eight new Maniwaki launches across June 1–2 and July 8–9, 2004.
- Recent 2026 archive: 16 soundings parsed from the NOAA/NCEI recent-data archives for Maniwaki, Albany, Gray, and Buffalo.
- The prior 10-row comparison used 32 historical plus 16 recent soundings. The new 56-sounding comparison has not completed yet.
- The fixed-width parser retains level types and quality flags, converts pressure/temperature/dewpoint/wind units, handles 00Z release-time rollover, anchors the surface level at 0 m AGL, and retains height-only wind levels for kinematic calculations.
- The expanded historical QA pass found 40/40 thermodynamic calculation passes and 39/40 kinematic coverage passes. Albany 2012-05-29 00Z is held from kinematic comparison because its largest low-level wind gap is 2,119 m; all eight new Maniwaki 2004 soundings passed both profile checks.

### ERA5 matching

The prior completed ERA5 station acquisition covered seven UTC dates and eight original station/time matches, plus two historical-coordinate sensitivities (10 comparison rows). The updated manifest adds June 1 and July 8, 2004, refines the June 9 event window, and carries historical Maniwaki-coordinate sensitivities for all three 2004 dates. The refreshed station acquisition and comparison are pending.

| Event day | Primary station | Approx. station-to-event distance | ERA5 time offset |
|---|---|---:|---:|
| 2004-06-09 | Maniwaki | 124 mi | 23Z proxy; IGRA release minute missing |
| 2008-07-18 | Gray | 143 mi | 8 min before launch |
| 2011-07-26 | Gray | 93 mi | 18 min before launch |
| 2012-05-29 | Gray | 113 mi | nominal ERA5 hour equals launch minute |
| 2022-07-18 | Gray | 151 mi | 19 min before launch |
| 2026-05-29 | Maniwaki | 115 mi | 17 min before launch |

Nearest ERA5 gridpoint offsets from the current inventory coordinates range from about 4.1 to 13.6 km. ERA5 gridpoint terrain differs from the listed station elevation by roughly -35 to +55 m in these matches.


### Follow-on 2004 station matches (pending updated ERA5 acquisition)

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

The following statistics use the **six primary event-day rows only**. Timing-sensitivity, alternate-station, and historical-location rows are excluded. Bias is ERA5 minus IGRA.

| Diagnostic | Bias | MAE | RMSE |
|---|---:|---:|---:|
| SBCAPE | -10 J/kg | 102 J/kg | 146 J/kg |
| MLCAPE | +12 J/kg | 30 J/kg | 52 J/kg |
| MUCAPE | -159 J/kg | 262 J/kg | 475 J/kg |
| PWAT | +2.39 mm | 2.39 mm | 3.09 mm |
| DCAPE | -112 J/kg | 116 J/kg | 208 J/kg |
| 700–500 hPa lapse rate | 0.00 °C/km | 0.10 °C/km | 0.12 °C/km |
| 0–1 km bulk shear | -2.59 kt | 9.58 kt | 11.18 kt |
| 0–3 km bulk shear | -5.20 kt | 5.20 kt | 5.63 kt |
| 0–6 km bulk shear | -2.14 kt | 4.43 kt | 5.80 kt |
| 0–1 km SRH | -14 m²/s² | 59 m²/s² | 74 m²/s² |
| 0–3 km SRH | -24 m²/s² | 81 m²/s² | 95 m²/s² |

The 700–500 hPa lapse rate and PWAT agree relatively well in this small sample. MUCAPE and DCAPE show larger differences, as do SRH values. These differences can reflect the reanalysis grid, vertical resolution, parcel definition, station representativeness, and time matching; they should not be attributed to a single calculation error without further testing.

## Vertical profile comparison

A reproducible profile-level comparison now accompanies the scalar diagnostics.

- Temperature, dewpoint, relative humidity, U/V wind, and AGL height are paired at ERA5 pressure levels using linear interpolation in log-pressure space.
- No pressure extrapolation is performed.
- Wind components are also compared at 250, 500, 1,000, 1,500, 3,000, 5,000, and 6,000 m AGL.
- Height interpolation is rejected when the bracketing IGRA wind-level gap exceeds 1,500 m.
- Historical-location sensitivity rows re-reference IGRA heights using the corresponding historical metadata elevation before pairing.

For the six primary event-day cases, the pressure-level comparison contains 175 attempted level pairs; the valid-pair count varies by variable:

| Variable | Valid level pairs | Bias | MAE | RMSE |
|---|---:|---:|---:|---:|
| Temperature | 158 | +0.14 °C | 0.83 °C | 1.22 °C |
| Dewpoint | 158 | +1.76 °C | 3.46 °C | 5.80 °C |
| Relative humidity | 72 | +6.36 percentage points | 15.08 points | 21.16 points |
| U wind | 158 | -0.06 m/s | 2.01 m/s | 2.66 m/s |
| V wind | 158 | -0.06 m/s | 2.23 m/s | 2.93 m/s |
| AGL height | 158 | +17 m | 38 m | 45 m |

At the seven fixed AGL heights, there are 42 paired wind levels across the six primary cases:

| Component | Bias | MAE | RMSE |
|---|---:|---:|---:|
| U wind | +0.11 m/s | 2.27 m/s | 3.06 m/s |
| V wind | -0.26 m/s | 2.51 m/s | 3.15 m/s |

The exact-release-time subset excludes the 2004 timing-proxy case and contains five event days. Temperature MAE is 0.85 °C, dewpoint MAE is 3.21 °C, and fixed-height U/V wind MAE is 2.52/2.70 m/s, respectively.

Temperature agreement is strongest in the middle troposphere: pressure-layer temperature MAE is 1.13 °C from the surface to 850 hPa, 0.67 °C from 850–500 hPa, 0.43 °C from 500–300 hPa, and 0.94 °C from 300–100 hPa. Dewpoint differences increase aloft, which warrants attention in subsequent moisture-profile and parcel-diagnostic work.

These are level-pair statistics, not 175 independent atmospheric cases. Multiple levels from one sounding are vertically correlated, and only six event days are represented.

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

## Next research gates

1. Add more independent observed profiles and nearby stations where actual launches exist.
2. Investigate the Maniwaki historical coordinate discrepancy using independent station-history sources before assigning a definitive historical location.
3. Expand vertical moisture-profile review and determine whether CAPE/DCAPE differences are driven by moisture, parcel definition, or profile resolution.
4. Extend independent IGRA–ERA5 comparisons to the newly geolocated June 1, June 9, and July 8, 2004 and July 18, 2008 cases where a suitable station and launch time can be justified; do not force distant or mismatched soundings into the validation sample.
5. Complete official source review of the severe-weather control candidates before any tornado-versus-control composite inference.


## Follow-on 2004 sounding targets added — December 21, 2026

The expanded tornado-track geolocation enables two additional event-day candidates for independent profile validation:

- **BTV-20040601 — Constable, NY:** NCEI event 5408506; point 44.93333 N, 74.28333 W; 22:05–22:08Z. The nearest usable current-inventory IGRA station is Maniwaki (CAM00071722), approximately 121 mi away. Target 23Z as the primary ERA5 timing proxy and 00Z the following day as sensitivity.
- **BTV-20040708 — Mooers, NY:** NCEI event 5413920; point 44.95000 N, 73.56667 W; 19:15–19:20Z. Maniwaki is approximately 147 mi away. Target 23Z as the primary timing proxy and 00Z the following day as sensitivity.
- **BTV-20040609:** update the event window to 20:15–20:45Z from NCEI events 5408602/5408603; Maniwaki is approximately 124 mi from the mean of the two track centers.
- **BTV-20080718:** existing Gray/Albany sounding comparisons remain applicable; NCEI events 128100/128102 now refine the two tornado-specific track locations and times.

The official IGRA station inventory lists Montreal CAM00071627 only through 1995, so it cannot provide a 2004 sounding. The station-history audit also identifies an undated alternate Maniwaki coordinate 28.2 km from the current inventory position; without a dated move record, that location should be retained as a sensitivity for 2004 comparisons. The historical IGRA acquisition workflow now includes Maniwaki target dates June 1–2 and July 8–9, 2004. Maniwaki RELTIME is missing for June 1 and June 9, so 23Z remains a timing proxy and 00Z a sensitivity point. The July 8 event has a usable 23:15Z release time for the nominal 00Z July 9 sounding; the 23Z ERA5 hour is 15 minutes before launch and 00Z is 45 minutes after. These follow-on comparisons are pending; the existing 48-sounding / 10-row comparison results above have not been silently changed.


## Historical IGRA archive expansion completed — December 21, 2026

The targeted historical IGRA acquisition completed successfully. The updated artifact contains **40 historical soundings**, including eight additional Maniwaki records for nominal launch dates June 1–2 and July 8–9, 2004. The eight new soundings all passed thermodynamic and kinematic profile QA.

Across all 40 historical soundings:
- Thermodynamic status: 40 pass.
- Kinematic status: 39 pass, 1 review.
- The single review is Albany (USM00072518), nominal 2012-05-29 00Z / actual release 2012-05-28 23:07Z, flagged for an insufficient/discontinuous 0–6 km wind profile (maximum gap 2,119 m). This is a source-profile limitation, not a calculation error.
- Maniwaki 2004-06-01 and 2004-06-09 have missing IGRA RELTIME; 23Z remains a timing proxy and 00Z a sensitivity point.
- Maniwaki's nominal 2004-07-09 00Z sounding has an actual release time of 2004-07-08 23:15Z. The 23Z ERA5 profile is 15 minutes before launch; 00Z is 45 minutes after. The nominal 2004-07-08 00Z sounding launched on July 7 and is not the event-adjacent profile.

The source artifact is [btv-igra-historical-sounding-qa](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50831874904/artifacts/17451582210). The station-coordinate ERA5 acquisition and the updated matching/comparison workflow are still running; the existing 48-sounding / 10-row comparison results above remain the prior comparison baseline until the new match artifact is complete.
