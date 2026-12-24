#!/usr/bin/env python3
"""Writes all rules, one per line, in the form read by verify/search.rs.  Standard library only.

    python3 decagon/scripts/prepare_rules.py rules.txt
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "decagon" / "verify"))
from rules import EQUATIONS, TABLES, table  # noqa: E402

bits = lambda p: sum(1 << v for v in p)  # noqa: E731
with open(sys.argv[1], "w") as out:
    first = (json.loads(x) for x in (ROOT / "data" / "rules.jsonl").open())
    for rows in (first, *map(table, TABLES), *map(table, EQUATIONS)):
        for r in rows:
            print(r["n"], bits(r["then"]) if r["then"] else 0, *map(bits, r["if"]), file=out)
