"""Check the routes a reader actually takes and the records behind them.

Copyright © 2026 Gateway Information Group LLC. All rights reserved.
"""
from __future__ import annotations

from datetime import date
import re
import unittest

try:
    from tests import review_releases as release
    from tests.test_professional_portfolio import navigation_links, public_text_paths, visible_markdown
except ImportError:
    import review_releases as release
    from test_professional_portfolio import navigation_links, public_text_paths, visible_markdown


ROOT = release.ROOT
PORTFOLIO = release.CATALOG.parent
RAW = "https://raw.githubusercontent.com/Jnapier2/Jnapier2/main/"
SAFETY_FIELDS = {
    "private_release_archives", "support_exports", "credentials", "user_or_machine_identifiers",
    "local_paths", "private_package_digests", "drive_references", "production_datasets",
    "private_policy_content", "proprietary_implementation",
}


def read(path):
    return path.read_text(encoding="utf-8")


def entries(data):
    return data["projects"] + data["held_programs"] + data["interactive_examples"]


def validate_catalog(data):
    flags = data["sanitization"]
    if set(flags) != SAFETY_FIELDS or any(value is not False for value in flags.values()):
        raise ValueError("Review the public data boundary.")
    if not (date.fromisoformat(data["published_date"]) <= date.fromisoformat(data["previous_review_date"])
            < date.fromisoformat(data["reviewed_date"])):
        raise ValueError("Catalog dates are out of sequence.")
    for field in ("id", "case_study_path", "display_name"):
        values = [item[field].strip().casefold() for item in entries(data)]
        if not all(values) or len(set(values)) != len(values):
            raise ValueError("Duplicate or empty identity across catalog sections.")


def check_recovery(record):
    expected = [
        ("Configuration changed after review", "The prepared update was refused and the newer content was preserved."),
        ("Approved change with a current preview", "The planned bytes were written and an encrypted backup was created."),
        ("A later edit conflicts with rollback", "Rollback was refused and the later edit was preserved."),
        ("Approved rollback from the expected state", "The original file was restored byte for byte."),
    ]
    if record["fixture_is_synthetic"] is not True or [
        (row["scenario"], row["observed_result"]) for row in record["observations"]
    ] != expected:
        raise ValueError("The saved recovery decisions have changed.")


def edition_row(project):
    """Keep the example, application and saved report on the same project row."""
    name = project["display_name"]
    case = project["case_study_path"]
    if "archive_path" in project:
        example = f"[Check the savings rate]({case}#which-spend-counts-toward-the-savings-rate)"
        files = f'[Account Analyst {project["version"]} (ZIP)]({RAW}{project["archive_path"]})'
    elif "reviewer_demo" in project:
        demo = project["reviewer_demo"]
        label = {
            "data-contract-monitor": ("Trace order errors", "Order validation", "data-contract-monitor"),
            "policy-procedure-navigator": ("Compare access by role", "Policy review", "policy-navigator"),
            "operations-intelligence-platform": ("Compare backlog estimates", "Backlog", None),
        }
        action, topic, section = label[project["id"]]
        if section:
            example = f"[{action}](professional-portfolio/evidence/reviewer-output-examples.md#{section})"
        else:
            example = f"[{action}]({case}#compare-the-backlog-scenarios)"
        files = ""
        if "featured_reviewer_edition" in project:
            interactive = project["featured_reviewer_edition"]
            files = f'[{topic} demo {interactive["version"]} (ZIP)]({interactive["download_url"]}) · '
        kind = "reports" if section else "report"
        files += f'[{topic} {kind} {demo["version"]} (ZIP)]({demo["download_url"]})'
    elif project.get("public_companion_demo", {}).get("type") == "interactive-excel-workbook":
        example = f'[Trace the overrun (PDF)]({project["evidence_path"]})'
        files = f'[Adjust an invoice (XLSX)]({RAW}{project["public_companion_demo"]["example_path"]})'
    else:
        return None
    return f"| [{name}]({case}) | {example} | {files} |"


def check_examples(data, page):
    """Validate each sample within its own section, including the link back to the demo."""
    sections = page.split("\n## ")
    introduction = sections.pop(0)
    expected = {
        "data-contract-monitor": ("Data Contract Monitor", "data-quality"),
        "policy-procedure-navigator": ("Policy Navigator", "policy-and-governance"),
    }
    for project in data["projects"]:
        demo = project.get("featured_reviewer_edition")
        if not demo:
            continue
        name, setup = expected.pop(project["id"])
        matches = [section for section in sections if section.startswith(name + "\n")]
        if len(matches) != 1 or f'{name} **{demo["version"]}**' not in introduction:
            raise ValueError("Missing or mismatched sample edition.")
        links = navigation_links(matches[0])
        targets = [
            "../reviewer-guide.md#" + setup,
            demo["example_path"].removeprefix("professional-portfolio/evidence/"),
            "../" + project["case_study_path"].removeprefix("professional-portfolio/"),
            demo["release_url"],
        ]
        if sorted(links) != sorted(targets):
            raise ValueError("Sample, case study and release links must agree within each section.")
    if expected:
        raise ValueError("Missing reviewer edition.")


def check_windows(data, guide):
    # The standalone replay is a companion to the guide, not a second configuration app.
    section = guide.partition("\n## Reliable automation\n")[2].split("\n## ", 1)[0]
    if data["supporting_demos"][0]["guide_section"] != "reliable-automation":
        raise ValueError("Missing guide section for the standalone replay.")
    for slug, demo in release.windows_demos(data).items():
        name = slug.replace("-", " ").title()
        download = f'[{name} (Windows ZIP)]({demo["download_url"]})'
        paragraph = [p for p in section.split("\n\n") if download in p]
        if (len(paragraph) != 1 or navigation_links(paragraph[0])[:2] != [demo["download_url"], demo["url"]]
                or demo["release_url"] not in navigation_links(section)):
            raise ValueError("Match each Windows download to its own setup instructions.")
    # Reconstruct accepted values from the published fictional input sequence.
    accepted = {}
    rows = []
    for record, units in (("sample-A", 12), ("sample-A", 12), ("sample-A", 15), ("sample-B", 4)):
        if record not in accepted:
            decision = "Accept the first report" if not accepted else "Accept the independent report"
            accepted[record] = units
        elif accepted[record] == units:
            decision = "Ignore the duplicate"
        else:
            decision = "Flag the conflict for review"
        rows.append(f"| {record} | {units} | {decision} | {accepted[record]} |")
    if rows != [line for line in section.splitlines() if line.startswith("| sample-")]:
        raise ValueError("Replayed event decisions disagree with the example.")


def check_actions(workflow):
    """Guard the simple block syntax used by this workflow, including named steps."""
    pins = {"checkout": "3d3c42e5aac5ba805825da76410c181273ba90b1",
            "setup-python": "6d4fd22b20465ccc0f7354476588e8df7c9ca0e0"}
    uses = re.findall(r"(?m)^\s*(?:-\s+)?uses:\s+(\S+)", workflow)
    expected = [f"actions/{name}@{pins[name]}" for name in ("checkout", "checkout", "setup-python")]
    if (sorted(uses) != sorted(expected)
            or len(re.findall(r"""\buses["']?\s*:""", workflow)) != len(expected)):
        raise ValueError("Check actions against the reviewed commit pins.")
    if (len(re.findall(r"""\bpermissions["']?\s*:""", workflow)) != 1
            or workflow.count("persist-credentials: false") != 2):
        raise ValueError("Check workflow and job permissions.")
    triggers = "on:\n  push:\n  pull_request:\n  workflow_dispatch:\n"
    matrix = re.findall(r"(?m)^        python-version: \[([^\n]+)\]$", workflow)
    if (triggers not in workflow or len(matrix) != 1
            or [part.strip() for part in matrix[0].split(",")] != ['"3.11"', '"3.13"', '"3.14"']):
        raise ValueError("Check the trigger and the Python versions that run the release review.")
    condition = ("github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main' "
                 "&& matrix.python-version == '3.14'")
    command = "run: python -B tests/review_releases.py"
    if workflow.count("tests/review_releases.py") != 1 or f"        if: {condition}\n        {command}\n" not in workflow:
        raise ValueError("Live checks must stay on the manual main-branch step.")


def check_routes(item, case, profile, index):
    title = case.splitlines()[0].removeprefix("# ").split(" — ")[0]
    links = set(navigation_links(case))
    if title.casefold() != item["display_name"].casefold():
        raise ValueError("Case title disagrees with the catalog.")
    if item["case_study_path"] not in {link.partition("#")[0] for link in profile}:
        raise ValueError("Profile has no direct path to a catalog entry.")
    returns = {"../README.md"} if item.get("entry_path") else {"README.md", "../README.md"}
    if not any(link.split("#")[0] in returns for link in links):
        raise ValueError("Case study needs a return path.")
    demo = item.get("demonstration_url")
    if demo and (demo not in links or demo not in index):
        raise ValueError("Hosted demonstration no longer matches the case and index.")
    if "version" in item and not re.search(r"(?<![\d.])" + re.escape(item["version"]) + r"(?!\d|\.\d)", case):
        raise ValueError("Missing case study version.")


class CatalogIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Parse once so a duplicate catalog key produces a single root-cause report.
        try:
            cls.data = release.decode(read(release.CATALOG))
        except ValueError as error:
            raise AssertionError("Invalid catalog JSON. Check syntax, repeated keys and number formats.") from error

    def verify(self, validator, *args):
        try:
            validator(*args)
        except ValueError as error:
            self.fail(str(error))

    def test_json_files_are_unambiguous(self):
        for path in public_text_paths(ROOT):
            if path.suffix == ".json":
                with self.subTest(file=path.name):
                    self.assertIsInstance(release.decode(read(path)), dict)

    def test_public_catalog_boundaries(self):
        self.verify(validate_catalog, self.data)
        for item in self.data["held_programs"]:
            self.assertEqual(item["public_deliverable_type"], "case-study-documentation")
            self.assertFalse({"repository_url", "release_url", "archive_path", "download_url"} & item.keys())
        self.assertEqual(self.data["publisher"], "Gateway Information Group LLC")

    def test_every_catalog_entry_has_consistent_navigation(self):
        profile = set(navigation_links(read(ROOT / "README.md")))
        index = set(navigation_links(read(PORTFOLIO / "README.md")))
        for item in entries(self.data):
            with self.subTest(project=item["id"]):
                case_path = item["case_study_path"]
                self.assertTrue(case_path.removeprefix("professional-portfolio/") in index,
                                "Catalog entry is absent from the program index.")
                self.verify(check_routes, item, read(ROOT / case_path), profile, index)

    def test_edition_guide_matches_catalog(self):
        doc = release.decode(read(ROOT / "PROJECT_FRAMEWORK_METADATA.json"))
        guide = doc["edition_guide"]
        self.assertEqual(guide["catalog"], release.CATALOG.relative_to(ROOT).as_posix())
        self.assertEqual(guide["catalog_schema"], self.data["schema_version"])
        self.assertEqual(doc["rights"]["notice"], self.data["copyright"])
        self.assertLessEqual(date.fromisoformat(guide["updated"]), date.fromisoformat(self.data["reviewed_date"]))
        changes = read(ROOT / "PROJECT_FRAMEWORK_CHANGELOG.md")
        self.assertEqual(next(line for line in changes.splitlines() if line.startswith("## ")),
                         f'## v{doc["public_version"]} — {guide["updated"]}')
        for page in (ROOT / "README.md", PORTFOLIO / "README.md", PORTFOLIO / "reviewer-guide.md"):
            prefix = "" if page.parent == ROOT else "../"
            self.assertIn(prefix + "PROJECT_FRAMEWORK.md#" + guide["section"], navigation_links(read(page)))
        table = visible_markdown(read(ROOT / "PROJECT_FRAMEWORK.md")).split("## Choose an edition\n", 1)[1].split("\n## ", 1)[0]
        rows = [line for line in table.splitlines() if line.startswith("| [")]
        expected = [row for item in entries(self.data) if (row := edition_row(item))]
        self.assertTrue(sorted(rows) == sorted(expected), "Edition guide is out of sync with the catalog.")

    def test_synthetic_preview_transaction_and_repeat_dates(self):
        item = next(i for i in self.data["projects"] if i["id"] == "gateway-env-updater")
        test = item["verification"]
        transaction = test["windows_transaction_fixture"]
        later = item["newer_scoped_verification"]
        events = [
            (item["reviewed_date"], test["example_path"], "generated_on"),
            (transaction["reviewed_date"], transaction["evidence_path"], "review_date"),
            (later["review_date"], later["evidence_path"], "review_date"),
        ]
        case = read(ROOT / item["case_study_path"])
        dates = []
        for stamp, path, field in events:
            record = release.decode(read(ROOT / path))
            self.assertTrue(record[field] == stamp, "Saved date differs from the catalog.")
            observed = date.fromisoformat(stamp)
            dates.append(observed)
            self.assertIn(f"{observed:%B} {observed.day}, {observed.year}", case)
        self.assertEqual(dates, sorted(set(dates)))
        self.verify(check_recovery, release.decode(read(ROOT / transaction["evidence_path"])))

    def test_release_assets_have_distinct_identities_and_exact_links(self):
        targets = release.public_releases(self.data)
        for item in self.data["projects"]:
            case = set(navigation_links(read(ROOT / item["case_study_path"])))
            for key in ("reviewer_demo", "featured_reviewer_edition", "public_companion_demo"):
                demo = item.get(key, {})
                if "download_url" in demo:
                    self.assertTrue(demo["download_url"] in case, "Catalog ZIP not offered on its case page.")
        self.assertGreater(len(targets), 0)

    def test_samples_resolve_within_their_project_sections(self):
        self.verify(check_examples, self.data, read(PORTFOLIO / "evidence/reviewer-output-examples.md"))

    def test_windows_replay_and_settings_preview(self):
        self.verify(check_windows, self.data, read(PORTFOLIO / "reviewer-guide.md"))

    def test_workflow_remains_read_only_and_actions_are_pinned(self):
        workflow = read(ROOT / ".github/workflows/framework.yml")
        self.assertRegex(workflow, r"(?m)^permissions:\n  contents: read\n\n")
        self.assertNotIn("pull_request_target", workflow)
        self.verify(check_actions, workflow)
        self.assertIn("python -m unittest discover -s tests", workflow)
        self.assertIn("node --test tests/test_account_analytics.cjs", workflow)
        self.assertIn("tests/account_browser_smoke.py", workflow)


if __name__ == "__main__":
    unittest.main()
