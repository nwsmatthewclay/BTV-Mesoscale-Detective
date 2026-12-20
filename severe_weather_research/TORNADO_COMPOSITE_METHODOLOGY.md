# BTV Tornado ERA5 Composite Methodology

Status: working methodology for the provisional 18-event-day / 22-track BTV cohort. The first expanded MetPy diagnostic run is complete for the coordinate-available subset; this remains a research analysis, not an operational forecast tool.

## 1. Units of analysis and cohort accounting

Keep three distinct units separate:

- **Candidate report dates:** the IEM LSR acquisition manifest contains 17 historical candidate dates and 21 catalog reports. It is intentionally broader than the final BTV ERA5 cohort so candidate reports can be cross-walked and rejected when they fall outside the CWA or do not verify as tornadoes.
- **Independent event days:** the current working ERA5 manifest contains 18 provisional BTV-CWA event days. The July 26, 2011 Lemington, VT-to-Colebrook, NH event is distinct from the two Kirkland/Oneida County NY tracks documented by NWS Binghamton; only the latter are excluded. The two 2026 additions are included.
- **Individual tornado tracks:** the current register contains 22 track records across those 18 event days. Multiple tracks on one day remain separate track records but do not create additional independent synoptic cases.

The cohort remains provisional. The June 1, 2004 and August 3, 2010 cases still need primary-source detail checks; the July 8, 2004 Mooers case is included based on the retrospective confirmation in the official NWS BTV June 2025 review, while its original survey details remain unresolved.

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
- Current spatial manifest: 46 points across 16 tracks and 14 event days. Six of the 22 track records have no defensible spatial sample point and are not assigned invented town/county centroids. The four event days without spatial samples are June 1, 2004; June 9, 2004; July 8, 2004; and July 18, 2008.
- When coordinates are unavailable, retain temporal/event-day metadata and flag the track. Do not fabricate a track center.

## 5. ERA5 diagnostic framework

ERA5 is used to describe the synoptic and mesoscale environment surrounding the event, not to resolve tornado-scale circulations. The current acquisition requests hourly pressure-level and single-level fields. After GRIB integrity and decoding checks, the planned environmental diagnostics include:

- Thermodynamics: SBCAPE, MLCAPE, MUCAPE, CIN, LCL, precipitable water, DCAPE, and low-/mid-level lapse rates.
- First-pass kinematics: Bunkers right/left movers, vector 0–1/0–3/0–6-km bulk shear, and 0–1/0–3-km SRH with positive/negative contributions.
- Synoptic context: 500-hPa height/geopotential and winds, sea-level pressure, surface temperature/dewpoint and low-level moisture.

All derived values must retain units, valid time, source dataset and calculation method. ERA5-derived diagnostics must be clearly distinguished from values quoted in NWS event reviews or SPC mesoanalysis.

## 6. Planned composite products

The expanded extraction and MetPy diagnostics now run successfully for the coordinate-available subset: 77 primary track-hour rows across 14 event days / 16 tracks, plus 616 separate 3x3-neighborhood sensitivity rows. All 14 sampled event days have time-anchored rows. Four event days (six tracks) remain unsampled because defensible spatial points are unavailable; they are not silently treated as missing meteorology. The four missing event days include radar-context-only, report-time-only, and event-day-only timing categories, plus the two July 18, 2008 tracks whose timing is approximate but whose endpoints have not yet been digitized. After independent profile validation:

1. Build one event-day environmental time series per case.
2. Create equal-event-day composites for the pre-event environment, using the timing classification above.
3. Produce separate subsets for higher-confidence, time-anchored cases and the broader event-day-only cohort.
4. Compare tornado cases with non-tornadic severe-weather cases only after the corresponding wind/hail cohorts have been independently verified and normalized.
5. Report sample sizes and missingness alongside every composite; do not present the similarity or composite score as a probability.

## 7. Current limitations and next gates

- The 18-event-day / 22-track cohort remains provisional; source QA and geographic crosswalk checks are incomplete.
- The current profile artifact contains 24,273 vertical-profile rows and 221 point/time samples across 16 tracks / 14 event days; 32 unique GRIB files were opened with zero extraction errors.
- Six tracks across four event days have no defensible spatial sample point. Do not substitute inferred centroids. This means the current diagnostics are a spatially selected subset, not a complete 18-day cohort analysis.
- MetPy diagnostics produced 77 primary track-hour rows and 616 separate 3x3-neighborhood sensitivity rows. Every reported diagnostic field has 100% valid coverage across the 77 primary rows; zero calculation errors and zero kinematic review flags.
- The 14 sampled event days are time-anchored. Report-time-only, radar-context-only and event-day-only cases remain outside the touchdown-environment composite until spatial sampling can be supported.
- Event-day diagnostics average hourly values within each track, then average track means equally within each event day. Cross-event distributions use one row per sampled event day.
- Twenty-six candidate severe-weather control dates have been assembled from the 30-case manifest. None is yet a confirmed non-tornadic control; do not infer control status from the absence of an LSR.
- Independent observed-sounding validation remains outstanding. ERA5 pressure-level spacing and 0.25-degree grid representativeness also need to be described alongside any composite.
- No local threshold, probability, or operational guidance has been established.

The next scientific gates are to validate a subset of ERA5 profiles against observed soundings, finish source-level cohort and geographic QA, obtain defensible spatial samples for the six unsampled tracks where possible, and independently verify the severe-weather control cohort before comparison.
