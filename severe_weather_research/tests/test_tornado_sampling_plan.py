"""Tests for equal-event-day weighting in the tornado ERA5 sample plan."""
import unittest

from severe_weather_research.acquisition.prepare_tornado_era5_samples import (
    build_event_day_composite_plan,
)


class TestEventDayCompositePlan(unittest.TestCase):
    def test_overlapping_tracks_are_deduplicated_and_day_weight_sums_to_one(self):
        track_rows = [
            {"case_id":"A","event_day_id":"DAY-A","event_date_local":"2022-07-18","valid_time_utc":"2022-07-18T21:00:00Z","track_id":"A-1","time_basis":"verified_occurrence_window","temporal_method":"verified"},
            {"case_id":"A","event_day_id":"DAY-A","event_date_local":"2022-07-18","valid_time_utc":"2022-07-18T22:00:00Z","track_id":"A-1","time_basis":"verified_occurrence_window","temporal_method":"verified"},
            {"case_id":"A","event_day_id":"DAY-A","event_date_local":"2022-07-18","valid_time_utc":"2022-07-18T21:00:00Z","track_id":"A-2","time_basis":"verified_occurrence_window","temporal_method":"verified"},
            {"case_id":"B","event_day_id":"DAY-B","event_date_local":"2021-03-26","valid_time_utc":"2021-03-26T17:00:00Z","track_id":"B-1","time_basis":"verified_occurrence_window","temporal_method":"verified"},
        ]
        result = build_event_day_composite_plan(track_rows)
        day_a = [row for row in result if row["event_day_id"] == "DAY-A"]
        day_b = [row for row in result if row["event_day_id"] == "DAY-B"]
        self.assertEqual(len(day_a), 2)
        self.assertEqual(len(day_b), 1)
        self.assertEqual(day_a[0]["contributing_track_count"], 2)
        self.assertAlmostEqual(sum(row["composite_weight"] for row in day_a), 1.0)
        self.assertAlmostEqual(sum(row["composite_weight"] for row in day_b), 1.0)

    def test_empty_plan_returns_empty_result(self):
        self.assertEqual(build_event_day_composite_plan([]), [])


if __name__ == "__main__":
    unittest.main()
