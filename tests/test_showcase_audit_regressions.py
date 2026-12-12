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

    def test_privacy_scan_covers_game_pages_and_redacts_matches(self):
        hidden = "C:/Users/" + "NonexistentFixtureAccount/settings.json"
        game = portfolio.ROOT / "games" / "scam-the-scammer.md"
        self.check_rejection(
            "test_public_files_contain_no_sensitive_residue",
            lambda path, text: text + "\n" + hidden if path == game else text,
            "Sensitive pattern detected",
            keep_private=(hidden,),
        )

    def test_unsafe_url_is_rejected_without_echoing_it(self):
        profile = portfolio.ROOT / "README.md"
        private = "https://test:userinfo-fixture@example.invalid/"
        self.check_rejection(
            "test_local_markdown_links_resolve_inside_repository",
            lambda path, text: text + f"\n[fixture]({private})\n" if path == profile else text,
            "Unsupported or credential-bearing public link",
            keep_private=(private,),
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
