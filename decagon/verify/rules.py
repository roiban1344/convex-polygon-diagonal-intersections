"""D1, D7: checks the certificates of the rules for decagons.  Standard library only, integer arithmetic.

    python3 decagon/verify/rules.py CERTIFICATES.jsonl [processes]     inequalities; the file is written by scripts/certify.py
    python3 decagon/verify/rules.py                                    only the rules proved by polynomial equations

With a file, the rules of the tables rules-*.jsonl.xz that are proved by inequalities must all have a correct certificate in it.
"""
import json
import lzma
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
sys.path.insert(0, str(HERE.parents[1] / "verify"))
from certificates import Tree, check_inequality  # noqa: E402

TABLES = "rules-lp-first", "rules-nonagon", "rules-lp-search", "rules-five"
EQUATIONS = "rules-equations", "rules-five-equations"


def table(name):
    f = DATA / (name + ".jsonl.xz")
    with lzma.open(f, "rt") if f.exists() else open(DATA / (name + ".jsonl")) as g:
        yield from map(json.loads, g)


def key(r):
    return r["n"], tuple(sorted(map(tuple, r["if"])))


def inequality(text):
    r = json.loads(text)
    return key(r) if not r["then"] and check_inequality([tuple(p) for p in r["if"]], r["certificate"]) else None


def equations(r):
    Tree(r["n"], r["certificate"]).check([tuple(p) for p in r["if"]])


def main(path=None, processes=4):
    trees = [r for name in ("rules-nonagon", *EQUATIONS) for r in table(name) if r["id"] == "T"]
    for r in trees:
        equations(r)
    print(f"  {len(trees)} rules proved by equations")
    if path:
        need = {key(r) for name in TABLES for r in table(name) if r["id"] != "T"}
        total = len(need)
        with open(path) as f, Pool(int(processes)) as pool:
            for k in pool.imap_unordered(inequality, f, chunksize=200):
                need.discard(k)
        assert not need, f"{len(need)} rules without a certificate"
        print(f"  {total} rules proved by inequalities")


if __name__ == "__main__":
    main(*sys.argv[1:])
