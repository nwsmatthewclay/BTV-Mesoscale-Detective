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
- Storm-relative helicity: trapezoidal integration using the MetPy sign convention,
  (v-c_v) du - (u-c_u) dv, equivalent to summing
  u_next_rel * v_prev_rel - u_prev_rel * v_next_rel over adjacent hodograph
  segments. Both Bunkers movers are evaluated over 0–1 km and 0–3 km AGL.
  Positive segment contributions, negative segment contributions, and their
  signed total are retained separately.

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


## Related thermodynamic diagnostic safeguards

The 30-case environmental pipeline also applies two separate calculation safeguards:

- **700–500 hPa lapse rate:** first interpolate geopotential height as a function of pressure to obtain the 500- and 700-hPa heights; then interpolate temperature as a function of height. Pressure values must never be used as target heights. A synthetic profile with a known 5 C/km lapse rate is covered by a unit test.
- **Below-ground thermodynamic levels:** the 30-case diagnostics exclude pressure levels with pressure greater than local ERA5 surface pressure (plus a small 0.5-hPa tolerance) before parcel, PWAT, and height-based calculations. The surface-based parcel therefore starts at the lowest valid above-ground pressure level; this is not a true 2-m surface parcel because the 30-case acquisition does not include 2-m temperature/dewpoint.
- **CAPE sign handling:** CAPE is physically nonnegative. If MetPy returns a negative raw integral for a profile with no positive-buoyancy layer, the operational diagnostic column is floored at 0 J/kg. The original raw value and a floor-applied flag are retained for audit. CIN remains signed.
- **Profile top QC:** ERA5 pressure-level data extend to approximately 1 hPa, so a profile-top AGL proxy near 31 km is expected; the plausibility ceiling is 35 km rather than 30 km.
