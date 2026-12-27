# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Generate tools/standard-manifest.json: the per-file sha256 of every standard file.

Reads tools/standard-files.txt (one path or glob per line, `#` comments skipped), hashes
the matching files that exist, and writes tools/standard-manifest.json. It prints the
sha256 of the manifest, which you put in tools/standard.env as STANDARD_MANIFEST_SHA256.

This is the marker (feat-1, REQ-006; decision D9). Release tags attach the manifest as an
immutable GitHub release asset (Phase 150); a consuming repo vendors it.

Usage: uv run --frozen python tools/release/make-manifest.py [--version V] [--write]
  --version: the standard version to record (default: 0.0.0, the pre-release).
  --write:   write tools/standard-manifest.json (default: print it to stdout).
"""

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
FILES_LIST = Path("tools") / "standard-files.txt"
MANIFEST = Path("tools") / "standard-manifest.json"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def expand(root: Path, list_path: Path) -> list[str]:
    """Return the sorted relative paths of the files the list names (globs allowed)."""
    if not list_path.is_file():
        raise SystemExit(f"ERROR: {list_path} is missing")
    found: set[str] = set()
    for line in list_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        candidates = root.glob(line) if any(char in line for char in "*?[") else [root / line]
        for match in candidates:
            if match.is_file():
                found.add(match.relative_to(root).as_posix())
    return sorted(found)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate the standard manifest.")
    parser.add_argument("--version", default="0.0.0", help="the standard version to record")
    parser.add_argument("--write", action="store_true", help="write the manifest (default: print it)")
    args = parser.parse_args()

    rels = expand(REPO_ROOT, REPO_ROOT / FILES_LIST)
    if not rels:
        raise SystemExit(f"ERROR: {FILES_LIST} named no existing file")
    files = {rel: f"sha256:{sha256_file(REPO_ROOT / rel)}" for rel in rels}
    manifest = {
        "standard_version": args.version,
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "files": files,
    }
    text = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    if args.write:
        (REPO_ROOT / MANIFEST).write_text(text, encoding="utf-8")
        print(f"wrote {MANIFEST} ({len(rels)} file(s))")
        print(f"STANDARD_MANIFEST_SHA256={sha256_file(REPO_ROOT / MANIFEST)}")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
