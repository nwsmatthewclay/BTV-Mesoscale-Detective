# Independent Sounding Validation Plan

Updated: 2026-12-20

## Objective

Validate the ERA5 profile extraction and thermodynamic/kinematic calculations against independent observed radiosonde profiles before interpreting local tornado-environment differences or proposing any operational thresholds.

Primary data source: NOAA/NCEI Integrated Global Radiosonde Archive (IGRA), version 2.2:
https://www.ncei.noaa.gov/products/integrated-global-radiosonde-archive

## Initial event sample

Start with the four tornado event days that overlap the 30-case severe-weather pilot:

- 2004-06-09 — St. Lawrence County, NY (two surveyed tracks; one event day).
- 2008-07-18 — North Cambridge, VT.
- 2012-05-29 — Wolcott, VT.
- 2022-07-18 — Addison County, VT (two surveyed tracks; one event day).

Use the official event-time windows already recorded in the track register. Prefer soundings within ±6 hours of the event window; document the actual time offset rather than treating a 00Z/12Z sounding as simultaneous with the tornado.

## Station selection

1. Retrieve the current IGRA station inventory and verify station identifiers, coordinates, elevation, record availability, and launch times.
2. Select the nearest stations with usable soundings to each event. Include stations inside the BTV CWA where available and nearby regional stations where needed.
3. Record station-to-track distance and direction for every comparison. A distant sounding can validate calculation behavior but cannot establish the storm's local environment.
4. Do not assume that KBTV has a routine radiosonde record; verify availability from the official inventory.

## Matched-profile procedure

For every selected sounding:

1. Parse pressure, temperature, dewpoint (or humidity), wind direction/speed, geopotential/geopotential height, and station metadata.
2. Apply quality control: remove missing/sentinel values, duplicate pressure levels, physically impossible values, and below-ground levels.
3. Convert observed winds to meteorological U/V components and heights to metres AGL using station elevation.
4. Interpolate the ERA5 profile to the radiosonde station coordinates and the nearest matching UTC time. Record the time offset and horizontal distance.
5. Run both observed and ERA5 profiles through the same kinematics calculation implementation. Compare 0–1, 0–3, and 0–6 km vector shear, Bunkers right/left mover components, and 0–1/0–3 km SRH.
6. Compare thermodynamic profile values and derived CAPE/CIN, PWAT, LCL, and lapse rates where the observed sounding supports those calculations.

## Metrics and acceptance review

Report sample count and paired differences for:

- Temperature and dewpoint bias/RMSE by pressure layer.
- Wind U/V bias/RMSE by layer.
- 0–1, 0–3, and 0–6 km shear magnitude differences.
- Bunkers right-mover speed and direction differences.
- 0–1 and 0–3 km SRH differences, including signed and positive/negative contributions.
- CAPE/CIN and lapse-rate differences, with parcel definition and missing-data handling documented.

Do not set a single pass/fail threshold before inspecting the observed sample quality and representativeness. Document systematic biases and sensitivity to sounding time, station distance, vertical gaps, and interpolation.

## Scientific safeguards

- This is a calculation-validation exercise, not proof that a distant sounding represents the tornado's local inflow.
- Do not mix observed-sounding validation results into the 30-case group comparison as if they were additional event cases.
- A sounding that is too far from the track or too far in time can still test numerical implementation, but must be labeled as a weak environmental match.
- Keep the four tornado event days as four independent event samples; multiple tracks on one day do not increase the event-day sample count.
- No local climatological thresholds, probabilities, or operational guidance should be inferred from four tornado days.


## Preliminary IGRA station inventory screen — December 20, 2026

The current NOAA/NCEI IGRA v2.2 station inventory was screened for stations with long records and useful proximity to the four pilot tornado event days. These are **candidate validation stations**, not yet confirmed date-specific sounding matches.

| Candidate station | IGRA ID | Coordinates | Elevation | Inventory period | Soundings in inventory |
|---|---|---:|---:|---:|---:|
| Albany County Airport, NY | USM00072518 | 42.7500, -73.8000 | 88.0 m | 1930–2026 | 74,689 |
| Maniwaki, Quebec | CAM00071722 | 46.1417, -76.0811 | 199.0 m | 1954–2026 | 51,041 |
| Gray, Maine | USM00074389 | 43.8925, -70.2572 | 124.5 m | 1940–2026 | 66,732 |
| Buffalo, NY | USM00072528 | 42.9411, -78.7189 | 218.4 m | 1929–2026 | 80,647 |

Approximate great-circle distances from representative event locations to these stations:

| Pilot event | Maniwaki | Albany | Gray | Buffalo | Closest candidate |
|---|---:|---:|---:|---:|---|
| 2004-06-09 Chippewa Bay (approximate location) | 114 mi | 157 mi | 278 mi | 181 mi | Maniwaki |
| 2008-07-18 North Cambridge (approximate location) | 182 mi | 145 mi | 143 mi | 316 mi | Gray |
| 2012-05-29 West Glover (track midpoint) | 211 mi | 155 mi | 113 mi | 344 mi | Gray |
| 2022-07-18 Addison/Waltham (mean of track endpoints) | 196 mi | 98 mi | 151 mi | 284 mi | Albany |

The 2004 and 2008 event locations are approximate place-based coordinates because the track register does not yet contain surveyed endpoints. The 2012 and 2022 distances use the published track coordinates. Distances are screening estimates, not station-to-track validation metrics.

### Implications for the validation design

- The inventory confirms that Albany, Maniwaki, Gray, and Buffalo have record periods spanning all four pilot event years. It does **not** prove that a usable sounding exists on each event date or at the desired launch time; that must be checked in the station files.
- For all four events, the 00Z sounding on the following UTC date is the first launch to inspect: it is approximately 1–4.5 hours after the event windows. The 12Z event-day launch is approximately 7.5–10.8 hours before the events and falls outside the initial ±6-hour preference.
- Use the closest candidate station for each event only after checking that the actual sounding contains adequate temperature, moisture, height, and wind levels. Retain a second station where available as a sensitivity comparison.
- Even the closest candidate stations are roughly 98–182 miles from these event locations. These soundings are therefore useful for **independent numerical/calculation validation and broad environmental consistency checks**, but are weak proxies for the tornado's local inflow. Do not describe them as collocated or storm-environment soundings.
- A future validation report must show station distance, launch-time offset, vertical completeness, and missing-variable coverage next to every paired comparison. If a station/time pair is too distant or incomplete, retain it as a calculation check only and do not use it as environmental verification.

Inventory source: https://www.ncei.noaa.gov/pub/data/igra/igra2-station-list.txt  
IGRA v2.2 documentation and access: https://www.ncei.noaa.gov/products/weather-balloon/integrated-global-radiosonde-archive


### Follow-on station screen for newly confirmed / added cohort events

After the four-case pilot, two expanded-cohort events should be checked next:

| Event | Approximate track location | Closest screened IGRA candidate | Approx. distance | First launch to inspect |
|---|---:|---|---:|---|
| 2011-07-26 Lemington, VT → Colebrook, NH | 44.8950, -71.5124 | Gray, ME (USM00074389) | 93 mi | 00Z 2011-07-27, about 2 h 46 min after the 21:14Z event |
| 2026-05-29 St. Lawrence County, NY | 44.4953, -75.7179 | Maniwaki, Quebec (CAM00071722) | 115 mi | 00Z 2026-05-30, about 1 h 52 min after the 22:08Z event |

These remain distant sounding matches and must carry the same representativeness caveats as the pilot. Add them to the observed-profile comparison only if the exact launch exists and has sufficient vertical coverage; otherwise retain them as station/time availability findings.


## IGRA fixed-width parser and recent-sounding QA — December 20, 2026

A dedicated parser is now implemented at `acquisition/parse_igra_soundings.py`, with regression tests in `tests/test_igra_parser.py`. It follows the documented fixed-width header and level fields, preserves level-type identifiers and processing flags, treats both -9999 (missing) and -8888 (removed by IGRA quality assurance) as unavailable, and converts reported units to hPa, °C, m/s, and meteorological U/V components.

Important parsing distinctions:

- The header's nominal observation hour and the actual release time are different fields. For the nominal 00Z soundings in this sample, launch times are on the previous UTC date, approximately 41–58 minutes before nominal 00Z. The parser resolves this midnight rollover by selecting the release timestamp nearest the nominal sounding hour.
- Pressure levels (types 1 and 2) and non-pressure levels (type 3) are retained separately. Type-3 levels can contain height-only wind observations; these are valuable for kinematics and must not be discarded merely because pressure, temperature, and moisture are absent.
- Temperature and dewpoint depression are converted directly to temperature and dewpoint. RH is retained independently. No hydrostatic heights are invented where reported geopotential height is absent.
- Heights are converted from MSL to AGL using the station elevations recorded in `acquisition/igra_station_elevations.json`. These are current inventory elevations; historical station relocation/elevation changes remain a documented source of uncertainty.

The parser was run locally against the four downloaded 2026 recent-data archives for May 29–30, producing **16 soundings** (four stations × two nominal launch cycles × two dates), plus a row-level level file. This is a parser/coverage smoke test, not yet the historical event validation sample.

For the 2026-05-30 nominal 00Z Maniwaki sounding:

- Header reports 126 total records; 55 are pressure-level records (15 standard and 40 other pressure levels), while 71 are non-pressure levels.
- 54 pressure levels have temperature and dewpoint depression; 15 have reported geopotential height.
- The non-pressure group contributes height-only winds. Across both pressure and non-pressure groups, 17 wind observations fall within 0–6 km AGL, with a maximum adjacent vertical gap of 670 m. This is substantially more useful for a wind-profile check than the pressure-level-only count would suggest.
- The launch occurred at 23:17Z on May 29, 43 minutes before the nominal May 30 00Z sounding hour.

Across the 16 sounding sample, the number of wind observations with an AGL coordinate in the lowest 6 km ranges from 17 at Maniwaki to 86 at Albany; the maximum adjacent wind-level gap ranges from 267 to 870 m. These are coverage diagnostics only. Before any profile is used for a calculation comparison, inspect the actual vertical distribution, quality flags, duplicate heights, lowest observed wind level, and top of profile. The lowest observed wind is not a true 10-m surface wind and should not be silently extrapolated to the ground.

The acquisition workflow now runs parser unit tests, downloads the four recent station archives, parses the May 29–30 sample, and uploads separate source and parsed-QA artifacts. The recent archives only cover 2026; they do not provide the 2004, 2008, 2012, or 2022 historical pilot soundings.



### Observed-profile diagnostic implementation

The historical sample now contains **32 parsed soundings** across Maniwaki, Albany, and Gray. An initial MetPy 1.7.1 calculation pass completed for all 32 thermodynamic profiles. The kinematic profile gate passed 31 of 32; the single review case is Albany 2012-05-29 00Z, with only 15 wind levels in the lowest 6 km and a 2,119 m maximum adjacent gap. This is a profile-coverage rejection, not a failed meteorological calculation.

Additional handling decisions:

- IGRA level-type minor code 1 identifies the surface. The parser anchors every such pressure level at 0 m AGL, even when its reported MSL geopotential differs slightly from the station inventory elevation. The original MSL geopotential is retained unchanged, and the AGL assignment is recorded as `height_source=surface_level_assigned_zero_agl`.
- No radiosonde wind is extrapolated downward to the ground. Bulk shear and SRH layers are referenced to the lowest observed wind level and extend to fixed 1, 3, or 6 km AGL tops. The base height is stored explicitly, so comparisons can use the same base in ERA5.
- The wind profile gate requires a lowest wind observation no higher than 250 m AGL, at least eight observations in the lowest 6 km, a top at or above 6 km, and no adjacent gap larger than 1,500 m.
- Bunkers motion and SRH are calculated from the observed height/wind profile; positive and negative SRH contributions are retained separately. Pressure-level thermodynamics use temperature and dewpoint depression, with RH-derived dewpoint only as a fallback.
- CAPE outputs retain the raw MetPy value and apply a zero floor to the published CAPE field where the raw calculation is negative. CIN remains signed. DCAPE uses the MetPy 1.7 three-value return and records the descending parcel's minimum temperature.
- Thermodynamic calculations include SB, 100-hPa mixed-layer, and 300-hPa most-unstable parcel CAPE/CIN, PWAT, DCAPE, and a 700–500-hPa lapse rate where reported heights support it.

These outputs are independent observed-profile diagnostics. They are not yet an ERA5 validation result. A dedicated station-coordinate ERA5 sample is being acquired for the actual launch hours, including the Gray, Maine location just east of the earlier tornado-cohort ERA5 extraction domain. The comparison will use the same diagnostic routines and the IGRA lowest-wind base height.


### Selected historical launch matches for ERA5 comparison

| Event day | IGRA station | Distance to event | Actual launch (UTC) | Match timing |
|---|---|---:|---|---|
| 2004-06-09 | Maniwaki | 114 mi | Minute unavailable; nominal 2004-06-10 00Z | Retain both 2004-06-09 23Z and 2004-06-10 00Z ERA5 times as timing sensitivity |
| 2008-07-18 | Gray, Maine | 143 mi | 2008-07-18 23:08Z | ERA5 23Z, 8 min before launch |
| 2008-07-18 alternate | Albany, NY | 145 mi | 2008-07-19 00:03Z | ERA5 00Z, 3 min before launch |
| 2011-07-26 | Gray, Maine | 93 mi | 2011-07-26 23:18Z | ERA5 23Z, 18 min before launch |
| 2012-05-29 | Gray, Maine | 113 mi | 2012-05-29 23:00Z | ERA5 23Z, exact launch hour |
| 2022-07-18 | Gray, Maine | 151 mi | 2022-07-19 00:19Z | ERA5 00Z, 19 min before launch |
| 2026-05-29 | Maniwaki | 115 mi | 2026-05-29 23:17Z | ERA5 23Z, 17 min before launch |

All distances are approximate station-to-event distances, not gridpoint-to-track distances. The Gray 2022 profile is a relatively distant environmental proxy; the 2004 release minute is not available and must remain explicitly time-uncertain. These station comparisons validate profile calculations and broad environmental consistency, not the exact storm inflow at the tornado track.


The latest surface-anchored QA rerun retained the same 32/32 thermodynamic and 31/32 kinematic outcomes. DCAPE was finite for all 32 profiles. One non-event-day Albany profile (2022-07-19 12Z) returned negative raw SB/ML/MU CAPE; the exported CAPE values are floored at 0 J/kg while the raw negative values and floor flags remain in the output. This preserves the calculation audit trail without reporting physically negative CAPE.


## Current validation status — December 20, 2026

The independent IGRA–ERA5 station comparison is complete for the first six event-day matches, with two historical-location sensitivities, one timing sensitivity, and one alternate-station row. The fixed-width parser, station-history audit, scalar diagnostics, and pressure-/height-level profile comparisons are automated and tested. See [IGRA–ERA5 Validation Results](IGRA_ERA5_VALIDATION_RESULTS.md) for methods, statistics, station-coordinate caveats, reproducible artifacts, and next gates.

The comparison is a calculation-validation and broad-environment consistency check only. Candidate stations remain roughly 93–151 miles from the associated tornadoes, and the small event-selected sample is not suitable for operational thresholds or tornado-versus-control inference.


## Follow-on 2004 event-day validation targets — December 21, 2026

The NCEI geolocation update makes two additional 2004 event days suitable for a first IGRA station screen:

| Event day | Tornado location | Nearest usable IGRA station | Distance | Event window (UTC) | ERA5 timing candidates |
|---|---|---|---:|---|---|
| 2004-06-01 | Constable, NY | Maniwaki (CAM00071722) | 121 mi | 22:05–22:08Z | 23:15Z actual release; 23Z primary, 00Z sensitivity |
| 2004-07-08 | Mooers, NY | Maniwaki (CAM00071722) | 147 mi | 19:15–19:20Z | 23Z primary proxy; 00Z next-day sensitivity |

The June 9, 2004 event window is also refined to 20:15–20:45Z using the two NCEI track records; Maniwaki is approximately 124 mi from the mean of the two track centers. The 2008-07-18 validation case already includes Gray and Albany station profiles; the new NCEI coordinates now distinguish the two tornado tracks but do not change the existing sounding targets.

The current official IGRA station inventory lists the Montreal station CAM00071627 only through 1995, so it is not a valid 2004 sounding source. Maniwaki remains the nearest usable current-inventory station for these added dates. The station-history audit also retains an undated historical Maniwaki coordinate (46.3830 N, 75.9670 W; 170 m), 28.2 km from the current inventory coordinate. Because no dated move record is available, this alternate location is included as a sensitivity for all three 2004 Maniwaki comparisons (June 1, June 9, and July 8). Station coordinates and period-of-record checks use the [official NCEI IGRA v2.2 station list](https://www.ncei.noaa.gov/pub/data/igra/igra2-station-list.txt).

The historical sounding acquisition workflow now targets the Maniwaki archive for June 1–2 and July 8–9, 2004; the extraction returned eight additional launch records. RELTIME is missing for June 1 and June 9, so 23Z is retained as a timing proxy and 00Z as sensitivity. For July 8, the nominal 00Z July 9 sounding reports an actual release at 23:15Z July 8; 23Z ERA5 is 15 minutes before launch and 00Z is 45 minutes after. All eight new Maniwaki soundings passed thermodynamic and kinematic profile QA. Follow-on ERA5 station extraction and profile matching are pending; no new comparison result is claimed yet.
