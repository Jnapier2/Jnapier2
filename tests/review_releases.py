"""Compare the catalog with the exact public GitHub release files, without executing downloads.

The normal suite is offline. Invoke this file explicitly for a read-only GitHub check.
Copyright © 2026 Gateway Information Group LLC. All rights reserved.
"""
from __future__ import annotations

import http.client
import json
import re
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "professional-portfolio" / "SHOWCASE_METADATA.json"
TAG_URL = re.compile(r"https://github\.com/Jnapier2/([a-z0-9-]+)/releases/tag/([a-zA-Z0-9._-]+)")
MAX_RELEASES = 12
MAX_BODY = 1_048_576


def unique_fields(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError("Duplicate JSON key.")
        result[name] = value
    return result


def invalid_number(_):
    raise ValueError("Non-finite JSON value.")


def decode(text):
    return json.loads(text, object_pairs_hook=unique_fields, parse_constant=invalid_number)


def public_releases(catalog):
    releases = {}
    identities = set()
    for project in catalog["projects"]:
        for kind in ("reviewer_demo", "featured_reviewer_edition", "public_companion_demo"):
            demo = project.get(kind)
            if not demo or (kind == "public_companion_demo" and demo["type"] == "interactive-excel-workbook"):
                continue
            match = TAG_URL.fullmatch(demo["release_url"])
            if not match or match[2] in (".", ".."):
                raise ValueError("Invalid public release location.")
            repo, tag = match.groups()
            prefix = f"https://github.com/Jnapier2/{repo}/releases/download/{tag}/"
            url = demo["download_url"]
            if (not url.startswith(prefix) or not re.fullmatch(r"[\w.-]+\.zip", url[len(prefix):])
                    or demo["sha256_url"] != url + ".sha256"):
                raise ValueError("Mismatched release, download or checksum.")
            expected = releases.setdefault((repo, tag), {})
            for key, address in (("archive_asset_id", url), ("checksum_asset_id", url + ".sha256")):
                identity = demo[key]
                if type(identity) is not int or identity <= 0 or identity in identities or address in expected:
                    raise ValueError("Missing or duplicate public asset identity.")
                identities.add(identity)
                expected[address] = identity
    if not 0 < len(releases) <= MAX_RELEASES:
        raise ValueError("Check the number of catalog releases before requesting GitHub data.")
    return releases


def compare_release(tag, expected, release):
    if release.get("draft") is not False or release.get("tag_name") != tag:
        raise ValueError("Release is missing, private or mismatched.")
    # Older downloads can legitimately share a release. Select by exact URL and asset ID.
    seen = set()
    for asset in release["assets"]:
        address = asset["browser_download_url"]
        if address not in expected:
            continue
        if (address in seen or asset.get("id") != expected[address] or asset.get("state") != "uploaded"
                or asset.get("name") != address.rsplit("/", 1)[1] or asset.get("size", 0) <= 0
                or not re.fullmatch(r"sha256:[a-f0-9]{64}", asset.get("digest") or "")):
            raise ValueError("Reviewed file was replaced or has incomplete metadata.")
        seen.add(address)
    if seen != expected.keys():
        raise ValueError("Reviewed ZIP or checksum is missing.")


def read_release(repo, tag, remaining):
    conn = http.client.HTTPSConnection("api.github.com", timeout=12)
    try:
        conn.request("GET", f"/repos/Jnapier2/{repo}/releases/tags/{tag}",
                     headers={"User-Agent": "Showcase-catalog-review", "Accept": "application/vnd.github+json"})
        response = conn.getresponse()
        if response.status != 200 or response.getheader("Retry-After") is not None:
            raise ValueError("GitHub unavailable. Stopped without retrying.")
        if int(response.getheader("X-RateLimit-Remaining", "-1")) < remaining:
            raise ValueError("GitHub quota insufficient to finish the review.")
        body = response.read(MAX_BODY + 1)
        if len(body) > MAX_BODY:
            raise ValueError("Unexpected response size.")
        return decode(body.decode("utf-8"))
    finally:
        conn.close()


def check(releases, read, pause):
    for i, ((repo, tag), expected) in enumerate(sorted(releases.items())):
        if i:
            pause(2)
        compare_release(tag, expected, read(repo, tag, len(releases) - i - 1))
    return sum(map(len, releases.values()))


if __name__ == "__main__":
    try:
        catalog = decode(CATALOG.read_text(encoding="utf-8"))
        releases = public_releases(catalog)
        count = check(releases, read_release, time.sleep)
    except (ValueError, KeyError, TypeError, AttributeError, OSError, http.client.HTTPException):
        sys.exit("Release review incomplete. Check public availability, quota and catalog asset identities. "
                 "No retry or update was attempted.")
    print(f"Verified metadata for {count} files across {len(releases)} public GitHub releases.")
