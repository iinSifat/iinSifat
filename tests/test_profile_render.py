import unittest
from datetime import date, datetime, timedelta, timezone
from unittest.mock import patch
from xml.etree import ElementTree

from scripts import render_profile_art
from scripts.profile_data import build_payload


class ProfileRenderTests(unittest.TestCase):
    def test_hero_has_an_explicit_card_background_for_dark_mode(self) -> None:
        hero = ElementTree.fromstring(render_profile_art.hero())
        svg_namespace = "{http://www.w3.org/2000/svg}"
        self.assertEqual(hero.attrib["width"], "660")
        self.assertFalse(any("portrait-row" in node.attrib.get("class", "") for node in hero.iter()))
        self.assertTrue(
            any(
                node.tag == f"{svg_namespace}rect"
                and node.attrib.get("fill") == render_profile_art.PAPER
                for node in hero.iter()
            )
        )
        self.assertFalse(
            any(
                node.tag in {f"{svg_namespace}ellipse", f"{svg_namespace}circle"}
                for node in hero.iter()
            )
        )
        preview = render_profile_art.preview_html(None)
        self.assertIn('src="../assets/profile-portrait.png"', preview)
        self.assertIn(f"background:{render_profile_art.PAPER}", preview)

    def test_activity_cards_render_from_the_shared_data_contract(self) -> None:
        today = date(2026, 12, 11)
        start = today.replace(month=1, day=1)
        daily_counts = {}
        current = start
        while current <= today:
            daily_counts[current] = 0
            current += timedelta(days=1)
        daily_counts[today - timedelta(days=1)] = 2
        daily_counts[today] = 1
        payload = build_payload(
            daily_counts,
            today,
            datetime(2026, 12, 11, tzinfo=timezone.utc),
        )

        heatmap = ElementTree.fromstring(render_profile_art.heatmap(payload))
        activity = ElementTree.fromstring(render_profile_art.activity(payload))
        svg_namespace = "{http://www.w3.org/2000/svg}"
        heatmap_titles = [
            node.text
            for node in heatmap.iter(f"{svg_namespace}title")
            if node.text and "contribution" in node.text
        ]
        activity_titles = [
            node.text
            for node in activity.iter(f"{svg_namespace}title")
            if node.text and ":" in node.text
        ]
        contribution_total = next(
            node
            for node in heatmap.iter(f"{svg_namespace}text")
            if "contributions" in "".join(node.itertext())
        )
        month_labels = [
            node
            for node in heatmap.iter(f"{svg_namespace}text")
            if node.text in {"JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"}
        ]
        graph_cells = [
            node
            for node in heatmap.iter(f"{svg_namespace}rect")
            if "graph-cell" in node.attrib.get("class", "")
        ]
        legend = next(
            node
            for node in heatmap.iter(f"{svg_namespace}g")
            if node.attrib.get("transform") == "translate(858 48)"
        )

        self.assertIn("2026-12-10: 2 contributions", heatmap_titles)
        self.assertIn("2026-12-11: 1 contribution", heatmap_titles)
        self.assertGreaterEqual(
            min(float(node.attrib["y"]) for node in month_labels)
            - float(contribution_total.attrib["y"]),
            20,
        )
        self.assertGreater(
            min(float(node.attrib["y"]) for node in graph_cells),
            float(legend.attrib["transform"].split()[1].rstrip(")")) + 50,
        )
        self.assertEqual(heatmap.attrib["height"], "250")
        self.assertEqual(len(activity_titles), 12)
        self.assertEqual(payload["total_contributions"], 3)
        self.assertTrue(any("graph-cell" in node.attrib.get("class", "") for node in heatmap.iter()))
        self.assertTrue(any("activity-bar" in node.attrib.get("class", "") for node in activity.iter()))
        self.assertTrue(any("best-value" in node.attrib.get("class", "") for node in activity.iter()))
        self.assertTrue(any("count-frame" in node.attrib.get("class", "") for node in activity.iter()))
        self.assertTrue(any("count-static" in node.attrib.get("class", "") for node in activity.iter()))

        with patch.object(render_profile_art, "STATIC", True):
            static_activity = ElementTree.fromstring(render_profile_art.activity(payload))
        self.assertFalse(any("count-frame" in node.attrib.get("class", "") for node in static_activity.iter()))
        self.assertTrue(any("3" == (node.text or "").strip() for node in static_activity.iter()))

    def test_empty_activity_state_contains_no_contribution_totals(self) -> None:
        heatmap, activity = render_profile_art.activity_cards(None)

        for svg in (heatmap, activity):
            root = ElementTree.fromstring(svg)
            visible_text = " ".join(
                node.text or ""
                for node in root.iter(f"{{{root.tag.split('}')[0][1:]}}}text")
            )
            self.assertIn("Contribution activity will appear", visible_text)
            self.assertNotIn("0 contributions", visible_text)

    def test_motion_can_be_disabled_for_static_previews(self) -> None:
        body = '<text class="motion">Readable without movement</text>'

        with patch.object(render_profile_art, "STATIC", True):
            static_svg = render_profile_art.document(100, 40, "Static card", body)

        self.assertIn(".motion{animation:none!important;opacity:1!important;transform:none!important}", static_svg)
        self.assertIn(".shine-overlay{display:none!important}", static_svg)

    def test_animated_output_includes_motion_and_reduced_motion_fallback(self) -> None:
        body = '<text class="motion">Readable with reduced motion</text>'

        with patch.object(render_profile_art, "STATIC", False):
            animated_svg = render_profile_art.document(100, 40, "Animated card", body)

        self.assertIn("@keyframes graph-pop", animated_svg)
        self.assertIn("@media (prefers-reduced-motion: reduce)", animated_svg)
        self.assertNotIn(".motion{animation:none!important;opacity:1!important;transform:none!important}", animated_svg)


if __name__ == "__main__":
    unittest.main()
