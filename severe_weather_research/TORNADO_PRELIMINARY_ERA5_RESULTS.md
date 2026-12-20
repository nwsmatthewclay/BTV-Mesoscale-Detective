# BTV Tornado Environment — Preliminary ERA5 Results

Updated: 2026-12-20  
Status: **first-pass diagnostics complete for a five-event spatial subset; not a final climatology**

## Executive status

The first reproducible ERA5 diagnostic pass now completes successfully for the currently sampled subset:

- 16 independent event days in the working BTV cohort.
- 20 track records across those event days.
- 10 track records currently represented in the spatial sample archive across 9 event days.
- 5 event days represented in the diagnostic output.
- 28 primary track-hour diagnostic rows and 224 separate 3x3-neighborhood sensitivity rows.
- Zero calculation errors; all core thermodynamic and kinematic fields had 100% valid coverage in the primary rows.
- Diagnostic aggregation averages hourly samples within each track, then gives each track equal weight within its event day; the cross-event distribution gives each event day one row.

The five analyzed event days are May 29, 2012; July 18, 2022; August 11, 2024; June 10, 2025; and June 18, 2026. This is a coordinate-available subset, not a random or complete sample of the 16-event cohort.

## Event-day mean diagnostics

Values below are event-day means: hourly samples are averaged within each track first, then track means are averaged equally within each event day. They are not instantaneous values at tornado touchdown.

| Event day | Tracks sampled | SBCAPE (J/kg) | MLCAPE (J/kg) | MUCAPE (J/kg) | 0–1 km shear (kt) | 0–3 km shear (kt) | 0–6 km shear (kt) | 0–1 km SRH | 0–3 km SRH |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2012-05-29 | 1 | 1,196 | 1,244 | 1,496 | 14.9 | 36.1 | 47.9 | 117 | 177 |
| 2022-07-18 | 2 | 660 | 237 | 680 | 33.0 | 31.3 | 37.2 | 299 | 407 |
| 2024-08-11 | 1 | 899 | 229 | 899 | 16.6 | 18.7 | 42.4 | 87 | 91 |
| 2025-06-10 | 1 | 742 | 387 | 763 | 17.3 | 24.3 | 47.3 | 81 | 105 |
| 2026-06-18 | 1 | 215 | 246 | 368 | 38.3 | 51.1 | 65.3 | 392 | 482 |

SRH values are in m²/s². Storm motion for the SRH calculation is the ERA5-derived Bunkers right mover.

## Five-event subset distribution

| Parameter | Median | Interquartile range |
|---|---:|---:|
| SBCAPE | 742 J/kg | 660–899 J/kg |
| MLCAPE | 246 J/kg | 237–387 J/kg |
| MUCAPE | 763 J/kg | 680–899 J/kg |
| 0–1 km bulk shear | 17.3 kt | 16.6–33.0 kt |
| 0–3 km bulk shear | 31.3 kt | 24.3–36.1 kt |
| 0–6 km bulk shear | 47.3 kt | 42.4–47.9 kt |
| 0–1 km SRH | 117 m²/s² | 87–299 m²/s² |
| 0–3 km SRH | 177 m²/s² | 105–407 m²/s² |

## Early scientific interpretation — deliberately limited

The five cases show substantial environmental spread rather than one obvious tornado profile. June 18, 2026 is a notably low-instability/high-shear example in this subset, while May 29, 2012 has much greater buoyancy and weaker low-level shear. July 18, 2022 has comparatively strong low-level SRH and shear despite modest mixed-layer CAPE.

These contrasts support retaining multiple environment regimes in the analysis. They do **not** establish local thresholds, causal relationships, or predictive skill. Five event days are far too few for that, and the current sample is selected by coordinate availability.

## Data and cohort limitations

1. **Spatial coverage is incomplete.** The expanded spatial sample manifest contains 24 points across 10 tracks and 9 event days: seven distinct endpoint triplets, one coincident-rounded endpoint pair represented by a single point, and two explicitly sourced report-location-only points. Ten of the 20 track records still have no spatial sample points.
2. **Only five of 16 event days are represented** in the current ERA5 diagnostic output. The other 11 must not be treated as zero or silently included in a composite.
3. **Timing quality varies.** The cohort includes verified occurrence windows, approximate occurrence windows/times, radar-context-only times, report-time-only records, and event-day-only records. Radar/report timestamps are not equivalent to tornado touchdown times.
4. **Cohort verification is not complete.** The structural audit passes with 20 unique track IDs and no integrity errors, but it explicitly warns that this is not event-truth validation. The IEM LSR crosswalk found 15 candidates (13 explicit tornado-type rows) across the 17-date candidate archive; all event-day matches remain review items because IEM is incomplete and report time can differ from occurrence time.
5. **ERA5 is a 0.25° reanalysis.** It describes the synoptic/mesoscale environment and cannot resolve tornado-scale circulations or damage-path intensity.

## Processing correction completed

The first diagnostics attempt exposed a MetPy API mismatch: the implementation unpacked the return values of `mixed_layer` and `most_unstable_parcel` incorrectly. This caused MLCAPE/MLCIN and MUCAPE/MUCIN to be missing even though the workflow reported no fatal calculation errors. The implementation now uses `mixed_parcel`, handles the most-unstable parcel source index, and the successful rerun produces valid MLCAPE and MUCAPE for all 28 primary diagnostic rows.

A coverage QA gate has also been added so future runs report valid percentages for core thermodynamic and kinematic fields and fail review if any critical field falls below 90% coverage. The vertical-gap output now distinguishes the low-level kinematic layer from the full sounding column.

## Next work to close the tornado research phase

1. Query the NOAA/NCEI Event Footprint Catalog for 2010-current tracks. Its annual tornado GeoJSON outputs are based primarily on NWS Damage Assessment Toolkit surveys and supplemented by Storm Events Database records. Check each feature's source and geometry type before adding it; the catalog may contain lines or polygons, and it retains source-data limitations. Documentation: https://www.ncei.noaa.gov/products/event-footprint-catalog.
2. Expand spatial coverage without inventing track coordinates. Retrieve/verify official NWS survey maps and PNS details for the remaining historical tracks.
3. Re-extract profiles for newly georeferenced tracks and preserve the separate 3x3 sensitivity sample.
4. Complete source-level event-day verification and freeze the BTV-only cohort.
5. Build the equal-event-day composite and case-regime summaries only after the cohort and coverage audits pass.
6. Add independently verified non-tornadic severe controls before evaluating whether any parameters distinguish tornado cases from other severe storms.
7. Validate a subset of ERA5 profiles against independent observed soundings before considering any operational application.

**Bottom line:** the first-pass calculation engine is working. The main remaining blockers are spatial/source completeness and the need for a larger, independently verified comparison sample—not the basic ability to calculate the environmental parameters.
