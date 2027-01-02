from __future__ import annotations

import base64
import csv
import hashlib
from datetime import date
import json
import os
import posixpath
import re
import stat
from statistics import median
import subprocess
import unittest
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree
from zipfile import ZipFile

try:
    from tests.public_sanitization_patterns import SENSITIVE_PATTERNS
except ModuleNotFoundError:
    from public_sanitization_patterns import SENSITIVE_PATTERNS


ROOT = Path(__file__).resolve().parents[1]
PORTFOLIO = ROOT / "professional-portfolio"
PROGRAM_PAGES = (
    PORTFOLIO / "media-production-governance.md",
    PORTFOLIO / "configuration-change-review.md",
    PORTFOLIO / "media-link-collector.md",
    PORTFOLIO / "media-metadata-preservation.md",
    PORTFOLIO / "gateway-directory.md",
    PORTFOLIO / "gateway-website-search.md",
    PORTFOLIO / "website-opportunity-scanner.md",
    PORTFOLIO / "data-contract-monitor.md",
    PORTFOLIO / "data-governance-lineage-portal.md",
    PORTFOLIO / "workflow-case-management-platform.md",
    PORTFOLIO / "policy-procedure-navigator.md",
    PORTFOLIO / "operations-intelligence-automation-platform.md",
    PORTFOLIO / "pc-reliability-incident-intelligence-suite.md",
    PORTFOLIO / "memory-reliability.md",
)
PUBLIC_FILES = (
    PORTFOLIO / "README.md",
    PORTFOLIO / "reviewer-guide.md",
    PORTFOLIO / "evidence" / "reviewer-output-examples.md",
    PORTFOLIO / "evidence" / "recovery-decisions.md",
    PORTFOLIO / "evidence" / "recovery-examples.json",
    *PROGRAM_PAGES,
    PORTFOLIO / "SHOWCASE_METADATA.json",
    PORTFOLIO / "evidence" / "configuration-review-example.json",
    PORTFOLIO / "evidence" / "configuration-recovery-example.json",
    PORTFOLIO / "evidence" / "configuration-update-fixture.json",
    PORTFOLIO / "evidence" / "media-link-collector-sample.csv",
    PORTFOLIO / "evidence" / "media-link-collector-sample.txt",
    PORTFOLIO / "evidence" / "data-contract-monitor-benchmark-review.json",
    PORTFOLIO / "evidence" / "memory-guard-windows-checks.json",
    PORTFOLIO / "assets" / "data-contract-monitor-architecture.svg",
    PORTFOLIO / "assets" / "backlog-scenarios.svg",
)
# Pin each individually reviewed binary. A change to its contents or metadata
# requires a fresh review. All other files still go through the text scanner.
REVIEWED_BINARIES = {
    "professional-portfolio/assets/recovery-review.png": "7e54de85e8de2574cc5b8fe94f97c079925b0765",
    "professional-portfolio/downloads/recovery-review-1.1.0.zip": "f053ba878aff2fcbcbffba2f6c9e6cf3c3626393",
    "professional-portfolio/downloads/account-analyst-1.0.2.zip": "8a52835fd2673a33c273762aa5b6025811eb5b6f",
    "games/assets/scam-the-scammer-home.jpg": "44a5505c0a6986a2449634546735368fe3db00c8",
    "professional-portfolio/assets/media-production-governance.png": "3ca490c17229b82583ccc96084bd5b7f4fb14a7f",
    "professional-portfolio/evidence/media-production-governance.pdf": "e3701aa75af182bb8720227b737dd8770223c771",
    "professional-portfolio/evidence/media-production-budget.xlsx": "b9318eb05caa685f077f9fd5bd5205d8afd7b321",
}
EVIDENCE_TYPES = {".csv", ".json", ".txt", ".pdf", ".xlsx"}
REVIEWER_PACKAGE_NAMES = {
    "data-contract-monitor": "Data-Contract-Monitor",
    "policy-procedure-navigator": "Policy-Navigator",
}
MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
HEADING = re.compile(r"^ {0,3}#{1,6}[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


def visible_markdown(markdown: str) -> str:
    """Keep prose outside HTML comments and fenced blocks in our project pages."""
    visible = []
    fence = ""
    for line in re.sub(r"<!--.*?(?:-->|\Z)", "", markdown, flags=re.DOTALL).splitlines():
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
            continue
        if marker:
            fence = marker[1]
            continue
        visible.append(line)
    return "\n".join(visible)


def navigation_links(markdown: str) -> list[str]:
    """A link example or an embedded image is not a route to a document."""
    prose = visible_markdown(markdown)
    prose = re.sub(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)", "code", prose, flags=re.DOTALL)
    return re.findall(r"(?<![!\\])\[[^\]\n]+\]\(([^)\n]+)\)", prose)


def heading_fragments(markdown: str) -> set[str]:
    """Collect section IDs for the ATX headings used by this portfolio."""
    anchors = set()
    for line in visible_markdown(markdown).splitlines():
        heading = HEADING.match(line)
        if heading:
            base = re.sub(r"[^\w -]", "", heading[1].lower()).replace(" ", "-")
            anchor = base
            suffix = 1
            while anchor in anchors:
                anchor = f"{base}-{suffix}"
                suffix += 1
            anchors.add(anchor)
    return anchors


def public_text_paths(root: Path) -> list[Path]:
    names = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=root
    ).decode("utf-8").split("\x00")
    return sorted({root / name for name in names if name and name not in REVIEWED_BINARIES})


def is_linked(path: Path) -> bool:
    info = path.lstat()
    return path.is_symlink() or bool(
        getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    )


def metadata_evidence_paths(item):
    if isinstance(item, dict):
        for key, value in item.items():
            if key in {"evidence_path", "example_path"}:
                yield value
            else:
                yield from metadata_evidence_paths(value)
    elif isinstance(item, list):
        for value in item:
            yield from metadata_evidence_paths(value)


class ProfessionalPortfolioTests(unittest.TestCase):
    def assert_portfolio_file(self, path: str, directory: str, suffixes: set[str]) -> None:
        self.assertIsInstance(path, str)
        parts = PurePosixPath(path)
        self.assertFalse(parts.is_absolute() or ".." in parts.parts or "\\" in path or ":" in path)
        self.assertTrue(parts.is_relative_to(PurePosixPath(directory)))
        self.assertIn(parts.suffix.lower(), suffixes)
        candidate = ROOT / path
        self.assert_unlinked_target(candidate)
        self.assertTrue(candidate.is_file(), f"Expected a file: {path}")

    def assert_unlinked_target(self, path: Path) -> None:
        self.assertTrue(path.is_relative_to(ROOT), "Public path leaves the repository.")
        candidate = ROOT
        for part in path.relative_to(ROOT).parts:
            candidate /= part
            try:
                linked = is_linked(candidate)
            except FileNotFoundError:
                self.fail(f"Missing public target: {candidate.relative_to(ROOT)}")
            self.assertFalse(linked, f"Linked public target: {candidate.relative_to(ROOT)}")

    def test_files_are_strict_utf8_without_nul_bytes(self) -> None:
        for path in PUBLIC_FILES:
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertTrue(path.is_file())
                data = path.read_bytes()
                self.assertNotIn(b"\x00", data)
                data.decode("utf-8", errors="strict")

    def test_local_markdown_links_resolve_inside_repository(self) -> None:
        paths = [path for path in public_text_paths(ROOT) if path.suffix.lower() == ".md"]
        for path in paths:
            self.assert_unlinked_target(path)
            text = path.read_text(encoding="utf-8")
            for raw_target in MARKDOWN_LINK.findall(text):
                try:
                    target = urlsplit(raw_target.strip())
                except ValueError:
                    with self.subTest(path=path.relative_to(ROOT)):
                        self.fail("Invalid public link URL.")
                    continue
                if target.scheme or target.netloc:
                    with self.subTest(path=path.relative_to(ROOT)):
                        # Do not include an untrusted URL or embedded credential in CI output.
                        allowed = (
                            target.scheme == "https" and bool(target.hostname)
                            and target.username is None and target.password is None
                        ) or (
                            target.scheme == "mailto" and not target.netloc and "@" in target.path
                        )
                        self.assertTrue(allowed, "Unsupported or credential-bearing public link.")
                    continue
                resolved = Path(os.path.abspath(path.parent / unquote(target.path))) if target.path else path
                with self.subTest(path=path.relative_to(ROOT)):
                    self.assert_unlinked_target(resolved)
                    if target.fragment and resolved.suffix.lower() == ".md":
                        fragments = heading_fragments(resolved.read_text(encoding="utf-8"))
                        self.assertTrue(unquote(target.fragment) in fragments,
                                        f"Public link section missing from {resolved.relative_to(ROOT)}.")

    def test_profile_reaches_case_pages_and_downloads(self) -> None:
        """A valid link on an unreachable page does not give reviewers a path."""
        files = {p.relative_to(ROOT).as_posix() for p in public_text_paths(ROOT)}
        files.update(REVIEWED_BINARIES)
        required = {name for name in files if (
            name.startswith(("games/", "professional-portfolio/")) and name.endswith(".md")
            or name.startswith(("professional-portfolio/evidence/", "professional-portfolio/downloads/"))
            or name == "professional-portfolio/SHOWCASE_METADATA.json"
        )}
        pending = ["README.md"]
        seen = set()
        raw = "https://raw.githubusercontent.com/Jnapier2/Jnapier2/main/"
        while pending:
            page = pending.pop()
            if page in seen:
                continue
            seen.add(page)
            if not page.endswith(".md"):
                continue
            self.assert_unlinked_target(ROOT / page)
            for link in navigation_links((ROOT / page).read_text(encoding="utf-8")):
                if link.startswith(raw):
                    target = unquote(link[len(raw):])
                    self.assertTrue(target in files, "Raw download is missing from this checkout.")
                else:
                    try:
                        url = urlsplit(link)
                    except ValueError:
                        self.fail("Invalid public link URL.")
                    if url.scheme or url.netloc or not url.path:
                        continue
                    target = posixpath.normpath(posixpath.join(posixpath.dirname(page), unquote(url.path)))
                    if target not in files:
                        target = posixpath.normpath(posixpath.join(target, "README.md"))
                if target in files:
                    pending.append(target)
        self.assertTrue(required <= seen, "Some case pages or evidence cannot be reached from the profile.")

    def test_catalog_covers_the_program_table_and_case_files(self) -> None:
        metadata = json.loads((PORTFOLIO / "SHOWCASE_METADATA.json").read_text(encoding="utf-8"))
        entries = [*metadata["projects"], *metadata["held_programs"]]
        index = (PORTFOLIO / "README.md").read_text(encoding="utf-8")
        table = visible_markdown(index).split("## Explore the programs", 1)[1].split("\n## ", 1)[0]
        rows = re.findall(r"^\| \[([^\]]+)\]\(([^)]+)\) \|", table, re.MULTILINE)
        listed = [(name, f"professional-portfolio/{path}") for name, path in rows]
        catalog = [(item["display_name"], item["case_study_path"]) for item in entries]
        self.assertCountEqual(listed, catalog, "Program table and metadata disagree.")
        files = {path for path in PORTFOLIO.glob("*.md")
                 if path.name not in {"README.md", "reviewer-guide.md"}}
        self.assertEqual(set(PROGRAM_PAGES), files)
        self.assertCountEqual([path for _, path in catalog],
                              [path.relative_to(ROOT).as_posix() for path in files])

        held = {item["id"]: item for item in metadata["held_programs"]}
        media = held["media-metadata-preservation"]
        self.assertEqual(media["version"], "0.4.3")
        self.assertEqual(media["public_deliverable_type"], "case-study-documentation")
        self.assertEqual(media["status"], "held from public source publication")
        self.assertIn("unresolved filesystem-reconciliation hold",
                      (PORTFOLIO / "media-metadata-preservation.md").read_text(encoding="utf-8"))

        reviewed = date.fromisoformat(metadata["reviewed_date"])
        def dates(node):
            if isinstance(node, dict):
                for key, value in node.items():
                    if key in {"reviewed_date", "review_date", "observation_date", "capture_date"}:
                        yield date.fromisoformat(value)
                    else:
                        yield from dates(value)
            elif isinstance(node, list):
                for item in node:
                    yield from dates(item)

        self.assertLessEqual(max(dates(entries)), reviewed, "Catalog review predates its evidence.")

    def test_recovery_examples_match_recorded_decisions(self) -> None:
        metadata = json.loads((PORTFOLIO / "SHOWCASE_METADATA.json").read_text(encoding="utf-8"))
        case, = (c for c in metadata["supporting_case_studies"] if c["id"] == "recovery-decisions")
        page = (ROOT / case["case_study_path"]).read_text(encoding="utf-8")
        records = json.loads((ROOT / case["evidence_path"]).read_text(encoding="utf-8"))
        self.assertEqual(case["reviewed_date"], records["reviewed_date"])
        self.assertIn("Documentation-only", page)
        self.assertIn("(recovery-examples.json)", page)
        media = records["media_tagger"]
        self.assertIn("Media Tagger " + media["version"], page)
        before, edit, undo = (media[key] for key in ("before", "after_edit", "after_undo_rename"))
        self.assertNotEqual(edit["filename"], before["filename"])
        self.assertNotEqual(edit["title"], before["title"])
        self.assertEqual(undo["filename"], before["filename"])
        self.assertEqual(undo["title"], edit["title"])
        self.assertTrue(undo["edited_file_bytes_unchanged"])
        self.assertTrue(edit["audio_frame_bytes_unchanged"])
        self.assertTrue(edit["whole_file_changed"])
        self.assertIn(edit["note"], page)
        replacement = media["separate_checks"]["replacement_with_same_size_and_modification_time"]
        self.assertTrue(replacement["undo_blocked"] and replacement["replacement_unchanged"])
        for label, step in (("Original", before), ("After editing and renaming", edit),
                            ("After undoing the rename", undo)):
            self.assertIn(f"| {label} | `{step['filename']}` | {step['title']} |", page)
        outcomes = records["incident_review"]["observations"]
        self.assertEqual(len({item["example"] for item in outcomes}), 6)
        self.assertEqual(len(outcomes), 6)
        self.assertIn("Later successful work in the same run", [item["example"] for item in outcomes])
        for item in outcomes:
            condition = item["example"]
            expected = "In history" if condition == "Later successful work in the same run" else "Open"
            self.assertEqual(item["observed"], expected)
            self.assertTrue(item["event_retained"] and item["marker_absent"])
            self.assertIn(f"| {condition} | {expected} |", page)

    def test_recovery_exercise_matches_its_evidence(self) -> None:
        metadata = json.loads((PORTFOLIO / "SHOWCASE_METADATA.json").read_text(encoding="utf-8"))
        case, = (c for c in metadata["supporting_case_studies"] if c["id"] == "recovery-decisions")
        demo = case["public_companion_demo"]
        page = (ROOT / case["case_study_path"]).read_text(encoding="utf-8")
        data = json.loads((ROOT / case["evidence_path"]).read_text(encoding="utf-8"))
        self.assertTrue(demo["fixture_is_synthetic"])
        file = ROOT / demo["archive_path"]
        self.assertEqual(file.name, f"recovery-review-{demo['version']}.zip")
        self.assertEqual(file.stat().st_size, demo["archive_bytes"])
        digest = base64.b64encode(hashlib.sha256(file.read_bytes()).digest()).decode()
        self.assertEqual("sha256-" + digest, demo["archive_integrity"])
        self.assertIn("../assets/" + Path(demo["preview_path"]).name, page)
        for target in (ROOT / "README.md", PORTFOLIO / "README.md", PORTFOLIO / "reviewer-guide.md",
                       ROOT / case["case_study_path"]):
            self.assertIn("https://raw.githubusercontent.com/Jnapier2/Jnapier2/main/" +
                          demo["archive_path"], target.read_text(encoding="utf-8"))
        with ZipFile(file) as bundle:
            allowed = {"index.html", "review.js", "styles.css", "cases.js", "README.txt"}
            self.assertCountEqual(bundle.namelist(), allowed | {"manifest.json"})
            self.assertFalse(bundle.comment)
            self.assertIsNone(bundle.testzip())
            for info in bundle.infolist():
                self.assertFalse(info.comment or info.extra)
                self.assertTrue(stat.S_ISREG(info.external_attr >> 16))
            manifest = json.loads(bundle.read("manifest.json"))
            self.assertEqual(manifest["version"], demo["version"])
            self.assertEqual(manifest["entrypoint"], "index.html")
            self.assertEqual(manifest["sha256"], {
                n: hashlib.sha256(bundle.read(n)).hexdigest() for n in allowed})
            for n in allowed:
                text = bundle.read(n).decode("utf-8")
                for label, pattern in SENSITIVE_PATTERNS.items():
                    self.assertIsNone(pattern.search(text), label)
                self.assertNotRegex(text, r"(?i)https?://|file://|localStorage|XMLHttpRequest|fetch\(")
            self.assertIn("connect-src 'none'", bundle.read("index.html").decode())
            records = json.loads(bundle.read("cases.js").decode().split(" = ", 1)[1].strip().removesuffix(";"))
        self.assertEqual([item["label"] for item in records],
                         ["Missing image", "Rename reversal", "File conflict", "Restart", "Recovery",
                          "Export location", "Duplicate names", "Different run"])
        self.assertEqual([item["options"][item["answer"]] for item in records],
                         ["Fetch only the missing image", "Undo the filename change",
                          "Stop and preserve the replacement", "Keep it open", "Move it to history",
                          "Stop the export", "Pause and reconcile the records", "Keep it open"])
        self.assertIn(data["media_tagger"]["after_edit"]["filename"], str(records[1]["evidence"]))
        image = data["image_collection"]
        self.assertIn(image["test_build"], page)
        self.assertEqual(image["update"], dict(initial_saved=2, removed=1, fetched_on_update=1,
                                               skipped_on_update=1))
        handling = image["file_handling"]
        export = handling["export"]
        self.assertEqual(export, dict(folder_type="Windows directory junction", target_before="Empty",
                                      outcome="Stopped", target_after="Empty"))
        self.assertIn(export["folder_type"], str(records[5]["evidence"]))
        self.assertIn("The export stopped and the target folder stayed empty.", page)
        self.assertEqual(handling["ambiguous_records"], dict(difference="Capitalization only",
                         same_file_on_windows=True, move="Blocked", contents_unchanged=True))
        first, second, _ = (value for _, value in records[6]["evidence"])
        self.assertNotEqual(first, second)
        self.assertEqual(first.casefold(), second.casefold())
        other, = (r for r in data["incident_review"]["observations"]
                  if r["example"] == records[7]["label"])
        self.assertEqual(other["observed"], "Open")
        self.assertEqual(manifest["date"], demo["reviewed_date"])
        self.assertIn("Review differences", page)
        queue = image["queue"]
        self.assertCountEqual([r["condition"] for r in queue["runs"]],
                              ["Standard run", "Competing disk writes", "Delayed writes"])
        for row in queue["runs"]:
            jobs = queue["queue_capacity"] + queue["waiting_at_start"]
            self.assertEqual(row["jobs_completed"], jobs)
            self.assertEqual(row["queue_remaining"], 0)
            self.assertTrue(0 < row["elapsed_seconds"] <= queue["deadline_seconds"])
            self.assertIn(f"| {row['condition']} | {jobs} | {row['elapsed_seconds']:.2f} s | 0 |", page)

    def test_local_evidence_has_one_catalog_owner(self) -> None:
        metadata = json.loads((PORTFOLIO / "SHOWCASE_METADATA.json").read_text(encoding="utf-8"))
        linked = list(metadata_evidence_paths(metadata))
        available = [p.relative_to(ROOT).as_posix() for p in (PORTFOLIO / "evidence").iterdir()
                     if p.suffix in EVIDENCE_TYPES]
        self.assertCountEqual(linked, available, "Each data artifact needs one catalog owner.")

    def test_configuration_capture_retains_values_and_repeat_run_is_idle(self) -> None:
        def read(name):
            return json.loads((PORTFOLIO / "evidence" / name).read_text(encoding="utf-8"))

        review = read("configuration-review-example.json")
        original = review["input"]["text"]
        preview = review["preview"]["text"]
        self.assertTrue(preview.startswith(original), "Preview changed the input prefix.")
        additions = preview[len(original):].splitlines()
        self.assertTrue(all(not line.strip() or line.startswith("#") for line in additions))
        for field in ("MAX_WORKERS", "EXPORT_DIR", "TIMEOUT_SECONDS"):
            self.assertEqual(preview.count(f"# {field}="), 1)
        self.assertEqual(preview.count("RETRY_LIMIT="), 2)
        for key in ("duplicate_field_flagged", "ambiguous_edit_refused", "repeat_preview_unchanged"):
            self.assertIs(review["checks"][key], True)
        update = read("configuration-update-fixture.json")
        self.assertIs(update["fixture_is_synthetic"], True)
        self.assertIs(update["first_run"]["existing_active_values_changed"], False)
        self.assertEqual(update["repeat_run"], {"files_changed": 0, "files_created": 0},
                         "Repeat run must leave files unchanged.")
        self.assertIs(update["rollback"]["original_file_bytes_restored"], True)
        self.assertIs(update["rollback"]["created_file_restored_to_absence"], True)

    def test_media_selection_retains_query_and_provenance(self) -> None:
        evidence = PORTFOLIO / "evidence"
        urls = (evidence / "media-link-collector-sample.txt").read_text(encoding="utf-8").splitlines()
        with (evidence / "media-link-collector-sample.csv").open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(urls), 6)
        self.assertEqual(len(set(urls)), len(urls))
        self.assertTrue(any(urlsplit(url).query == "sig=DEMO%2F123" for url in urls))
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0]["url"] in urls and rows[0]["url"].endswith("/chapter-2.webm"))
        self.assertEqual(rows[0]["source_page"], "http://example.test/gallery/chapter-2")
        self.assertEqual(rows[0]["evidence"], "og:video")

    def test_historical_benchmark_is_separate_and_medians_reconcile(self) -> None:
        metadata = json.loads((PORTFOLIO / "SHOWCASE_METADATA.json").read_text(encoding="utf-8"))
        project = next(item for item in metadata["projects"] if item["id"] == "data-contract-monitor")
        benchmark = project["historical_benchmark"]
        self.assert_portfolio_file(benchmark["evidence_path"], "professional-portfolio/evidence", {".json"})
        capture = json.loads((ROOT / benchmark["evidence_path"]).read_text(encoding="utf-8"))
        self.assertEqual(capture["version"], benchmark["version"])
        self.assertEqual(capture["version"], "0.1.2")
        self.assertEqual(capture["dataset"]["data"], "synthetic")
        for run in ("packaged_evidence", "fresh_review"):
            values = capture[run]["durations_seconds"]
            self.assertEqual(len(values), capture[run]["trials"])
            self.assertTrue(all(value > 0 for value in values))
            self.assertEqual(median(values), capture[run]["median_seconds"])

    def test_backlog_table_preserves_the_saved_planning_intervals(self) -> None:
        # Reference values from evidence.json in the November 14 offline report.
        page = (PORTFOLIO / "operations-intelligence-automation-platform.md").read_text(encoding="utf-8")
        section = visible_markdown(page).split("## Compare the backlog scenarios", 1)[-1].split("\n## ", 1)[0]
        rows = [line for line in section.splitlines() if line.startswith("| ")]
        self.assertTrue(rows == [
            "| Scenario | Estimated open requests | 80% planning interval |",
            "| --- | ---: | ---: |",
            "| Baseline | 71.0 | 35.4 to 106.6 |",
            "| Demand up 10% | 118.1 | 82.5 to 153.7 |",
            "| Capacity up 10% | 27.3 | 0.0 to 62.9 |",
        ], "Backlog table differs from the saved planning intervals.")
        for context in ("November 14, 2026", "six weeks", "fictional", "37 requests", "evidence.json"):
            self.assertTrue(context in section, "Missing scenario context.")

    def test_metadata_matches_public_claims(self) -> None:
        metadata = json.loads(
            (PORTFOLIO / "SHOWCASE_METADATA.json").read_text(encoding="utf-8")
        )
        self.assertEqual(metadata["schema_version"], "1.13")
        self.assertEqual(metadata["classification"], "public")
        items = [*metadata["projects"], *metadata["held_programs"]]
        ids = [item["id"] for item in items]
        case_paths = [item["case_study_path"] for item in items]
        self.assertEqual(len(ids), len(set(ids)), "Project IDs must be unique.")
        self.assertEqual(len(case_paths), len(set(case_paths)), "Case study paths must be unique.")
        for item in items:
            with self.subTest(project_id=item["id"]):
                self.assertRegex(item["id"], r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
                self.assert_portfolio_file(item["case_study_path"], "professional-portfolio", {".md"})
                case = ROOT / item["case_study_path"]
                case_links = navigation_links(case.read_text(encoding="utf-8"))
                for target in metadata_evidence_paths(item):
                    self.assert_portfolio_file(target, "professional-portfolio/evidence", EVIDENCE_TYPES)
                    relative = os.path.relpath(ROOT / target, case.parent)
                    download = "?raw=true" if target.endswith(".xlsx") else ""
                    self.assertTrue(Path(relative).as_posix() + download in case_links,
                                  "Metadata evidence must be linked from its project case study.")
        by_id = {item["id"]: item for item in metadata["projects"]}

        contract = by_id["data-contract-monitor"]
        self.assertEqual(contract["version"], "0.3.4")
        self.assertEqual(contract["build"], "DCM-0.3.4-B20260901-SECURITY1")
        self.assertEqual(contract["verification"]["managed_files_verified"], 145)
        self.assertEqual(contract["verification"]["automated_tests_passed"], 71)
        self.assertEqual(
            contract["repository_url"],
            "https://github.com/Jnapier2/data-contract-monitor",
        )
        self.assertTrue(contract["release_url"].endswith("/releases/tag/v0.3.4"))

        governance = by_id["data-governance-lineage-portal"]
        self.assertEqual(governance["version"], "0.3.0")
        self.assertEqual(governance["verification"]["managed_files_verified"], 140)
        self.assertEqual(governance["verification"]["source_tests_passed"], 84)
        self.assertEqual(governance["verification"]["typescript_build"], "pass")
        self.assertEqual(governance["verification"]["windows_field_evidence"], "pass")
        self.assertEqual(governance["verification"]["active_bat_cmd_launchers"], 1)
        self.assertEqual(
            governance["verification"]["doctor"],
            "10/10 pass with no advisories",
        )
        self.assertEqual(governance["verification"]["database_quick_check"], "pass")
        self.assertEqual(
            governance["verification"]["governance_migration"],
            "current migration pass",
        )
        self.assertNotIn("migration_head", governance["verification"])

        workflow = by_id["workflow-case-management-platform"]
        self.assertEqual(workflow["version"], "0.5.2")
        self.assertEqual(workflow["verification"]["automated_tests_passed"], 68)
        self.assertEqual(workflow["verification"]["managed_files_verified"], 123)

        policy = by_id["policy-procedure-navigator"]
        self.assertEqual(policy["version"], "0.3.2")
        self.assertEqual(policy["verification"]["test_cases_collected"], 67)
        self.assertEqual(policy["verification"]["tests_passed"], 66)
        self.assertEqual(
            policy["verification"]["environment_dependent_tests_skipped"], 1
        )

        operations = by_id["operations-intelligence-platform"]
        self.assertEqual(operations["version"], "0.3.1")
        self.assertEqual(operations["verification"]["http_smoke_checks"], "40/40 pass")
        self.assertEqual(operations["verification"]["managed_files_verified"], 46)

        for project_id in (
            "data-contract-monitor",
            "policy-procedure-navigator",
            "operations-intelligence-platform",
        ):
            with self.subTest(project_id=project_id):
                project = by_id[project_id]
                demo = project["reviewer_demo"]
                self.assertEqual(demo["version"], "0.4.1")
                self.assertNotEqual(demo["version"], project["version"])
                self.assertTrue(demo["fixture_is_synthetic"])
                self.assertEqual(
                    demo["release_url"],
                    f'{project["repository_url"]}/releases/tag/v{demo["version"]}-reviewer-demo',
                )
                release_download = demo["release_url"].replace("/releases/tag/", "/releases/download/")
                self.assertTrue(demo["download_url"].startswith(release_download + "/"))
                self.assertTrue(demo["download_url"].endswith("_Reviewer_Demo_docs.1.zip"))
                self.assertEqual(demo["sha256_url"], demo["download_url"] + ".sha256")
                self.assert_portfolio_file(project["case_study_path"], "professional-portfolio", {".md"})
                case_path = ROOT / project["case_study_path"]
                archived_links = navigation_links(case_path.read_text(encoding="utf-8"))
                self.assertIn(demo["download_url"], archived_links)
                self.assertIn(demo["release_url"], archived_links)
                featured = demo
                if project_id in REVIEWER_PACKAGE_NAMES:
                    featured = project["featured_reviewer_edition"]
                    version = featured["version"]
                    self.assertEqual(version, demo["version"])
                    self.assertEqual(version, "0.4.1")
                    self.assertIs(featured["prerelease"], False)
                    self.assertEqual(featured["type"], "runnable offline public edition")
                    self.assertIs(featured["fixture_is_synthetic"], True)
                    release_base = f'{project["repository_url"]}/releases'
                    tag = f"public-edition-v{version}"
                    archive = f"{REVIEWER_PACKAGE_NAMES[project_id]}-Public-Edition-{version}.zip"
                    self.assertTrue(featured["release_url"] == f"{release_base}/tag/{tag}",
                                    "Featured edition release URL differs from the expected tag.")
                    self.assertTrue(featured["download_url"] == f"{release_base}/download/{tag}/{archive}",
                                    "Featured edition download does not identify the expected ZIP.")
                    self.assertTrue(featured["sha256_url"] == featured["download_url"] + ".sha256",
                                    "Featured edition checksum must belong to the same ZIP.")
                for page in (ROOT / "README.md", PORTFOLIO / "README.md", PORTFOLIO / "reviewer-guide.md", case_path):
                    with self.subTest(page=page.relative_to(ROOT)):
                        lines = visible_markdown(page.read_text(encoding="utf-8")).splitlines()
                        linked_rows = [navigation_links(line) for line in lines]
                        if page == case_path:
                            linked_rows = [links for links in linked_rows if featured["download_url"] in links]
                        else:
                            case_link = case_path.relative_to(page.parent).as_posix()
                            linked_rows = [links for links in linked_rows if case_link in links]
                        self.assertTrue(linked_rows, "Expected a download beside the case study.")
                        for links in linked_rows:
                            downloads = {
                                link for link in links
                                if "/releases/download/" in link
                            }
                            self.assertTrue(downloads == {featured["download_url"]},
                                            "Reviewer page must link to its project's featured download.")
                            if page.name == "reviewer-guide.md" or page == case_path:
                                self.assertTrue(featured["release_url"] in links,
                                                "Reviewer page must link to the matching release notes.")

        held = next(item for item in metadata["held_programs"]
                    if item["id"] == "pc-reliability-incident-intelligence-suite")
        self.assertEqual(held["id"], "pc-reliability-incident-intelligence-suite")
        self.assertEqual(held["version"], "0.3.1")
        self.assertEqual(held["automated_tests_passed"], 104)
        self.assertTrue((ROOT / held["case_study_path"]).is_file())

        self.assertNotIn("collection_package", metadata)
        self.assertIn("Historical", metadata["evidence_scope"])
        for item in [*metadata["projects"], *metadata["held_programs"]]:
            expected = "runnable-source" if item.get("repository_url") else "case-study-documentation"
            if item["id"] == "data-contract-monitor":
                expected = "historical-source"
                self.assertIn("inspection only", item["source_status"])
                self.assertIn("advisories", item["source_status"])
                self.assertIn("inspection only due to dependency advisories",
                              (PORTFOLIO / "README.md").read_text(encoding="utf-8"))
            self.assertEqual(item["public_deliverable_type"], expected)
            if expected == "case-study-documentation":
                self.assertNotIn("build", item)

    def test_lineage_review_links_match_the_scoped_case_study(self) -> None:
        slug = "data-governance-lineage-portal"
        metadata = json.loads(
            (PORTFOLIO / "SHOWCASE_METADATA.json").read_text(encoding="utf-8")
        )
        item = next(p for p in metadata["projects"] if p["id"] == slug)
        review = item["newer_scoped_verification"]
        self.assertEqual(item["public_deliverable_type"], "case-study-documentation")
        case = (PORTFOLIO.parent / item["case_study_path"]).read_text(encoding="utf-8")
        self.assertIn(f'**{review["version"]}**', case)
        self.assertEqual(review["review_date"], "2027-01-02")
        self.assertIn("January 2, 2027", case)
        self.assertIn("did not recalculate customer counts", case)
        self.assertIn("## Who can change Active Customers?", case)
        target = f"{slug}.md#who-can-change-active-customers"
        for path, prefix in (
            (PORTFOLIO / "README.md", ""),
            (PORTFOLIO / "reviewer-guide.md", ""),
            (PORTFOLIO.parent / "README.md", "professional-portfolio/"),
        ):
            with self.subTest(path=path):
                self.assertIn(f"({prefix}{target})", path.read_text(encoding="utf-8"))

    def test_case_studies_preserve_evidence_boundaries(self) -> None:
        contract = (PORTFOLIO / "data-contract-monitor.md").read_text(encoding="utf-8")
        governance = (PORTFOLIO / "data-governance-lineage-portal.md").read_text(
            encoding="utf-8"
        )
        workflow = (PORTFOLIO / "workflow-case-management-platform.md").read_text(
            encoding="utf-8"
        )
        policy = (PORTFOLIO / "policy-procedure-navigator.md").read_text(
            encoding="utf-8"
        )
        operations = (
            PORTFOLIO / "operations-intelligence-automation-platform.md"
        ).read_text(encoding="utf-8")
        reliability = (
            PORTFOLIO / "pc-reliability-incident-intelligence-suite.md"
        ).read_text(encoding="utf-8")

        for path in PORTFOLIO.glob("*.md"):
            with self.subTest(path=path.name):
                self.assertFalse(
                    any(line.startswith("+") for line in path.read_text(encoding="utf-8").splitlines()),
                    "Public Markdown must not contain leading patch markers.",
                )

        for marker in (
            "0.3.4 historical public evaluation release",
            "71 tests passed",
            "Historical v0.1.2 synthetic measurements",
            "not presented as v0.3.4 throughput",
            "## Evidence boundary",
        ):
            self.assertIn(marker, contract)

        for marker in (
            "## Recorded verification",
            "Version | 0.3.0",
            "Windows operation confirmed for this version during the recorded field check",
            "84/84 source tests",
            "140/140 managed files",
            "Doctor 10/10",
            "Public case study; proprietary implementation",
            "## Evidence boundary",
        ):
            self.assertIn(marker, governance)
        self.assertNotIn("0003_governance", governance)

        overview = (PORTFOLIO / "README.md").read_text(encoding="utf-8")
        self.assertIn("Historical test counts", overview)

        self.assertIn("68 automated tests", workflow)
        self.assertIn("123/123 managed files", workflow)
        self.assertIn("one environment-dependent symbolic-link check skipped", policy)
        self.assertIn("40/40 HTTP smoke checks", operations)
        self.assertIn("104 tests passed", reliability)
        self.assertIn("physical-Windows evidence remains open", reliability)
        self.assertNotIn("production ready", reliability.lower())

    def test_profile_links_current_program_pages(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        targets = (
            "professional-portfolio/workflow-case-management-platform.md",
            "professional-portfolio/policy-procedure-navigator.md",
            "professional-portfolio/operations-intelligence-automation-platform.md",
            "professional-portfolio/pc-reliability-incident-intelligence-suite.md",
        )
        for target in targets:
            with self.subTest(target=target):
                self.assertIn(target, readme)

    def test_profile_links_current_public_sources_and_windows_demos(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        public_targets = (
            "https://github.com/Jnapier2/data-contract-monitor",
            "https://github.com/Jnapier2/workflow-case-management-platform",
            "https://github.com/Jnapier2/policy-procedure-navigator",
            "https://github.com/Jnapier2/operations-intelligence-platform",
            "https://github.com/Jnapier2/automation-reliability-case-studies/releases/tag/windows-demos-2026-11-28",
        )
        for target in public_targets:
            with self.subTest(target=target):
                self.assertIn(target, readme)
        windows_demo = public_targets[-1]
        self.assertIn(f"[Try the Windows demos]({windows_demo})", readme)
        self.assertIn("(professional-portfolio/reviewer-guide.md)", readme)
        self.assertIn("(reviewer-guide.md)", (PORTFOLIO / "README.md").read_text(encoding="utf-8"))

    def reviewer_output(self, project_id: str) -> tuple[str, dict]:
        metadata = json.loads((PORTFOLIO / "SHOWCASE_METADATA.json").read_text(encoding="utf-8"))
        project = next(item for item in metadata["projects"] if item["id"] == project_id)
        edition = project["featured_reviewer_edition"]
        example = edition["example_path"]
        self.assert_portfolio_file(example, "professional-portfolio/evidence", {".json"})
        return edition["version"], json.loads((ROOT / example).read_text(encoding="utf-8"))

    def test_data_contract_output_matches_reviewed_example(self) -> None:
        version, report = self.reviewer_output("data-contract-monitor")
        self.assertEqual(set(report), {
            "project", "version", "edition", "corrected", "resolvedRules",
            "synthetic", "scenario", "referenceTimeUtc",
            "maxAgeHours", "rowsChecked", "outcome", "errors", "warnings", "findings",
        })
        self.assertEqual(report["project"], "Data Contract Monitor")
        self.assertEqual(report["version"], version)
        self.assertEqual(report["edition"], "Public Edition")
        self.assertIs(report["corrected"], False)
        self.assertEqual(report["resolvedRules"], [])
        self.assertIs(report["synthetic"], True)
        self.assertEqual(report["scenario"], "key-errors")
        self.assertEqual(report["outcome"], "failed")
        self.assertEqual(report["referenceTimeUtc"], "2026-12-01T12:00:00Z")
        self.assertEqual(report["maxAgeHours"], 48)
        self.assertEqual(report["rowsChecked"], 3)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        findings = report["findings"]
        self.assertTrue(all(set(value) == {"rule", "severity", "message", "rows"} for value in findings))
        self.assertTrue([value["message"] for value in findings] == [
            "An order is missing its ID.", "Multiple orders share the same ID.",
        ], "Finding descriptions differ from the reviewed report.")
        self.assertEqual([(value["rule"], value["severity"], value["rows"]) for value in findings], [
            ("required-order-id", "error", [3]), ("unique-order-id", "error", [1, 2]),
        ])

    def test_policy_output_matches_reviewed_example(self) -> None:
        version, report = self.reviewer_output("policy-procedure-navigator")
        self.assertEqual(set(report), {"project", "edition", "version", "synthetic", "decision"})
        self.assertEqual(report["project"], "Policy Navigator")
        self.assertEqual(report["edition"], "Public Edition")
        self.assertEqual(report["version"], version)
        self.assertIs(report["synthetic"], True)
        decision = report["decision"]
        self.assertEqual(set(decision), {"questionId", "question", "role", "status", "answer", "citations"})
        self.assertEqual(decision["questionId"], "evidence-access")
        self.assertEqual(decision["role"], "administrator")
        self.assertEqual(decision["status"], "Answered")
        self.assertEqual(len(decision["citations"]), 1)
        self.assertTrue(decision["answer"].startswith("Security reviewers and administrators can examine"))
        citation = decision["citations"][0]
        self.assertEqual(set(citation), {"id", "title", "version", "section"})
        self.assertEqual(citation["id"], "security-evidence-policy")
        self.assertEqual(citation["title"], "Vendor Evidence Handling")
        self.assertEqual(citation["version"], "2.0")
        self.assertEqual(citation["section"], "§3 · Evidence review")
        self.assertEqual(decision["question"], "Who can review a vendor's security evidence?")

    def test_saved_outputs_are_reachable_without_a_zip(self) -> None:
        path = "evidence/reviewer-output-examples.md"
        guide = PORTFOLIO / "reviewer-guide.md"
        root_profile = ROOT / "README.md"
        examples = PORTFOLIO / path
        for source, target in ((root_profile, "professional-portfolio/" + path), (guide, path)):
            self.assertTrue(target in navigation_links(source.read_text(encoding="utf-8")))
        metadata = json.loads((PORTFOLIO / "SHOWCASE_METADATA.json").read_text(encoding="utf-8"))
        links = navigation_links(examples.read_text(encoding="utf-8"))
        for project in metadata["projects"]:
            edition = project.get("featured_reviewer_edition")
            if edition and "example_path" in edition:
                self.assertTrue(PurePosixPath(edition["example_path"]).name in links)
                self.assertTrue(edition["release_url"] in links)

    def test_featured_evidence_links_are_pinned_to_revisions(self) -> None:
        evidence = (
            ("README.md", "workflow-case-management-platform", "docs/PORTFOLIO_DEMO_GUIDE.md"),
            ("professional-portfolio/README.md", "workflow-case-management-platform", "docs/PORTFOLIO_DEMO_GUIDE.md"),
            ("professional-portfolio/reviewer-guide.md", "workflow-case-management-platform",
             "docs/PORTFOLIO_DEMO_GUIDE.md"),
            ("README.md", "automation-reliability-case-studies", "docs/botops-control-plane-cohesion.md"),
            ("README.md", "windows-health-audit", "examples/synthetic-snapshot.json"),
            ("professional-portfolio/workflow-case-management-platform.md",
             "workflow-case-management-platform", "docs/PORTFOLIO_DEMO_GUIDE.md"),
            ("professional-portfolio/memory-reliability.md",
             "automation-reliability-case-studies", "docs/diagnostic-archive-accountability.md"),
        )
        revisions = {}
        for page, repository, artifact in evidence:
            with self.subTest(page=page, artifact=artifact):
                links = navigation_links((ROOT / page).read_text(encoding="utf-8"))
                prefix = f"https://github.com/Jnapier2/{repository}/blob/"
                matching = [link for link in links
                            if link.startswith(prefix) and link.endswith("/" + artifact)]
                pattern = re.escape(prefix) + r"[a-f0-9]{40}/" + re.escape(artifact)
                for url in matching:
                    self.assertTrue(url == revisions.setdefault((repository, artifact), url),
                                    "The same walkthrough points to different revisions.")
                self.assertTrue(matching and all(re.fullmatch(pattern, link) for link in matching),
                                "Expected evidence links pinned to an exact GitHub commit.")

    def test_return_links_lead_to_the_section_listing_the_project(self) -> None:
        profile = (ROOT / "README.md").read_text(encoding="utf-8")
        listings = {}
        for section in re.split(r"(?m)(?=^#{2,3} )", profile):
            first_line = section.partition("\n")[0]
            for anchor in heading_fragments(first_line):
                listings[anchor] = navigation_links(section)
        for folder in (PORTFOLIO, ROOT / "games"):
            for page in folder.glob("*.md"):
                links = navigation_links(page.read_text(encoding="utf-8"))
                for link in links:
                    if link.startswith("../README.md#"):
                        with self.subTest(page=page.name):
                            section = link.partition("#")[2]
                            self.assertTrue(page.relative_to(ROOT).as_posix() in listings.get(section, []),
                                            "Return link must lead to the project's own listing.")

    def test_stewardship_example_links_the_reviewed_input_and_source(self) -> None:
        page = (PORTFOLIO / "reviewer-guide.md").read_text(encoding="utf-8")
        section = page.split("## Digital asset governance", 1)[-1].split("\n## ", 1)[0]
        links = navigation_links(section)
        source = "https://github.com/Jnapier2/digital-asset-governance-case-study"
        revision = "c9f26f2a42df2e99c5612e1f5ee04a0a7bf4e660"
        for target in ("tests/fixtures/synthetic_catalog.csv", "catalog_audit.py"):
            self.assertTrue(f"{source}/blob/{revision}/{target}" in links, "Expected reviewed audit revision.")
        self.assertIn(f"{source}/tree/{revision}", links)
        # Compare both rows against the synthetic catalog and the audit's review_queue items.
        self.assertTrue("| ASSET-003 | Verified | Present | Medium |" in section)
        self.assertTrue("| ASSET-004 | Unknown | Missing | High |" in section)
        self.assertIn("python catalog_audit.py tests/fixtures/synthetic_catalog.csv --format json", section)
        for source_page, prefix in ((ROOT / "README.md", "professional-portfolio/"),
                                    (PORTFOLIO / "README.md", "")):
            targets = navigation_links(source_page.read_text(encoding="utf-8"))
            self.assertIn(prefix + "reviewer-guide.md#digital-asset-governance", targets)

    def test_public_marketing_leads_with_outcomes(self) -> None:
        overview = (PORTFOLIO / "README.md").read_text(encoding="utf-8")
        opening = overview[:800].lower()
        self.assertIn("practical tools", opening)
        self.assertNotIn("chatgpt", opening)
        self.assertNotIn("prompt", opening)
        self.assertNotIn("backend strategy", opening)
        self.assertNotIn("tool orchestration", opening)

    def test_media_budget_example_reconciles_to_workbook(self) -> None:
        case = (PORTFOLIO / "media-production-governance.md").read_text(encoding="utf-8")
        path = PORTFOLIO / "evidence" / "media-production-budget.xlsx"
        self.assert_unlinked_target(path)
        with ZipFile(path) as book:
            self.assertIsNone(book.testzip())
            sheets = ElementTree.fromstring(book.read("xl/workbook.xml")).findall(".//{*}sheet")
            self.assertEqual([s.get("name") for s in sheets], ["Summary", "Records", "Mapping"])
            self.assertTrue(all(s.get("state", "visible") == "visible" for s in sheets))
            records = ElementTree.fromstring(book.read("xl/worksheets/sheet2.xml"))
            cells = {cell.get("r"): cell.findtext("{*}v") for cell in records.findall(".//{*}c")}
            # The workbook groups the four Seasonal production lines in rows 10-13.
            lines = [[int(cells[f"{col}{row}"]) for col in "FGH"] for row in range(10, 14)]
            self.assertEqual(lines[1], [21000, 18200, 4200])
            balances = [approved - actual - pending for approved, actual, pending in lines]
            self.assertEqual((balances[1], sum(balances)), (-1400, 2500))
            self.assertEqual(sum(int(cells[f"E{row}"]) for row in range(10, 14)), 15)
            # Check the implemented formulas before independently recomputing the scenarios.
            formulas = {c.get("r"): c.findtext("{*}f") for c in records.findall(".//{*}c")}
            self.assertEqual(formulas["J11"], 'IF(COUNT(G11:H11)=2,SUM(G11:H11),"Check input")')
            self.assertEqual(formulas["K11"], 'IF(COUNT(F11,J11)=2,F11-J11,"Check input")')
            estimate, posted, pending = lines[1]
            other = sum(balances) - balances[1]
            invoice = 2800
            expected = [
                "| Scenario | Posted G11 | Open PO H11 | Committed | Voice-over line | Campaign |",
                "| --- | ---: | ---: | ---: | ---: | ---: |",
            ]
            for scenario, actual, open_po in (
                ("$2,800 invoice posts", posted + invoice, pending - invoice),
                ("$1,800 commitment reduction", posted, pending - 1800),
                ("Invoice counted twice", posted + invoice, pending),
            ):
                committed = actual + open_po
                line = estimate - committed
                campaign = other + line
                line_text = "over estimate" if line < 0 else "left"
                budget_text = "over budget" if campaign < 0 else "remaining"
                expected.append(
                    f"| {scenario} | `{actual}` | `{open_po}` | ${committed:,} | "
                    f"${abs(line):,} {line_text} | ${abs(campaign):,} {budget_text} |"
                )
        section = visible_markdown(case).partition("## Reconcile a dubbing invoice\n")[2].split("\n## ", 1)[0]
        rows = [row for row in section.splitlines() if row.startswith("|")]
        self.assertTrue(rows == expected, "Check each invoice scenario against its workbook balances.")
        self.assertIn(f"Start with `Records!G11` at `{posted}` and `Records!H11` at `{pending}`.", section)

    def test_reviewed_binaries_are_unchanged(self) -> None:
        for name, expected in REVIEWED_BINARIES.items():
            with self.subTest(artifact=name):
                self.assert_unlinked_target(ROOT / name)
                actual = subprocess.check_output(
                    ["git", "hash-object", "--no-filters", "--", name], cwd=ROOT, text=True
                ).strip()
                self.assertEqual(actual, expected, "Recheck file content and metadata before publication.")

    def test_public_files_contain_no_sensitive_residue(self) -> None:
        for path in public_text_paths(ROOT):
            with self.subTest(path=path.relative_to(ROOT)):
                self.assert_unlinked_target(path)
                try:
                    text = path.read_text(encoding="utf-8", errors="strict")
                except UnicodeDecodeError:
                    self.fail("Unreadable text or unreviewed binary. Inspect before publication.")
                self.assertFalse("\x00" in text, "Public text contains a NUL byte.")
                for label, pattern in SENSITIVE_PATTERNS.items():
                    with self.subTest(pattern=label):
                        self.assertFalse(bool(pattern.search(text)),
                                         "Sensitive pattern detected. Match withheld from CI output.")

    def test_memory_case_study_preserves_candidate_and_privacy_boundary(self) -> None:
        metadata = json.loads((PORTFOLIO / "SHOWCASE_METADATA.json").read_text(encoding="utf-8"))
        matches = [item for item in metadata["held_programs"] if item["id"] == "gateway-memory-guard"]
        self.assertEqual(len(matches), 1)
        item = matches[0]
        self.assertEqual(item["version"], "0.3.1")
        self.assertEqual(item["public_deliverable_type"], "case-study-documentation")
        self.assertEqual(item["status"], "held from public source publication")
        self.assertNotIn("repository_url", item)
        self.assertNotIn("release_url", item)
        self.assertNotIn("build", item)
        verification = item["verification"]
        self.assertEqual(verification["norton"], "pending")
        self.assertIn("full monitoring and dashboard use remain open", verification["native_windows"])
        evidence_path = PORTFOLIO / "evidence" / "memory-guard-windows-checks.json"
        self.assertEqual(ROOT / item["evidence_path"], evidence_path)
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        self.assertEqual(evidence["candidate_version"], item["version"])
        self.assertEqual(evidence["observed_date"], verification["observation_date"])
        self.assertEqual(
            evidence["automated_source_suite"]["top_level_passed"],
            verification["top_level_tests_passed"],
        )
        self.assertEqual(
            evidence["automated_source_suite"]["top_level_skipped"],
            verification["top_level_tests_skipped"],
        )
        text = (ROOT / item["case_study_path"]).read_text(encoding="utf-8")
        for marker in (
            "Documentation only",
            "implementation remains private",
            "engineering candidate",
            "synthetic",
            "[sanitized verification summary](evidence/memory-guard-windows-checks.json)",
            "endpoint-protection acceptance remain open",
        ):
            self.assertIn(marker, text)
        self.assertIn("[Gateway Memory Guard](memory-reliability.md)", (PORTFOLIO / "README.md").read_text(encoding="utf-8"))
        self.assertIn("[Program index](README.md)", text)
        self.assertIn("[GitHub profile](../README.md)", text)

    def test_rights_notice_is_present(self) -> None:
        notice = "Copyright © 2026 Gateway Information Group LLC. All rights reserved."
        for path in PUBLIC_FILES:
            with self.subTest(path=path.relative_to(ROOT)):
                if path.name == "data-contract-monitor-architecture.svg":
                    self.assertIn(notice, (PORTFOLIO / "data-contract-monitor.md").read_text(encoding="utf-8"))
                elif path.name in ("backlog-scenarios.svg", "recovery-decisions.md", "recovery-examples.json"):
                    self.assertIn(notice.replace("2026", "2027"), path.read_text(encoding="utf-8"))
                elif path.name in ("media-link-collector-sample.csv", "media-link-collector-sample.txt"):
                    case = (PORTFOLIO / "media-link-collector.md").read_text(encoding="utf-8")
                    self.assertIn(notice, case)
                    self.assertIn("evidence/" + path.name, case)
                else:
                    self.assertIn(notice, path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
