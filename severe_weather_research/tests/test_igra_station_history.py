"""Tests for fixed-width IGRA station-history parsing and match audit."""
import tempfile
import unittest
from pathlib import Path

from severe_weather_research.acquisition.audit_igra_station_history import (
    parse_metadata_record, build_match_audit, build_location_consistency, distance_km,
)


def record(station="USM00074389", name="GRAY", lat=43.89, lon=-70.25,
           elev=124.5, year=2010, month=1, day=1, event="STATION MOVED",
           date_uncertain="0", before="OLD SITE", after="NEW SITE"):
    chars = [" "] * 354
    def put(a, b, value):
        chars[a:b] = list(str(value).ljust(b-a)[:b-a])
    put(0,11,station); put(12,17,"74389"); put(18,48,name)
    put(51,60,f"{lat:9.4f}"); put(63,72,f"{lon:9.4f}")
    put(75,81,f"{elev:6.1f}"); put(84,88,f"{year:04d}")
    put(89,91,f"{month:02d}"); put(92,94,f"{day:02d}")
    put(95,97,"00"); put(98,99,date_uncertain); put(100,119,event)
    put(123,163,before); put(165,167,"TO"); put(168,208,after)
    put(210,235,"TEST REFERENCE")
    return "".join(chars)


class TestIGRAStationHistory(unittest.TestCase):
    def test_fixed_width_fields_parse(self):
        parsed = parse_metadata_record(record())
        self.assertEqual(parsed["station_id"], "USM00074389")
        self.assertEqual(parsed["event_date"], "2010-01-01")
        self.assertEqual(parsed["event_type"], "STATION MOVED")
        self.assertAlmostEqual(parsed["latitude"], 43.89)
        self.assertAlmostEqual(parsed["longitude"], -70.25)
        self.assertAlmostEqual(parsed["elevation_m"], 124.5)
        self.assertEqual(parsed["before_info"], "OLD SITE")
        self.assertEqual(parsed["after_info"], "NEW SITE")

    def test_unknown_date_is_not_fabricated(self):
        line = list(record())
        line[89:91] = list("99")
        parsed = parse_metadata_record("".join(line))
        self.assertIsNone(parsed["event_date"])

    def test_historical_coordinate_discrepancy_is_flagged_not_accepted(self):
        records = [
            parse_metadata_record(record(year=2000, lat=47.9, lon=-70.25)),
            parse_metadata_record(record(year=2010, lat=47.9, lon=-70.25)),
        ]
        manifest = [{
            "event_day_id":"DAY-A", "station_id":"USM00074389",
            "station_name":"Gray Maine", "event_start_utc":"2012-05-29T19:25:00Z",
            "igra_nominal_time_utc":"2012-05-30T00:00:00Z",
            "station_latitude":"43.8925", "station_longitude":"-70.2572",
        }]
        rows = build_location_consistency(manifest, records)
        self.assertEqual(len(rows), 1)
        self.assertGreater(rows[0]["distance_from_current_inventory_km"], 400)
        self.assertEqual(rows[0]["location_consistency"], "major_discrepancy_gt_20km")
        self.assertFalse(rows[0]["accepted_for_era5_matching"])

    def test_station_move_event_wins_same_day_tie(self):
        records = [
            parse_metadata_record(record(year=1997, lat=42.75, lon=-73.8,
                                         event="CHANGE SONDE MODEL")),
            parse_metadata_record(record(year=1997, lat=42.7, lon=-73.8333,
                                         event="STATION MOVED")),
        ]
        manifest = [{
            "event_day_id":"DAY-ALB", "station_id":"USM00074389",
            "station_name":"Test station", "event_start_utc":"2008-07-18T19:00:00Z",
            "igra_nominal_time_utc":"2008-07-19T00:00:00Z",
            "station_latitude":"42.75", "station_longitude":"-73.8",
        }]
        audit = build_match_audit(manifest, records)
        self.assertEqual(audit[0]["history_event_type"], "STATION MOVED")
        self.assertAlmostEqual(audit[0]["history_latitude"], 42.7)

    def test_distance_zero_for_identical_coordinates(self):
        self.assertAlmostEqual(distance_km(42.75, -73.8, 42.75, -73.8), 0.0)

    def test_match_uses_latest_record_on_or_before_event(self):
        records = [
            parse_metadata_record(record(year=2000, lat=43.8, lon=-70.1)),
            parse_metadata_record(record(year=2010, lat=43.9, lon=-70.2)),
            parse_metadata_record(record(year=2020, lat=44.0, lon=-70.3)),
        ]
        manifest = [{
            "event_day_id":"DAY-A", "station_id":"USM00074389",
            "station_name":"Gray Maine", "event_start_utc":"2012-05-29T19:25:00Z",
            "igra_nominal_time_utc":"2012-05-30T00:00:00Z",
            "station_latitude":"43.8925", "station_longitude":"-70.2572",
        }]
        audit = build_match_audit(manifest, records)
        self.assertEqual(audit[0]["history_record_date"], "2010-01-01")
        self.assertEqual(audit[0]["history_latitude"], 43.9)
        self.assertEqual(audit[0]["history_record_selection"],
                         "latest_dated_metadata_record_on_or_before_event")


if __name__ == "__main__":
    unittest.main()
