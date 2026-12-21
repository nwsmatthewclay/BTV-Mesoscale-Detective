import unittest

import pandas as pd

from severe_weather_research.acquisition.qa_tornado_lsr_candidates import missing_months_for_window


class TestIemArchiveCoverage(unittest.TestCase):
    def test_marks_missing_event_month(self):
        self.assertEqual(
            missing_months_for_window(pd.Timestamp("2026-04-16"), {"2026-04"}),
            ["2026-04"],
        )

    def test_marks_missing_adjacent_month_at_boundary(self):
        self.assertEqual(
            missing_months_for_window(pd.Timestamp("2008-06-01"), {"2008-05"}),
            ["2008-05"],
        )

    def test_no_gap_when_all_three_dates_covered(self):
        self.assertEqual(
            missing_months_for_window(pd.Timestamp("2026-04-16"), set()),
            [],
        )

    def test_returns_sorted_unique_months(self):
        self.assertEqual(
            missing_months_for_window(
                pd.Timestamp("2026-04-01"),
                {"2026-05", "2026-03", "2026-04", "2026-04"},
            ),
            ["2026-03", "2026-04", "2026-05"],
        )


if __name__ == "__main__":
    unittest.main()
