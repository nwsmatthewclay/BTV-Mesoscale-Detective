# BTV Tornado Environment — Preliminary ERA5 Results

Updated: 2026-12-21  
Status: **expanded ERA5 profile extraction and MetPy diagnostics passed for the full 18-event-day / 22-track working cohort**

## Executive status

The expanded ERA5 profile extraction and MetPy diagnostic workflow now complete successfully across all 18 event days and 22 track records. Six previously unsampled historical tracks were geolocated from official NCEI Storm Events records, preserving single-point and endpoint geometries separately.

- Provisional BTV-CWA cohort: **18 event days / 22 individual tornado tracks**.
- Spatial sample manifest: **56 points across all 22 tracks and 18 event days** (17 endpoint pairs / 51 points plus five single-point geometries); zero tracks remain without a sourced sample point.
- Sampling plan: **107 track-hour rows** and **91 event-day composite rows**. All 22 tracks are time-anchored, all 18 event days are represented, and each event-day composite's weights sum to 1.0.
- Profile extraction: **32,683 vertical-profile rows**, 271 point/time samples, 22 tracks, 18 event days, 40 unique GRIB files opened (20 hourly pairs), and zero extraction errors. All 56 spatial points have time rows; 1,849 below-ground rows are flagged.
- MetPy diagnostics: **107 primary track-hour rows** and **856 separate 3x3-neighborhood sensitivity rows**.
- QA: **100% valid coverage for every reported diagnostic field**, zero calculation errors, zero kinematic review flags, and no QA failures.
- All 107 primary samples are time-anchored. No context-only rows are included in the touchdown-environment composite.
- The July 26, 2011 Lemington, VT-to-Colebrook, NH track is included as a BTV-CWA border event. It is distinct from the separate Kirkland/Oneida County NY tracks documented by NWS Binghamton, which remain excluded.

The latest regression-verified full-cohort profile extraction is [GitHub Actions run 50854494714](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50854494714), with [profile artifact 17461696579](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50854494714/artifacts/17461696579). It again produced 32,683 profile rows across 271 point/time samples, 22 tracks, and 18 event days with zero extraction errors; the profile schema now also preserves optional control-report metadata and weights. The latest regression-verified diagnostic rerun, including raw-energy aggregation, floor-count propagation, and the separate control-context code path, is [GitHub Actions run 50854916924](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50854916924), with [diagnostic artifact 17460937018](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50854916924/artifacts/17460937018). It again passed with 107 primary rows, 856 neighborhood rows, zero errors, and zero QA failures.

## Event-day mean diagnostics — sampled time-anchored cases

Hourly values are averaged within each track first, then track means are averaged equally within each event day. Each event day contributes one row to the cross-case distribution, including days with two tracks. Values are environmental means over the sampled time window, not instantaneous observations at tornado touchdown.

| Event day | Tracks | SBCAPE (J/kg) | MLCAPE (J/kg) | MUCAPE (J/kg) | PWAT (mm) | DCAPE (J/kg) | 0–1 km shear (kt) | 0–3 km shear (kt) | 0–6 km shear (kt) | 0–1 km SRH (m²/s²) | 0–3 km SRH (m²/s²) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2004-06-01 | 1 | 138 | 130 | 301 | 25.5 | 138 | 15.7 | 26.7 | 27.4 | 84 | 128 |
| 2004-06-09 | 2 | 1,674 | 760 | 1,767 | 44.5 | 715 | 17.0 | 29.5 | 35.0 | 70 | 141 |
| 2004-07-08 | 1 | 1,802 | 600 | 1,802 | 34.8 | 721 | 10.4 | 17.3 | 32.0 | 12 | 49 |
| 2008-07-18 | 2 | 1,063 | 451 | 1,063 | 40.8 | 429 | 17.9 | 38.4 | 33.7 | 102 | 176 |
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

## Eighteen-event time-anchored distribution

| Parameter | Median | Interquartile range |
|---|---:|---:|
| SBCAPE | 710 J/kg | 364–1,359 J/kg |
| MLCAPE | 426 J/kg | 245–600 J/kg |
| MUCAPE | 831 J/kg | 623–1,577 J/kg |
| PWAT | 31.4 mm | 26.8–39.7 mm |
| DCAPE | 446 J/kg | 359–649 J/kg |
| 0–1 km bulk shear | 17.5 kt | 15.4–24.6 kt |
| 0–3 km bulk shear | 30.2 kt | 24.7–40.3 kt |
| 0–6 km bulk shear | 39.8 kt | 33.4–53.1 kt |
| 0–1 km SRH | 98 m²/s² | 82–148 m²/s² |
| 0–3 km SRH | 174 m²/s² | 121–241 m²/s² |
| Surface LCL height | 491 m AGL | 332–666 m AGL |
| 0–3 km lapse rate | 6.64 °C/km | 5.87–7.02 °C/km |
| 700–500 hPa lapse rate | 5.78 °C/km | 5.43–6.21 °C/km |

## Spatial representativeness — 3x3 sensitivity

The 856 neighborhood rows provide eight surrounding grid cells for each of the 107 primary track-hour samples. Comparing the central nearest-gridpoint value with the 3x3 neighborhood mean:

| Parameter | Median absolute difference | 90th percentile |
|---|---:|---:|
| SBCAPE | 9.6% | 38.2% |
| MLCAPE | 9.4% | 42.0% |
| MUCAPE | 8.8% | 32.3% |
| PWAT | 0.9% | 3.3% |
| DCAPE | 3.6% | 13.1% |
| 0–1 km shear | 3.0% | 8.7% |
| 0–3 km shear | 1.4% | 4.4% |
| 0–6 km shear | 0.9% | 4.1% |
| 0–1 km SRH | 4.7% | 23.7% |
| 0–3 km SRH | 2.9% | 11.1% |

CAPE is notably more spatially variable than PWAT or deep-layer shear in this sample. This supports retaining the neighborhood sensitivity product alongside the nearest-gridpoint result; it does not establish that the 3x3 mean is inherently more representative of the tornado environment.

## Preliminary interpretation — descriptive only

The 18 sampled event days span multiple environmental regimes:

- Some cases have appreciable buoyancy with moderate shear, such as July 16, 2009 and May 29, 2012.
- Several cases have modest or very small surface-based buoyancy but stronger shear/helicity, including March 26, 2021, May 29, 2026 and June 18, 2026.
- PWAT ranges widely across cases, and the neighborhood analysis suggests it is spatially more stable than CAPE at the ERA5 grid scale.
- The 0–1 km SRH values vary substantially, including negative individual track-hour values. Those values should be retained with sign rather than clipped; event-day averages are not a substitute for examining the hourly hodographs and storm-motion assumptions.

These patterns justify preserving multiple environmental regimes in later analysis. They do **not** establish local thresholds, causal relationships, tornado probabilities, or predictive skill. The sample is small and selected by spatial availability.

## Cohort and data limitations

1. **Spatial sampling now covers the full working cohort, but not every track is fully resolved.** All 22 tracks have sourced sample points; 17 have endpoint pairs and five have a single point only. Single-point cases are not full path samples.
2. **Timing confidence varies.** The 22 tracks include verified and approximate occurrence windows/times. The six newly geolocated historical tracks use NCEI local-standard-time values converted to UTC; those times are explicitly marked approximate and source notes preserve the convention.
3. **The cohort is still provisional.** Some historical cases require additional source-level review and the EFC/NWS track crosswalk must remain explicit. The 2011 Lemington event must not be conflated with the separate Kirkland/Oneida County tracks outside the BTV CWA.
4. **Controls are not finalized.** All 26 candidate dates have a tiered disposition. The NCEI screen found no VT/NY tornado record for 21 dates and other-WFO VT/NY tornado records for five; the broader nine-state screen separates five near-field dates, nine broad-region-only dates, and twelve with no regional record. Source review includes seven stronger survey/event-specific findings and 14 limited-scope event/survey narratives. The current disposition is four strict local control candidates (not yet final), six near-miss/rotation/funnel cases, three organized-convection sensitivity cases, six event-summary-only provisional controls, five regional tornado-activity holdouts, one regional microburst holdout, and one broad-region sensitivity-only case. The exact-date NCEI BTV report counts are preserved in the control register. Absence of a tornado LSR or NCEI record is not proof of no tornado.
5. **ERA5 is a 0.25° reanalysis.** It describes synoptic/mesoscale environments and cannot resolve tornado-scale circulations or damage-path intensity. Pressure-level vertical spacing is relatively coarse; the 0–6 km wind profiles are interpolated to a 250-m grid for calculation, which does not create new observed vertical information.
6. **Independent profile validation has a completed first pass, but representativeness remains limited.** The expanded IGRA archive contains 56 soundings (40 historical + 16 recent 2026) and 16 matched station/coordinate/time rows across eight event days. Eight rows are primary comparisons (six actual-release matches and two explicit timing proxies); all 16 rows passed thermodynamic and kinematic status checks. Historical QA is 40/40 thermodynamic passes and 39/40 kinematic coverage passes; one Albany profile remains excluded from kinematic comparison because of a 2,119-m low-level wind gap. Candidate stations are approximately 93–151 miles from the tornado locations, so this validates calculation behavior and broad environmental consistency—not collocated storm inflow or local tornado-scale conditions. Station-history coordinate and launch-time sensitivities remain explicit.

## Processing and QA notes

- Fixed MetPy 1.7.1 API compatibility for precipitable water and downdraft CAPE.
- **December 21 numerical/physical audit:** the prior 856-row neighborhood artifact contained two raw MLCAPE values of -0.8011 J/kg and one raw DCAPE value of -4.9690 J/kg. The diagnostic now preserves each raw SBCAPE/MLCAPE/MUCAPE/DCAPE result, exports a nonnegative energy magnitude, and records a parameter-specific floor-applied flag. CIN and SRH remain signed and are not clipped.
- The latest regression-verified rerun ([run 50854916924](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50854916924); [artifact 17460937018](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50854916924/artifacts/17460937018)) passed all **10 tornado diagnostic regression tests**, processed all 107 primary and 856 neighborhood rows, and reported zero negative exported energy values, zero calculation errors, zero kinematic review rows, and zero QA failures. No primary-row energy value required flooring; the neighborhood output records two MLCAPE floors and one DCAPE floor. Raw energy values now propagate into track and event-day summaries, with floor counts retained at those aggregation levels. The central-point event-day composite is unchanged; the neighborhood sensitivity summary was recalculated using the corrected energy values.
- Added regression tests for shear, SRH, PWAT, DCAPE, and retaining thermodynamics when kinematic depth is inadequate.
- Kinematic failures are now isolated from thermodynamic diagnostics and explicitly flagged for review.
- Track-hour samples are averaged within tracks, then tracks are weighted equally within event days.
- The 3x3 neighborhood output remains a separate sensitivity sample and is not pooled into the primary event-day composite.
- The corrected diagnostic QA summary reports all 107 primary rows valid for all diagnostic fields, with zero negative exported CAPE/DCAPE values, zero calculation errors, zero kinematic review rows, and no QA failures. Raw energy values are retained in track-hour, neighborhood, track-summary, and event-day CSVs; row-level floor flags remain in the hourly/sensitivity files, and track/event-day outputs carry explicit floor counts.

## Next research gates — December 21, 2026

1. **Close the remaining source-level tornado cohort audit.** All 22 tracks have sourced sample points. The five single-point geometries are now individually documented with NCEI, NWS survey, PNS, and LSR source links; no coordinate-bearing endpoints were established, so they remain point-only rather than being artificially extended. Continue reconciling the six historical additions with approximate time/location metadata across NWS surveys, NCEI Storm Events, EFC, and local LSRs.
2. **Finish control adjudication and sampling.** The 26-date pool now has a tiered disposition and source-review crosswalk. Four strict local candidates remain for primary control sampling; 14 limited-scope event/survey narratives and the near-miss/organized-convection cases stay in separate sensitivity groups. Regional-tornado dates remain holdouts. The report-time sampling manifest is now built and passed QA: 85 reports across four strict candidates, no duplicate NCEI IDs, equal 0.25 event-day weights, 15 unique ERA5 hours, and report-to-hour offsets within 30 minutes. The ERA5 profile acquisition, context diagnostics, and separate 18-vs-4 comparison have completed successfully in [run 50856524535](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50856524535), with [control artifact 17462982072](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50856524535/artifacts/17462982072). The control artifact contains 85 report-time samples, 22,185 profile rows, 85 primary diagnostics, and 680 neighborhood sensitivity rows; all diagnostics passed coverage/kinematic QA. The comparison is now reviewed in `TORNADO_CONTROL_ERA5_COMPARISON_REVIEW.md`. Fourteen report rows repeat an identical nearest-gridpoint/ERA5-hour combination; a unique-grid/hour sensitivity produces similar control medians. The comparison remains a pilot because it has only four control event days and the controls are report-time context, not storm-initiation samples.
3. **Maintain the completed ERA5 numerical/physical audit.** Raw-versus-exported CAPE/DCAPE handling, signed CIN/SRH preservation, below-ground flags, profile-depth checks, event-day weighting, and 3x3 sensitivity are now covered by the corrected 107/856 artifact and regression suite. Reopen these gates only if subsequent code changes alter the calculations or QC path.
4. **Document the expanded IGRA validation limits and retain it as a calculation check.** The 56-sounding archive produced 16 matched station/coordinate/time rows across eight event days; eight are primary comparisons (six actual-release matches and two timing proxies), and all 16 matched rows passed thermodynamic and kinematic status checks. Additional nearby/representative soundings would strengthen it, but the current stations cannot validate storm-inflow conditions.
5. **Complete the equal-event-day tornado-versus-severe comparison.** The strict-control register is tiered and the four primary local candidates have source-reviewed severe-report samples. The automated comparison uses 18 tornado event days versus four strict severe-report context days, gives each day equal weight, and reports medians/IQRs/sample sizes only. Keep near-miss, organized-convection, and regional-activity cases separate from the primary comparison.
6. Keep all results descriptive; the 18-day working cohort and ERA5 resolution do not support local thresholds, probabilities, or operational guidance.

**Bottom line:** the working tornado cohort has 18 event days / 22 tracks, 107 primary track-hour rows, and 856 neighborhood sensitivity rows. The corrected MetPy artifact and 10 regression tests pass; the expanded IGRA comparison has 56 soundings and 16 matched rows across eight event days. The five point-only geometry limitations are now documented and no longer block the analysis. The strict-control sample manifest QA is complete. The remaining blockers are source-level cohort/time reconciliation and deciding whether the four provisional strict-local control candidates are defensible enough for a narrowly scoped descriptive comparison—not basic profile extraction, diagnostic calculation, IGRA validation, or the initial comparison pipeline.
