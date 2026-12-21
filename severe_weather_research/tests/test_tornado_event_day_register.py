import unittest

from severe_weather_research.acquisition.validate_tornado_event_day_register import validate_register


class TestTornadoEventDayRegister(unittest.TestCase):
    def setUp(self):
        self.events = [
            {"EVENT_DAY_ID": "DAY-A", "DATE": "2020-05-01", "TORNADO_REPORTS": "2"},
            {"EVENT_DAY_ID": "DAY-B", "DATE": "2021-06-02", "TORNADO_REPORTS": "1"},
        ]
        self.manifest = [
            {"case_id": "CASE-A", "event_date_local": "2020-05-01"},
            {"case_id": "CASE-B", "event_date_local": "2021-06-02"},
        ]
        self.tracks = [
            {"case_id": "TRACK-A1", "event_day_id": "DAY-A", "event_date_local": "2020-05-01"},
            {"case_id": "TRACK-A2", "event_day_id": "DAY-A", "event_date_local": "2020-05-01"},
            {"track_id": "TRACK-B1", "event_day_id": "DAY-B", "event_date_local": "2021-06-02"},
        ]

    def test_validates_consistent_event_days_and_track_counts(self):
        result = validate_register(self.events, self.manifest, self.tracks, 2, 3)
        self.assertEqual(result["status"], "pass")
        self.assertEqual(result["event_days"], 2)
        self.assertEqual(result["tracks"], 3)
        self.assertEqual(result["tracks_by_event_day"], {"DAY-A": 2, "DAY-B": 1})

    def test_rejects_stale_or_extra_event_day(self):
        stale = self.events + [
            {"EVENT_DAY_ID": "OLD", "DATE": "2019-01-01", "TORNADO_REPORTS": "1"}
        ]
        with self.assertRaisesRegex(ValueError, "IDs do not match"):
            validate_register(stale, self.manifest, self.tracks)

    def test_rejects_incorrect_track_count(self):
        wrong = [dict(row) for row in self.events]
        wrong[0]["TORNADO_REPORTS"] = "1"
        with self.assertRaisesRegex(ValueError, "track cohort requires"):
            validate_register(wrong, self.manifest, self.tracks)

    def test_rejects_manifest_date_mismatch(self):
        wrong_manifest = [dict(row) for row in self.manifest]
        wrong_manifest[1]["event_date_local"] = "2021-06-03"
        with self.assertRaisesRegex(ValueError, "manifest dates do not match"):
            validate_register(self.events, wrong_manifest, self.tracks)

    def test_rejects_duplicate_track_ids(self):
        duplicate = self.tracks + [dict(self.tracks[0])]
        with self.assertRaisesRegex(ValueError, "duplicate track ID"):
            validate_register(self.events, self.manifest, duplicate)


if __name__ == "__main__":
    unittest.main()
