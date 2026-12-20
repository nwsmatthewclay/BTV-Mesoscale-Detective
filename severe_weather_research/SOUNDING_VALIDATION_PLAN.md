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
