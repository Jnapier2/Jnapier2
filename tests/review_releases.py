"""Compare the catalog with the exact public GitHub release files, without executing downloads.

The normal suite is offline. Invoke this file explicitly for a read-only GitHub check.
Copyright © 2026 Gateway Information Group LLC. All rights reserved.
"""
from __future__ import annotations

import base64
from dataclasses import dataclass
import http.client
import json
import math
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


def finite_number(value):
    number = float(value)
    if not math.isfinite(number):
        invalid_number(value)
    return number


def decode(text):
    return json.loads(text, object_pairs_hook=unique_fields, parse_constant=invalid_number,
                      parse_float=finite_number)


@dataclass(frozen=True)
class Asset:
    identity: int
    size: int
    digest: str
    prerelease: bool


def reviewed_asset(demo, slot):
    identity = demo[slot + "_asset_id"]
    size = demo[slot + "_bytes"]
    integrity = demo[slot + "_integrity"]
    prerelease = demo["prerelease"]
    if (type(identity) is not int or identity <= 0 or type(size) is not int or size <= 0
            or type(prerelease) is not bool or not isinstance(integrity, str)
            or not re.fullmatch(r"sha256-[A-Za-z0-9+/]{43}=", integrity)):
        raise ValueError("Invalid public file identity or integrity record.")
    # Catalog uses SHA-256 integrity notation. GitHub returns the same digest in hex.
    digest = base64.b64decode(integrity[7:], validate=True)
    if base64.b64encode(digest).decode("ascii") != integrity[7:]:
        raise ValueError("Noncanonical public digest.")
    return Asset(identity, size, "sha256:" + digest.hex(), prerelease)


# Explicit portfolio coverage. A deleted edition must fail before the first network request.
# A role belongs to a project, even when another record uses the same release tag.
REQUIRED_EDITIONS = {
    ("data-contract-monitor", "featured_reviewer_edition"),
    ("data-contract-monitor", "reviewer_demo"),
    ("policy-procedure-navigator", "featured_reviewer_edition"),
    ("policy-procedure-navigator", "reviewer_demo"),
    ("operations-intelligence-platform", "reviewer_demo"),
    ("gateway-env-updater", "public_companion_demo"),
}


def demos(catalog):
    seen = set()
    for project in catalog["projects"]:
        for kind in ("reviewer_demo", "featured_reviewer_edition", "public_companion_demo"):
            if kind not in project:
                continue
            demo = project[kind]
            if kind == "public_companion_demo" and demo["type"] == "interactive-excel-workbook":
                continue
            role = (project["id"], kind)
            if role not in REQUIRED_EDITIONS or role in seen:
                raise ValueError("Unexpected or duplicate release edition.")
            seen.add(role)
            if kind != "public_companion_demo":
                tag = ("v" + demo["version"] + "-reviewer-demo" if kind == "reviewer_demo"
                       else "public-edition-v" + demo["version"])
                repository = "https://github.com/Jnapier2/" + project["id"]
                if (project["repository_url"] != repository
                        or demo["release_url"] != repository + "/releases/tag/" + tag
                        or demo["fixture_is_synthetic"] is not True):
                    raise ValueError("Project, edition and release tag disagree.")
            if kind == "featured_reviewer_edition":
                captured = project.get("reviewer_demo", {})
                if (demo["type"] != "runnable offline public edition"
                        or demo["prerelease"] is not False
                        or demo["version"] != captured.get("version")):
                    raise ValueError("Check the public edition version, release status and recorded evidence.")
            yield demo
    if seen != REQUIRED_EDITIONS:
        raise ValueError("A reviewed edition is missing from the catalog.")
    yield from catalog["supporting_demos"]


def windows_demos(catalog):
    extras = catalog["supporting_demos"]
    if [item["id"] for item in extras] != ["evidence-reconciliation"]:
        raise ValueError("Check the standalone replay identity.")
    settings = next((item.get("public_companion_demo") for item in catalog["projects"]
                     if item["id"] == "gateway-env-updater"), None)
    if not settings or settings.get("release_url") != extras[0]["release_url"]:
        raise ValueError("Both Windows demos must be present on the reviewed release.")
    items = {"configuration-change-preview": settings, "evidence-reconciliation": extras[0]}
    for slug, demo in items.items():
        tag_url = demo["release_url"]
        readme = tag_url.replace("/releases/tag/", "/blob/") + f"/demos/{slug}/README.md"
        if (not tag_url.startswith("https://github.com/Jnapier2/automation-reliability-case-studies/releases/tag/")
                or demo["type"] != "offline-windows-demo" or demo["url"] != readme
                or not demo["download_url"].endswith(f"/{slug}-windows.zip")):
            raise ValueError("Windows instructions and release file must share a tag and demo name.")
    return items


def public_releases(catalog):
    windows_demos(catalog)
    releases = {}
    identities = set()
    for demo in demos(catalog):
        match = TAG_URL.fullmatch(demo["release_url"])
        if not match or match[2] in (".", ".."):
            raise ValueError("Invalid public release location.")
        repo, tag = match.groups()
        prefix = f"https://github.com/Jnapier2/{repo}/releases/download/{tag}/"
        url = demo["download_url"]
        if (not url.startswith(prefix) or not re.fullmatch(r"[a-zA-Z0-9_.-]+\.zip", url[len(prefix):])
                or demo["sha256_url"] != url + ".sha256"):
            raise ValueError("Mismatched release, download or checksum.")
        expected = releases.setdefault((repo, tag), {})
        for slot, address in (("archive", url), ("checksum", url + ".sha256")):
            asset = reviewed_asset(demo, slot)
            if asset.identity in identities or address in expected:
                raise ValueError("Duplicate public asset identity.")
            identities.add(asset.identity)
            expected[address] = asset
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
        pin = expected[address]
        if (address in seen or release.get("prerelease") is not pin.prerelease
                or type(asset.get("id")) is not int or asset["id"] != pin.identity
                or type(asset.get("size")) is not int or asset["size"] != pin.size
                or asset.get("digest") != pin.digest or asset.get("state") != "uploaded"
                or asset.get("name") != address.rsplit("/", 1)[1]):
            raise ValueError("Reviewed file or release status changed.")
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
    except (ValueError, OverflowError, RecursionError, KeyError, TypeError, AttributeError, OSError, http.client.HTTPException):
        sys.exit("Release review incomplete. Check public availability, quota and catalog asset identities. "
                 "No retry or update was attempted.")
    print(f"Verified metadata for {count} files across {len(releases)} public GitHub releases.")
