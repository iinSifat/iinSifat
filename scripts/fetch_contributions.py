#!/usr/bin/env python3
"""Fetch GitHub contribution-calendar data and write the shared JSON contract."""

from __future__ import annotations

import json
import os
import sys
from datetime import date, datetime, time, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .profile_data import USERNAME, build_payload, reporting_period, validate_payload


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "contributions.json"
GRAPHQL_URL = "https://api.github.com/graphql"
QUERY = """
query ProfileContributionCalendar($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""


def _graphql_request(token: str, today: date) -> dict[str, Any]:
    start, end = reporting_period(today)
    variables = {
        "login": USERNAME,
        "from": datetime.combine(start, time.min, timezone.utc).isoformat().replace("+00:00", "Z"),
        "to": datetime.combine(end, time.max, timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
    }
    body = json.dumps({"query": QUERY, "variables": variables}).encode("utf-8")
    request = Request(
        GRAPHQL_URL,
        data=body,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/vnd.github+json",
            "User-Agent": "iinSifat-profile-readme",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=30) as response:
            response_body = response.read(2_000_001)
    except HTTPError as error:
        raise RuntimeError(f"GitHub GraphQL request failed with HTTP {error.code}") from None
    except URLError as error:
        raise RuntimeError(f"Could not reach GitHub GraphQL API: {error.reason}") from None

    if len(response_body) > 2_000_000:
        raise RuntimeError("GitHub GraphQL response exceeded the 2 MB safety limit")
    try:
        result = json.loads(response_body)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise RuntimeError("GitHub GraphQL returned invalid JSON") from error
    if not isinstance(result, dict):
        raise RuntimeError("GitHub GraphQL returned an invalid response")
    if result.get("errors"):
        messages = "; ".join(
            item.get("message", "Unknown GraphQL error")
            for item in result["errors"]
            if isinstance(item, dict)
        )
        raise RuntimeError(f"GitHub GraphQL query failed: {messages or 'Unknown GraphQL error'}")
    return result


def collect(today: date | None = None, token: str | None = None) -> dict[str, Any]:
    token = token or os.environ.get("PROFILE_READ_TOKEN")
    if not token:
        raise RuntimeError("Set the PROFILE_READ_TOKEN environment variable to a read-only GitHub token")

    today = today or datetime.now(timezone.utc).date()
    result = _graphql_request(token, today)
    try:
        user = result["data"]["user"]
        if user is None:
            raise RuntimeError(f"GitHub user {USERNAME} was not found")
        calendar = user["contributionsCollection"]["contributionCalendar"]
        contribution_days = [
            day
            for week in calendar["weeks"]
            for day in week["contributionDays"]
        ]
    except (KeyError, TypeError) as error:
        raise RuntimeError("GitHub GraphQL response did not contain the expected contribution calendar") from error

    daily_counts: dict[date, int] = {}
    start, end = reporting_period(today)
    for item in contribution_days:
        try:
            day = date.fromisoformat(item["date"])
            count = item["contributionCount"]
        except (KeyError, TypeError, ValueError) as error:
            raise RuntimeError("GitHub contribution calendar contained an invalid day") from error
        if start <= day <= end:
            if day in daily_counts:
                raise RuntimeError(f"GitHub returned duplicate contribution data for {day.isoformat()}")
            if isinstance(count, bool) or not isinstance(count, int) or count < 0:
                raise RuntimeError(f"GitHub returned an invalid contribution count for {day.isoformat()}")
            daily_counts[day] = count

    expected_days = (end - start).days + 1
    if len(daily_counts) != expected_days:
        raise RuntimeError(
            f"GitHub returned {len(daily_counts)} of {expected_days} expected daily contribution records"
        )

    payload = build_payload(daily_counts, today)
    return validate_payload(payload)


def main() -> int:
    try:
        payload = collect()
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    except (OSError, RuntimeError, ValueError) as error:
        print(f"Contribution fetch failed: {error}", file=sys.stderr)
        return 1

    print(
        f"Wrote {OUTPUT.relative_to(ROOT)} "
        f"({payload['total_contributions']} contributions, "
        f"{payload['period']['from']} to {payload['period']['to']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
