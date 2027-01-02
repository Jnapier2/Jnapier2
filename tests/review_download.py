"""Check one downloaded demonstration against this checkout. No network or extraction.

Copyright © 2027 Gateway Information Group LLC. All rights reserved.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import os
from pathlib import Path
import re
import stat
import unicodedata
import sys
import zipfile

try:
    from . import review_releases as releases
except ImportError:
    import review_releases as releases


def select_pair(catalog, filename):
    matches = []
    for (repo, tag), assets in releases.public_releases(catalog).items():
        for url, archive in assets.items():
            if url.endswith(".zip") and url.rsplit("/", 1)[-1] == filename:
                matches.append((repo, tag, archive, assets[url + ".sha256"]))
    if len(matches) != 1:
        raise ValueError("Use the original ZIP filename for one catalog edition.")
    return matches[0]


def local_path(path):
    # Check local path syntax before asking the filesystem about its contents.
    if (str(path).startswith(("//", "\\\\")) or ".." in path.parts
            or (path.anchor and not path.is_absolute())):
        raise ValueError("Use a local path without parent references.")
    path = path.absolute()
    if os.name == "nt":
        if not re.fullmatch(r"[a-zA-Z]:", path.drive):
            raise ValueError("Choose a local drive.")
        import ctypes
        if ctypes.windll.kernel32.GetDriveTypeW(path.anchor) not in (2, 3, 5, 6):
            raise ValueError("Choose a local drive.")
    for directory in reversed(path.parents):
        info = directory.lstat()
        if not stat.S_ISDIR(info.st_mode) or redirected(info):
            raise ValueError("Use a local folder without redirected components.")
    return path


def redirected(info):
    # Reparse points, offline data and files that would require cloud recall.
    return bool(getattr(info, "st_file_attributes", 0) & (0x400 | 0x1000 | 0x40000 | 0x400000))


def checked_bytes(path, asset, limit):
    path = local_path(path)
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or redirected(info):
        raise ValueError("Choose regular local files.")
    if not 0 < info.st_size == asset.size <= limit:
        raise ValueError("Check the size and edition of both files.")
    with path.open("rb") as stream:
        content = stream.read(asset.size + 1)
    if len(content) != asset.size or "sha256:" + hashlib.sha256(content).hexdigest() != asset.digest:
        raise ValueError("File contents differ from the reviewed edition.")
    return content


def valid_component(part):
    reserved = r"CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[0-9¹²³]"
    return (bool(part) and not part.endswith((" ", "."))
            and not re.fullmatch(reserved, part.split(".")[0].rstrip(), re.IGNORECASE)
            and not any(ord(c) < 32 or c in '<>:"|?*\\' for c in part))


def verify_pair(path, pair):
    repo, tag, archive, checksum = pair
    data = checked_bytes(path, archive, 16 * 1024 * 1024)
    sidecar = checked_bytes(path.with_name(path.name + ".sha256"), checksum, 4096)
    expected = hashlib.sha256(data).hexdigest() + "  " + path.name
    if sidecar.decode("ascii").splitlines() != [expected]:
        raise ValueError("The checksum must name this exact ZIP and digest.")
    # Inspect the same bytes we hashed. No member is written or executed.
    with zipfile.ZipFile(io.BytesIO(data)) as package:
        entries = package.infolist()
        if not 1 <= len(entries) <= 256 or sum(item.file_size for item in entries) > 32 * 1024 * 1024:
            raise ValueError("This package is outside the review limits.")
        seen = set()
        folders = set()
        for entry in entries:
            name = entry.orig_filename
            parts = name.split("/")
            key = unicodedata.normalize("NFC", name).casefold()
            if (name != entry.filename or "\\" in name or ":" in name or entry.flag_bits & 1
                    or stat.S_IFMT(entry.external_attr >> 16) not in (0, stat.S_IFREG)
                    or len(name) > 512 or len(parts) > 32 or not all(map(valid_component, parts))
                    or key in seen):
                raise ValueError("Unexpected archive layout.")
            seen.add(key)
            folders.update("/".join(key.split("/")[:i]) for i in range(1, len(parts)))
        if folders & seen:
            raise ValueError("A file and a directory share a name.")
        if package.testzip() is not None:
            raise ValueError("A ZIP member failed its integrity check.")
    return repo, tag, len(entries)


def main():
    parser = argparse.ArgumentParser(description="Check a GitHub Releases demo and its adjacent .sha256 file offline.")
    parser.add_argument("zip", type=Path, help="Local path to the original ZIP")
    path = parser.parse_args().zip
    try:
        data = releases.decode(releases.CATALOG.read_text(encoding="utf-8"))
        result = verify_pair(path, select_pair(data, path.name))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RuntimeError, zipfile.BadZipFile):
        sys.exit("Unverified. Check the catalog version, original filename and matching .sha256 file before opening.")
    repo, tag, count = result
    print(f"Matched {repo} {tag}. Both files match the catalog. Checked {count} ZIP members offline.")


if __name__ == "__main__":
    main()
