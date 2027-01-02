from __future__ import annotations

import json
from pathlib import Path
import unittest
from unittest.mock import patch

try:
    from tests import test_professional_portfolio as portfolio
except ImportError:
    import test_professional_portfolio as portfolio


class ShowcaseAuditRegressionTests(unittest.TestCase):
    """Inject representative public-content mistakes in memory."""

    def check_rejection(self, check, transform, expected, *, keep_private=()):
        read_text = Path.read_text

        def substitute(path, *args, **kwargs):
            return transform(path, read_text(path, *args, **kwargs))

        outcome = unittest.TestResult()
        with patch.object(Path, "read_text", substitute):
            portfolio.ProfessionalPortfolioTests(check).run(outcome)

        self.assertFalse(outcome.errors, "The guard must report a validation failure.")
        messages = [message for _, message in outcome.failures]
        self.assertTrue(any(expected in message for message in messages),
                        "Expected the guard to reject the synthetic mistake.")
        self.assertFalse(any(value in message for value in keep_private for message in messages),
                         "A guard emitted the injected test value.")

    def test_unreachable_evidence_and_missing_raw_download_are_rejected(self):
        index = portfolio.PORTFOLIO / "README.md"
        # A second route through the checklist keeps the catalog reachable if the index link breaks.
        checklist = portfolio.ROOT / "PROJECT_FRAMEWORK_CHECKLIST.md"
        routes = {index: "(SHOWCASE_METADATA.json)", checklist: "(professional-portfolio/SHOWCASE_METADATA.json)"}
        for remaining, target in routes.items():
            other = next(path for path in routes if path != remaining)
            original = Path.read_text

            def omit_one(path, *args, **kwargs):
                text = original(path, *args, **kwargs)
                return text.replace(routes[other], "(README.md)") if path == other else text

            with self.subTest(route=remaining.name), patch.object(Path, "read_text", omit_one):
                self.assertIn(target, remaining.read_text(encoding="utf-8"))
                portfolio.ProfessionalPortfolioTests().test_profile_reaches_case_pages_and_downloads()

        self.check_rejection(
            "test_profile_reaches_case_pages_and_downloads",
            lambda path, text: text.replace(routes[path], "(README.md)") if path in routes else text,
            "cannot be reached from the profile",
        )
        self.check_rejection(
            "test_profile_reaches_case_pages_and_downloads",
            lambda path, text: text + "\n[Demo](https://raw.githubusercontent.com/Jnapier2/Jnapier2/main/missing.zip)"
            if path == index else text,
            "Raw download is missing",
        )

    def test_examples_and_images_cannot_supply_the_only_route(self):
        index = portfolio.PORTFOLIO / "README.md"
        checklist = portfolio.ROOT / "PROJECT_FRAMEWORK_CHECKLIST.md"
        route = "[project catalog (JSON)](SHOWCASE_METADATA.json)"
        self.assertIn(route, index.read_text(encoding="utf-8"))
        for hidden in (f"<!--\n{route}\n-->", f"\n~~~md\n{route}\n~~~\n", f"`{route}`", "!" + route):
            def hide(path, text):
                if path == index:
                    return text.replace(route, hidden)
                if path == checklist:
                    return text.replace("(professional-portfolio/SHOWCASE_METADATA.json)", "(README.md)")
                return text

            with self.subTest(example=hidden):
                self.check_rejection("test_profile_reaches_case_pages_and_downloads", hide,
                                     "cannot be reached from the profile")

    def test_invoice_scenarios_cannot_exchange_their_costs(self):
        page = portfolio.PORTFOLIO / "media-production-governance.md"

        def exchange(path, text):
            if path != page:
                return text
            return text.replace("$22,400", "temporary").replace("$20,600", "$22,400").replace("temporary", "$20,600")

        self.check_rejection("test_media_budget_example_reconciles_to_workbook", exchange,
                             "Check each invoice scenario against its workbook balances.")

    def test_privacy_scan_covers_game_pages_and_redacts_matches(self):
        hidden = "/".join(["C:", "Users", "NonexistentFixtureAccount", "settings.json"])
        game = portfolio.ROOT / "games" / "scam-the-scammer.md"
        self.check_rejection(
            "test_public_files_contain_no_sensitive_residue",
            lambda path, text: text + "\n" + hidden if path == game else text,
            "Sensitive pattern detected",
            keep_private=(hidden,),
        )

    def test_privacy_scan_includes_test_sources_and_redacts_matches(self):
        fixture = portfolio.ROOT / "tests" / "test_account_analytics.cjs"
        hidden = "github_pat_" + "SYNTHETIC" * 4
        self.check_rejection(
            "test_public_files_contain_no_sensitive_residue",
            lambda path, text: text + hidden if path == fixture else text,
            "Sensitive pattern detected",
            keep_private=(hidden,),
        )

    def test_privacy_scan_includes_extensionless_and_unfamiliar_text_files(self):
        names = b"\0".join([b"README.md", b"sample.config.local", b"reference", b"tests/data.tsv", b""])
        with patch.object(portfolio.subprocess, "check_output", return_value=names):
            paths = portfolio.public_text_paths(portfolio.ROOT)
        self.assertEqual({path.relative_to(portfolio.ROOT).as_posix() for path in paths},
                         {"README.md", "sample.config.local", "reference", "tests/data.tsv"})

    def test_unsafe_url_is_rejected_without_echoing_it(self):
        profile = portfolio.ROOT / "README.md"
        private = "https://test:userinfo-fixture@example.invalid/"
        self.check_rejection(
            "test_local_markdown_links_resolve_inside_repository",
            lambda path, text: text + f"\n[fixture]({private})\n" if path == profile else text,
            "Unsupported or credential-bearing public link",
            keep_private=(private,),
        )

    def test_catalog_cannot_drop_a_documentation_only_case(self):
        metadata = portfolio.PORTFOLIO / "SHOWCASE_METADATA.json"

        def remove_case(path, text):
            if path != metadata:
                return text
            data = json.loads(text)
            data["held_programs"] = [item for item in data["held_programs"]
                                      if item["id"] != "media-metadata-preservation"]
            return json.dumps(data)

        self.check_rejection("test_catalog_covers_the_program_table_and_case_files",
                             remove_case, "Program table and metadata disagree.")

    def test_repeat_run_cannot_claim_an_unreported_write(self):
        fixture = portfolio.PORTFOLIO / "evidence" / "configuration-update-fixture.json"
        self.check_rejection(
            "test_configuration_capture_retains_values_and_repeat_run_is_idle",
            lambda path, text: text.replace('"files_changed": 0', '"files_changed": 1') if path == fixture else text,
            "Repeat run must leave files unchanged.",
        )

    def test_wrong_planning_interval_is_rejected(self):
        page = portfolio.PORTFOLIO / "operations-intelligence-automation-platform.md"
        self.check_rejection(
            "test_backlog_table_preserves_the_saved_planning_intervals",
            lambda path, text: text.replace("0.0 to 62.9", "0.0 to 26.9") if path == page else text,
            "Backlog table differs from the saved planning intervals.",
        )

    def test_duplicate_project_ids_are_rejected(self):
        path = portfolio.PORTFOLIO / "SHOWCASE_METADATA.json"

        def duplicate(file, text):
            if file != path:
                return text
            data = json.loads(text)
            first, second, *_ = data["projects"]
            second["id"] = first["id"]
            return json.dumps(data)

        self.check_rejection("test_metadata_matches_public_claims", duplicate,
                             "Project IDs must be unique")

    def test_consistent_links_to_wrong_file_type_are_rejected(self):
        metadata = portfolio.PORTFOLIO / "SHOWCASE_METADATA.json"
        projects = json.loads(metadata.read_text(encoding="utf-8"))["projects"]
        contract = next(project for project in projects if project["id"] == "data-contract-monitor")
        correct = contract["featured_reviewer_edition"]["download_url"]
        incorrect = correct.rsplit("/", 1)[0] + "/synthetic-mismatch.txt"
        self.check_rejection(
            "test_metadata_matches_public_claims",
            lambda _path, text: text.replace(correct, incorrect),
            "Featured edition download does not identify the expected ZIP",
        )


if __name__ == "__main__":
    unittest.main()
