"""Exercise download checks on synthetic archives without opening a network connection."""
from __future__ import annotations

import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

try:
    from tests import review_download as review
except ImportError:
    import review_download as review


def pin(content):
    return review.releases.Asset(123, len(content), "sha256:" + hashlib.sha256(content).hexdigest(), False)


class DownloadTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "example.zip"
        self.sidecar = self.path.with_name("example.zip.sha256")

    def fixture(self, members=("notes.txt",), filename="example.zip"):
        data = io.BytesIO()
        with zipfile.ZipFile(data, "w") as archive:
            for name in members:
                archive.writestr(name, "synthetic")
        blob = data.getvalue()
        # Windows normalizes backslashes while writing ZIPs. Set both stored
        # names after serialization so every host receives the same fixture.
        if members == ("folder\\item",):
            blob = blob.replace(b"folder/item", b"folder\\item")
            self.assertEqual(blob.count(b"folder\\item"), 2)
        self.path.write_bytes(blob)
        text = (hashlib.sha256(blob).hexdigest() + "  " + filename + "\n").encode()
        self.sidecar.write_bytes(text)
        return "sample", "v1", pin(blob), pin(text)

    def test_network_and_parent_paths_fail_before_filesystem_lookup(self):
        with patch.object(Path, "lstat", side_effect=AssertionError("unexpected lookup")):
            for path in (Path("//server/share/sample.zip"), Path("../sample.zip")):
                with self.assertRaises(ValueError):
                    review.local_path(path)

    def test_offline_and_redirected_attributes_are_refused(self):
        from types import SimpleNamespace
        for flags in (0x400, 0x1000, 0x40000, 0x400000):
            self.assertTrue(review.redirected(SimpleNamespace(st_file_attributes=flags)))
        with patch.object(review, "redirected", return_value=True):
            with self.assertRaises(ValueError):
                review.local_path(self.path)

    def test_matching_archive_is_not_extracted(self):
        self.assertEqual(review.verify_pair(self.path, self.fixture()), ("sample", "v1", 1))
        self.assertEqual(set(self.path.parent.iterdir()), {self.path, self.sidecar})

    def test_same_size_replacements_fail(self):
        for file in (self.path, self.sidecar):
            pair = self.fixture()
            content = file.read_bytes()
            file.write_bytes(bytes([content[0] ^ 1]) + content[1:])
            with self.assertRaises(ValueError):
                review.verify_pair(self.path, pair)

    def test_wrong_checksum_filename_fails_even_if_both_files_match_pins(self):
        with self.assertRaises(ValueError):
            review.verify_pair(self.path, self.fixture(filename="other.zip"))

    def test_ambiguous_or_nonportable_layouts_fail(self):
        for names in (("../outside",), ("a/x", "A/X"), ("file", "file/x"), ("CON.txt",),
                      ("data:more",), ("notes. ",), ("folder\\item",), ("a//b",)):
            with self.subTest(names=names), self.assertRaises(ValueError):
                review.verify_pair(self.path, self.fixture(names))

    def test_checklist_and_guide_use_the_reviewed_download_check(self):
        lib = review.releases
        metadata = lib.decode((lib.ROOT / "PROJECT_FRAMEWORK_METADATA.json").read_text(encoding="utf-8"))
        method = metadata["verification"]["download_check"]
        self.assertEqual(lib.ROOT / method["path"], Path(review.__file__).resolve())
        for field in ("network", "extracts_files", "runs_demo"):
            self.assertIs(method[field], False)
        data = lib.decode(lib.CATALOG.read_text(encoding="utf-8"))
        project = next(p for p in data["projects"] if p["id"] == "data-contract-monitor")
        filename = project["featured_reviewer_edition"]["download_url"].split("/")[-1]
        guide = (lib.CATALOG.parent / "reviewer-guide.md").read_text(encoding="utf-8")
        command = f'python -B {method["path"]} "$HOME/Downloads/{filename}"'
        self.assertIn(command, guide.split("## Verify a download", 1)[1])
        checklist = (lib.ROOT / "PROJECT_FRAMEWORK_CHECKLIST.md").read_text(encoding="utf-8")
        self.assertIn("professional-portfolio/reviewer-guide.md#verify-a-download", checklist)

    def test_each_catalog_download_can_be_identified_by_filename(self):
        lib = review.releases
        data = lib.decode(lib.CATALOG.read_text(encoding="utf-8"))
        for key, assets in lib.public_releases(data).items():
            for url in assets:
                if url.endswith(".zip"):
                    self.assertEqual(review.select_pair(data, url.split("/")[-1])[:2], key)
        with self.assertRaises(ValueError):
            review.select_pair(data, "unlisted.zip")
