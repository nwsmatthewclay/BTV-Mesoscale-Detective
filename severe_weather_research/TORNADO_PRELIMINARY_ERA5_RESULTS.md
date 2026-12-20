# BTV Tornado Environment — Preliminary ERA5 Results

Updated: 2026-12-20  
Status: **expanded first-pass MetPy diagnostics complete for 14 spatially sampled event days; the 18-event-day cohort remains incomplete**

## Executive status

The expanded ERA5 profile extraction and MetPy diagnostic workflow now complete successfully on the current coordinate-available subset.

- Provisional BTV-CWA cohort: **18 event days / 22 individual tornado tracks**.
- Spatial sample manifest: **46 points across 16 tracks and 14 event days**.
- Six tracks across four event days have no defensible spatial sample point and are not represented in the current diagnostic composite: June 1, 2004 (one track), June 9, 2004 (two tracks), July 8, 2004 (one track), and July 18, 2008 (two tracks).
- Profile extraction: **24,273 vertical-profile rows**, 221 point/time samples, 16 tracks, 14 event days, 32 unique GRIB files opened, and zero extraction errors.
- MetPy diagnostics: **77 primary track-hour rows** and **616 separate 3x3-neighborhood sensitivity rows**.
- QA: **100% valid coverage for every reported diagnostic field**, zero calculation errors, zero kinematic review flags, and no QA failures.
- All 77 primary samples are time-anchored. Report-time-only, radar-context-only and event-day-only cases remain outside the touchdown-environment composite until defensible spatial sampling is available.
- The July 26, 2011 Lemington, VT-to-Colebrook, NH track is included as a BTV-CWA border event. It is distinct from the separate Kirkland/Oneida County NY tracks documented by NWS Binghamton, which remain excluded.

The successful workflow run is [GitHub Actions run 50671659728](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50671659728). The diagnostic artifact is [btv-tornado-era5-diagnostics](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50671659728/artifacts/17383504574).

## Event-day mean diagnostics — sampled time-anchored cases

Hourly values are averaged within each track first, then track means are averaged equally within each event day. Each event day contributes one row to the cross-case distribution, including days with two tracks. Values are environmental means over the sampled time window, not instantaneous observations at tornado touchdown.

| Event day | Tracks | SBCAPE (J/kg) | MLCAPE (J/kg) | MUCAPE (J/kg) | PWAT (mm) | DCAPE (J/kg) | 0–1 km shear (kt) | 0–3 km shear (kt) | 0–6 km shear (kt) | 0–1 km SRH (m²/s²) | 0–3 km SRH (m²/s²) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2009-05-09 | 1 | 599 | 330 | 604 | 26.8 | 409 | 17.8 | 41.0 | 61.1 | 135 | 250 |
| 2009-07-16 | 1 | 1,413 | 1,044 | 1,605 | 28.9 | 773 | 15.3 | 25.8 | 33.3 | 94 | 125 |
| 2010-06-05 | 1 | 1,611 | 559 | 1,611 | 28.6 | 532 | 14.1 | 30.8 | 44.4 | 60 | 120 |
| 2010-08-03 | 1 | 568 | 600 | 717 | 41.3 | 572 | 21.1 | 23.9 | 37.2 | 150 | 173 |
| 2011-07-26 | 1 | 677 | 401 | 746 | 26.9 | 390 | 12.2 | 18.7 | 31.9 | 44 | 68 |
| 2012-05-29 | 1 | 1,196 | 1,244 | 1,496 | 38.0 | 675 | 14.9 | 36.1 | 47.9 | 117 | 177 |
| 2021-03-26 | 1 | 228 | 232 | 426 | 25.3 | 326 | 35.1 | 43.5 | 64.1 | 250 | 265 |
| 2022-07-18 | 2 | 660 | 237 | 680 | 53.7 | 217 | 33.0 | 31.3 | 37.2 | 299 | 407 |
| 2023-07-13 | 1 | 1,626 | 630 | 1,673 | 36.7 | 785 | 25.2 | 28.6 | 30.2 | 144 | 214 |
| 2024-08-11 | 1 | 899 | 229 | 899 | 26.4 | 296 | 16.6 | 18.7 | 42.4 | 87 | 91 |
| 2025-06-10 | 1 | 742 | 387 | 763 | 30.3 | 464 | 17.3 | 24.3 | 47.3 | 81 | 105 |
| 2026-04-16 | 1 | 54 | 512 | 948 | 32.4 | 530 | 22.8 | 42.9 | 54.8 | 89 | 198 |
| 2026-05-29 | 1 | 28 | 12 | 52 | 18.5 | 376 | 28.4 | 41.5 | 75.8 | 186 | 265 |
| 2026-06-18 | 2 | 296 | 270 | 411 | 40.3 | 354 | 39.8 | 49.1 | 64.4 | 392 | 486 |

SRH uses the ERA5-derived Bunkers right mover. Shear is vector bulk shear. DCAPE uses MetPy's saturated descending-parcel method; the accompanying minimum parcel temperature is the minimum along the returned descending parcel trace.

## Fourteen-event time-anchored distribution

| Parameter | Median | Interquartile range |
|---|---:|---:|
| SBCAPE | 669 J/kg | 364–1,121 J/kg |
| MLCAPE | 394 J/kg | 245–590 J/kg |
| MUCAPE | 755 J/kg | 623–1,359 J/kg |
| PWAT | 29.6 mm | 26.8–37.7 mm |
| DCAPE | 436 J/kg | 359–562 J/kg |
| 0–1 km bulk shear | 19.4 kt | 15.6–27.6 kt |
| 0–3 km bulk shear | 31.1 kt | 24.7–41.4 kt |
| 0–6 km bulk shear | 45.9 kt | 37.2–59.6 kt |
| 0–1 km SRH | 126 m²/s² | 87–177 m²/s² |
| 0–3 km SRH | 187 m²/s² | 121–261 m²/s² |
| Surface LCL height | 537 m AGL | 332–698 m AGL |
| 0–3 km lapse rate | 6.64 °C/km | 5.78–7.05 °C/km |
| 700–500 hPa lapse rate | 5.86 °C/km | 5.69–6.21 °C/km |

## Spatial representativeness — 3x3 sensitivity

The 616 neighborhood rows provide eight surrounding grid cells plus the central grid cell for the 77 primary track-hour samples. Comparing the central nearest-gridpoint value with the 3x3 neighborhood mean:

| Parameter | Median absolute difference | 90th percentile |
|---|---:|---:|
| SBCAPE | 9.4% | 43.2% |
| MLCAPE | 9.8% | 72.9% |
| MUCAPE | 7.9% | 25.6% |
| PWAT | 0.7% | 3.1% |
| DCAPE | 3.4% | 13.3% |
| 0–1 km shear | 2.7% | 6.2% |
| 0–3 km shear | 1.2% | 4.3% |
| 0–6 km shear | 0.6% | 2.2% |
| 0–1 km SRH | 4.4% | 13.3% |
| 0–3 km SRH | 2.9% | 9.2% |

CAPE is notably more spatially variable than PWAT or deep-layer shear in this sample. This supports retaining the neighborhood sensitivity product alongside the nearest-gridpoint result; it does not establish that the 3x3 mean is inherently more representative of the tornado environment.

## Preliminary interpretation — descriptive only

The 14 sampled event days span multiple environmental regimes:

- Some cases have appreciable buoyancy with moderate shear, such as July 16, 2009 and May 29, 2012.
- Several cases have modest or very small surface-based buoyancy but stronger shear/helicity, including March 26, 2021, May 29, 2026 and June 18, 2026.
- PWAT ranges widely across cases, and the neighborhood analysis suggests it is spatially more stable than CAPE at the ERA5 grid scale.
- The 0–1 km SRH values vary substantially, including negative individual track-hour values. Those values should be retained with sign rather than clipped; event-day averages are not a substitute for examining the hourly hodographs and storm-motion assumptions.

These patterns justify preserving multiple environmental regimes in later analysis. They do **not** establish local thresholds, causal relationships, tornado probabilities, or predictive skill. The sample is small and selected by spatial availability.

## Cohort and data limitations

1. **The diagnostic set is not the full 18-day cohort.** Six tracks across four event days have no defensible spatial point. The current 14-day results cannot be presented as a complete BTV tornado climatology.
2. **Four unsampled days have different timing quality.** June 1, 2004 is report-time-only; June 9, 2004 has two radar-context-only tracks; July 8, 2004 is event-day-only; July 18, 2008 has two approximate occurrence-window tracks but no digitized endpoints. These should remain separate until spatial evidence is available.
3. **The cohort is still provisional.** Some historical cases require additional source-level review and the EFC/NWS track crosswalk must remain explicit. The 2011 Lemington event must not be conflated with the separate Kirkland/Oneida County tracks outside the BTV CWA.
4. **Controls are not validated.** Twenty-six candidate severe-weather control dates have been assembled, but none should be labeled a confirmed non-tornadic control until independently screened against NWS/NCEI sources. Absence of a tornado LSR is not proof of no tornado.
5. **ERA5 is a 0.25° reanalysis.** It describes synoptic/mesoscale environments and cannot resolve tornado-scale circulations or damage-path intensity. Pressure-level vertical spacing is relatively coarse; the 0–6 km wind profiles are interpolated to a 250-m grid for calculation, which does not create new observed vertical information.
6. **Independent validation remains outstanding.** A subset of profiles should be compared with nearby observed soundings, with station distance, launch time, and representativeness limitations documented.

## Processing and QA notes

- Fixed MetPy 1.7.1 API compatibility for precipitable water and downdraft CAPE.
- Added regression tests for shear, SRH, PWAT, DCAPE, and retaining thermodynamics when kinematic depth is inadequate.
- Kinematic failures are now isolated from thermodynamic diagnostics and explicitly flagged for review.
- Track-hour samples are averaged within tracks, then tracks are weighted equally within event days.
- The 3x3 neighborhood output remains a separate sensitivity sample and is not pooled into the primary event-day composite.
- The diagnostic QA summary reports all 77 primary rows valid for all diagnostic fields, with zero calculation errors and zero kinematic review rows.

## Next research gates

1. Independently validate selected ERA5 profiles against observed soundings.
2. Finish source-level cohort and geographic QA, especially the historical 2004 and 2008 cases.
3. Obtain defensible spatial points for the six unsampled tracks where official sources support them; do not invent centroids.
4. Complete independent screening and labeling of the non-tornadic severe control cohort.
5. Only after control labels and coverage audits pass, build the equal-event-day tornado-versus-severe comparison.
6. Keep all outputs descriptive until the sample is larger and validation supports stronger conclusions.

**Bottom line:** the MetPy calculation pipeline is now functioning end-to-end and produces a QA-passing 14-event spatial subset with thermodynamic, moisture, downdraft, and kinematic diagnostics. The remaining scientific blockers are cohort completeness, independent profile validation, and control-case verification—not the core MetPy calculation pipeline.
