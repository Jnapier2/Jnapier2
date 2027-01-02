"""Compare the public chart with the case table and its saved-report reference.

Copyright © 2027 Gateway Information Group LLC. All rights reserved.
"""
from __future__ import annotations

import unittest
from xml.etree import ElementTree as ET

try:
    from tests import review_releases as release
    from tests.test_professional_portfolio import visible_markdown
except ImportError:
    import review_releases as release
    from test_professional_portfolio import visible_markdown


CHART = "professional-portfolio/assets/backlog-scenarios.svg"


def positions(svg):
    """Map the three markers and their intervals back to requests using the labeled axis."""
    root = ET.fromstring(svg)
    if root.tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError("Expected an SVG chart.")
    for node in root.iter():
        if node.tag.split("}")[-1] not in {"svg", "metadata", "title", "desc", "g", "text", "path", "line", "circle", "rect"}:
            raise ValueError("Unexpected chart element.")
        for name, value in node.attrib.items():
            if name.lower().startswith("on") or "href" in name.lower() or "url(" in value.lower():
                raise ValueError("External references and event handlers are not chart data.")
    ticks = {node.text: float(node.get("x")) for node in root.iterfind(".//{*}text") if node.text.isdigit()}
    if ticks != {str(n): 212 + n * 3 for n in range(0, 161, 40)}:
        raise ValueError("Check the chart axis.")

    def value(x):
        return f"{(float(x) - ticks['0']) / 3:.1f}"

    start = root.find(".//*[@id='start']")
    if value(start.get("x1")) != "37.0" or start.get("x1") != start.get("x2"):
        raise ValueError("Check the starting backlog.")
    rows = []
    for i in range(3):
        group = root.find(f".//*[@id='scenario-{i}']")
        name, estimate = group.findall("{*}text")
        bar, dot = group.find("{*}line"), group.find("{*}circle")
        caps = group.findall("{*}rect")
        mid = value(dot.get("cx"))
        ends = [float(bar.get(key)) for key in ("x1", "x2")]
        centers = [float(cap.get("x")) + float(cap.get("width")) / 2 for cap in caps]
        if (centers != ends or estimate.text != mid + " estimated"
                or group.get("transform") != f"translate(0 {144 + 73 * i})"
                or (dot.get("cy"), bar.get("y1"), bar.get("y2")) != ("0", "0", "0")):
            raise ValueError("Check the marker, label and interval endpoints.")
        rows.append(f"| {name.text} | {mid} | {value(ends[0])} to {value(ends[1])} |")
    return rows


class OperationsChartTests(unittest.TestCase):
    def test_chart_matches_its_report_edition_and_table(self):
        data = release.decode(release.CATALOG.read_text(encoding="utf-8"))
        project = next(p for p in data["projects"] if p["id"] == "operations-intelligence-platform")
        demo = project["reviewer_demo"]
        self.assertEqual((demo["version"], demo["capture_date"]), ("0.4.1", "2026-11-14"))
        self.assertEqual(demo["chart"], {
            "path": CHART, "source_file": "evidence.json", "scenario_weeks": 6,
            "open_backlog": 37, "planning_interval_pct": 80,
        })
        page = visible_markdown((release.ROOT / project["case_study_path"]).read_text(encoding="utf-8"))
        section = page.partition("## Compare the backlog scenarios\n")[2].split("\n## ", 1)[0]
        self.assertRegex(section, r"!\[[^\]\n]*37 requests[^\]\n]*\]\(assets/backlog-scenarios\.svg\)")
        svg = (release.ROOT / CHART).read_text(encoding="utf-8")
        for label in ("80% planning interval", "Start · 37 requests", "Fictional workload", "after six weeks"):
            self.assertIn(label, svg)
        rows = [line for line in section.splitlines() if line.startswith("| ")][2:]
        self.assertEqual(positions(svg), rows)

    def test_shifted_estimate_is_rejected(self):
        svg = (release.ROOT / CHART).read_text(encoding="utf-8")
        shifted = svg.replace('cx="293.9"', 'cx="393.9"')
        with self.assertRaisesRegex(ValueError, "marker"):
            positions(shifted)


if __name__ == "__main__":
    unittest.main()
