from __future__ import annotations

import json
import os
import re
import stat
import subprocess
import unittest
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

try:
    from tests.public_sanitization_patterns import SENSITIVE_PATTERNS
except ModuleNotFoundError:
    from public_sanitization_patterns import SENSITIVE_PATTERNS


ROOT = Path(__file__).resolve().parents[1]
PORTFOLIO = ROOT / "professional-portfolio"
PROGRAM_PAGES = (
    PORTFOLIO / "configuration-change-review.md",
    PORTFOLIO / "media-link-collector.md",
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
)
TEXT_SUFFIXES = {
    ".bat", ".cmd", ".css", ".csv", ".html", ".ini", ".ipynb", ".js", ".json",
    ".md", ".mjs", ".ps1", ".py", ".sh", ".svg", ".toml", ".txt", ".xml", ".yaml", ".yml",
}
REVIEWER_PACKAGE_NAMES = {
    "data-contract-monitor": "Data-Contract-Monitor",
    "policy-procedure-navigator": "Policy-Navigator",
}
MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
HEADING = re.compile(r"^ {0,3}#{1,6}[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


def heading_fragments(markdown: str) -> set[str]:
    """Collect section IDs for the ATX headings used by this portfolio."""
    anchors = set()
    fence = ""
    for line in markdown.splitlines():
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
            continue
        if marker:
            fence = marker[1]
            continue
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
    # The tests intentionally contain credential-shaped synthetic fixtures.
    paths = {
        root / name for name in names
        if name and PurePosixPath(name).parts[0] != "tests"
        and (PurePosixPath(name).suffix.lower() in TEXT_SUFFIXES
             or PurePosixPath(name).name in {"LICENSE", "NOTICE", ".env", ".gitignore"})
    }
    return sorted(paths)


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

    def test_metadata_matches_public_claims(self) -> None:
        metadata = json.loads(
            (PORTFOLIO / "SHOWCASE_METADATA.json").read_text(encoding="utf-8")
        )
        self.assertEqual(metadata["schema_version"], "1.7")
        self.assertEqual(metadata["classification"], "public")
        self.assertEqual(len(metadata["projects"]), 10)
        self.assertEqual(len(metadata["held_programs"]), 2)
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
                case_links = MARKDOWN_LINK.findall(case.read_text(encoding="utf-8"))
                for target in metadata_evidence_paths(item):
                    self.assert_portfolio_file(target, "professional-portfolio/evidence", {".csv", ".json", ".txt"})
                    relative = os.path.relpath(ROOT / target, case.parent)
                    self.assertTrue(Path(relative).as_posix() in case_links,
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
                archived_links = MARKDOWN_LINK.findall(case_path.read_text(encoding="utf-8"))
                self.assertIn(demo["download_url"], archived_links)
                self.assertIn(demo["release_url"], archived_links)
                featured = demo
                if project_id in REVIEWER_PACKAGE_NAMES:
                    featured = project["featured_reviewer_edition"]
                    version = featured["version"]
                    self.assertRegex(version, r"^[1-9]\d*\.\d+\.\d+$")
                    self.assertEqual(featured["type"], "runnable offline reviewer edition")
                    self.assertIs(featured["fixture_is_synthetic"], True)
                    release_base = f'{project["repository_url"]}/releases'
                    tag = f"reviewer-edition-v{version}"
                    archive = f"{REVIEWER_PACKAGE_NAMES[project_id]}-Interactive-Reviewer-Edition-{version}.zip"
                    self.assertTrue(featured["release_url"] == f"{release_base}/tag/{tag}",
                                    "Featured edition release URL differs from the expected tag.")
                    self.assertTrue(featured["download_url"] == f"{release_base}/download/{tag}/{archive}",
                                    "Featured edition download does not identify the expected ZIP.")
                    self.assertTrue(featured["sha256_url"] == featured["download_url"] + ".sha256",
                                    "Featured edition checksum must belong to the same ZIP.")
                for page in (ROOT / "README.md", PORTFOLIO / "README.md", PORTFOLIO / "reviewer-guide.md", case_path):
                    with self.subTest(page=page.relative_to(ROOT)):
                        lines = page.read_text(encoding="utf-8").splitlines()
                        linked_rows = [MARKDOWN_LINK.findall(line) for line in lines]
                        if page == case_path:
                            linked_rows = [links for links in linked_rows if featured["download_url"] in links]
                        else:
                            case_link = case_path.relative_to(page.parent).as_posix()
                            linked_rows = [links for links in linked_rows if case_link in links]
                        self.assertTrue(linked_rows, "Expected a download beside the case study.")
                        for links in linked_rows:
                            downloads = {
                                link for link in links
                                if "/releases/download/" in link and ("-reviewer-demo/" in link or "/reviewer-edition-v" in link)
                            }
                            self.assertTrue(downloads == {featured["download_url"]},
                                            "Reviewer page must link to its project's featured download.")
                            if page.name == "reviewer-guide.md" or page == case_path:
                                self.assertTrue(featured["release_url"] in links,
                                                "Reviewer page must link to the matching release notes.")

        held = metadata["held_programs"][0]
        self.assertEqual(held["id"], "pc-reliability-incident-intelligence-suite")
        self.assertEqual(held["version"], "0.3.1")
        self.assertEqual(held["automated_tests_passed"], 104)
        self.assertTrue((ROOT / held["case_study_path"]).is_file())

        self.assertNotIn("collection_package", metadata)
        self.assertIn("Historical", metadata["evidence_scope"])
        for item in [*metadata["projects"], *metadata["held_programs"]]:
            expected = "runnable-source" if item.get("repository_url") else "case-study-documentation"
            self.assertEqual(item["public_deliverable_type"], expected)
            if expected == "case-study-documentation":
                self.assertNotIn("build", item)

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
            "Windows-working known-good save state",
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
            "project", "reviewerEdition", "synthetic", "scenario", "referenceTimeUtc",
            "maxAgeHours", "rowsChecked", "outcome", "errors", "warnings", "findings",
        })
        self.assertEqual(report["project"], "Data Contract Monitor")
        self.assertEqual(report["reviewerEdition"], version)
        self.assertIs(report["synthetic"], True)
        self.assertEqual(report["scenario"], "key-errors")
        self.assertEqual(report["outcome"], "failed")
        self.assertEqual(report["rowsChecked"], 3)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        findings = report["findings"]
        self.assertTrue(all(set(value) == {"rule", "severity", "message", "rows"} for value in findings))
        self.assertEqual([(value["rule"], value["severity"], value["rows"]) for value in findings], [
            ("required-order-id", "error", [3]), ("unique-order-id", "error", [1, 2]),
        ])

    def test_policy_output_matches_reviewed_example(self) -> None:
        version, report = self.reviewer_output("policy-procedure-navigator")
        self.assertEqual(set(report), {"project", "edition", "synthetic", "decision"})
        self.assertEqual(report["project"], "Policy Navigator")
        self.assertEqual(report["edition"], version)
        self.assertIs(report["synthetic"], True)
        decision = report["decision"]
        self.assertEqual(set(decision), {"questionId", "question", "role", "status", "answer", "citations"})
        self.assertEqual(decision["questionId"], "evidence-access")
        self.assertEqual(decision["role"], "administrator")
        self.assertEqual(decision["status"], "Answered")
        self.assertEqual(len(decision["citations"]), 1)
        citation = decision["citations"][0]
        self.assertEqual(set(citation), {"id", "title", "version", "section"})
        self.assertEqual(citation["id"], "security-evidence-policy")
        self.assertEqual(citation["title"], "Vendor Evidence Handling")

    def test_saved_outputs_are_reachable_without_a_zip(self) -> None:
        path = "evidence/reviewer-output-examples.md"
        guide = PORTFOLIO / "reviewer-guide.md"
        root_profile = ROOT / "README.md"
        examples = PORTFOLIO / path
        for source, target in ((root_profile, "professional-portfolio/" + path), (guide, path)):
            self.assertTrue(target in MARKDOWN_LINK.findall(source.read_text(encoding="utf-8")))
        metadata = json.loads((PORTFOLIO / "SHOWCASE_METADATA.json").read_text(encoding="utf-8"))
        links = MARKDOWN_LINK.findall(examples.read_text(encoding="utf-8"))
        for project in metadata["projects"]:
            edition = project.get("featured_reviewer_edition")
            if edition and "example_path" in edition:
                self.assertTrue(PurePosixPath(edition["example_path"]).name in links)
                self.assertTrue(edition["release_url"] in links)

    def test_featured_evidence_links_are_pinned_to_revisions(self) -> None:
        evidence = (
            ("README.md", "workflow-case-management-platform", "docs/PORTFOLIO_DEMO_GUIDE.md"),
            ("README.md", "automation-reliability-case-studies", "docs/botops-control-plane-cohesion.md"),
            ("README.md", "windows-health-audit", "examples/synthetic-snapshot.json"),
            ("professional-portfolio/workflow-case-management-platform.md",
             "workflow-case-management-platform", "docs/PORTFOLIO_DEMO_GUIDE.md"),
            ("professional-portfolio/memory-reliability.md",
             "automation-reliability-case-studies", "docs/diagnostic-archive-accountability.md"),
        )
        for page, repository, artifact in evidence:
            with self.subTest(page=page, artifact=artifact):
                links = MARKDOWN_LINK.findall((ROOT / page).read_text(encoding="utf-8"))
                prefix = f"https://github.com/Jnapier2/{repository}/blob/"
                matching = [link for link in links
                            if link.startswith(prefix) and link.endswith("/" + artifact)]
                pattern = re.escape(prefix) + r"[a-f0-9]{40}/" + re.escape(artifact)
                self.assertTrue(matching and all(re.fullmatch(pattern, link) for link in matching),
                                "Expected evidence links pinned to an exact GitHub commit.")

    def test_public_marketing_leads_with_outcomes(self) -> None:
        overview = (PORTFOLIO / "README.md").read_text(encoding="utf-8")
        opening = overview[:800].lower()
        self.assertIn("practical tools", opening)
        self.assertNotIn("chatgpt", opening)
        self.assertNotIn("prompt", opening)
        self.assertNotIn("backend strategy", opening)
        self.assertNotIn("tool orchestration", opening)

    def test_public_files_contain_no_sensitive_residue(self) -> None:
        for path in public_text_paths(ROOT):
            with self.subTest(path=path.relative_to(ROOT)):
                self.assert_unlinked_target(path)
                text = path.read_text(encoding="utf-8", errors="strict")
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
        for path in PUBLIC_FILES[:-1]:
            with self.subTest(path=path.relative_to(ROOT)):
                if path.name in ("media-link-collector-sample.csv", "media-link-collector-sample.txt"):
                    case = (PORTFOLIO / "media-link-collector.md").read_text(encoding="utf-8")
                    self.assertIn(notice, case)
                    self.assertIn("evidence/" + path.name, case)
                else:
                    self.assertIn(notice, path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
