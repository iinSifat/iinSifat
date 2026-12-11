import unittest
from datetime import date, datetime, timedelta, timezone
from unittest.mock import patch

from scripts.fetch_contributions import collect
from scripts.profile_data import build_payload, reporting_period, validate_payload


class ProfileDataTests(unittest.TestCase):
    def setUp(self) -> None:
        self.today = date(2026, 12, 11)
        self.start, _ = reporting_period(self.today)
        self.daily_counts: dict[date, int] = {}
        current = self.start
        while current <= self.today:
            self.daily_counts[current] = 0
            current += timedelta(days=1)

    def test_builds_months_streaks_and_totals_from_daily_values(self) -> None:
        self.daily_counts[self.today - timedelta(days=2)] = 2
        self.daily_counts[self.today - timedelta(days=1)] = 1
        self.daily_counts[self.today] = 4
        self.daily_counts[self.today - timedelta(days=6)] = 3

        payload = build_payload(
            self.daily_counts,
            self.today,
            datetime(2026, 12, 11, tzinfo=timezone.utc),
        )

        self.assertEqual(payload["total_contributions"], 10)
        self.assertEqual(payload["active_days"], 4)
        self.assertEqual(payload["current_streak"], 3)
        self.assertEqual(payload["longest_streak"], 3)
        self.assertEqual(len(payload["months"]), 12)
        self.assertEqual(sum(month["count"] for month in payload["months"]), 10)
        self.assertEqual(validate_payload(payload), payload)

    def test_today_zero_does_not_break_current_streak(self) -> None:
        self.daily_counts[self.today - timedelta(days=1)] = 1
        self.daily_counts[self.today - timedelta(days=2)] = 1

        payload = build_payload(self.daily_counts, self.today)

        self.assertEqual(payload["current_streak"], 2)

    def test_rejects_daily_and_monthly_total_mismatch(self) -> None:
        payload = build_payload(self.daily_counts, self.today)
        payload["months"][0]["count"] = 1

        with self.assertRaisesRegex(ValueError, "Monthly totals"):
            validate_payload(payload)

    def test_graphql_collection_requires_complete_daily_calendar(self) -> None:
        contribution_days = [
            {"date": current.isoformat(), "contributionCount": 1}
            for current in self.daily_counts
        ]
        result = {
            "data": {
                "user": {
                    "contributionsCollection": {
                        "contributionCalendar": {
                            "weeks": [{"contributionDays": contribution_days}]
                        }
                    }
                }
            }
        }

        with patch("scripts.fetch_contributions._graphql_request", return_value=result):
            payload = collect(self.today, token="test-token")

        self.assertEqual(payload["total_contributions"], len(contribution_days))
        self.assertEqual(payload["username"], "iinSifat")

        result["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"][0][
            "contributionDays"
        ].pop()
        with patch("scripts.fetch_contributions._graphql_request", return_value=result):
            with self.assertRaisesRegex(RuntimeError, "expected daily contribution records"):
                collect(self.today, token="test-token")

    def test_fetch_requires_token_without_making_a_request(self) -> None:
        with patch.dict("os.environ", {}, clear=True), patch(
            "scripts.fetch_contributions._graphql_request"
        ) as request:
            with self.assertRaisesRegex(RuntimeError, "PROFILE_READ_TOKEN"):
                collect(self.today, token=None)
        request.assert_not_called()


if __name__ == "__main__":
    unittest.main()
