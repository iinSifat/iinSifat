#!/usr/bin/env python3
"""Render the profile's animated SVG cards and self-contained local preview."""

from __future__ import annotations

import html
import os
from datetime import date, datetime
from pathlib import Path
from typing import Any, Callable, TypedDict

from .profile_data import load_payload


ROOT = Path(__file__).resolve().parents[1]
CARDS = ROOT / "cards"
DATA = ROOT / "data" / "contributions.json"
PREVIEW = ROOT / "preview" / "profile.html"

PAPER = "#F6F4EF"
INK = "#252B30"
MUTED = "#716F68"
RULE = "#E4DED3"
BLUE = "#52738E"
TERRACOTTA = "#B86F59"
MUSTARD = "#C39A45"
SERIF = "Georgia, 'Times New Roman', serif"
SANS = "Arial, Helvetica, sans-serif"
MONO = "'Courier New', monospace"
STATIC = os.environ.get("STATIC") == "1"


class WorldCard(TypedDict):
    number: str
    name: str
    color: str
    copy: str
    mark: Callable[[str], str]


PROJECTS: tuple[dict[str, str], ...] = (
    {
        "slug": "dengue-outbreak-prediction-system",
        "name": "Dengue Outbreak Prediction System",
        "kind": "ACADEMIC MACHINE-LEARNING PROJECT",
        "purpose": "Explores whether weather variables and past case counts can help forecast dengue risk in Bangladesh.",
        "contribution": "Linear-regression forecasts, K-means risk zones, Markov-chain transitions, and a Streamlit dashboard.",
        "detail": "An academic project exploring whether weather variables and past case counts can help forecast dengue risk in Bangladesh. I implemented linear-regression forecasts using weather, lag, and seasonal features; K-means clustering into low, medium, and high risk zones; and a Markov chain for week-to-week risk transitions. The Streamlit dashboard includes trends, predictions, risk zones, and error analysis. Forecasts are evaluated with RMSE, MAE, and R².",
        "status": "Synthetic dataset · Not validated · Not deployed",
        "stack": "PYTHON  /  PANDAS  /  SCIKIT-LEARN  /  STREAMLIT",
        "accent": BLUE,
    },
    {
        "slug": "Safe-Space",
        "name": "Safe Space",
        "kind": "DATABASE MANAGEMENT COURSEWORK",
        "purpose": "A locally run PHP/MySQL mental-health support platform with separate patient, professional, volunteer, and admin roles.",
        "contribution": "Role-specific flows, verification, bcrypt password hashing, and a relational schema of 48 tables.",
        "detail": "A mental-health support platform built as a database management course project. I worked on role-specific flows for patients, mental-health professionals, volunteers, and admins, alongside verification and access rules. The normalized 48-table schema covers sessions, availability, forums, notifications, badges, and audit logs. Authentication uses bcrypt password hashing, a separate admin login, session handling, and activity logging. The admin panel includes user verification, announcements, analytics, and moderation tools.",
        "status": "Coursework · Runs locally · No public deployment",
        "stack": "PHP  /  MYSQL  /  HTML & CSS  /  APACHE",
        "accent": TERRACOTTA,
    },
    {
        "slug": "AOOP",
        "name": "JavaFX & OOP Coursework",
        "kind": "ADVANCED OBJECT-ORIENTED PROGRAMMING",
        "purpose": "An indexed collection of Java exercises and JavaFX mini-applications created while learning the course material.",
        "contribution": "Examples cover collections, files, sockets, threads, scene switching, and small GUI applications.",
        "detail": "An indexed collection of Java exercises and JavaFX mini-applications from my Advanced Object-Oriented Programming course. The repository covers collections, file handling, sockets, threads, scene switching, and small GUI applications.",
        "status": "Coursework and reference code · Not production software",
        "stack": "JAVA  /  JAVAFX",
        "accent": MUSTARD,
    },
)


def document(width: int, height: int, label: str, body: str) -> str:
    static_css = (
        ".motion{animation:none!important;opacity:1!important;transform:none!important}"
        ".shine-overlay{display:none!important}"
        ".count-frame{display:none!important}.count-static{display:inline!important}"
        if STATIC
        else ""
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title description">
  <title id="title">{html.escape(label)}</title>
  <desc id="description">{html.escape(label)}</desc>
  <style>
    text {{ text-rendering: geometricPrecision; }}
    @keyframes rise {{ from {{ opacity:0; transform:translateY(14px) }} to {{ opacity:1; transform:none }} }}
    @keyframes tile-in {{ 0% {{ opacity:0; transform:translateY(28px) scale(.96) }} 72% {{ opacity:1; transform:translateY(-2px) scale(1.01) }} 100% {{ opacity:1; transform:none }} }}
    @keyframes graph-pop {{ 0% {{ opacity:0; transform:scale(.3) }} 72% {{ opacity:1; transform:scale(1.12) }} 100% {{ opacity:1; transform:none }} }}
    @keyframes grow {{ from {{ opacity:.45; transform:scaleY(.04) }} to {{ opacity:1; transform:scaleY(1) }} }}
    @keyframes pop {{ 0% {{ opacity:0; transform:scale(.55) }} 72% {{ opacity:1; transform:scale(1.12) }} 100% {{ opacity:1; transform:none }} }}
    @keyframes drift {{ 0%,100% {{ transform:translateY(0) }} 50% {{ transform:translateY(-2px) }} }}
    @keyframes shine {{ 0%,15% {{ opacity:0; transform:translateX(-300px) }} 24% {{ opacity:.85 }} 48%,100% {{ opacity:0; transform:translateX(340px) }} }}
    .motion {{ transform-box:fill-box; transform-origin:center }}
    .count-static {{ display:none }}
    .count-frame {{ display:inline }}
    .hero-name {{ animation:rise .8s cubic-bezier(.2,.7,.2,1) both }}
    .name-first {{ animation-delay:.1s }}
    .name-second {{ animation-delay:.28s }}
    .hero-copy {{ animation:rise .7s ease-out .46s both }}
    .shine-overlay {{ opacity:0; animation:shine 7s ease-in-out 1.7s infinite }}
    .world-tile {{ animation:tile-in .9s cubic-bezier(.2,.8,.2,1) both }}
    .world-mark {{ animation:drift 7s ease-in-out 2s infinite }}
    .graph-cell {{ animation:graph-pop .42s cubic-bezier(.2,.7,.2,1) both }}
    .activity-bar {{ transform-box:fill-box; transform-origin:center bottom; animation:grow .8s cubic-bezier(.2,.7,.2,1) both }}
    .best-value {{ animation:pop .42s ease-out both }}
    .project-card {{ animation:rise .8s cubic-bezier(.2,.7,.2,1) both }}
    .empty-state {{ animation:rise .7s ease-out 2.35s both }}
    @media (prefers-reduced-motion: reduce) {{ .motion {{ animation:none!important; opacity:1!important; transform:none!important }} .shine-overlay {{ display:none!important }} .count-frame {{ display:none!important }} .count-static {{ display:inline!important }} }}
    {static_css}
  </style>
  {body}
</svg>
"""
    return "\n".join(line.rstrip() for line in svg.splitlines()) + "\n"


def count_up(value: int, x: float, y: float, attributes: str, begin: float) -> str:
    final_text = f"{value:,}"
    if STATIC:
        return f'<text class="count-static" x="{x}" y="{y}" {attributes}>{final_text}</text>'

    duration = 1.1
    frames = 18
    elements: list[str] = []
    for frame in range(frames + 1):
        progress = frame / frames
        eased = 1 - (1 - progress) ** 3
        frame_text = final_text if frame == frames else f"{round(value * eased):,}"
        frame_start = begin + duration * progress
        text_element = (
            f'<text class="count-frame" x="{x}" y="{y}" {attributes} opacity="0">{frame_text}'
            f'<set attributeName="opacity" to="1" begin="{frame_start:.3f}s"/>'
        )
        if frame < frames:
            frame_end = begin + duration * (frame + 1) / frames
            text_element += f'<set attributeName="opacity" to="0" begin="{frame_end:.3f}s"/>'
        elements.append(text_element + "</text>")
    elements.append(
        f'<text class="count-static" x="{x}" y="{y}" {attributes}>{final_text}</text>'
    )
    return "".join(elements)


def hero() -> str:
    body = f"""
  <defs>
    <clipPath id="sifat-name">
      <text x="60" y="236" font-family="{SERIF}" font-style="italic" font-size="72" letter-spacing="-2.6">Sifat</text>
    </clipPath>
    <linearGradient id="name-shine" x1="0" x2="1">
      <stop offset="0" stop-color="{BLUE}" stop-opacity="0"/>
      <stop offset=".48" stop-color="#DCEAF0" stop-opacity=".9"/>
      <stop offset=".7" stop-color="{BLUE}" stop-opacity=".55"/>
      <stop offset="1" stop-color="{BLUE}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="0" y="0" width="660" height="440" fill="{PAPER}"/>

  <text x="64" y="68" fill="{MUTED}" font-family="{MONO}" font-size="12" letter-spacing="1.2">
    CSE UNDERGRADUATE  /  UNITED INTERNATIONAL UNIVERSITY
  </text>
  <text class="motion hero-name name-first" x="60" y="158" fill="{INK}" font-family="{SERIF}" font-size="72" letter-spacing="-2.6">
    Iffat Ibne Nashir
  </text>
  <text class="motion hero-name name-second" x="60" y="236" fill="{INK}" font-family="{SERIF}" font-size="72" letter-spacing="-2.6">
    <tspan font-style="italic" fill="{BLUE}">Sifat</tspan>
  </text>
  <g clip-path="url(#sifat-name)">
    <rect class="motion shine-overlay" x="60" y="168" width="250" height="82" fill="url(#name-shine)"/>
  </g>

  <g class="motion hero-copy" fill="{INK}" font-family="{SANS}" font-size="18">
    <text x="64" y="302">I’m drawn to software development and questions</text>
    <text x="64" y="330">at the intersection of machine learning, biology,</text>
    <text x="64" y="358">and public health. I’m learning by building</text>
    <text x="64" y="386">projects and strengthening my computer science</text>
    <text x="64" y="414">foundations.</text>
  </g>

"""
    return document(
        660,
        440,
        "Iffat Ibne Nashir Sifat — CSE undergraduate at United International University. "
        "Interested in software development and questions at the intersection of machine learning, biology, and public health. "
        "Personal introduction.",
        body,
    )


def build_mark(color: str) -> str:
    return f"""
    <g fill="none" stroke="{color}" stroke-width="1.4">
      <path d="M247 37h45v45h-45z" opacity=".66"/>
      <path d="M258 26h45v45h-45z" opacity=".78"/>
      <path d="M269 48h23M280.5 37v23" stroke-linecap="round"/>
      <circle cx="303" cy="26" r="3" fill="{color}" stroke="none"/>
    </g>
"""


def research_mark(color: str) -> str:
    return f"""
    <g fill="none" stroke="{color}" stroke-width="1.35">
      <path d="M261 31c9-9 22-4 23 7 2 11-8 18-18 15-10-3-12-15-5-22z" opacity=".82"/>
      <path d="M284 46c8-8 19-4 20 6 1 9-7 15-16 13-9-2-11-12-4-19z" opacity=".72"/>
      <path d="M250 59c7-8 18-5 19 4 1 9-7 14-15 12-8-2-10-10-4-16z" opacity=".62"/>
      <path d="M272 52l-7 8m18-9 8 3" stroke-linecap="round"/>
      <circle cx="271" cy="39" r="2.5" fill="{color}" stroke="none"/>
      <circle cx="295" cy="58" r="2.5" fill="{color}" stroke="none"/>
      <circle cx="258" cy="67" r="2.5" fill="{color}" stroke="none"/>
    </g>
"""


def learn_mark(color: str) -> str:
    return f"""
    <g fill="none" stroke="{color}" stroke-width="1.4" stroke-linecap="round">
      <path d="M250 42c8-12 22-16 34-10 12 6 16 19 10 30-7 13-22 17-34 10"
        opacity=".76"/>
      <path d="M261 65c-7-8-7-19 0-27 6-7 17-9 25-4" opacity=".58"/>
      <path d="M274 44l5-5 5 5m-4-4v12" />
      <circle cx="299" cy="31" r="2.5" fill="{color}" stroke="none"/>
      <circle cx="249" cy="71" r="2.5" fill="{color}" stroke="none"/>
    </g>
"""


WORLDS: tuple[WorldCard, ...] = (
    {
        "number": "01",
        "name": "BUILD",
        "color": BLUE,
        "copy": "Software engineering and development, explored through coursework and personal projects.",
        "mark": build_mark,
    },
    {
        "number": "02",
        "name": "RESEARCH",
        "color": TERRACOTTA,
        "copy": "Machine learning, computational biology, bioinformatics, and cancer research.",
        "mark": research_mark,
    },
    {
        "number": "03",
        "name": "LEARN",
        "color": MUSTARD,
        "copy":         "Strengthening core CS foundations, exploring new ideas, and learning through experimentation.",
        "mark": learn_mark,
    },
)


def world_card(world: WorldCard, index: int) -> str:
    color = world["color"]
    name = world["name"]
    number = world["number"]
    copy = world["copy"]
    mark = world["mark"]

    lines = {
        "BUILD": (
            "Software engineering and",
            "development, explored through",
            "coursework and personal projects.",
        ),
        "RESEARCH": (
            "Machine learning, computational",
            "biology, bioinformatics, and",
            "cancer research.",
        ),
        "LEARN": (
            "Strengthening core CS",
            "foundations, exploring new ideas,",
            "and learning through",
            "experimentation.",
        ),
    }[name]
    copy_svg = "".join(
        f'<text x="28" y="{164 + index * 21}" fill="{INK}" font-family="{SANS}" font-size="15">{html.escape(line)}</text>'
        for index, line in enumerate(lines)
    )
    body = f"""
  <g class="motion world-tile" style="animation-delay:{1.05 + index * 0.18:.2f}s">
  <rect x="1" y="1" width="338" height="280" rx="7" fill="{PAPER}" stroke="{RULE}"/>
  <path d="M28 24h34" stroke="{color}" stroke-width="2"/>
  <text x="28" y="48" fill="{MUTED}" font-family="{MONO}" font-size="11" letter-spacing="1">
    {number}  /  AN INTEREST
  </text>
  <g class="motion world-mark">{mark(color)}</g>
  <text x="26" y="123" fill="{INK}" font-family="{SERIF}" font-size="42" letter-spacing="-.6">{name}</text>
  {copy_svg}
  <path d="M28 250h284" stroke="{RULE}" stroke-width="1"/>
  <circle cx="29" cy="267" r="2.5" fill="{color}"/>
  <text x="39" y="271" fill="{MUTED}" font-family="{MONO}" font-size="10" letter-spacing=".8">
    CURIOSITY IN PRACTICE
  </text>
  </g>
"""
    return document(340, 282, f"{name}: {copy}", body)


def activity_cards(payload: dict[str, Any] | None) -> tuple[str, str]:
    if payload is None:
        message = "Contribution activity will appear after the first successful data refresh."
        return (
            no_data_heatmap(message),
            no_data_activity(message),
        )
    return heatmap(payload), activity(payload)


def no_data_heatmap(message: str) -> str:
    body = f"""
  <rect x="1" y="1" width="1038" height="248" rx="8" fill="{PAPER}" stroke="{RULE}"/>
  <text class="motion empty-state" x="42" y="56" fill="{INK}" font-family="{SERIF}" font-size="31">A year, <tspan fill="{BLUE}" font-style="italic">in contributions</tspan></text>
  <text class="motion empty-state" x="44" y="128" fill="{MUTED}" font-family="{SANS}" font-size="16">{html.escape(message)}</text>
  <path d="M44 160h950" stroke="{RULE}"/>
"""
    return document(1040, 250, message, body)


def no_data_activity(message: str) -> str:
    body = f"""
  <rect x="1" y="1" width="1038" height="310" rx="8" fill="{PAPER}" stroke="{RULE}"/>
  <text class="motion empty-state" x="42" y="54" fill="{MUTED}" font-family="{MONO}" font-size="11" letter-spacing="1.1">MONTHLY ACTIVITY  /  LAST 12 MONTHS</text>
  <text class="motion empty-state" x="44" y="117" fill="{INK}" font-family="{SERIF}" font-size="36">A quiet place for the signal.</text>
  <text class="motion empty-state" x="44" y="151" fill="{MUTED}" font-family="{SANS}" font-size="16">{html.escape(message)}</text>
  <path d="M44 248h950" stroke="{RULE}"/>
  <path d="M44 220h950" stroke="{RULE}" stroke-dasharray="2 8"/>
"""
    return document(1040, 312, message, body)


def _heat_level(count: int, maximum: int) -> str:
    if count == 0:
        return "#EAE6DD"
    ratio = count / maximum
    return "#DCE6EB" if ratio < 0.25 else "#A9C0CC" if ratio < 0.5 else "#7899AA" if ratio < 0.75 else BLUE


def heatmap(payload: dict[str, Any]) -> str:
    days = payload["days"]
    start = date.fromisoformat(payload["period"]["from"])
    max_count = max((item["count"] for item in days), default=0) or 1
    lead = (start.weekday() + 1) % 7
    cells: list[str] = []
    month_labels: list[str] = []
    seen_months: set[str] = set()
    for index, item in enumerate(days):
        day = date.fromisoformat(item["date"])
        offset = index + lead
        column, row = divmod(offset, 7)
        if day.day <= 7 and day.strftime("%Y-%m") not in seen_months:
            seen_months.add(day.strftime("%Y-%m"))
            month_labels.append(
                f'<text x="{48 + column * 17}" y="97" fill="{MUTED}" font-family="{MONO}" font-size="10">{day.strftime("%b").upper()}</text>'
            )
        cells.append(
            f'<rect class="motion graph-cell" style="animation-delay:{2.2 + column * 0.018 + row * 0.012:.2f}s" x="{48 + column * 17}" y="{113 + row * 17}" width="12" height="12" rx="2" fill="{_heat_level(item["count"], max_count)}">'
            f'<title>{item["date"]}: {item["count"]} contribution{"s" if item["count"] != 1 else ""}</title></rect>'
        )
    labels = "".join(
        f'<text x="20" y="{122 + row * 17}" fill="{MUTED}" font-family="{MONO}" font-size="9">{label}</text>'
        for row, label in ((1, "M"), (3, "W"), (5, "F"))
    )
    body = f"""
  <rect x="1" y="1" width="1038" height="248" rx="8" fill="{PAPER}" stroke="{RULE}"/>
  <text x="42" y="48" fill="{MUTED}" font-family="{MONO}" font-size="11" letter-spacing="1.1">DAILY CONTRIBUTIONS  /  LAST 12 MONTHS</text>
  <text x="42" y="74" fill="{INK}" font-family="{SERIF}" font-size="25">{payload["total_contributions"]:,} <tspan fill="{BLUE}" font-style="italic">contributions</tspan></text>
  {labels}
  {''.join(month_labels)}
  {''.join(cells)}
  <g transform="translate(858 48)">
    <text x="0" y="0" fill="{MUTED}" font-family="{MONO}" font-size="9">LESS</text>
    <rect x="34" y="-10" width="11" height="11" rx="2" fill="#EAE6DD"/>
    <rect x="49" y="-10" width="11" height="11" rx="2" fill="#DCE6EB"/>
    <rect x="64" y="-10" width="11" height="11" rx="2" fill="#A9C0CC"/>
    <rect x="79" y="-10" width="11" height="11" rx="2" fill="#7899AA"/>
    <rect x="94" y="-10" width="11" height="11" rx="2" fill="{BLUE}"/>
    <text x="112" y="0" fill="{MUTED}" font-family="{MONO}" font-size="9">MORE</text>
  </g>
"""
    return document(
        1040,
        250,
        f'{payload["total_contributions"]:,} GitHub contributions in the last 12 months',
        body,
    )


def activity(payload: dict[str, Any]) -> str:
    months = payload["months"]
    top = max((month["count"] for month in months), default=0) or 1
    x0, base, max_height, bar_width, gap = 48, 280, 118, 36, 16
    bars: list[str] = []
    best_index = max(range(len(months)), key=lambda index: months[index]["count"])
    best_value = ""
    for index, month in enumerate(months):
        x = x0 + index * (bar_width + gap)
        height = max(3, round(month["count"] / top * max_height)) if month["count"] else 3
        y = base - height
        delay = 3.65 + index * 0.045
        bars.append(
            f'<rect class="motion activity-bar" style="animation-delay:{delay:.2f}s" x="{x}" y="{y}" width="{bar_width}" height="{height}" rx="3" fill="{BLUE if index == best_index and month["count"] else "#D9D5CC"}">'
            f'<title>{month["month"]}: {month["count"]} contribution{"s" if month["count"] != 1 else ""}</title></rect>'
            f'<text x="{x + bar_width / 2}" y="303" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="9">{datetime.strptime(month["month"], "%Y-%m").strftime("%b").upper()}</text>'
        )
        if index == best_index and month["count"]:
            value_text = count_up(
                month["count"],
                x + bar_width / 2,
                y - 10,
                f'text-anchor="middle" fill="{BLUE}" font-family="{MONO}" font-size="10"',
                delay + 0.65,
            )
            best_value = (
                f'<g class="motion best-value" style="animation-delay:{delay + 0.65:.2f}s">'
                f"{value_text}"
                "</g>"
            )
    total = count_up(
        payload["total_contributions"],
        42,
        106,
        f'fill="{INK}" font-family="{SERIF}" font-size="43"',
        3.35,
    )
    active_days = count_up(
        payload["active_days"],
        730,
        103,
        f'fill="{INK}" font-family="{SERIF}" font-size="28"',
        3.45,
    )
    current_streak = count_up(
        payload["current_streak"],
        730,
        179,
        f'fill="{INK}" font-family="{SERIF}" font-size="28"',
        3.55,
    )
    longest_streak = count_up(
        payload["longest_streak"],
        730,
        255,
        f'fill="{INK}" font-family="{SERIF}" font-size="28"',
        3.65,
    )
    body = f"""
  <rect x="1" y="1" width="1038" height="328" rx="8" fill="{PAPER}" stroke="{RULE}"/>
  <text x="42" y="48" fill="{MUTED}" font-family="{MONO}" font-size="11" letter-spacing="1.1">MONTHLY ACTIVITY  /  LAST 12 MONTHS</text>
  {total}
  <text x="46" y="129" fill="{MUTED}" font-family="{SANS}" font-size="12">contributions in the last 12 months</text>
  <path d="M690 76v226" stroke="{RULE}"/>
  {active_days}
  <text x="733" y="122" fill="{MUTED}" font-family="{SANS}" font-size="11">active days</text>
  <path d="M730 143h260" stroke="{RULE}"/>
  {current_streak}
  <text x="733" y="198" fill="{MUTED}" font-family="{SANS}" font-size="11">current streak · days</text>
  <path d="M730 219h260" stroke="{RULE}"/>
  {longest_streak}
  <text x="733" y="274" fill="{MUTED}" font-family="{SANS}" font-size="11">longest streak · days</text>
  <path d="M44 281h612" stroke="{RULE}"/>
  {''.join(bars)}
  {best_value}
"""
    return document(
        1040,
        330,
        f'{payload["total_contributions"]:,} contributions across the last 12 months; '
        f'{payload["active_days"]} active days; current streak {payload["current_streak"]} days',
        body,
    )


def project_card(project: dict[str, str], index: int) -> str:
    title_lines = {
        "dengue-outbreak-prediction-system": ("Dengue Outbreak", "Prediction System"),
        "Safe-Space": ("Safe Space",),
        "AOOP": ("JavaFX & OOP", "Coursework"),
    }[project["slug"]]
    purpose_lines = {
        "dengue-outbreak-prediction-system": (
            "Explores whether weather variables and past case counts can help",
            "forecast dengue risk in Bangladesh.",
        ),
        "Safe-Space": (
            "A locally run PHP/MySQL mental-health support platform with",
            "separate patient, professional, volunteer, and admin roles.",
        ),
        "AOOP": (
            "An indexed collection of Java exercises and JavaFX mini-apps",
            "created while learning Advanced Object-Oriented Programming.",
        ),
    }[project["slug"]]
    contribution_lines = {
        "dengue-outbreak-prediction-system": (
            "Regression forecasts, K-means risk zones, Markov transitions,",
            "and a Streamlit dashboard.",
        ),
        "Safe-Space": (
            "Role-specific flows, verification, bcrypt password hashing,",
            "and a relational schema of 48 tables.",
        ),
        "AOOP": (
            "Exercises on collections, files, sockets, threads, scene",
            "switching, and small GUI applications.",
        ),
    }[project["slug"]]
    title_svg = "".join(
        f'<text x="38" y="{80 + index * 34}" fill="{INK}" font-family="{SERIF}" font-size="27">{html.escape(line)}</text>'
        for index, line in enumerate(title_lines)
    )
    purpose_svg = "".join(
        f'<text x="410" y="{74 + index * 20}" fill="{INK}" font-family="{SANS}" font-size="13">{html.escape(line)}</text>'
        for index, line in enumerate(purpose_lines)
    )
    contribution_svg = "".join(
        f'<text x="410" y="{151 + index * 18}" fill="{INK}" font-family="{SANS}" font-size="12">{html.escape(line)}</text>'
        for index, line in enumerate(contribution_lines)
    )
    body = f"""
  <g class="motion project-card" style="animation-delay:{5.05 + index * 0.22:.2f}s">
  <rect x="1" y="1" width="1038" height="218" rx="8" fill="{PAPER}" stroke="{RULE}"/>
  <path d="M2 9v200" stroke="{project["accent"]}" stroke-width="3"/>
  <text x="38" y="42" fill="{MUTED}" font-family="{MONO}" font-size="10" letter-spacing="1">{html.escape(project["kind"])}</text>
  {title_svg}
  <text x="40" y="171" fill="{MUTED}" font-family="{MONO}" font-size="9">{html.escape(project["status"].upper())}</text>
  <path d="M380 30v158" stroke="{RULE}"/>
  <text x="410" y="48" fill="{MUTED}" font-family="{MONO}" font-size="9" letter-spacing=".8">PURPOSE</text>
  {purpose_svg}
  <text x="410" y="132" fill="{MUTED}" font-family="{MONO}" font-size="9" letter-spacing=".8">MY CONTRIBUTION</text>
  {contribution_svg}
  <text x="410" y="201" fill="{project["accent"]}" font-family="{MONO}" font-size="9" letter-spacing=".5">{html.escape(project["stack"])}</text>
  </g>
"""
    return document(
        1040,
        220,
        f'{project["name"]}. {project["kind"]}. {project["purpose"]} '
        f'My contribution: {project["contribution"]} Status: {project["status"]}.',
        body,
    )


def _project_disclosure(project: dict[str, str]) -> str:
    if project["slug"] == "dengue-outbreak-prediction-system":
        return (
            "> **Data and validation.** Uses a prepared synthetic dataset (261 weekly records "
            "for Dhaka, January 2020–December 2024), not real case records from IEDCR or another "
            "source. It has not been clinically or epidemiologically validated and is not a "
            "deployed early-warning tool. This is a study in applying the methods correctly."
        )
    if project["slug"] == "Safe-Space":
        return "> **Status.** Runs locally on XAMPP/WAMP; there is no public deployment."
    return "> Coursework and reference code written while learning the material, not production software."


def preview_html(payload: dict[str, Any] | None) -> str:
    project_sections = "\n".join(
        f"""      <article class="project">
        <a href="https://github.com/iinSifat/{html.escape(project["slug"])}">
          <img src="../cards/project-{html.escape(project["slug"])}.svg" alt="{html.escape(project["name"])}: {html.escape(project["purpose"])}">
        </a>
        <p>{html.escape(project["detail"])}</p>
        <blockquote>{html.escape(_project_disclosure(project).replace("> ", "").replace("**", ""))}</blockquote>
        <p class="stack"><strong>Stack:</strong> {html.escape(project["stack"].replace("  /  ", " · ").replace("  / ", " · "))}</p>
      </article>"""
        for project in PROJECTS
    )
    cards = "\n".join(
        f'        <a href="#featured-projects"><img src="../cards/world-{str(world["name"]).lower()}.svg" alt="{html.escape(str(world["name"]))} — {html.escape(str(world["copy"]))}"></a>'
        for world in WORLDS
    )
    generation_note = (
        f'Updated {html.escape(payload["generated_at"])} · {payload["total_contributions"]:,} '
        f'contributions in this 12-month view.'
        if payload
        else "Contribution data has not been fetched locally; no activity totals are shown."
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Iffat Ibne Nashir Sifat — Profile preview</title>
  <style>
    :root {{
      color-scheme: light;
      font-family: Arial, Helvetica, sans-serif;
      background: #ECE9E2;
      color: {INK};
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; padding: 38px 20px; }}
    main {{ max-width: 1040px; margin: 0 auto; }}
    .eyebrow {{ color: {MUTED}; font: 11px {MONO}; letter-spacing: 1px; margin: 0 0 20px; }}
    .hero-layout {{ display:grid; grid-template-columns:minmax(0, 1.5fr) minmax(0, 1fr); align-items:center; overflow:hidden; border:1px solid {RULE}; border-radius:8px; background:{PAPER}; }}
    .hero-layout img, .worlds img, .activity img, .project img {{ display:block; width:100%; height:auto; }}
    .worlds {{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:16px; margin-top:16px; }}
    .worlds a, .project a {{ display:block; }}
    .tagline {{ color:{MUTED}; font-family:{SERIF}; font-style:italic; font-size:18px; text-align:center; margin:24px 0 46px; }}
    h2 {{ color:{INK}; font-family:{SERIF}; font-size:31px; font-weight:400; margin:48px 0 16px; }}
    .activity img {{ margin:14px 0; }}
    .activity-note {{ color:{MUTED}; text-align:center; font-size:12px; margin:4px 0 45px; }}
    .project {{ margin:0 0 32px; }}
    .project p {{ color:{INK}; font-size:15px; line-height:1.75; }}
    blockquote {{ border-left:2px solid {TERRACOTTA}; color:{MUTED}; margin:18px 0; padding:2px 0 2px 18px; line-height:1.7; }}
    .stack {{ color:{MUTED}!important; font-size:13px!important; }}
    .about {{ border-top:1px solid {RULE}; margin-top:48px; padding-top:18px; line-height:1.8; }}
    .about a, .footer a {{ color:{BLUE}; }}
    .footer {{ text-align:center; margin-top:42px; }}
    .footer, .workflow-note {{ color:{MUTED}; font-size:13px; }}
    .workflow-note {{ text-align:center; margin-top:32px; }}
    @media (max-width: 720px) {{
      body {{ padding:24px 14px; }}
      .hero-layout {{ grid-template-columns:minmax(0, 1.15fr) minmax(0, .85fr); }}
      .worlds {{ grid-template-columns:1fr; gap:12px; }}
      h2 {{ font-size:27px; }}
    }}
  </style>
</head>
<body>
  <main>
    <div class="hero-layout">
      <img src="../cards/hero.svg" alt="Iffat Ibne Nashir Sifat — CSE undergraduate at United International University. Interested in software development and questions at the intersection of machine learning, biology, and public health.">
      <img src="../assets/profile-portrait.png" alt="ASCII portrait image supplied for the profile.">
    </div>
    <nav class="worlds" aria-label="Three interests">
{cards}
    </nav>
    <p class="tagline">Learning by building, exploring, and following questions that connect code and life.</p>

    <section class="activity" aria-label="GitHub activity">
      <h2>Activity, over time</h2>
      <img src="../cards/heatmap.svg" alt="GitHub daily contributions over the last 12 months.">
      <img src="../cards/activity.svg" alt="GitHub monthly activity over the last 12 months.">
      <p class="activity-note">{generation_note} Totals reflect GitHub's contribution calendar, not a measure of project quality.</p>
    </section>

    <section id="featured-projects">
      <h2>Featured projects</h2>
{project_sections}
    </section>

    <section class="about">
      <h2>A little more</h2>
      <p>I’m a Computer Science and Engineering undergraduate at <strong>United International University</strong>. I’m especially interested in machine learning, computational biology, bioinformatics, and how data-driven methods can be applied to biological and public-health questions. I’m still building the foundations for this work, including statistics, model evaluation, and critical reading of research.</p>
      <p><strong>Exploring:</strong> C · C++ · Java · JavaFX · object-oriented programming · HTML/CSS · Git · Python · SQL/MySQL · PHP · DBMS · machine learning</p>
      <p>Coursework and practice repositories: <a href="https://github.com/iinSifat/DSA2">DSA2</a> · <a href="https://github.com/iinSifat/C--programming">C--programming</a> · <a href="https://github.com/iinSifat/python-learning-phase">python-learning-phase</a> · <a href="https://github.com/iinSifat/Contest">Contest</a> · <a href="https://github.com/iinSifat/Previous_OOP_final_solutions">Previous_OOP_final_solutions</a></p>
      <details><summary>A small personal note</summary><p>A few months before starting my CSE degree, I barely knew how to operate a personal computer. Now I write code and build things; it has been a fairly abrupt crash course in life.</p></details>
    </section>

    <p class="footer"><a href="https://github.com/iinSifat">GitHub</a> &nbsp;·&nbsp; <a href="https://www.linkedin.com/in/iinsifat/">LinkedIn</a> &nbsp;·&nbsp; <a href="mailto:iffatibnenashirsifat@gmail.com">Email</a></p>
    <p class="workflow-note">Activity refreshes through GitHub Actions. Configure the repository secret <code>PROFILE_READ_TOKEN</code> with a token authorized to read profile contributions.</p>
  </main>
</body>
</html>
"""


def main() -> None:
    CARDS.mkdir(parents=True, exist_ok=True)
    (CARDS / "hero.svg").write_text(hero(), encoding="utf-8")
    for index, world in enumerate(WORLDS):
        filename = f'world-{str(world["name"]).lower()}.svg'
        (CARDS / filename).write_text(world_card(world, index), encoding="utf-8")
    for index, project in enumerate(PROJECTS):
        filename = f'project-{project["slug"]}.svg'
        (CARDS / filename).write_text(project_card(project, index), encoding="utf-8")

    PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    payload: dict[str, Any] | None = None
    if DATA.exists():
        payload = load_payload(DATA)
    (CARDS / "heatmap.svg").write_text(activity_cards(payload)[0], encoding="utf-8")
    (CARDS / "activity.svg").write_text(activity_cards(payload)[1], encoding="utf-8")
    PREVIEW.write_text(preview_html(payload), encoding="utf-8")
    print(f"Rendered SVG cards in {CARDS.relative_to(ROOT)}")
    print(f"Rendered local preview: {PREVIEW.relative_to(ROOT)}")
    print(f"Output mode: {'static' if STATIC else 'animated with reduced-motion support'}")


if __name__ == "__main__":
    main()
