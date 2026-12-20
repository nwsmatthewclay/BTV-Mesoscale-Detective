import unittest
import numpy as np
import pandas as pd

from severe_weather_research.acquisition.compare_igra_era5_vertical_profiles import (
    interpolate_log_pressure, interpolate_height, pressure_layer, summarize_differences,
)


class TestVerticalProfileComparison(unittest.TestCase):
    def test_log_pressure_interpolation(self):
        levels = pd.DataFrame({"pressure_hpa":[1000.0, 500.0], "temperature_c":[0.0, 10.0]})
        target = np.sqrt(1000.0 * 500.0)
        self.assertAlmostEqual(interpolate_log_pressure(levels, "temperature_c", target), 5.0)

    def test_log_pressure_does_not_extrapolate(self):
        levels = pd.DataFrame({"pressure_hpa":[1000.0, 500.0], "temperature_c":[0.0, 10.0]})
        self.assertTrue(np.isnan(interpolate_log_pressure(levels, "temperature_c", 400.0)))

    def test_height_interpolation_within_gap(self):
        levels = pd.DataFrame({"height_m_agl":[0.0, 1000.0], "u_wind_ms":[0.0, 10.0]})
        self.assertAlmostEqual(interpolate_height(levels, "u_wind_ms", 500.0), 5.0)

    def test_height_interpolation_rejects_large_gap(self):
        levels = pd.DataFrame({"height_m_agl":[0.0, 2000.0], "u_wind_ms":[0.0, 10.0]})
        self.assertTrue(np.isnan(interpolate_height(levels, "u_wind_ms", 1000.0, max_gap_m=1500.0)))

    def test_height_interpolation_does_not_extrapolate(self):
        levels = pd.DataFrame({"height_m_agl":[100.0, 1000.0], "u_wind_ms":[0.0, 10.0]})
        self.assertTrue(np.isnan(interpolate_height(levels, "u_wind_ms", 0.0)))

    def test_pressure_layer_boundaries(self):
        self.assertEqual(pressure_layer(900), "surface-850_hPa")
        self.assertEqual(pressure_layer(700), "850-500_hPa")
        self.assertEqual(pressure_layer(400), "500-300_hPa")
        self.assertEqual(pressure_layer(200), "300-100_hPa")

    def test_summary_metrics(self):
        frame = pd.DataFrame({"role":["primary"]*3, "diff":[-2.0, 0.0, 4.0]})
        summary = summarize_differences(frame, ["role"], {"temperature":"diff"})
        self.assertEqual(summary.iloc[0].n_level_pairs, 3)
        self.assertAlmostEqual(summary.iloc[0].bias_era5_minus_igra, 2.0/3.0)
        self.assertAlmostEqual(summary.iloc[0].mae, 2.0)
        self.assertAlmostEqual(summary.iloc[0].rmse, np.sqrt(20.0/3.0))


if __name__ == "__main__":
    unittest.main()
