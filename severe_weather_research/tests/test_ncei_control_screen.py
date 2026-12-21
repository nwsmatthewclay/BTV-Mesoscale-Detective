import unittest
import pandas as pd

from severe_weather_research.acquisition.screen_controls_ncei_storm_events import (
    latest_annual_files, parse_local_event_date, filter_tornado_events, build_screen, REGIONAL_STATES, distance_from_kbtv_km,
)


class TestNCEIControlScreen(unittest.TestCase):
    def test_latest_revision_selected_per_year(self):
        html = """
        <a href="StormEvents_details-ftp_v1.0_d2011_c20250101.csv.gz">old</a>
        <a href="StormEvents_details-ftp_v1.0_d2011_c20260323.csv.gz">new</a>
        <a href="StormEvents_details-ftp_v1.0_d2022_c20260323.csv.gz">2022</a>
        """
        result = latest_annual_files(html, {2011, 2022})
        self.assertEqual(result[2011], "StormEvents_details-ftp_v1.0_d2011_c20260323.csv.gz")
        self.assertEqual(result[2022], "StormEvents_details-ftp_v1.0_d2022_c20260323.csv.gz")

    def test_missing_year_raises(self):
        with self.assertRaises(RuntimeError):
            latest_annual_files("", {2012})

    def test_local_date_parsing(self):
        parsed = parse_local_event_date(pd.Series([
            "5/26/2011 16:45:00", "04/1/2012 20:48:00",
            "26-MAY-11 16:45:00", "bad"
        ]))
        self.assertEqual(parsed.iloc[0].strftime("%Y-%m-%d"), "2011-05-26")
        self.assertEqual(parsed.iloc[1].strftime("%Y-%m-%d"), "2012-04-01")
        self.assertEqual(parsed.iloc[2].strftime("%Y-%m-%d"), "2011-05-26")
        self.assertTrue(pd.isna(parsed.iloc[3]))

    def test_state_and_tornado_filter(self):
        frame = pd.DataFrame({
            "EVENT_ID":[1,2,3,4],
            "STATE":["VERMONT","NEW YORK","NEW HAMPSHIRE","VERMONT"],
            "EVENT_TYPE":["Tornado","Tornado","Tornado","Hail"],
            "BEGIN_DATE_TIME":["5/26/2011 16:45:00"]*4,
            "WFO":["BTV","BGM","ALY","BTV"],
        })
        result = filter_tornado_events([frame])
        self.assertEqual(result.EVENT_ID.astype(str).tolist(), ["1","2"])
        regional = filter_tornado_events([frame], states=REGIONAL_STATES)
        self.assertEqual(regional.EVENT_ID.astype(str).tolist(), ["1","2","3"])

    def test_regional_state_set_includes_adjacent_northeast_states(self):
        self.assertTrue({"PENNSYLVANIA", "NEW HAMPSHIRE", "MASSACHUSETTS", "MAINE"}.issubset(REGIONAL_STATES))
        self.assertNotIn("OHIO", REGIONAL_STATES)

    def test_kbtv_reference_distance(self):
        self.assertLess(distance_from_kbtv_km(44.5, -73.1), 10)
        self.assertGreater(distance_from_kbtv_km(41.8922, -76.5270), 350)

    def test_near_and_broad_regional_counts_are_separated(self):
        controls = pd.DataFrame({"EVENT_DAY_ID":["BTV001"],"DATE":pd.to_datetime(["2011-05-26"])})
        events = pd.DataFrame({
            "EVENT_ID":["near","far"], "STATE":["NEW YORK","PENNSYLVANIA"],
            "WFO":["BTV","BGM"], "BEGIN_DATE_LOCAL":pd.to_datetime(["2011-05-26","2011-05-26"]),
            "BEGIN_TIME":["1200","1800"], "CZ_NAME":["CLINTON","BRADFORD"], "CZ_TYPE":["C","C"],
            "BEGIN_LOCATION":["TOWN A","MILAN"], "END_LOCATION":["",""],
            "BEGIN_LAT":[44.5,41.8922], "BEGIN_LON":[-73.1,-76.5270],
            "END_LAT":["",""], "END_LON":["",""], "TOR_F_SCALE":["EF0","EF1"], "MAGNITUDE":["",""],
            "EPISODE_ID":["50","51"], "EVENT_NARRATIVE":["near","far"], "EPISODE_NARRATIVE":["",""],
            "SOURCE_FILE":["test.csv.gz","test.csv.gz"],
        })
        summary, details = build_screen(controls, events)
        self.assertEqual(summary.iloc[0].NCEI_TORNADO_EVENTS_WITHIN_250KM_OF_KBTV, 1)
        self.assertEqual(summary.iloc[0].NCEI_TORNADO_EVENTS_OVER_250KM_FROM_KBTV, 1)
        self.assertEqual(len(details), 2)

    def test_screen_is_conservative_and_includes_plus_minus_one_day(self):
        controls = pd.DataFrame({
            "EVENT_DAY_ID":["BTV001"], "DATE":pd.to_datetime(["2011-05-26"])
        })
        events = pd.DataFrame({
            "EVENT_ID":["101"], "STATE":["NEW YORK"], "WFO":["BGM"], "BEGIN_DATE_LOCAL":pd.to_datetime(["2011-05-27"]),
            "BEGIN_TIME":["0100"], "CZ_NAME":["CLINTON"], "CZ_TYPE":["C"],
            "BEGIN_LOCATION":["TOWN A"], "END_LOCATION":[""], "BEGIN_LAT":[""], "BEGIN_LON":[""],
            "END_LAT":[""], "END_LON":[""], "TOR_F_SCALE":["EF0"], "MAGNITUDE":[""],
            "EPISODE_ID":["50"], "EVENT_NARRATIVE":["test"], "EPISODE_NARRATIVE":["test"],
            "SOURCE_FILE":["test.csv.gz"],
        })
        summary, details = build_screen(controls, events)
        self.assertEqual(summary.iloc[0].NCEI_STATEWIDE_TORNADO_EVENTS_IN_WINDOW, 1)
        self.assertEqual(summary.iloc[0].OFFICIAL_SCREEN_STATUS, "statewide_tornado_records_other_WFO_review_CWA")
        self.assertEqual(summary.iloc[0].NCEI_OTHER_WFO_TORNADO_EVENTS_IN_WINDOW, 1)
        self.assertEqual(summary.iloc[0].NCEI_BTV_WFO_TORNADO_EVENTS_IN_WINDOW, 0)
        self.assertEqual(details.iloc[0].NCEI_WFO, "BGM")
        self.assertEqual(len(details), 1)

    def test_btv_wfo_tornado_gets_priority_status(self):
        controls = pd.DataFrame({"EVENT_DAY_ID":["BTV003"],"DATE":pd.to_datetime(["2010-07-21"])})
        events = pd.DataFrame({
            "EVENT_ID":["102"], "STATE":["VERMONT"], "WFO":["BTV"],
            "BEGIN_DATE_LOCAL":pd.to_datetime(["2010-07-21"]),
            "BEGIN_TIME":["1200"], "CZ_NAME":["CHITTENDEN"], "CZ_TYPE":["C"],
            "BEGIN_LOCATION":["TOWN"], "END_LOCATION":[""], "BEGIN_LAT":[""], "BEGIN_LON":[""],
            "END_LAT":[""], "END_LON":[""], "TOR_F_SCALE":["EF0"], "MAGNITUDE":[""],
            "EPISODE_ID":["51"], "EVENT_NARRATIVE":["test"], "EPISODE_NARRATIVE":["test"],
            "SOURCE_FILE":["test.csv.gz"],
        })
        summary, _ = build_screen(controls, events)
        self.assertEqual(summary.iloc[0].OFFICIAL_SCREEN_STATUS,
                         "BTV_WFO_tornado_record_in_review_window")
        self.assertEqual(summary.iloc[0].NCEI_BTV_WFO_TORNADO_EVENTS_IN_WINDOW, 1)

    def test_no_match_is_not_verified_control(self):
        controls = pd.DataFrame({"EVENT_DAY_ID":["BTV002"],"DATE":pd.to_datetime(["2010-07-21"])})
        summary, details = build_screen(controls, pd.DataFrame(columns=["EVENT_ID","BEGIN_DATE_LOCAL"]))
        self.assertEqual(summary.iloc[0].OFFICIAL_SCREEN_STATUS,
                         "no_statewide_tornado_record_in_SED_window_not_verified_control")
        self.assertTrue(details.empty)


if __name__ == "__main__":
    unittest.main()
