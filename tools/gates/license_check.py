# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Gate license-check: the licences of the SBOM files against the permitted-licences
list, with the NOTICE and license-attribution check folded in
(feat-6-gate-improvement-1-2-0, task 120.120; REQ-002; the SpecMgrDemo and the SpecMgr
models).

The gate is OPTIONAL and opt-in (the wiring of the supply-chain direction, decision
D20): the standard ships the recipe, the gate script and the documentation; a
consuming repository enables it in its own justfile and CI. The mandatory set stays
offline and universal.

What the gate does:

  1. It reads the SBOM files build/sbom/*.cdx.json of `just sbom` (the recipe
     license-check has sbom as a prerequisite, so the files are new).
  2. It compares the licence of every component (nested components included) with
     tools/license/permitted-licenses.txt (one SPDX licence, or one `licence WITH
     exception`, per line) and the table of names tools/license/license-names.txt
     (a free name => SPDX expression). The library license-expression parses the
     expressions: OR is permitted when one alternative is permitted, AND when all
     parts are permitted, `X WITH Y` is one entry as a whole. The gate fails closed
     (the SpecMgrDemo model): a component with no licence, a free name the table does
     not know, a LicenseRef or a DocumentRef, or an expression the library cannot
     parse is "not known" and stops the gate; a licence that is known but not in the
     list is "not permitted" and stops the gate too.
  3. The NOTICE check (the SpecMgr model: the NOTICE lists the direct runtime
     dependencies; for the AGPL-family repositories). Where a NOTICE file exists at
     the root, it must list every direct runtime dependency of the SBOM: a top-level
     component whose scope is absent or `required`. The gate matches the name of the
     component with the entries of the NOTICE text: an entry is a line whose first
     token sequence is the name (a list marker may lead it; case-insensitive; `-`, `_`
     and `.` ignored, so `PyYAML` matches `pyyaml` and `python-dotenv` matches
     `python_dotenv`) - a name in unrelated prose does not satisfy the check (decision
     D31). A dependency the NOTICE does not list is a finding. A
     repository without a NOTICE file skips the check (the model focuses on the
     AGPL-family repositories).

Exit codes: the house contract 0/1/2 - 0 all licences permitted and the NOTICE
complete; 1 at least one licence not permitted or not known, or a NOTICE gap; 2 an
operational error (a file missing or wrong: the SBOM folder, the list, the table).

Usage: uv run --frozen python tools/gates/license_check.py [--root DIR]
  --root: the repository to check (default: this repository; the tests use fixture trees).
"""

import json
import re
from pathlib import Path
from typing import Any

from license_expression import LicenseSymbol, LicenseWithExceptionSymbol, get_spdx_licensing

from _lib import EXIT_ERROR, EXIT_FAIL, EXIT_PASS, REPO_ROOT, GateError, main_wrapper

# The statuses of one component (the SpecMgrDemo model, license_check.py).
PERMITTED = "PERMITTED"
NOT_PERMITTED = "NOT PERMITTED"
NOT_KNOWN = "NOT KNOWN"

SBOM_DIR = Path("build") / "sbom"
PERMITTED_LIST = Path("tools") / "license" / "permitted-licenses.txt"
NAMES_TABLE = Path("tools") / "license" / "license-names.txt"
NOTICE_FILE = Path("NOTICE")

# The library maps these prefixes to SPDX licences with its own aliases (for example
# LicenseRef-Apache to Apache-2.0). They are not SPDX licence identifiers, so they are
# not known.
REF_PATTERN = re.compile(r"(DocumentRef|LicenseRef)-", re.IGNORECASE)
# A token of the NOTICE text: a name with its separators (python-dotenv, PyYAML).
NOTICE_TOKEN = re.compile(r"[A-Za-z0-9]+(?:[-_.][A-Za-z0-9]+)*")
# The list marker of an entry line of the NOTICE (`- alpha`, `* alpha`, `1. alpha`).
ENTRY_MARKER = re.compile(r"^(?:[-*•]|\d+[.)])\s+")


class Unknown(Exception):
    """A licence is not known (the gate stops)."""


def normalize_name(name: str) -> str:
    """Return the comparable form of a package name: casefold, `-`, `_` and `.` removed."""
    return re.sub(r"[-_.]", "", name.casefold())


class Policy:
    """The list of permitted licences, the table of names and the evaluation."""

    def __init__(self, permitted_file: Path, names_file: Path) -> None:
        self.licensing = get_spdx_licensing()
        self.permitted = self._load_permitted(permitted_file)
        self.names = self._load_names(names_file)

    def _normalize(self, text: str) -> Any:
        """Parse text to a tree. Raise Unknown when the library cannot do it."""
        if not isinstance(text, str) or not text.strip():
            raise Unknown("empty licence expression")
        if REF_PATTERN.search(text):
            raise Unknown("LicenseRef and DocumentRef are not SPDX licence identifiers")
        try:
            info = self.licensing.validate(text)
            if info.errors or info.invalid_symbols or info.normalized_expression is None:
                raise Unknown("; ".join(info.errors) or "the expression is not valid")
            tree = self.licensing.parse(text)
        except Unknown:
            raise
        except Exception as error:  # the library can raise other errors (fail closed)
            raise Unknown(f"the library cannot parse the expression ({type(error).__name__}: {error})") from error
        if tree is None:
            raise Unknown("the library found no licence in the expression")
        return tree

    def _load_lines(self, path: Path) -> list[str]:
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError) as error:
            # Invalid UTF-8 is an unreadable config like a missing one (the phase-160
            # hardening pattern, extended here; the review fix round, decision D31).
            raise GateError(f"cannot read {path}: {error}") from error
        return [line.strip() for line in lines if line.strip() and not line.lstrip().startswith("#")]

    def _load_permitted(self, path: Path) -> set[str]:
        permitted: set[str] = set()
        for entry in self._load_lines(path):
            try:
                tree = self._normalize(entry)
            except Unknown as error:
                raise GateError(f"{path}: the entry '{entry}' is not valid: {error}") from error
            if not isinstance(tree, (LicenseSymbol, LicenseWithExceptionSymbol)):
                raise GateError(f"{path}: the entry '{entry}' must be one licence or one `licence WITH exception`")
            permitted.add(str(tree))
        if not permitted:
            raise GateError(f"{path}: the list of permitted licences is empty")
        return permitted

    def _load_names(self, path: Path) -> dict[str, str]:
        names: dict[str, str] = {}
        for entry in self._load_lines(path):
            name, separator, expression = entry.partition(" => ")
            if not separator:
                raise GateError(f"{path}: the line '{entry}' must have the form `name => SPDX expression`")
            try:
                self._normalize(expression.strip())
            except Unknown as error:
                raise GateError(f"{path}: the entry '{entry}' is not valid: {error}") from error
            names[" ".join(name.split())] = expression.strip()
        return names

    def _evaluate(self, node: Any) -> bool:
        if isinstance(node, LicenseWithExceptionSymbol):
            return str(node) in self.permitted
        if isinstance(node, LicenseSymbol):
            return node.key in self.permitted
        if isinstance(node, self.licensing.AND):
            return all(self._evaluate(argument) for argument in node.args)
        if isinstance(node, self.licensing.OR):
            return any(self._evaluate(argument) for argument in node.args)
        raise Unknown(f"unexpected element in the expression: {type(node).__name__}")

    def classify_expression(self, text: str) -> tuple[str, str]:
        """Return (status, detail) for one SPDX expression."""
        try:
            tree = self._normalize(text)
            permitted = self._evaluate(tree)
        except Unknown as error:
            return NOT_KNOWN, str(error)
        if permitted:
            return PERMITTED, str(tree)
        return NOT_PERMITTED, str(tree)

    def classify_name(self, name: str) -> tuple[str, str]:
        """Return (status, detail) for a licence name that is not an SPDX identifier."""
        expression = self.names.get(" ".join(str(name).split()))
        if expression is None:
            return NOT_KNOWN, f"the licence name '{name}' is not in the table of names"
        status, detail = self.classify_expression(expression)
        return status, f"name '{name}' is {detail}"

    def classify_choice(self, choice: Any) -> tuple[str, str]:
        """Return (status, detail) for one entry of `licenses` of a component."""
        if not isinstance(choice, dict):
            return NOT_KNOWN, "an entry of licenses is not an object"
        if "expression" in choice:
            return self.classify_expression(choice["expression"])
        licence = choice.get("license")
        if isinstance(licence, dict):
            if "id" in licence:
                return self.classify_expression(licence["id"])
            if "name" in licence:
                return self.classify_name(licence["name"])
        return NOT_KNOWN, "the entry has no licence id, name or expression"

    def classify_component(self, component: dict[str, Any]) -> tuple[str, str]:
        """All entries in `licenses` of one component must be permitted (the strict reading)."""
        choices = component.get("licenses")
        if not isinstance(choices, list) or not choices:
            return NOT_KNOWN, "the component has no licence in the SBOM"
        results = [self.classify_choice(choice) for choice in choices]
        details = " AND ".join(detail for _, detail in results)
        statuses = {status for status, _ in results}
        if NOT_KNOWN in statuses:
            return NOT_KNOWN, details
        if NOT_PERMITTED in statuses:
            return NOT_PERMITTED, details
        return PERMITTED, details


def iter_components(components: Any, where: str) -> list[dict[str, Any]]:
    """Return all components, the nested ones included."""
    if not isinstance(components, list):
        raise GateError(f"{where}: `components` is not a list")
    found: list[dict[str, Any]] = []
    for component in components:
        if not isinstance(component, dict):
            raise GateError(f"{where}: an entry of `components` is not an object")
        found.append(component)
        if "components" in component:
            found.extend(iter_components(component["components"], where))
    return found


def label(component: dict[str, Any]) -> str:
    group = component.get("group")
    name = component.get("name", "<no name>")
    pkg_version = component.get("version", "<no version>")
    return f"{group + ':' if group else ''}{name}@{pkg_version}"


def is_runtime(component: dict[str, Any]) -> bool:
    """True for a component that is a runtime dependency (the scope absent or `required`)."""
    scope = component.get("scope")
    return scope is None or scope == "required"


def notice_tokens(notice_text: str) -> set[str]:
    """Return the normalized names the NOTICE text lists as entries.

    An entry is a line whose FIRST token sequence is the name (a list marker like `- ` or
    `1. ` may lead it): the fixture shape of the SpecMgr model (the name on its own line,
    the copyright line after it) and the Apache NOTICE convention (one block per
    dependency). A name in unrelated prose does NOT satisfy the check (the review fix
    round, decision D31): the token-anywhere reading counted a dependency named in a
    sentence as listed.
    """
    names: set[str] = set()
    for line in notice_text.splitlines():
        text = ENTRY_MARKER.sub("", line).strip()
        match = NOTICE_TOKEN.match(text)
        if match:
            names.add(normalize_name(match.group(0)))
    return names


def check_notice(root: Path, sboms: list[tuple[Path, dict[str, Any]]]) -> list[str]:
    """Return the NOTICE findings; empty when the check passes or is skipped.

    The check applies where a NOTICE file exists at the root (the SpecMgr model): it
    must list every direct runtime dependency of the SBOMs - a top-level component
    whose scope is absent or `required`.
    """
    notice = root / NOTICE_FILE
    if not notice.is_file():
        print(
            "license-check: no NOTICE file at the root; the NOTICE check is skipped "
            "(the SpecMgr model focuses on the AGPL-family repositories)"
        )
        return []
    try:
        text = notice.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        # Invalid UTF-8 is an unreadable config like a missing one (decision D31).
        raise GateError(f"cannot read {notice}: {error}") from error
    names = notice_tokens(text)
    findings: list[str] = []
    for source, sbom in sboms:
        components = sbom.get("components")
        if not isinstance(components, list):
            raise GateError(f"{source}: `components` is not a list")
        for component in components:
            if not isinstance(component, dict) or not is_runtime(component):
                continue
            name = component.get("name")
            if not isinstance(name, str) or not name:
                findings.append(f"{source}: a direct runtime component has no name; the NOTICE cannot list it")
            elif normalize_name(name) not in names:
                findings.append(f"{source}: the NOTICE does not list the direct runtime dependency {label(component)}")
    return findings


def check_sbom(path: Path, policy: Policy) -> tuple[dict[str, Any], int, list[tuple[str, str]]]:
    """Check one SBOM file.

    Return the parsed SBOM, the number of components and the findings as (status, text)
    pairs - the structured status of decision D31, so the caller never re-classifies a
    formatted string by substring.
    """
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as error:
        raise GateError(f"cannot read {path}: {error}") from error
    except ValueError as error:
        raise GateError(f"{path}: cannot read the SBOM as JSON: {error}") from error
    if not isinstance(data, dict) or data.get("bomFormat") != "CycloneDX" or not data.get("specVersion"):
        raise GateError(f"{path}: this is not a CycloneDX SBOM (`bomFormat` and `specVersion` are necessary)")
    if "components" not in data:
        raise GateError(f"{path}: the SBOM has no `components` list (an empty SBOM has `components: []`)")
    components = iter_components(data["components"], str(path))
    findings: list[tuple[str, str]] = []
    for component in components:
        status, detail = policy.classify_component(component)
        print(f"  {'OK  ' if status == PERMITTED else 'STOP'} {label(component)}: {status} ({detail})")
        if status != PERMITTED:
            findings.append((status, f"{label(component)} [{status}: {detail}]"))
    return data, len(components), findings


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    if argv[:1] == ["--root"] and len(argv) == 2:
        root = Path(argv[1]).resolve()
        if not root.is_dir():
            raise GateError(f"{root} is not a directory")
    elif argv:
        print("usage: license_check.py [--root DIR]")
        return EXIT_ERROR

    policy = Policy(root / PERMITTED_LIST, root / NAMES_TABLE)
    sbom_dir = root / SBOM_DIR
    files = sorted(sbom_dir.glob("*.cdx.json")) if sbom_dir.is_dir() else []
    if not files:
        raise GateError(
            f"no SBOM file (*.cdx.json) in {sbom_dir}; run `just sbom` first (the recipe license-check does it)"
        )
    print(f"license-check: permitted licences: {len(policy.permitted)}, names in the table: {len(policy.names)}")

    not_permitted: list[str] = []
    not_known: list[str] = []
    sboms: list[tuple[Path, dict[str, Any]]] = []
    total = 0
    for path in files:
        print(f"{path}:")
        sbom, count, findings = check_sbom(path, policy)
        print(f"  {count} component(s)")
        total += count
        not_permitted += [text for status, text in findings if status == NOT_PERMITTED]
        not_known += [text for status, text in findings if status == NOT_KNOWN]
        sboms.append((path, sbom))

    notice_gaps = check_notice(root, sboms)

    if not_permitted or not_known or notice_gaps:
        print(
            f"RESULT: STOP. {NOT_PERMITTED}: {len(not_permitted)}. {NOT_KNOWN}: {len(not_known)}. "
            f"NOTICE gaps: {len(notice_gaps)}."
        )
        for item in not_permitted:
            print(f"  {NOT_PERMITTED}: {item}")
        for item in not_known:
            print(f"  {NOT_KNOWN}: {item}")
        for item in notice_gaps:
            print(f"  NOTICE: {item}")
        return EXIT_FAIL
    print(f"RESULT: PASS. {total} component(s), all licences permitted; the NOTICE check is complete or skipped.")
    return EXIT_PASS


if __name__ == "__main__":
    main_wrapper(main)
