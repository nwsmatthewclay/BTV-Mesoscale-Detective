# ERA5 Kinematic Diagnostics — Method and Validation

This note documents the terrain-relative kinematic implementation added in the
`fix/era5-kinematics-validation` branch.

## Required input fields

Pressure-level profiles must include pressure, U and V wind components, and
geopotential. The matching ERA5 single-level file must include surface pressure,
surface geopotential, and 10-m U/V winds. Geopotential is converted to geometric
height using standard gravity (9.80665 m s-2); pressure-level heights are
referenced to the model surface geopotential.

Pressure levels greater than local surface pressure are excluded as below-ground.
The 10-m wind is used as the lowest-level wind anchor. A diagnostic is missing
rather than extrapolated if the profile does not reach the required layer top.

## Calculations

- 0–1, 0–3, and 0–6 km bulk shear: vector differences in U and V, plus vector
  magnitude in knots. The layer base is the 10-m wind and the layer top is
  interpolated at the requested AGL height.
- Bunkers storm motion: 0–6 km pressure-level/10-m layer mean wind plus or minus
  7.5 m s-1 perpendicular to the 0–6 km bulk-shear vector. Both right and left
  movers are retained. Directions are meteorological directions (wind-from).
- Storm-relative helicity: trapezoidal integration of
  (u-c_u) dv - (v-c_v) du along the observed/interpolated hodograph, for both
  Bunkers movers, over 0–1 km and 0–3 km AGL. Positive segment contributions,
  negative segment contributions, and their signed total are retained separately.

## Validation and caveats

The synthetic unit tests exercise known linear wind profiles, terrain offsets,
below-ground pressure-level exclusion, finite storm-motion/SRH output, and
insufficient profile depth. The 30-case processing workflow runs these tests
before processing the historical artifact.

These calculations are research diagnostics, not operationally validated
guidance. The Bunkers deviation is fixed at 7.5 m s-1; storm motion can differ
substantially in unusual or strongly curved hodographs. ERA5 is a reanalysis
with hourly temporal resolution and smoothed grid-scale structure. The
10-m-wind anchor is not a true zero-height observation. SRH depends on the
vertical sampling and the selected storm motion. These outputs should be
compared with independent sounding calculations (e.g., SHARPpy) before
climatological conclusions or operational use.

The historical artifact must be regenerated from the acquisition workflow
because the prior profile CSV does not contain all required geopotential and
surface fields. Do not combine old kinematic values with the corrected series.
