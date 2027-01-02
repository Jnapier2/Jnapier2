"""Simulate metadata drift and GitHub release changes without network requests."""
from __future__ import annotations

import unittest

try:
    from tests import review_releases as release
    from tests.test_catalog_integration import (
        SAFETY_FIELDS, check_actions, check_examples, check_recovery, check_routes,
        check_windows, read, validate_catalog,
    )
except ImportError:
    import review_releases as release
    from test_catalog_integration import (
        SAFETY_FIELDS, check_actions, check_examples, check_recovery, check_routes,
        check_windows, read, validate_catalog,
    )


class CatalogDriftTests(unittest.TestCase):
    def setUp(self):
        self.catalog = {
            "published_date": "2026-10-01", "previous_review_date": "2026-10-02", "reviewed_date": "2026-10-03",
            "sanitization": dict.fromkeys(SAFETY_FIELDS, False),
            "projects": [],
            "interactive_examples": [{"id": "first", "case_study_path": "one.md", "display_name": "One"}],
            "held_programs": [{"id": "second", "case_study_path": "two.md", "display_name": "Two"}],
        }
        self.targets = {}
        for i, name in enumerate(("sample", "second")):
            self.targets[name, f"v{i + 1}"] = {
                f"fixtures/{name}.zip{suffix}": release.Asset(
                    100 + 2 * i + j, 12 + j, "sha256:" + str(j + 1) * 64, False)
                for j, suffix in enumerate(("", ".sha256"))
            }

    def test_ambiguous_values_are_rejected_without_echoing_input(self):
        for raw in ('{"claim":{"n":2,"n":1}}', '{"claim":NaN}', '{"claim":Infinity}', '{"claim":1e999}'):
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
        files = [{"browser_download_url": url, "id": pin.identity, "name": url.rsplit("/", 1)[1],
                  "state": "uploaded", "size": pin.size, "digest": pin.digest}
                 for url, pin in expected.items()]
        example = {"draft": False, "prerelease": False, "tag_name": tag,
                   "assets": files + [{"browser_download_url": "old.zip"}]}
        release.compare_release(tag, expected, example)
        for changes in ({"assets": files[:-1]}, {"assets": files + files}, {"draft": True},
                        {"tag_name": "other"}, {"assets": [dict(files[0], id=1), *files[1:]]},
                        {"prerelease": True}, {"assets": [dict(files[0], size=0), *files[1:]]},
                        {"assets": [dict(files[0], size=13), files[1]]},
                        {"assets": [dict(files[0], size=12.0), files[1]]},
                        {"assets": [dict(files[0], digest=files[0]["digest"][:-1] + "a"), files[1]]},
                        {"assets": [files[0], dict(files[1], digest=files[0]["digest"])]}):
            with self.assertRaises(ValueError):
                release.compare_release(tag, expected, {**example, **changes})

    def test_wrong_section_or_edition_breaks_sample_links(self):
        data = release.decode(read(release.CATALOG))
        page = read(release.CATALOG.parent / "evidence/reviewer-output-examples.md")
        editions = [p["featured_reviewer_edition"] for p in data["projects"] if "featured_reviewer_edition" in p]
        first, second = [item["example_path"].split("/")[-1] for item in editions]
        swapped = page.replace(first, "swap.json").replace(second, first).replace("swap.json", second)
        for broken in (swapped, page.replace(f'**{editions[0]["version"]}**', "**unknown**", 1)):
            with self.assertRaisesRegex(ValueError, "sample|Sample"):
                check_examples(data, broken)

    def test_both_windows_files_are_required_and_paired_with_instructions(self):
        data = release.decode(read(release.CATALOG))
        page = read(release.CATALOG.parent / "reviewer-guide.md")
        replay = data["supporting_demos"][0]
        preview = next(p["public_companion_demo"] for p in data["projects"] if p["id"] == "gateway-env-updater")
        for key in ("url", "download_url"):
            a, b = replay[key], preview[key]
            swapped = page.replace(a, "temporary").replace(b, a).replace("temporary", b)
            with self.assertRaises(ValueError):
                check_windows(data, swapped)
        with self.assertRaises(ValueError):
            check_windows(data, page.replace("Flag the conflict for review | 12", "Flag the conflict for review | 15"))
        with self.assertRaises(ValueError):
            release.public_releases({**data, "supporting_demos": []})
        replay["url"] = replay["url"].replace("/blob/", "/blob/other/")
        with self.assertRaises(ValueError):
            release.public_releases(data)

    def test_each_required_download_is_present_before_network_access(self):
        for project, kind in sorted(release.REQUIRED_EDITIONS):
            with self.subTest(project=project, kind=kind):
                data = release.decode(read(release.CATALOG))
                item = next(p for p in data["projects"] if p["id"] == project)
                del item[kind]
                with self.assertRaises(ValueError):
                    release.public_releases(data)

    def test_edition_cannot_move_to_another_project_even_with_the_same_version(self):
        data = release.decode(read(release.CATALOG))
        projects = {p["id"]: p for p in data["projects"]}
        first, second = projects["data-contract-monitor"], projects["policy-procedure-navigator"]
        first["reviewer_demo"], second["reviewer_demo"] = second["reviewer_demo"], first["reviewer_demo"]
        with self.assertRaisesRegex(ValueError, "edition and release tag"):
            release.public_releases(data)

    def test_saved_reports_cannot_replace_the_public_edition_at_the_same_version(self):
        data = release.decode(read(release.CATALOG))
        project = next(p for p in data["projects"] if p["id"] == "data-contract-monitor")
        edition = project["featured_reviewer_edition"]
        for broken in (project["reviewer_demo"], dict(edition, prerelease=True),
                       dict(edition, type=project["reviewer_demo"]["type"])):
            project["featured_reviewer_edition"] = broken
            with self.assertRaises(ValueError):
                release.public_releases(data)

    def test_duplicate_editions_and_mislabeled_fixtures_are_rejected(self):
        data = release.decode(read(release.CATALOG))
        item = next(p for p in data["projects"] if p["id"] == "operations-intelligence-platform")
        with self.assertRaisesRegex(ValueError, "duplicate release edition"):
            release.public_releases({**data, "projects": data["projects"] + [item]})
        item["reviewer_demo"]["fixture_is_synthetic"] = False
        with self.assertRaises(ValueError):
            release.public_releases(data)

    def test_invalid_integrity_records_fail_before_requests(self):
        data = release.decode(read(release.CATALOG))
        replay = data["supporting_demos"][0]
        for bad in ({"archive_asset_id": True}, {"checksum_bytes": -1}, {"prerelease": 0},
                    {"archive_integrity": "sha256-abc"}, {"checksum_integrity": "sha256-" + "Z" * 43 + "="}):
            with self.assertRaises(ValueError):
                release.public_releases({**data, "supporting_demos": [{**replay, **bad}]})

    def test_workflow_detects_named_unpinned_steps_and_wrong_branch(self):
        workflow = read(release.ROOT / ".github/workflows/framework.yml")
        for changed in (
            workflow.replace("  workflow_dispatch:\n", ""),
            workflow.replace(', "3.14"', ""),
            workflow.replace("refs/heads/main", "refs/heads/other"),
            workflow.replace("== '3.14'", "== '3.11'"),
            workflow.replace("    steps:", "    permissions: write-all\n    steps:", 1),
            workflow.replace("    steps:", "    steps:\n      - name: Other\n        uses: actions/checkout@main", 1),
        ):
            with self.assertRaises(ValueError):
                check_actions(changed)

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
