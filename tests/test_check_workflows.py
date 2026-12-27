# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""check-workflows on the shape of good and bad workflows (feat-1, task 110.140). The
actionlint half needs a container and is exercised in CI, not here."""

import check_workflows

CHECKOUT = "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # actions/checkout v7.0.1"


def write(tmp_path, body):
    path = tmp_path / "ci.yml"
    path.write_text(body, encoding="utf-8")
    return path


GOOD = f"""
permissions:
  contents: read
jobs:
  check-thing:
    runs-on: ubuntu-latest
    steps:
      - uses: {CHECKOUT}
      - run: just check-thing
"""


def test_good(tmp_path):
    _n, problems = check_workflows.workflow_problems(write(tmp_path, GOOD), {"check-thing"})
    assert problems == []


def test_two_run_steps_fails(tmp_path):
    body = GOOD.replace("      - run: just check-thing\n", "      - run: just check-thing\n      - run: just other\n")
    _n, problems = check_workflows.workflow_problems(write(tmp_path, body), {"check-thing"})
    assert any("run:" in p for p in problems)


def test_wrong_recipe_fails(tmp_path):
    body = GOOD.replace("just check-thing", "just other")
    _n, problems = check_workflows.workflow_problems(write(tmp_path, body), {"check-thing"})
    assert any("just check-thing" in p for p in problems)


def test_bad_permissions_fails(tmp_path):
    body = GOOD.replace("contents: read", "contents: write")
    _n, problems = check_workflows.workflow_problems(write(tmp_path, body), {"check-thing"})
    assert any("permissions" in p for p in problems)
