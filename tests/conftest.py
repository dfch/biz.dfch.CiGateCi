# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Ronald Rink, d-fens GmbH, https://d-fens.ch

"""Make the gate scripts in tools/gates/ importable from the tests (feat-1, task 110.140)."""

import sys
from pathlib import Path

GATES = Path(__file__).resolve().parents[1] / "tools" / "gates"
if str(GATES) not in sys.path:
    sys.path.insert(0, str(GATES))
