"""Regression tests for fixed-width NOAA IGRA v2.2 sounding parsing."""
import unittest
from severe_weather_research.acquisition.parse_igra_soundings import parse_header, parse_level, summarize


class TestIGRAHeader(unittest.TestCase):
    def test_00z_nominal_time_rolls_late_evening_launch_to_previous_day(self):
        header = parse_header("#CAM00071722 2026 05 30 00 2317  126 ncdc-gts ncdc-gts  461417  -760811")
        self.assertEqual(header["observation_time_utc"], "2026-05-30T00:00:00+00:00")
        self.assertEqual(header["release_time_utc"], "2026-05-29T23:17:00+00:00")
        self.assertEqual(header["release_minus_nominal_minutes"], -43)
        self.assertEqual(header["num_levels_reported"], 126)
        self.assertAlmostEqual(header["latitude"], 46.1417)
        self.assertAlmostEqual(header["longitude"], -76.0811)

    def test_12z_launch_remains_on_same_utc_date(self):
        header = parse_header("#CAM00071722 2026 05 30 12 1116  138 ncdc-gts ncdc-gts  461417  -760811")
        self.assertEqual(header["release_time_utc"], "2026-05-30T11:16:00+00:00")
        self.assertEqual(header["release_minus_nominal_minutes"], -44)


class TestIGRALevel(unittest.TestCase):
    def test_pressure_level_units_and_dewpoint_depression(self):
        level = parse_level("21 -9999  98700B-9999    88B-9999    60   350    26 ", 199.0)
        self.assertEqual(level["level_group"], "pressure")
        self.assertAlmostEqual(level["pressure_hpa"], 987.0)
        self.assertAlmostEqual(level["temperature_c"], 8.8)
        self.assertAlmostEqual(level["dewpoint_depression_c"], 6.0)
        self.assertAlmostEqual(level["dewpoint_c"], 2.8)
        self.assertAlmostEqual(level["wind_speed_ms"], 2.6)
        self.assertAlmostEqual(level["u_wind_ms"], 0.451, places=2)
        self.assertIsNone(level["height_m_msl"])
        self.assertEqual(level["height_m_agl"], 0.0)
        self.assertEqual(level["height_source"], "surface_level_assigned_zero_agl")

    def test_surface_level_is_zero_agl_even_when_gph_is_reported(self):
        level = parse_level("21 -9999  98700B00300B   88B-9999    60   350    26 ", 199.0)
        self.assertEqual(level["height_m_msl"], 300.0)
        self.assertEqual(level["height_m_agl"], 0.0)
        self.assertEqual(level["height_source"], "surface_level_assigned_zero_agl")
        self.assertTrue(level["has_height"])

    def test_height_only_wind_level_is_retained_for_kinematics(self):
        level = parse_level("30 -9999  -9999   300 -9999 -9999 -9999   340   113 ", 199.0)
        self.assertEqual(level["level_group"], "nonpressure")
        self.assertAlmostEqual(level["height_m_agl"], 101.0)
        self.assertAlmostEqual(level["wind_speed_ms"], 11.3)
        self.assertTrue(level["has_wind"])
        self.assertFalse(level["has_temperature"])

    def test_surface_and_height_only_winds_form_a_ground_referenced_profile(self):
        header = parse_header("#CAM00071722 2026 05 30 00 2317  126 ncdc-gts ncdc-gts  461417  -760811")
        surface = parse_level("21 -9999  98700B-9999    88B-9999    60   350    26 ", 199.0)
        aloft = parse_level("30 -9999  -9999   300 -9999 -9999 -9999   340   113 ", 199.0)
        result = summarize(header, [surface, aloft], 199.0)
        self.assertEqual(result["wind_levels_0_6km_agl"], 2)
        self.assertEqual(result["max_wind_vertical_gap_0_6km_m"], 101.0)
        self.assertEqual(result["pressure_levels_with_reported_height_0_6km_agl"], 0)
        self.assertEqual(result["pressure_levels_with_temperature_and_moisture"], 1)

    def test_missing_and_qc_removed_values_are_not_used(self):
        level = parse_level("21 -9999  98700B-9999    88B-9999    60   350    26 ", 199.0)
        self.assertIsNone(level["height_m_msl"])
        self.assertIsNone(level["relative_humidity_pct"])


if __name__ == "__main__":
    unittest.main()
