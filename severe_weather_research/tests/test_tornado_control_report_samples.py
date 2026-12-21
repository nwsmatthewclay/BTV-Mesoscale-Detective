import csv
import gzip
import tempfile
import unittest
from pathlib import Path

from severe_weather_research.acquisition.build_tornado_control_report_samples import (
    build_samples,
    read_rows,
    timezone_offset_hours,
)


FIELDS = [
    "EVENT_ID", "STATE", "CZ_NAME", "WFO", "BEGIN_DATE_TIME", "CZ_TIMEZONE",
    "EVENT_TYPE", "MAGNITUDE", "MAGNITUDE_TYPE", "BEGIN_LAT", "BEGIN_LON",
    "BEGIN_LOCATION", "SOURCE", "EVENT_NARRATIVE",
]


class TestControlReportSampling(unittest.TestCase):
    def _write_annual_file(self, folder, year, rows):
        path = folder / f"StormEvents_details-ftp_v1.0_d{year}_test.csv.gz"
        with gzip.open(path, "wt", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        return path

    def _row(self, event_id, date_time, timezone_code, event_type, magnitude):
        return {
            "EVENT_ID": event_id,
            "STATE": "VERMONT",
            "CZ_NAME": "CHITTENDEN",
            "WFO": "BTV",
            "BEGIN_DATE_TIME": date_time,
            "CZ_TIMEZONE": timezone_code,
            "EVENT_TYPE": event_type,
            "MAGNITUDE": str(magnitude),
            "MAGNITUDE_TYPE": "EG" if event_type == "Thunderstorm Wind" else "",
            "BEGIN_LAT": "44.48",
            "BEGIN_LON": "-73.15",
            "BEGIN_LOCATION": "BURLINGTON",
            "SOURCE": "NWS Employee",
            "EVENT_NARRATIVE": "Synthetic test report.",
        }

    def test_est_standard_time_conversion_and_equal_event_weights(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ncei = root / "ncei"
            ncei.mkdir()
            self._write_annual_file(ncei, 2008, [
                self._row("2008001", "10-JUN-08 11:35:00", "EST-5", "Thunderstorm Wind", 60),
                self._row("2008002", "10-JUN-08 12:00:00", "EST-5", "Hail", 0.75),
            ])
            self._write_annual_file(ncei, 2022, [
                self._row("2022001", "30-AUG-22 15:13:00", "EST-5", "Thunderstorm Wind", 70),
            ])
            self._write_annual_file(ncei, 2017, [
                self._row("2017001", "18-MAY-17 16:29:00", "EST-5", "Thunderstorm Wind", 55),
                self._row("2017002", "18-MAY-17 16:30:00", "EST-5", "Hail", 0.75),
            ])
            self._write_annual_file(ncei, 2004, [
                self._row("2004001", "18-MAY-04 15:50:00", "EST", "Thunderstorm Wind", 74),
            ])

            disposition_path = root / "dispositions.csv"
            with disposition_path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(
                    stream,
                    fieldnames=["event_day_id", "candidate_date", "strict_local_control_candidate"],
                )
                writer.writeheader()
                writer.writerows([
                    {"event_day_id": "BTV002", "candidate_date": "2008-06-10", "strict_local_control_candidate": "yes_candidate"},
                    {"event_day_id": "BTV016", "candidate_date": "2022-08-30", "strict_local_control_candidate": "yes_candidate"},
                    {"event_day_id": "BTV020", "candidate_date": "2017-05-18", "strict_local_control_candidate": "yes_candidate"},
                    {"event_day_id": "BTV024", "candidate_date": "2004-05-18", "strict_local_control_candidate": "yes_candidate"},
                ])

            samples, summaries, qa = build_samples(read_rows(disposition_path), ncei)
            self.assertEqual(len(summaries), 4)
            self.assertEqual(len(samples), 4)
            self.assertFalse(qa["errors"])
            self.assertAlmostEqual(qa["sample_weight_sum"], 1.0)
            self.assertAlmostEqual(qa["event_day_weight_sum"], 1.0)
            self.assertTrue(all(float(row["event_day_weight"]) == 0.25 for row in samples))
            self.assertEqual({row["event_day_id"] for row in samples}, {"BTV002", "BTV016", "BTV020", "BTV024"})
            by_id = {row["report_id"]: row for row in samples}
            self.assertEqual(by_id["2008001"]["report_time_utc"], "2008-06-10T16:35:00Z")
            self.assertEqual(by_id["2008001"]["era5_valid_time_utc"], "2008-06-10T17:00:00Z")
            self.assertEqual(by_id["2022001"]["report_time_utc"], "2022-08-30T20:13:00Z")
            self.assertEqual(by_id["2017001"]["report_time_utc"], "2017-05-18T21:29:00Z")
            self.assertEqual(by_id["2004001"]["report_time_utc"], "2004-05-18T20:50:00Z")

    def test_timezone_offsets(self):
        self.assertEqual(timezone_offset_hours("EST-5"), -5)
        self.assertEqual(timezone_offset_hours("EDT-4"), -4)
        self.assertEqual(timezone_offset_hours("EST"), -5)
        self.assertEqual(timezone_offset_hours("UTC"), 0)

    def test_non_btv_or_nonsevere_reports_are_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ncei = root / "ncei"
            ncei.mkdir()
            rows = [
                self._row("wind49", "10-JUN-08 11:35:00", "EST-5", "Thunderstorm Wind", 49),
                self._row("hail075", "10-JUN-08 12:00:00", "EST-5", "Hail", 0.75),
                self._row("otherwfo", "10-JUN-08 12:05:00", "EST-5", "Thunderstorm Wind", 60),
            ]
            rows[-1]["WFO"] = "ALY"
            self._write_annual_file(ncei, 2008, rows)
            with self.assertRaisesRegex(ValueError, "no severe wind/hail NCEI reports"):
                from severe_weather_research.acquisition.build_tornado_control_report_samples import load_case_reports
                load_case_reports(next(ncei.glob("*.csv.gz")), "BTV002", __import__("datetime").date(2008, 6, 10))


if __name__ == "__main__":
    unittest.main()
