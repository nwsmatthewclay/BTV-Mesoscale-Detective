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
