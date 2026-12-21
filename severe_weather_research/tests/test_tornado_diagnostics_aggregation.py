"""Regression tests for event-day weighting, MetPy calculations, and diagnostic QA."""
import unittest
import numpy as np
import pandas as pd

from severe_weather_research.acquisition.calculate_tornado_era5_diagnostics import calc_one, nonnegative_energy

from severe_weather_research.acquisition.calculate_tornado_era5_diagnostics import (
    aggregate_event_day_diagnostics,
)


class TestEventDayWeighting(unittest.TestCase):
    def test_tracks_receive_equal_weight_within_event_day(self):
        rows = [
            {"event_day_id": "DAY-A", "event_date_local": "2020-01-01", "track_id": "A1", "sbcape_jkg": 1.0, "time_basis": "verified_occurrence_window"},
            {"event_day_id": "DAY-A", "event_date_local": "2020-01-01", "track_id": "A1", "sbcape_jkg": 1.0, "time_basis": "verified_occurrence_window"},
            {"event_day_id": "DAY-A", "event_date_local": "2020-01-01", "track_id": "A1", "sbcape_jkg": 1.0, "time_basis": "verified_occurrence_window"},
            {"event_day_id": "DAY-A", "event_date_local": "2020-01-01", "track_id": "A1", "sbcape_jkg": 1.0, "time_basis": "verified_occurrence_window"},
            {"event_day_id": "DAY-A", "event_date_local": "2020-01-01", "track_id": "A2", "sbcape_jkg": 9.0, "time_basis": "approximate_occurrence_window"},
        ]
        track, event, context = aggregate_event_day_diagnostics(rows, ["sbcape_jkg"])
        self.assertEqual(len(track), 2)
        self.assertEqual(float(event.iloc[0]["sbcape_jkg"]), 5.0)
        self.assertEqual(int(event.iloc[0]["tracks_in_event_day"]), 2)
        self.assertTrue(context.empty)

    def test_context_only_track_is_not_mixed_into_time_anchored_composite(self):
        rows = [
            {"event_day_id": "DAY-A", "event_date_local": "2020-01-01", "track_id": "A1", "sbcape_jkg": 4.0, "time_basis": "verified_occurrence_window"},
            {"event_day_id": "DAY-B", "event_date_local": "2020-01-02", "track_id": "B1", "sbcape_jkg": 9.0, "time_basis": "report_time_only"},
        ]
        _, event, context = aggregate_event_day_diagnostics(rows, ["sbcape_jkg"])
        self.assertEqual(event.event_day_id.tolist(), ["DAY-A"])
        self.assertEqual(context.event_day_id.tolist(), ["DAY-B"])
        self.assertEqual(float(context.iloc[0]["sbcape_jkg"]), 9.0)

    def test_energy_raw_values_and_floor_counts_survive_event_aggregation(self):
        rows = [
            {"event_day_id": "DAY-A", "event_date_local": "2020-01-01", "track_id": "A1",
             "sbcape_jkg": 0.0, "mlcape_raw_jkg": -0.8, "mlcape_floor_applied": True,
             "time_basis": "verified_occurrence_window"},
            {"event_day_id": "DAY-A", "event_date_local": "2020-01-01", "track_id": "A1",
             "sbcape_jkg": 10.0, "mlcape_raw_jkg": 10.0, "mlcape_floor_applied": False,
             "time_basis": "verified_occurrence_window"},
            {"event_day_id": "DAY-A", "event_date_local": "2020-01-01", "track_id": "A2",
             "sbcape_jkg": 20.0, "mlcape_raw_jkg": 20.0, "mlcape_floor_applied": False,
             "time_basis": "approximate_occurrence_time"},
        ]
        track, event, _ = aggregate_event_day_diagnostics(
            rows, ["sbcape_jkg", "mlcape_raw_jkg"])
        first_track = track.loc[track.track_id == "A1"].iloc[0]
        self.assertAlmostEqual(float(first_track["mlcape_raw_jkg"]), 4.6)
        self.assertEqual(int(first_track["mlcape_floor_count"]), 1)
        self.assertEqual(int(event.iloc[0]["mlcape_floor_count"]), 1)
        self.assertAlmostEqual(float(event.iloc[0]["mlcape_raw_jkg"]), 12.3)

    def test_ncei_report_time_context_stays_separate_from_tornado_time_anchored_sample(self):
        rows = [
            {"event_day_id": "BTV002", "event_date_local": "2008-06-10", "track_id": "R1",
             "sbcape_jkg": 100.0, "time_basis": "NCEI_report_time_standard_time_converted_to_UTC",
             "timing_status": "report_time_context_only", "event_day_weight": "0.25",
             "control_tier": "strict_local_control_candidate"},
            {"event_day_id": "BTV002", "event_date_local": "2008-06-10", "track_id": "R2",
             "sbcape_jkg": 200.0, "time_basis": "NCEI_report_time_standard_time_converted_to_UTC",
             "timing_status": "report_time_context_only", "event_day_weight": "0.25",
             "control_tier": "strict_local_control_candidate"},
            {"event_day_id": "BTV016", "event_date_local": "2022-08-30", "track_id": "R3",
             "sbcape_jkg": 300.0, "time_basis": "NCEI_report_time_standard_time_converted_to_UTC",
             "timing_status": "report_time_context_only", "event_day_weight": "0.25",
             "control_tier": "strict_local_control_candidate"},
        ]
        track, anchored, context = aggregate_event_day_diagnostics(rows, ["sbcape_jkg"])
        self.assertTrue(anchored.empty)
        self.assertEqual(len(context), 2)
        btv002 = context.loc[context.event_day_id == "BTV002"].iloc[0]
        btv016 = context.loc[context.event_day_id == "BTV016"].iloc[0]
        self.assertAlmostEqual(float(btv002["sbcape_jkg"]), 150.0)
        self.assertAlmostEqual(float(btv016["sbcape_jkg"]), 300.0)
        self.assertEqual(float(btv002["event_day_weight"]), 0.25)
        self.assertEqual(btv002["control_tier"], "strict_local_control_candidate")
        self.assertEqual(btv002["time_basis"], "NCEI_report_time_standard_time_converted_to_UTC")
        self.assertEqual(btv002["timing_status"], "report_time_context_only")
        self.assertEqual(int(btv002["tracks_in_event_day"]), 2)

    def test_each_event_day_is_one_output_row(self):
        rows = [
            {"event_day_id": "DAY-A", "event_date_local": "2020-01-01", "track_id": "A1", "sbcape_jkg": 2.0, "time_basis": "verified_occurrence_window"},
            {"event_day_id": "DAY-B", "event_date_local": "2020-01-02", "track_id": "B1", "sbcape_jkg": 6.0, "time_basis": "approximate_occurrence_time"},
            {"event_day_id": "DAY-B", "event_date_local": "2020-01-02", "track_id": "B1", "sbcape_jkg": 8.0, "time_basis": "approximate_occurrence_time"},
        ]
        _, event, _ = aggregate_event_day_diagnostics(rows, ["sbcape_jkg"])
        self.assertEqual(len(event), 2)
        self.assertEqual(float(event.loc[event.event_day_id == "DAY-B", "sbcape_jkg"].iloc[0]), 7.0)


class TestNonnegativeEnergyHandling(unittest.TestCase):
    def test_negative_raw_energy_is_preserved_and_operational_value_floored(self):
        value, raw, floored = nonnegative_energy(-0.8011)
        self.assertEqual(value, 0.0)
        self.assertAlmostEqual(raw, -0.8011)
        self.assertTrue(floored)

    def test_positive_and_zero_energy_are_not_flagged(self):
        self.assertEqual(nonnegative_energy(125.0), (125.0, 125.0, False))
        self.assertEqual(nonnegative_energy(0.0), (0.0, 0.0, False))

    def test_nonfinite_energy_remains_nonfinite(self):
        value, raw, floored = nonnegative_energy(np.nan)
        self.assertTrue(np.isnan(value))
        self.assertTrue(np.isnan(raw))
        self.assertFalse(floored)


class TestMetPyProfileDiagnostics(unittest.TestCase):
    @staticmethod
    def synthetic_profile():
        pressure = np.array([
            1000, 975, 950, 925, 900, 875, 850, 825, 800, 775, 750,
            725, 700, 675, 650, 625, 600, 575, 550, 525, 500, 475,
            450, 425, 400, 375, 350, 325, 300, 275, 250, 225, 200,
            175, 150, 125, 100,
        ], dtype=float)
        height = -8000.0 * np.log(pressure / 1000.0)
        temperature = 288.15 - 0.0062 * height
        rh = np.clip(82.0 - height / 350.0, 18.0, 90.0)
        u = 3.0 + 0.0025 * height
        v = 1.0 + 0.0015 * height
        rows = []
        for p, z, t, r, uu, vv in zip(pressure, height, temperature, rh, u, v):
            rows.append({
                "pressure_hpa": p, "height_m_agl": z, "temperature_k": t,
                "relative_humidity_pct": r, "u_wind_ms": uu, "v_wind_ms": vv,
                "below_ground_level": bool(p >= 1000.0),
                "surface_pressure_hpa": 1000.0, "t2m_k": 288.15,
                "d2m_k": 283.15, "u10_ms": 3.0, "v10_ms": 1.0,
            })
        return pd.DataFrame(rows)

    def test_water_and_downdraft_diagnostics_are_finite(self):
        result = calc_one(self.synthetic_profile())
        self.assertTrue(np.isfinite(result["pwat_mm"]), result.get("pwat_error"))
        self.assertGreater(result["pwat_mm"], 0.0)
        self.assertTrue(np.isfinite(result["dcape_jkg"]), result.get("dcape_error"))
        self.assertGreaterEqual(result["dcape_jkg"], 0.0)
        self.assertTrue(np.isfinite(result["dcape_min_temp_c"]))

    def test_core_kinematics_are_finite_on_complete_profile(self):
        result = calc_one(self.synthetic_profile())
        self.assertEqual(result["kinematic_status"], "pass")
        for field in ("shear01_kt", "shear03_kt", "shear06_kt",
                      "srh01_total", "srh03_total"):
            self.assertTrue(np.isfinite(result[field]), field)    
    def test_thermodynamics_survive_insufficient_kinematic_depth(self):
        profile = self.synthetic_profile()
        shallow = profile[profile["height_m_agl"] <= 4000.0].copy()
        result = calc_one(shallow)
        self.assertEqual(result["kinematic_status"], "review")
        self.assertTrue(np.isfinite(result["sbcape_jkg"]))
        self.assertTrue(np.isfinite(result["pwat_mm"]))
        self.assertTrue(np.isnan(result["shear06_kt"]))



if __name__ == "__main__":
    unittest.main()
