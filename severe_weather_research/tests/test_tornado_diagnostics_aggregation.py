"""Regression tests for event-day tornado diagnostic weighting."""
import unittest

from severe_weather_research.acquisition.calculate_tornado_era5_diagnostics import (
    aggregate_event_day_diagnostics,
)


class TestEventDayWeighting(unittest.TestCase):
    def test_tracks_receive_equal_weight_within_event_day(self):
        rows = [
            {"event_day_id": "DAY-A", "event_date_local": "2020-01-01", "track_id": "A1", "sbcape_jkg": 1.0},
            {"event_day_id": "DAY-A", "event_date_local": "2020-01-01", "track_id": "A1", "sbcape_jkg": 1.0},
            {"event_day_id": "DAY-A", "event_date_local": "2020-01-01", "track_id": "A1", "sbcape_jkg": 1.0},
            {"event_day_id": "DAY-A", "event_date_local": "2020-01-01", "track_id": "A1", "sbcape_jkg": 1.0},
            {"event_day_id": "DAY-A", "event_date_local": "2020-01-01", "track_id": "A2", "sbcape_jkg": 9.0},
        ]
        track, event = aggregate_event_day_diagnostics(rows, ["sbcape_jkg"])
        self.assertEqual(len(track), 2)
        self.assertEqual(float(event.iloc[0]["sbcape_jkg"]), 5.0)
        self.assertEqual(int(event.iloc[0]["tracks_in_event_day"]), 2)

    def test_each_event_day_is_one_output_row(self):
        rows = [
            {"event_day_id": "DAY-A", "event_date_local": "2020-01-01", "track_id": "A1", "sbcape_jkg": 2.0},
            {"event_day_id": "DAY-B", "event_date_local": "2020-01-02", "track_id": "B1", "sbcape_jkg": 6.0},
            {"event_day_id": "DAY-B", "event_date_local": "2020-01-02", "track_id": "B1", "sbcape_jkg": 8.0},
        ]
        _, event = aggregate_event_day_diagnostics(rows, ["sbcape_jkg"])
        self.assertEqual(len(event), 2)
        self.assertEqual(float(event.loc[event.event_day_id == "DAY-B", "sbcape_jkg"].iloc[0]), 7.0)


if __name__ == "__main__":
    unittest.main()
