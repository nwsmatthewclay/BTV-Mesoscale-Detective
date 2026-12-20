"""Tests for conservative ERA5 spatial sample-point construction."""
import unittest

from severe_weather_research.acquisition.build_tornado_spatial_samples import build_points


def track(track_id, lat0, lon0, lat1, lon1):
    return {
        "track_id": track_id, "event_day_id": "DAY", "event_date_local": "2022-07-18",
        "location": "test location", "coordinate_status": "published_endpoints",
        "start_lat": str(lat0), "start_lon": str(lon0),
        "end_lat": str(lat1), "end_lon": str(lon1),
        "source_confidence": "high", "source_url": "https://example.org/source",
    }


class TestSpatialSamplePoints(unittest.TestCase):
    def test_distinct_endpoints_create_start_midpoint_end(self):
        points = build_points([track("A", 44.0, -73.0, 44.2, -72.8)])
        self.assertEqual([p["sample_role"] for p in points], ["start", "midpoint", "end"])
        self.assertEqual(points[1]["latitude"], "44.100000")
        self.assertEqual(points[1]["longitude"], "-72.900000")

    def test_coincident_rounded_endpoints_create_one_point_not_track_line(self):
        points = build_points([track("B", 44.69, -72.26, 44.69, -72.26)])
        self.assertEqual(len(points), 1)
        self.assertEqual(points[0]["sample_role"], "reported_point")
        self.assertEqual(points[0]["geometry_status"], "coincident_rounded_endpoints_single_point")

    def test_explicit_report_location_is_not_mislabeled_as_track_midpoint(self):
        row = track("C", "", "", "", "")
        row["coordinate_status"] = "reported_point"
        row["reported_lat"] = "44.11"
        row["reported_lon"] = "-72.43"
        points = build_points([row])
        self.assertEqual(len(points), 1)
        self.assertEqual(points[0]["sample_role"], "reported_point")
        self.assertEqual(points[0]["geometry_status"], "published_report_location_only")
        self.assertEqual(points[0]["latitude"], "44.110000")
        self.assertEqual(points[0]["longitude"], "-72.430000")

    def test_incomplete_coordinates_are_not_geocoded(self):
        row = track("D", 44.0, -73.0, 44.1, -72.9)
        row["coordinate_status"] = "partial_coordinates_not_sampled"
        self.assertEqual(build_points([row]), [])


if __name__ == "__main__":
    unittest.main()
