#!/usr/bin/env python3
"""Shared contribution-data contract and calculations for the profile cards."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any


USERNAME = "iinSifat"
SCHEMA_VERSION = 1
MONTH_COUNT = 12


def month_start(value: date) -> date:
    return value.replace(day=1)


def shift_month(value: date, offset: int) -> date:
    month_index = value.year * 12 + value.month - 1 + offset
    return date(month_index // 12, month_index % 12 + 1, 1)


def reporting_period(today: date) -> tuple[date, date]:
    return shift_month(month_start(today), -(MONTH_COUNT - 1)), today


def _current_streak(days: list[dict[str, Any]], through: date) -> int:
    index = len(days) - 1
    if days[index]["date"] == through.isoformat() and days[index]["count"] == 0:
        index -= 1

    streak = 0
    while index >= 0 and days[index]["count"] > 0:
        streak += 1
        index -= 1
    return streak


def _longest_streak(days: list[dict[str, Any]]) -> int:
    longest = current = 0
    for day in days:
        current = current + 1 if day["count"] > 0 else 0
        longest = max(longest, current)
    return longest


def build_payload(
    daily_counts: dict[date, int],
    through: date,
    generated_at: datetime | None = None,
) -> dict[str, Any]:
    start, end = reporting_period(through)
    days: list[dict[str, Any]] = []
    current = start
    while current <= end:
        count = daily_counts.get(current, 0)
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise ValueError(f"Contribution count for {current.isoformat()} must be a non-negative integer")
        days.append({"date": current.isoformat(), "count": count})
        current += timedelta(days=1)

    monthly_totals = {shift_month(start, i).strftime("%Y-%m"): 0 for i in range(MONTH_COUNT)}
    for day in days:
        monthly_totals[day["date"][:7]] += day["count"]

    timestamp = generated_at or datetime.now(timezone.utc)
    if timestamp.tzinfo is None:
        raise ValueError("generated_at must include a timezone")
    timestamp = timestamp.astimezone(timezone.utc)

    return {
        "schema_version": SCHEMA_VERSION,
        "username": USERNAME,
        "generated_at": timestamp.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "period": {"from": start.isoformat(), "to": end.isoformat()},
        "total_contributions": sum(day["count"] for day in days),
        "active_days": sum(day["count"] > 0 for day in days),
        "current_streak": _current_streak(days, end),
        "longest_streak": _longest_streak(days),
        "months": [
            {"month": month, "count": count}
            for month, count in monthly_totals.items()
        ],
        "days": days,
    }


def validate_payload(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict) or payload.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("Unsupported or invalid contribution data schema")
    if payload.get("username") != USERNAME:
        raise ValueError(f"Contribution data must belong to {USERNAME}")

    try:
        start = date.fromisoformat(payload["period"]["from"])
        end = date.fromisoformat(payload["period"]["to"])
        datetime.fromisoformat(payload["generated_at"].replace("Z", "+00:00"))
    except (KeyError, TypeError, ValueError, AttributeError) as error:
        raise ValueError("Contribution data has invalid dates or generated_at timestamp") from error

    if start != shift_month(month_start(end), -(MONTH_COUNT - 1)) or start > end:
        raise ValueError("Contribution data does not cover the expected 12-month reporting period")

    days = payload.get("days")
    if not isinstance(days, list):
        raise ValueError("Contribution data days must be a list")
    expected_day_count = (end - start).days + 1
    if len(days) != expected_day_count:
        raise ValueError("Contribution data must contain every day in its reporting period")

    daily_total = 0
    active_days = 0
    monthly_totals = {shift_month(start, i).strftime("%Y-%m"): 0 for i in range(MONTH_COUNT)}
    for offset, day_record in enumerate(days):
        if not isinstance(day_record, dict):
            raise ValueError("Each contribution day must be an object")
        expected_date = start + timedelta(days=offset)
        count = day_record.get("count")
        if day_record.get("date") != expected_date.isoformat():
            raise ValueError("Contribution days must be consecutive and ordered")
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise ValueError("Contribution counts must be non-negative integers")
        daily_total += count
        active_days += count > 0
        monthly_totals[expected_date.strftime("%Y-%m")] += count

    expected_months = [
        {"month": month, "count": count}
        for month, count in monthly_totals.items()
    ]
    if payload.get("months") != expected_months:
        raise ValueError("Monthly totals do not match the daily contribution data")
    if payload.get("total_contributions") != daily_total:
        raise ValueError("Total contributions do not match the daily contribution data")
    if payload.get("active_days") != active_days:
        raise ValueError("Active-day total does not match the daily contribution data")
    if payload.get("current_streak") != _current_streak(days, end):
        raise ValueError("Current streak does not match the daily contribution data")
    if payload.get("longest_streak") != _longest_streak(days):
        raise ValueError("Longest streak does not match the daily contribution data")
    return payload


def load_payload(path: Path) -> dict[str, Any]:
    import json

    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"Could not read contribution data from {path}: {error}") from error
    return validate_payload(payload)
