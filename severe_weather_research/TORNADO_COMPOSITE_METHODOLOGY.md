# BTV Tornado ERA5 Composite Methodology

Status: working methodology for the provisional 18-event-day / 22-track BTV cohort. The expanded MetPy diagnostic run now covers all 18 event days and 22 tracks; this remains a research analysis, not an operational forecast tool.

## 1. Units of analysis and cohort accounting

Keep three distinct units separate:

- **Candidate report dates:** the IEM LSR acquisition manifest contains 17 historical candidate dates and 21 catalog reports. It is intentionally broader than the final BTV ERA5 cohort so candidate reports can be cross-walked and rejected when they fall outside the CWA or do not verify as tornadoes.
- **Independent event days:** the current working ERA5 manifest contains 18 provisional BTV-CWA event days. The July 26, 2011 Lemington, VT-to-Colebrook, NH event is distinct from the two Kirkland/Oneida County NY tracks documented by NWS Binghamton; only the latter are excluded. The two 2026 additions are included.
- **Individual tornado tracks:** the current register contains 22 track records across those 18 event days. Multiple tracks on one day remain separate track records but do not create additional independent synoptic cases.

The cohort remains provisional. NCEI Storm Events now supplies point/track geometry and local-standard-time records for the previously unsampled June 1, 2004, June 9, 2004, July 8, 2004 and July 18, 2008 tracks. The original NWS survey/PNS for June 1 and July 8, 2004 remains a source-review priority; August 3, 2010 also needs primary-source detail checks.

## 2. Evidence and timing classification

Each track row carries an explicit `time_basis`:

| Value | Meaning | Sampling treatment |
|---|---|---|
| `verified_occurrence_window` | Official survey/PNS supports the occurrence window | Nearest ERA5 hour to window midpoint, then -3 to +1 hours |
| `approximate_occurrence_window` | NWS narrative/PNS provides an approximate occurrence window | Same five-hour window, explicitly flagged approximate |
| `approximate_occurrence_time` | One approximate occurrence-time anchor is available | Five-hour window around the nearest ERA5 hour |
| `radar_context_only` | Time describes radar circulation/TVS evolution, not verified touchdown | Full manifest UTC day(s); do not treat radar timing as touchdown time |
| `report_time_only` | Timestamp is an LSR/report/survey time, not a verified occurrence time | Full manifest UTC day(s) |
| `event_day_only` | No defensible occurrence-time anchor is available | Full manifest UTC day(s) |

This prevents report issuance times and radar circulation windows from being silently promoted to tornado occurrence times. Original source notes and confidence fields remain attached to every normalized track.

For the touchdown-environment composite, only `verified_occurrence_window`, `approximate_occurrence_window`, `verified_occurrence_time`, and `approximate_occurrence_time` are considered **time-anchored**. `radar_context_only`, `report_time_only`, and `event_day_only` are written to a separate context dataset and are not pooled into the time-anchored composite.

## 3. Two complementary sampling products

The preparation script produces two tables:

1. **Track-level plan** — one row per track and UTC sample hour. This preserves each track's evidence, timing basis, coordinates and source.
2. **Event-day composite plan** — one row per unique event-day/UTC-hour pair. Overlapping track-hours on the same day are deduplicated. Each event day receives a total composite weight of 1.0, distributed evenly across its unique sampled hours.

Use the event-day plan for event-day composites and case-to-case comparisons. Use the track-level plan for track-specific diagnostics and provenance. Do not allow a day with two tornado tracks to count twice in a composite simply because it has two track records.

For the derived diagnostic tables, apply a second explicit hierarchy: average hourly samples within each track first; average those track means equally within each event day; then calculate the cross-case distribution with one row per event day. This prevents a track with a longer time window or a multi-track event day from dominating the climatological sample.

The composite weights are sampling weights, not probabilities, severity weights, or estimates of tornado occurrence likelihood.

## 4. Spatial sampling and missing track geometry

- Use published start/end coordinates only when both endpoint pairs are present and valid.
- A separately sourced NWS/LSR report coordinate may be retained as a `reported_point`; it is not a surveyed endpoint or track midpoint and must remain distinguishable in all tables.
- Do not infer missing endpoints from a report point, town centroid, radar circulation or county centroid.
- Tracks with distinct published endpoints receive start, midpoint and end samples. Coincident rounded endpoints are represented by one point, not a zero-length track line.
- Report-location-only samples receive one point and a separate 3x3 neighborhood sensitivity sample; they are never treated as a track midpoint.
- Current spatial manifest: **56 points across all 22 tracks and all 18 event days**. Seventeen tracks have published endpoint pairs and five have explicitly labeled single-point geometries. The six previously unsampled tracks were geolocated from NCEI Storm Events records: June 1, 2004 Constable; June 9, 2004 Chippewa Bay and Gouverneur; July 8, 2004 Mooers; and July 18, 2008 North Cambridge EF0 and EF1.
- The single-point locations remain single points; they are not converted into track endpoints or midpoints. The two endpoint pairs are the June 9, 2004 Chippewa Bay track and the July 18, 2008 North Cambridge EF1 track.

## 5. ERA5 diagnostic framework

ERA5 is used to describe the synoptic and mesoscale environment surrounding the event, not to resolve tornado-scale circulations. The current acquisition requests hourly pressure-level and single-level fields. After GRIB integrity and decoding checks, the planned environmental diagnostics include:

- Thermodynamics: SBCAPE, MLCAPE, MUCAPE, CIN, LCL, precipitable water, DCAPE, and low-/mid-level lapse rates.
- First-pass kinematics: Bunkers right/left movers, vector 0–1/0–3/0–6-km bulk shear, and 0–1/0–3-km SRH with positive/negative contributions.
- Synoptic context: 500-hPa height/geopotential and winds, sea-level pressure, surface temperature/dewpoint and low-level moisture.

All derived values must retain units, valid time, source dataset and calculation method. ERA5-derived diagnostics must be clearly distinguished from values quoted in NWS event reviews or SPC mesoanalysis.

**Energy sign and audit convention:** SBCAPE, MLCAPE, MUCAPE, and DCAPE are exported as nonnegative energy magnitudes. Preserve the unmodified MetPy integral in a separate `*_raw_jkg` field and a parameter-specific `*_floor_applied` flag whenever a negative numerical result is floored to 0 J/kg. CIN remains signed. Positive and negative SRH contributions and total SRH remain signed and must never be clipped. QA must verify both that the exported energy values are nonnegative and that any floor operation is traceable to its raw value.

## 6. Planned composite products

The expanded extraction and MetPy diagnostics now run successfully across the full working cohort: **107 primary track-hour rows across 18 event days / 22 tracks**, plus **856 separate 3x3-neighborhood sensitivity rows**. All 18 event days have time-anchored rows and every event-day composite receives a total weight of 1.0. No event day or track is excluded from the current diagnostic run for missing spatial points. With the expanded IGRA–ERA5 comparison now complete (56 soundings; 16 matched rows across eight event days), continue with the following gates. The distant sounding stations support calculation/broad-environment checks, not local storm-inflow validation:

1. Build one event-day environmental time series per case.
2. Create equal-event-day composites for the pre-event environment, using the timing classification above.
3. Produce separate subsets for higher-confidence, time-anchored cases and the broader event-day-only cohort.
4. Compare tornado cases with non-tornadic severe-weather cases only after the corresponding wind/hail cohorts have been independently verified and normalized.
5. Report sample sizes and missingness alongside every composite; do not present the similarity or composite score as a probability.

## 7. Current limitations and next gates

- The 18-event-day / 22-track cohort remains provisional; source QA and geographic crosswalk checks are incomplete.
- The expanded profile artifact contains **32,683 vertical-profile rows and 271 point/time samples** across 22 tracks / 18 event days; 40 unique GRIB files (20 hourly pairs) were opened with zero extraction errors. All 56 spatial points have time rows; 1,849 below-ground rows are flagged rather than silently removed.
- The expanded MetPy diagnostics contain **107 primary track-hour rows and 856 separate 3x3-neighborhood sensitivity rows**. Every reported diagnostic field has 100% valid coverage across the 107 primary rows; zero calculation errors, zero kinematic review flags, and no QA failures.
- All 22 tracks are time-anchored: 10 approximate occurrence windows, six approximate occurrence times, and six verified occurrence windows. No report-time-only, radar-context-only, or event-day-only tracks remain in the current working cohort.
- Event-day diagnostics average hourly values within each track, then average track means equally within each event day. Cross-event distributions use one row per sampled event day.
- Twenty-six candidate severe-weather control dates have been assembled from the 30-case manifest and screened against NCEI in Vermont/New York and across nine Northeast states. Five dates have near-field regional tornado activity within 250 km of KBTV, nine more have only broad-region activity beyond 250 km, and twelve have no Northeast record. None is yet a verified clean control; do not infer control status from the absence of an LSR.
- Expanded independent IGRA–ERA5 calculation validation is complete for 56 soundings and 16 matched station/coordinate/time rows across eight event days (eight primary comparisons plus timing, alternate-station, and historical-location sensitivities). All 16 matched rows passed thermodynamic and kinematic status checks. Candidate stations are distant from the tornado locations, so they test calculation behavior and broad environmental consistency rather than local storm inflow. ERA5 pressure-level spacing and 0.25-degree grid representativeness must also be described alongside any composite.
- No local threshold, probability, or operational guidance has been established.

The expanded IGRA–ERA5 station match is complete. Remaining scientific gates are to finish source-level cohort and geographic QA, revisit the five single-point-only tracks for any additional official survey geometry, complete the strict-control ERA5 comparison as a report-time context analysis, and then decide whether the evidence supports a limited descriptive comparison. The 26-candidate control register remains tiered; the four strict local candidates are still candidates rather than universally verified null events.
