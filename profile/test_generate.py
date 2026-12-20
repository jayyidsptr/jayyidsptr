import copy
import unittest
from xml.etree import ElementTree as ET

from generate import BLUE, GREY, INK, PAPER, profile, metrics, svg, text


def fixture(counts):
    return {
        "repositories": {"totalCount": 2, "nodes": [
            {"primaryLanguage": {"name": "TypeScript"}}, {"primaryLanguage": None},
        ]},
        "contributionsCollection": {"contributionCalendar": {
            "totalContributions": sum(counts), "weeks": [{"contributionDays": [
                {"date": f"2026-12-{i:02}", "contributionCount": count}
                for i, count in enumerate(counts, 1)
            ]}],
        }},
    }


class ProfileTest(unittest.TestCase):
    def test_mobile_uses_vector_logo_and_desktop_keeps_ascii(self):
        data = metrics(fixture([1]))
        ns = '{http://www.w3.org/2000/svg}'
        for dark in (False, True):
            mobile = ET.fromstring(profile(data, True, dark))
            self.assertGreater(len(mobile.findall('.//' + ns + 'path')), 2)
            self.assertNotIn('xml:space="preserve"', profile(data, True, dark))
            self.assertIn('xml:space="preserve"', profile(data, False, dark))

    def test_counts_streak_resets_and_monthly_totals(self):
        data = metrics(fixture([2, 1, 0, 3, 4, 1]))
        self.assertEqual((data["total"], data["active"], data["longest"]), (11, 5, 3))
        self.assertEqual(data["months"], [("2026-12", 11)])
        self.assertEqual(data["languages"], [("TypeScript", 1)])

    def test_streak_does_not_bridge_missing_dates(self):
        user = fixture([1, 1, 1])
        days = user["contributionsCollection"]["contributionCalendar"]["weeks"][0]["contributionDays"]
        days[-1]["date"] = "2026-12-09"
        self.assertEqual(metrics(user)["longest"], 2)

    def test_zero_activity_and_missing_languages_render(self):
        user = fixture([0, 0])
        user["repositories"] = {"totalCount": 0, "nodes": []}
        data = metrics(user)
        self.assertEqual((data["active"], data["longest"], data["languages"]), (0, 0, []))
        for mobile in (False, True):
            for dark in (False, True):
                ET.fromstring(profile(data, mobile, dark))

    def test_incomplete_data_is_rejected(self):
        user = fixture([1])
        for bad in (dict(totalCount=101, nodes=[]), dict(totalCount=3, nodes=[{}])):
            broken = copy.deepcopy(user)
            broken["repositories"] = bad
            with self.assertRaises(ValueError):
                metrics(broken)
        user["contributionsCollection"]["contributionCalendar"]["weeks"] = []
        with self.assertRaises(ValueError):
            metrics(user)

    def test_untrusted_text_is_xml_escaped(self):
        source = svg(480, 200, "<title & data>", text(20, 50, '<script> & "'))
        root = ET.fromstring(source)
        self.assertEqual(len(root.findall('.//{http://www.w3.org/2000/svg}script')), 0)
        self.assertIn('&lt;script&gt;', source)

    def test_text_palette_meets_aa_contrast(self):
        def luminance(color):
            channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            return sum(weight * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)
                       for weight, v in zip((.2126, .7152, .0722), channels))
        for foreground, background in [(INK, PAPER), (GREY, PAPER), (BLUE, PAPER),
                                       ('#E6EDF3', '#0D1117'), ('#A0AAB8', '#0D1117'),
                                       ('#79A8FF', '#0D1117')]:
            a, b = sorted([luminance(foreground), luminance(background)])
            self.assertGreaterEqual((b + .05) / (a + .05), 4.5)


if __name__ == "__main__":
    unittest.main()
