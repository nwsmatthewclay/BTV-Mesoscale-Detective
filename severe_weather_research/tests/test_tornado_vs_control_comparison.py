import unittest
import pandas as pd

from severe_weather_research.processing.compare_tornado_vs_control_era5 import build_comparison


class TestTornadoControlComparison(unittest.TestCase):
    def test_equal_event_day_descriptive_comparison(self):
        tornado = pd.DataFrame([
            {"event_day_id": "TOR1", "event_date_local": "2020-05-01", "sbcape_jkg": 100.0},
            {"event_day_id": "TOR2", "event_date_local": "2021-05-01", "sbcape_jkg": 300.0},
        ])
        control = pd.DataFrame([
            {"event_day_id": "CTL1", "event_date_local": "2008-06-10", "sbcape_jkg": 50.0,
             "control_tier": "strict_local_control_candidate", "time_basis": "NCEI_report_time_standard_time_converted_to_UTC",
             "event_day_weight": 0.5, "tracks_in_event_day": 59},
            {"event_day_id": "CTL2", "event_date_local": "2022-08-30", "sbcape_jkg": 150.0,
             "control_tier": "strict_local_control_candidate", "time_basis": "NCEI_report_time_standard_time_converted_to_UTC",
             "event_day_weight": 0.5, "tracks_in_event_day": 8},
        ])
        comparison, values, summary = build_comparison(tornado, control)
        row = comparison.loc[comparison.metric == "sbcape_jkg"].iloc[0]
        self.assertEqual(row.tornado_event_days_n, 2)
        self.assertEqual(row.control_event_days_n, 2)
        self.assertEqual(row.tornado_median, 200.0)
        self.assertEqual(row.control_median, 100.0)
        self.assertEqual(row.median_difference_tornado_minus_control, 100.0)
        self.assertEqual(summary["status"], "descriptive_only")
        self.assertEqual(summary["control_event_day_weights_sum"], 1.0)
        self.assertEqual(len(values), 4)
        self.assertFalse(any("p_value" in col for col in comparison.columns))

    def test_rejects_non_strict_or_non_ncei_control_rows(self):
        tornado = pd.DataFrame([
            {"event_day_id": "TOR1", "event_date_local": "2020-05-01", "sbcape_jkg": 100.0},
        ])
        control = pd.DataFrame([
            {"event_day_id": "CTL1", "event_date_local": "2008-06-10", "sbcape_jkg": 50.0,
             "control_tier": "event_summary_provisional_control", "time_basis": "NCEI_report_time_context",
             "event_day_weight": 1.0},
        ])
        with self.assertRaisesRegex(ValueError, "strict_local_control_candidate"):
            build_comparison(tornado, control)

    def test_rejects_duplicate_event_days(self):
        tornado = pd.DataFrame([
            {"event_day_id": "TOR1", "event_date_local": "2020-05-01", "sbcape_jkg": 100.0},
            {"event_day_id": "TOR1", "event_date_local": "2020-05-01", "sbcape_jkg": 120.0},
        ])
        control = pd.DataFrame([
            {"event_day_id": "CTL1", "event_date_local": "2008-06-10", "sbcape_jkg": 50.0,
             "control_tier": "strict_local_control_candidate", "time_basis": "NCEI_report_time_context",
             "event_day_weight": 1.0},
        ])
        with self.assertRaisesRegex(ValueError, "one row per event day"):
            build_comparison(tornado, control)


if __name__ == "__main__":
    unittest.main()
