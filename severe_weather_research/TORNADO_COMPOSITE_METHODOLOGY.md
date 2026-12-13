# BTV Tornado ERA5 Composite Methodology

Status: working methodology for the provisional 16-event-day BTV cohort. This is a research design, not a completed environmental analysis.

## 1. Units of analysis and cohort accounting

Keep three distinct units separate:

- **Candidate report dates:** the IEM LSR acquisition manifest contains 17 historical candidate dates and 21 catalog reports. It is intentionally broader than the final BTV ERA5 cohort so candidate reports can be cross-walked and rejected when they fall outside the CWA or do not verify as tornadoes.
- **Independent event days:** the current working ERA5 manifest contains 16 BTV-CWA event days after excluding the three confirmed out-of-CWA dates (July 21, 2003; July 26, 2011; August 21, 2019). The two 2026 event days are included.
- **Individual tornado tracks:** the current track registers contain 17 track records across those 16 event days. Multiple tracks on one day remain separate track records but do not create additional independent synoptic cases.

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

## 3. Two complementary sampling products

The preparation script produces two tables:

1. **Track-level plan** — one row per track and UTC sample hour. This preserves each track's evidence, timing basis, coordinates and source.
2. **Event-day composite plan** — one row per unique event-day/UTC-hour pair. Overlapping track-hours on the same day are deduplicated. Each event day receives a total composite weight of 1.0, distributed evenly across its unique sampled hours.

Use the event-day plan for event-day composites and case-to-case comparisons. Use the track-level plan for track-specific diagnostics and provenance. Do not allow a day with two tornado tracks to count twice in a composite simply because it has two track records.

The composite weights are sampling weights, not probabilities, severity weights, or estimates of tornado occurrence likelihood.

## 4. Spatial sampling and missing track geometry

- Use published start/end coordinates only when both endpoint pairs are present and valid.
- Do not infer missing endpoints from a report point, town centroid, radar circulation or county centroid.
- Track-level spatial sampling along a line is a later processing step; the current preparation stage records endpoint availability and does not claim to sample a tornado-scale path.
- When endpoints are unavailable, retain the event-day environmental sample and flag the track as lacking complete coordinates. Do not fabricate a track center.

## 5. ERA5 diagnostic framework

ERA5 is used to describe the synoptic and mesoscale environment surrounding the event, not to resolve tornado-scale circulations. The current acquisition requests hourly pressure-level and single-level fields. After GRIB integrity and decoding checks, the planned environmental diagnostics include:

- Thermodynamics: SBCAPE, MLCAPE, MUCAPE, CIN, LCL, precipitable water and low-/mid-level lapse rates.
- Kinematics: 0–1-km and 0–3-km SRH where supported by the vertical profile, 0–6-km bulk shear, and low-level wind fields.
- Synoptic context: 500-hPa height/geopotential and winds, sea-level pressure, surface temperature/dewpoint and low-level moisture.

All derived values must retain units, valid time, source dataset and calculation method. ERA5-derived diagnostics must be clearly distinguished from values quoted in NWS event reviews or SPC mesoanalysis.

## 6. Planned composite products

After the GRIB sampling and physical-plausibility audits pass:

1. Build one event-day environmental time series per case.
2. Create equal-event-day composites for the pre-event environment, using the timing classification above.
3. Produce separate subsets for higher-confidence, time-anchored cases and the broader event-day-only cohort.
4. Compare tornado cases with non-tornadic severe-weather cases only after the corresponding wind/hail cohorts have been independently verified and normalized.
5. Report sample sizes and missingness alongside every composite; do not present the similarity or composite score as a probability.

## 7. Current limitations and next gates

- The 16-day cohort is still provisional and source QA is incomplete.
- Some track times are radar/report proxies and are deliberately sampled as full event days.
- Several track endpoint pairs are not yet available.
- The event-day sampling plan is metadata only; no ERA5 GRIB values have been extracted by this script.
- No environmental composite, climatological probability, or operational threshold has been calculated.

The next scientific gate is to validate the cohort and sampling-plan outputs, then decode the acquired ERA5 files and run physical-plausibility checks before calculating any composite fields.
