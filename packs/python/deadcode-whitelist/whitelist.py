# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Vulture whitelist of the dead-code gate (feat-6-gate-improvement-1-2-0, phase 130).

The python pack removes a dead-code finding only through explicit configuration (the
suppression model of the plan, REQ-003): this directory (packs/python/deadcode-whitelist/)
is the whitelist surface of the python pack. The dead-code gate (tools/gates/dead_code.py)
scans the repository with vulture; every *.py file of this directory is scanned with the
repository, and a bare name or attribute reference in it marks the name as used everywhere
in the scanned code (the SpecMgr whitelist model - names are matched by name, not by
file/line, so each name is listed once even if several unrelated modules define it).

Do not add a name here just to silence a finding: confirm first (grep for the name) that
it is a genuine false positive (a framework false positive, an intentional bare reference
- a re-export, a CLI seam, a metaclass or decorator registration), not real dead code.
Genuine dead code found by vulture should be deleted instead.

There are no entries yet: the pinned vulture finds no dead code in this repository (the
gate scans it with --min-confidence 60, the SpecMgr invocation, and the standard noise
exclusions; the test functions of tests/ get the pytest handling of vulture - test_*
functions and methods and Test* classes are not reported). An entry looks like:

    # <why the name is intentional>
    <name>
    <Class.attribute>

The recipe: dead-code (one CI job, job id dead-code); the pins: VULTURE_VERSION of
tools/versions.env. The pack: packs/python/README.md.
"""