import unittest

from severe_weather_research.acquisition.build_tornado_control_era5_metadata import build_metadata


def sample(case_id, report_id, valid_time, weight="0.0625"):
    year_date = valid_time[:10]
    return {
        "event_day_id": case_id,
        "event_date_local": {
            "BTV002": "2008-06-10",
            "BTV016": "2022-08-30",
            "BTV020": "2017-05-18",
            "BTV024": "2004-05-18",
        }[case_id],
        "report_id": report_id,
        "era5_valid_time_utc": valid_time,
        "latitude": "44.48",
        "longitude": "-73.15",
        "location": "BURLINGTON",
        "county": "CHITTENDEN",
        "time_basis": "NCEI_BEGIN_DATE_TIME_converted_with_CZ_TIMEZONE",
        "sample_weight": weight,
        "event_day_weight": "0.25",
        "within_event_day_weight": "0.25",
        "event_type": "Thunderstorm Wind",
        "report_severity": "severe_wind_ge_50kt",
        "magnitude": "60",
        "magnitude_type": "EG",
        "report_source": "NWS Employee",
        "control_tier": "strict_local_control_candidate",
    }


class TestControlEra5Metadata(unittest.TestCase):
    def test_builds_unique_report_points_and_utc_manifest_ranges(self):
        samples = [
            sample("BTV002", "2008001", "2008-06-10T17:00:00Z"),
            sample("BTV002", "2008002", "2008-06-11T01:00:00Z"),
            sample("BTV016", "2022001", "2022-08-30T20:00:00Z"),
            sample("BTV020", "2017001", "2017-05-18T21:00:00Z"),
            sample("BTV020", "2017002", "2017-05-19T00:00:00Z"),
            sample("BTV024", "2004001", "2004-05-18T21:00:00Z"),
        ]
        points, plan, manifest, qa = build_metadata(samples)
        self.assertEqual(len(points), 6)
        self.assertEqual(len(plan), 6)
        self.assertFalse(qa["errors"])
        self.assertEqual({row["sample_role"] for row in points}, {"severe_report_context"})
        self.assertTrue(all(row["source_url"].endswith(row["report_id"]) for row in points))
        by_case = {row["case_id"]: row for row in manifest}
        self.assertEqual(by_case["BTV002"]["start_date_utc"], "2008-06-10")
        self.assertEqual(by_case["BTV002"]["end_date_utc"], "2008-06-11")
        self.assertEqual(by_case["BTV020"]["start_date_utc"], "2017-05-18")
        self.assertEqual(by_case["BTV020"]["end_date_utc"], "2017-05-19")
        self.assertEqual(by_case["BTV016"]["start_date_utc"], "2022-08-30")
        self.assertEqual(by_case["BTV016"]["end_date_utc"], "2022-08-30")

    def test_duplicate_report_id_is_rejected(self):
        row = sample("BTV002", "2008001", "2008-06-10T17:00:00Z")
        points, plan, manifest, qa = build_metadata([
            row,
            sample("BTV002", "2008001", "2008-06-10T18:00:00Z"),
            sample("BTV016", "2022001", "2022-08-30T20:00:00Z"),
            sample("BTV020", "2017001", "2017-05-18T21:00:00Z"),
            sample("BTV024", "2004001", "2004-05-18T21:00:00Z"),
        ])
        self.assertTrue(any("duplicate control report track_id" in e for e in qa["errors"]))


if __name__ == "__main__":
    unittest.main()
