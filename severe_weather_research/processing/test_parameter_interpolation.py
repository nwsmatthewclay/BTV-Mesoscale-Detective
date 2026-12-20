import unittest
import numpy as np
from metpy.units import units

from calculate_parameters import interp_at_pressure, interp_at_height, cape_diagnostics


class TestPressureInterpolation(unittest.TestCase):
    def test_700_500_hpa_lapse_rate_uses_pressure_not_height(self):
        pressure = np.array([1000, 900, 800, 700, 600, 500, 400], dtype=float)
        height = np.array([0, 1000, 2000, 3000, 4000, 5000, 6000], dtype=float)
        temperature = np.array([20, 15, 10, 5, 0, -5, -10], dtype=float)
        z700 = interp_at_pressure(pressure, height, 700)
        z500 = interp_at_pressure(pressure, height, 500)
        t700 = interp_at_height(height, temperature, z700)
        t500 = interp_at_height(height, temperature, z500)
        lapse = (t700 - t500) / ((z500 - z700) / 1000.0)
        self.assertAlmostEqual(z700, 3000.0, places=6)
        self.assertAlmostEqual(z500, 5000.0, places=6)
        self.assertAlmostEqual(lapse, 5.0, places=6)

    def test_pressure_interpolation_returns_nan_outside_profile(self):
        pressure = np.array([1000, 900, 800, 700], dtype=float)
        height = np.array([0, 1000, 2000, 3000], dtype=float)
        self.assertTrue(np.isnan(interp_at_pressure(pressure, height, 500)))

    def test_negative_cape_is_floored_but_raw_value_is_preserved(self):
        raw, value, floored = cape_diagnostics(-25 * units('J/kg'))
        self.assertEqual(raw, -25.0)
        self.assertEqual(value, 0.0)
        self.assertTrue(floored)

    def test_positive_cape_is_unchanged(self):
        raw, value, floored = cape_diagnostics(1250 * units('J/kg'))
        self.assertEqual(raw, 1250.0)
        self.assertEqual(value, 1250.0)
        self.assertFalse(floored)


if __name__ == "__main__":
    unittest.main()
