"""Tests for observed IGRA profile kinematic diagnostics."""
import unittest
import numpy as np
import pandas as pd

from severe_weather_research.acquisition.calculate_igra_profile_diagnostics import calculate_wind_diagnostics, _floor_cape


class TestIGRAWindDiagnostics(unittest.TestCase):
    def test_negative_raw_cape_is_floored_but_preserved(self):
        floored, raw, applied = _floor_cape(-37.5)
        self.assertEqual(floored, 0.0)
        self.assertEqual(raw, -37.5)
        self.assertTrue(applied)
        self.assertEqual(_floor_cape(125.0), (125.0, 125.0, False))

    @staticmethod
    def profile(heights=None):
        if heights is None:
            heights = [100, 500, 1000, 2000, 3000, 4000, 5000, 5500, 6000]
        heights = np.asarray(heights, dtype=float)
        return pd.DataFrame({
            "height_m_agl": heights,
            "u_wind_ms": 0.001 * heights,
            "v_wind_ms": 0.0005 * heights,
        })

    def test_bulk_shear_uses_lowest_observed_height_not_ground_extrapolation(self):
        result = calculate_wind_diagnostics(self.profile())
        self.assertEqual(result["kinematic_status"], "pass")
        self.assertEqual(result["kinematic_base_height_m_agl"], 100.0)
        self.assertAlmostEqual(result["shear01_base_to_top_ms"], np.hypot(0.9, 0.45), places=6)
        self.assertAlmostEqual(result["shear03_base_to_top_ms"], np.hypot(2.9, 1.45), places=6)
        self.assertAlmostEqual(result["shear06_base_to_top_ms"], np.hypot(5.9, 2.95), places=6)

    def test_bunkers_and_srh_are_finite_and_signed_components_close(self):
        result = calculate_wind_diagnostics(self.profile())
        for key in ("bunkers_rm_u_ms", "bunkers_rm_v_ms", "bunkers_lm_u_ms",
                    "bunkers_lm_v_ms", "srh01_total", "srh03_total"):
            self.assertTrue(np.isfinite(result[key]), key)
        self.assertAlmostEqual(result["srh01_positive"] + result["srh01_negative"], result["srh01_total"], places=6)
        self.assertAlmostEqual(result["srh03_positive"] + result["srh03_negative"], result["srh03_total"], places=6)

    def test_large_vertical_gap_is_flagged_for_review(self):
        result = calculate_wind_diagnostics(self.profile([100, 500, 1000, 2000, 4000, 6000]))
        self.assertEqual(result["kinematic_status"], "review")
        self.assertIn("discontinuous", result["kinematic_reason"])

    def test_profile_without_low_level_wind_is_not_extrapolated(self):
        result = calculate_wind_diagnostics(self.profile([400, 700, 1000, 2000, 3000, 4000, 5000, 5500, 6000]))
        self.assertEqual(result["kinematic_status"], "review")
        self.assertEqual(result["kinematic_base_height_m_agl"], 400.0)


if __name__ == "__main__":
    unittest.main()
