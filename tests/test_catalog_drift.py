"""Simulate metadata drift and GitHub release changes without network requests."""
from __future__ import annotations

import unittest

try:
    from tests import review_releases as release
    from tests.test_catalog_integration import SAFETY_FIELDS, check_recovery, check_routes, read, validate_catalog
except ImportError:
    import review_releases as release
    from test_catalog_integration import SAFETY_FIELDS, check_recovery, check_routes, read, validate_catalog


class CatalogDriftTests(unittest.TestCase):
    def setUp(self):
        self.catalog = {
            "published_date": "2026-10-01", "previous_review_date": "2026-10-02", "reviewed_date": "2026-10-03",
            "sanitization": dict.fromkeys(SAFETY_FIELDS, False),
            "projects": [],
            "interactive_examples": [{"id": "first", "case_study_path": "one.md", "display_name": "One"}],
            "held_programs": [{"id": "second", "case_study_path": "two.md", "display_name": "Two"}],
        }
        self.targets = {("sample", "v1"): {"fixtures/sample.zip": 100, "fixtures/sample.zip.sha256": 101},
                        ("second", "v2"): {"fixtures/other.zip": 102, "fixtures/other.zip.sha256": 103}}

    def test_ambiguous_values_are_rejected_without_echoing_input(self):
        for raw in ('{"claim":{"n":2,"n":1}}', '{"claim":NaN}', '{"claim":Infinity}'):
            with self.assertRaises(ValueError) as caught:
                release.decode(raw)
            self.assertNotIn("claim", str(caught.exception))

    def test_reversed_dates_and_bad_privacy_flags_fail(self):
        data = self.catalog
        previous = data["previous_review_date"]
        data["previous_review_date"] = "2099-01-01"
        with self.assertRaisesRegex(ValueError, "sequence"):
            validate_catalog(data)
        data["previous_review_date"] = previous
        for flag in (True, 0, None):
            data["sanitization"]["credentials"] = flag
            with self.assertRaisesRegex(ValueError, "boundary"):
                validate_catalog(data)

    def test_held_and_interactive_ids_cannot_collide(self):
        self.catalog["interactive_examples"][0]["id"] = self.catalog["held_programs"][0]["id"]
        with self.assertRaisesRegex(ValueError, "identity"):
            validate_catalog(self.catalog)

    def test_wrong_recovery_result_is_rejected(self):
        record = release.decode(read(release.CATALOG.parent / "evidence/configuration-recovery-example.json"))
        record["observations"][2]["observed_result"] = "Rollback was accepted."
        with self.assertRaisesRegex(ValueError, "decisions"):
            check_recovery(record)

    def test_deep_link_survives_but_wrong_page_or_missing_return_fails(self):
        item = {"display_name": "Example", "case_study_path": "example.md",
                "demonstration_url": "https://example.org/"}
        case = "# Example\n[Return](README.md)\n[Demo](https://example.org/)"
        profile = {"example.md#details"}
        index = {item["demonstration_url"]}
        check_routes(item, case, profile, index)
        for bad in (case.replace("README.md", "elsewhere.md"), case.replace("# Example", "# Other"),
                    case.replace("example.org", "other.example.org")):
            with self.assertRaises(ValueError):
                check_routes(item, bad, profile, index)

    def test_release_inspection_ignores_old_assets_but_detects_replacement(self):
        targets = self.targets
        (_, tag), expected = next(iter(targets.items()))
        files = [{"browser_download_url": url, "id": i, "name": url.rsplit("/", 1)[1],
                  "state": "uploaded", "size": 12, "digest": "sha256:" + "0" * 64}
                 for url, i in expected.items()]
        example = {"draft": False, "tag_name": tag, "assets": files + [{"browser_download_url": "old.zip"}]}
        release.compare_release(tag, expected, example)
        for changes in ({"assets": files[:-1]}, {"assets": files + files}, {"draft": True},
                        {"tag_name": "other"}, {"assets": [dict(files[0], id=1), *files[1:]]},
                        {"assets": [dict(files[0], size=0), *files[1:]]}):
            with self.assertRaises(ValueError):
                release.compare_release(tag, expected, {**example, **changes})

    def test_denial_stops_subsequent_reads(self):
        attempts = []

        def denied(*args):
            attempts.append(args)
            raise ValueError("GitHub unavailable")

        with self.assertRaisesRegex(ValueError, "unavailable"):
            release.check(self.targets, denied, self.fail)
        self.assertEqual(len(attempts), 1)


if __name__ == "__main__":
    unittest.main()
