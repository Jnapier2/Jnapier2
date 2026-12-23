"""Public boundaries for the synthetic Account Analyst adaptation.
Copyright © 2026 Gateway Information Group LLC. All rights reserved.
"""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
import json
import subprocess
import re
import unittest
from zipfile import ZIP_STORED, ZipFile

try:
    from tests.public_sanitization_patterns import SENSITIVE_PATTERNS
except ModuleNotFoundError:
    from public_sanitization_patterns import SENSITIVE_PATTERNS

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "professional-portfolio" / "account-analytics"


class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.scripts = []
        self.elements = []

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        self.elements.append((tag, attr))
        if "id" in attr:
            self.ids.append(attr["id"])
        if tag == "script":
            self.scripts.append(attr)


class AccountAnalyticsPrivacyTests(unittest.TestCase):
    version = "1.0.2"
    archive = f"professional-portfolio/downloads/account-analyst-{version}.zip"
    download = "https://raw.githubusercontent.com/Jnapier2/Jnapier2/main/" + archive

    def test_offline_package_matches_reviewed_sources(self):
        # Compare every member, including rights, to the separately scanned text files.
        files = {"index.html": DEMO / "index.html", "analytics.js": DEMO / "analytics.js",
                 "LICENSE.md": ROOT / "LICENSE.md"}
        with ZipFile(ROOT / self.archive) as package:
            self.assertFalse(package.comment)
            self.assertEqual(package.namelist(), list(files))
            for item in package.infolist():
                self.assertEqual(item.compress_type, ZIP_STORED)
                self.assertEqual(item.date_time, (1980, 1, 1, 0, 0, 0))
                self.assertEqual((item.create_system, item.external_attr), (0, 32))
                self.assertFalse(item.flag_bits or item.extra or item.comment)
                expected = files[item.filename].read_bytes()
                self.assertEqual(item.file_size, len(expected))
                self.assertTrue(package.read(item) == expected, "Package differs from reviewed source.")
            self.assertIsNone(package.testzip())

    def test_version_and_download_agree_across_review_paths(self):
        portfolio = DEMO.parent
        metadata = json.loads((portfolio / "SHOWCASE_METADATA.json").read_text(encoding="utf-8"))
        examples = metadata["interactive_examples"]
        self.assertEqual({x["case_study_path"] for x in examples},
                         {p.relative_to(ROOT).as_posix() for p in portfolio.glob("*/README.md")})
        self.assertEqual(len({x["id"] for x in examples}), len(examples))
        item = next(x for x in examples if x["id"] == DEMO.name)
        self.assertEqual(item["version"], self.version)
        self.assertEqual(item["archive_path"], self.archive)
        self.assertEqual(item["entry_path"], (DEMO / "index.html").relative_to(ROOT).as_posix())
        self.assertIs(item["fixture_is_synthetic"], True)
        self.assertEqual(item["type"], "offline browser demonstration")
        self.assertIn(f'version: "{self.version}"', (DEMO / "analytics.js").read_text(encoding="utf-8"))
        self.assertIn(f"v{self.version}", (DEMO / "index.html").read_text(encoding="utf-8"))
        guide = (portfolio / "reviewer-guide.md").read_text(encoding="utf-8")
        blob = subprocess.check_output(
            ["git", "hash-object", "--no-filters", "--", self.archive], cwd=ROOT, text=True
        ).strip()
        self.assertIn(f"Version {self.version} has Git blob ID `{blob}`", guide)
        self.assertIn(f"git hash-object --no-filters {Path(self.archive).name}", guide)
        for page in (ROOT / "README.md", portfolio / "README.md", portfolio / "reviewer-guide.md", DEMO / "README.md"):
            with self.subTest(page=page.name):
                links = re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8"))
                downloads = [link for link in links if "account-analyst-" in link and ".zip" in link]
                self.assertTrue(downloads == [self.download], "Missing or stale Account Analyst download.")

    def test_exact_public_file_surface(self):
        self.assertEqual({p.name for p in DEMO.iterdir()}, {"README.md", "index.html", "analytics.js"})
        for p in DEMO.iterdir():
            self.assertTrue(p.is_file() and not p.is_symlink())
            self.assertLess(p.stat().st_size, 20000)
            text = p.read_bytes().decode("utf-8", "strict")
            self.assertNotIn("\x00", text)
            self.assertIn("Copyright © 2026 Gateway Information Group LLC. All rights reserved.", text)

    def test_sensitive_markers_are_absent(self):
        for path in DEMO.iterdir():
            text = path.read_text(encoding="utf-8")
            for label, pattern in SENSITIVE_PATTERNS.items():
                with self.subTest(file=path.name, pattern=label):
                    self.assertFalse(bool(pattern.search(text)), "Sensitive pattern detected. Match withheld from CI output.")

    def test_no_network_or_storage_implementation(self):
        js = (DEMO / "analytics.js").read_text(encoding="utf-8")
        for pattern in (r"\bfetch\s*\(", r"\bXMLHttpRequest\b", r"\bWebSocket\b", r"\bsendBeacon\b",
                        r"\blocalStorage\b", r"\bsessionStorage\b", r"\bindexedDB\b", r"document\.cookie",
                        r"\binnerHTML\b", r"\beval\s*\(", r"https?://"):
            self.assertIsNone(re.search(pattern, js), pattern)

    def test_markup_loads_one_local_script(self):
        html = (DEMO / "index.html").read_text(encoding="utf-8")
        parsed = Markup(); parsed.feed(html)
        self.assertEqual(len(parsed.ids), len(set(parsed.ids)))
        self.assertEqual([s.get("src") for s in parsed.scripts], ["analytics.js"])
        self.assertTrue(all("defer" in s for s in parsed.scripts))
        self.assertFalse(any(tag in {"iframe", "form", "object", "embed", "link"} for tag, _ in parsed.elements))
        self.assertFalse(any(key.lower().startswith("on") for _, attrs in parsed.elements for key in attrs))
        self.assertIn("connect-src 'none'", html)
        self.assertIn("Entirely synthetic data.", html)
        self.assertIn('role="alert"', html)
        self.assertIn('aria-live="polite"', html)
        self.assertIn("not a copy of the original workbook", html)

    def test_documentation_labels_new_adaptation(self):
        text = (DEMO / "README.md").read_text(encoding="utf-8")
        for marker in ("not a recovered version", "All twelve records", "Complete-record reporting is an explicit rule",
                       "Source demonstration, not a production release", "No hosted website deployment is claimed",
                       "Physical Windows, Norton", "Source-workbook layout and formula inventory are intentionally omitted"):

            self.assertIn(marker, text)
        for target in re.findall(r"\]\(([^)]+)\)", text):
            if target == self.download:
                continue
            self.assertTrue((DEMO / target).resolve().is_relative_to(ROOT))
            self.assertTrue((DEMO / target).exists())


if __name__ == "__main__":
    unittest.main()
