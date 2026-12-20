# BTV Tornado ERA5 Analysis Method

Status: methods specification for the first reproducible tornado-environment extraction. No composites are calculated by this document.

## 1. Sampling units

- Primary independent sample: one tornado event day / synoptic episode.
- Secondary unit: individual surveyed tornado track.
- Multiple tracks on one day (June 9, 2004; July 18, 2008; July 18, 2022; June 18, 2026) remain separate in the track table but contribute one primary event-day weight.
- Preserve both track-level and event-day-level outputs. Never let a multi-track day contribute more weight to the event-day mean simply because it had more touchdowns.

## 2. Temporal sampling

- Use UTC throughout calculations and output.
- For tracks with verified or explicitly approximate occurrence windows/times, extract the ERA5 hourly analysis nearest the window midpoint or time anchor and retain the preceding 3 hours and following 1 hour as a short evolution window.
- Radar-circulation timestamps and LSR/report timestamps are context/report times, not occurrence-time anchors. Unless an independent source establishes an approximate occurrence time, retain the full manifest UTC day(s) for these cases.
- If track timing is unknown, retain the full event-day hourly series and flag the case as event-day-only. Do not invent a representative hour.
- For local-evening events crossing UTC midnight, the manifest must include both UTC dates (already handled for April 16, 2026 and August 3, 2010).

## 3. Spatial sampling

ERA5 is a 0.25-degree global reanalysis and cannot resolve tornado-scale circulations or damage paths.

For each track with coordinates:
1. Preserve the published start/end coordinates and their source/confidence.
2. Sample the nearest ERA5 grid point to the track midpoint.
3. Also calculate a 3x3-gridpoint neighborhood mean centered on that midpoint as a representativeness/sensitivity check.
4. Where both endpoints are known, sample the nearest grid point to each endpoint and retain the track midpoint result.
5. Do not substitute county centroids or guessed points when coordinates are absent. Such cases remain event-day-only until georeferencing is completed.
6. A single NWS/LSR report coordinate may be retained as a separately labeled `reported_point` when its source is explicit. It is not a surveyed endpoint or track midpoint; it may support a local environmental sample with lower confidence, but must not be used to reconstruct track geometry.

For event-day composites, first average track samples within each event day; then average event days. This prevents multi-track days from receiving extra weight.

## 4. Derived environmental parameters

Calculate from the hourly pressure-level profiles and single-level surface fields. Use MetPy thermodynamic/kinematic routines where appropriate and record package versions.

| Parameter | Definition / method | Unit |
|---|---|---|
| SBCAPE / SBCIN | Surface parcel, parcel profile from lowest valid model level | J kg-1 |
| MLCAPE / MLCIN | Mixed-layer parcel, lowest 100 hPa mass-weighted mean | J kg-1 |
| MUCAPE | Most unstable parcel in lowest 300 hPa | J kg-1 |
| LCL | Lifted condensation level of surface and mixed-layer parcels; retain both | m AGL |
| DCAPE | Downdraft CAPE using a documented downdraft parcel selection method | J kg-1 |
| 0-1 km SRH | Storm-relative helicity in lowest 1 km AGL; storm motion method explicitly recorded | m2 s-2 |
| 0-6 km bulk shear | Vector wind difference surface to 6 km AGL | kt |
| 0-1 km bulk shear | Vector wind difference surface to 1 km AGL | kt |
| 0-3 km lapse rate | Environmental temperature decrease divided by layer depth | C km-1 |
| 700-500 hPa lapse rate | Environmental temperature decrease divided by layer depth | C km-1 |
| PWAT | Pressure-integrated water vapor from surface to top valid pressure level | mm |
| 0-6 km mean wind | Mass/height-weighted vector mean | kt |
| MSLP | ERA5 mean sea-level pressure | hPa |
| 2-m temperature/dewpoint | ERA5 single-level fields | C |

Do not infer surface-based parcels from a fixed 1000-hPa level when surface pressure is below that level. Interpolate profiles in height above ground using geopotential and surface geopotential/pressure consistently. Mask below-ground pressure levels.

## 5. Storm motion and SRH

- Primary storm motion: Bunkers right-moving supercell motion calculated from the ERA5 wind profile.
- Sensitivity output: SRH using a documented observed/radar motion if available for a case.
- For low-topped/QLCS cases where a supercell motion assumption may be inappropriate, retain the primary metric but flag the storm-mode mismatch; do not silently reinterpret it.
- Keep storm-motion vector and method in the derived output.

## 6. Composite products

Produce:
1. Per-track hourly table.
2. Per-event-day hourly table (track values averaged within day where appropriate).
3. Event-day-weighted mean and median profiles/parameters.
4. Interquartile range and sample count for every parameter.
5. Case-by-case distribution plots; do not publish only a single mean sounding.
6. Seasonal/regime stratifications only where sample size supports them.
7. Sensitivity comparison: nearest grid point versus 3x3 neighborhood mean.

Every plotted parameter must include the valid sample count. Missing values are not zero. Do not use linear interpolation across long missing profile gaps without flagging it.

## 7. Scientific limitations

- ERA5 characterizes synoptic and mesoscale environments, not tornado vortices, storm-scale rotation, or damage intensity.
- A tornado report is not necessarily a discrete supercell; several cases are QLCS, low-CAPE/high-shear, or low-topped convective events.
- Means may conceal distinct regimes. Use distributions and case studies to show variability.
- Association is not causation. No parameter or composite index is a deterministic tornado predictor.
- Keep NWS survey facts, ERA5-derived diagnostics, and analyst interpretation clearly separated.

## 8. Reproducibility metadata

Each derived row must include:
- case ID, event date, track ID (nullable for event-day-only cases)
- UTC valid time
- grid sampling method and grid coordinates
- source file names
- parameter calculation version / code commit
- storm motion vector and method
- timing confidence and source
- coordinate confidence and source
- missing/quality flags

The first implementation should prioritize robust profile reconstruction and transparent QA over a large parameter count.

## 9. Sampling-plan implementation

The automated metadata stage is implemented in
`acquisition/prepare_tornado_era5_samples.py`. It normalizes the historical
and 2026 track-register schemas, preserves explicit timing evidence, and
writes both a track-hour plan and a deduplicated event-day composite plan. It
does not read GRIB files or calculate meteorological parameters.

- `verified_occurrence_window`, `approximate_occurrence_window`, and
  `approximate_occurrence_time` use the nearest ERA5 hour to the occurrence
  window midpoint or time anchor, plus the three preceding and one following
  hourly analyses.
- `radar_context_only` and `report_time_only` are not treated as occurrence
  times; these tracks receive the full inclusive UTC day window(s) from the
  manifest.
- `event_day_only` tracks also receive the full manifest UTC day window(s).
- The track-hour plan preserves every track-level sample. The event-day plan
  deduplicates overlapping event-day/hour rows and assigns each event day a
  total composite weight of 1.0, so multi-track days do not receive extra
  weight.
- A complete set of published start/end coordinates is required for
  track-centered spatial sampling. Partial or absent coordinates are retained
  as metadata but are not silently converted to a guessed point.
- Explicit single-point NWS/LSR locations may be sampled as `reported_point`
  records, separately from track-centered samples. They are not promoted to
  track midpoints or endpoints.
- The normalized track table preserves source URL, notes, confidence, timing
  status, and coordinate status.
- Track-hour rows are not independent samples. Any later composite must first
  reduce to one event-day contribution, as specified above.

The GitHub Actions workflow
`.github/workflows/build_btv_tornado_sampling_plan.yml` runs the structural
cohort audit, builds the normalized tables, and uploads them as an artifact.
A queued workflow is not considered a successful validation; inspect its
conclusion and artifact before advancing to GRIB-derived calculations.



## 10. Spatial sample-point manifest

The automated spatial metadata stage is implemented in
`acquisition/build_tornado_spatial_samples.py`. It consumes only the
normalized track register and creates a separate point manifest for the later
ERA5 grid extraction.

- Tracks with distinct published start/end coordinates receive start,
  arithmetic midpoint, and end sample points.
- Tracks whose published start/end coordinates are identical after rounding
  receive one `reported_point`; they are not interpreted as a resolved
  zero-length track line. This specifically protects the West Glover 2012
  rounded coordinate record from false geometric precision.
- Tracks with absent or partial endpoint coordinates receive no guessed
  spatial points. Their temporal samples can still be retained for
  event-day/regional analysis.
- A source-backed single report location may be retained as a
  `reported_point`, clearly distinguished from a surveyed endpoint pair.
  It is not used to infer track direction or path length.
- Start and end points are sampled at their nearest ERA5 grid cell.
- The midpoint receives both its nearest grid cell and a separate 3x3
  neighborhood sensitivity sample. A single reported point (when rounded
  endpoints coincide) receives the same nearest-plus-neighborhood treatment.
- The extractor preserves the sample role and grid-cell offsets so endpoint
  samples are not mistaken for independent neighborhood samples.


## 11. Terrain-aware height reconstruction

The ERA5 single-level request includes surface geopotential (GRIB shortName
`z`, units m2 s-2). Convert it to surface geopotential height by dividing by
standard gravity (9.80665 m s-2). Convert pressure-level geopotential to
geopotential height using the same constant. For each grid point and hour,
subtract surface geopotential height from pressure-level geopotential height
to obtain height above model terrain. Mask pressure levels below the local
surface pressure before interpolation or parcel calculations. Do not use a
fixed 1000-hPa level as the surface in elevated terrain. Retain the surface
pressure and surface geopotential alongside every reconstructed profile.

This is a model-grid terrain reference, not surveyed elevation at a tornado
track. Nearest-gridpoint and 3x3-neighborhood results must remain distinct.


## 12. Thirty-case severe-weather comparison pilot

A separate 30-case ERA5 reference pipeline supports a preliminary tornado-versus-other-severe comparison. Its event-day classification is stored in `acquisition/case_classification.csv`:

- 4 confirmed tornado event days.
- 24 provisional non-tornadic severe-weather candidates.
- 2 separate funnel-cloud candidates.

The 24 candidates are not confirmed controls. The IEM LSR screen found no matched explicit tornado-type reports in their date windows, but absence of an LSR is not proof of a non-tornadic event. The two funnel-cloud cases remain a separate group and must not be silently merged into ordinary controls.

The group comparison first averages the hourly/site diagnostics to one mean per event-day case, then compares those case means. This avoids treating the many hourly/site rows as independent event samples. Results are descriptive only; the sample size is small (four tornado days), the 24-hour sample is environmental context rather than touchdown-time matching, and no local thresholds or probabilities should be inferred.

The 30-case reference pipeline uses the shared terrain-relative implementation in `processing/kinematics.py` for all cases. The track-specific tornado pipeline in `acquisition/calculate_tornado_era5_diagnostics.py` currently uses MetPy's Bunkers, bulk-shear, and storm-relative-helicity routines on a 250-m interpolated wind profile. The custom module now follows MetPy's SRH sign convention, but the Bunkers shear definitions differ: the custom module uses a 10-m-to-6-km bulk-shear vector, while MetPy's Bunkers method uses the mean wind from 0–500 m to 5.5–6 km. The two outputs are therefore not pooled directly. Compare the implementations on identical profiles and document systematic differences before combining them.

For the 30-case reference pipeline:
- Pressure levels below local terrain are removed using ERA5 surface pressure before thermodynamic calculations. Because the 30-case acquisition does not include 2-m temperature/dewpoint, its surface-based parcel begins at the lowest valid above-ground pressure level. The separate track-specific tornado pipeline does use ERA5 2-m temperature/dewpoint to construct its near-surface parcel; do not pool the two pipelines' CAPE values without accounting for this difference.
- 700–500 hPa lapse rate is calculated by interpolating geopotential height as a function of pressure to find the 700- and 500-hPa heights, then interpolating temperature in height space. A unit test verifies a synthetic 5 C/km profile.
- Main CAPE diagnostics are constrained to be nonnegative. The raw MetPy value is retained in `*_raw_jkg` columns and a floor-applied flag is recorded; CIN remains signed.
- The profile-top QC ceiling is 35 km AGL to accommodate the ERA5 1-hPa upper level.
