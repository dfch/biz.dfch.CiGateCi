# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate check-standard: the copied standard files match the vendored manifest (feat-1, REQ-006).

The marker mechanism (decision D9/D11/D12): biz.dfch.CiGateCi publishes, per release tag, a
manifest with the per-file sha256 of every file an adopter copies. A consuming repository
vendors that manifest (tools/standard-manifest.json), pins its sha256 in tools/standard.env
and lists accepted deviations in tools/standard-deviations.txt. This gate checks the local
copies against the vendored manifest. It runs offline (no network, no token).

Steps:
  * the sha256 of the vendored manifest equals the pin STANDARD_MANIFEST_SHA256 (else fail:
    a stale or tampered manifest);
  * for every file in the manifest: the local copy is present and its sha256 matches;
    changed or missing files are drift;
  * drift listed in the deviations baseline is accepted (warns); drift that is not listed
    fails; a baseline entry with no drift any more is a stale-deviation warning (remove it).

The manifest covers machine files only. The SOP is free to copy and modify per project;
SOP drift is not tracked, code drift is.

Usage: uv run --frozen python tools/gates/check_standard.py [--root DIR]
"""

import hashlib
import json
from pathlib import Path

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, REPO_ROOT, GateError, main_wrapper, read_versions

STANDARD_ENV = Path("tools") / "standard.env"
MANIFEST = Path("tools") / "standard-manifest.json"
DEVIATIONS = Path("tools") / "standard-deviations.txt"


def sha256_file(path: Path) -> str:
    """Return the sha256 hex digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_deviations(path: Path) -> dict[str, str]:
    """Read the deviations baseline: `path` or `path: reason` per line; `#` comments skipped."""
    if not path.is_file():
        return {}
    result: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        target, _, reason = line.partition(":")
        result[target.strip()] = reason.strip()
    return result


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
    elif argv:
        print("usage: check_standard.py [--root DIR]")
        return EXIT_ERROR

    env_path = root / STANDARD_ENV
    if not env_path.is_file():
        raise GateError(f"{env_path} is missing")
    env = read_versions(env_path)
    standard_version = env.get("STANDARD_VERSION", "?")
    pin = env.get("STANDARD_MANIFEST_SHA256", "")

    manifest_path = root / MANIFEST
    if not manifest_path.is_file():
        raise GateError(f"{manifest_path} is missing (generate it with `just make-manifest`)")

    problems: list[str] = []
    actual = sha256_file(manifest_path)
    if pin and actual != pin:
        problems.append(f"the vendored manifest sha256 is {actual}, but {STANDARD_ENV} pins {pin}")

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise GateError(f"cannot read {manifest_path}: {error}") from error
    files = manifest.get("files") or {}
    deviations = read_deviations(root / DEVIATIONS)

    drift: dict[str, str] = {}
    for rel, expected in files.items():
        want = expected.split(":", 1)[1] if expected.startswith("sha256:") else expected
        path = root / rel
        if not path.is_file():
            drift[rel] = "missing"
        elif sha256_file(path) != want:
            drift[rel] = "modified"

    failures: list[str] = []
    for rel, kind in sorted(drift.items()):
        if rel in deviations:
            print(f"ok    {rel}: {kind} (accepted: {deviations[rel]})")
        else:
            failures.append(f"{rel}: {kind} (not listed in {DEVIATIONS})")
    for rel in sorted(deviations):
        if rel not in drift:
            print(f"WARN  {rel}: no drift found; remove the stale entry from {DEVIATIONS}")
    for line in failures:
        print(f"FAIL  {line}")
    for line in problems:
        print(f"FAIL  {line}")

    print(
        f"check-standard: standard {standard_version}, {len(files)} file(s) in the manifest, "
        f"{len(drift)} drifted, {len(failures)} unlisted, {len(problems)} pin problem(s)"
    )
    return EXIT_FAIL if failures or problems else EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
