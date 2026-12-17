#!/usr/bin/env python3
"""Writes the parts of the paper that come from data/: numbers, coordinates, the table of rules and the hashes.

    python3 scripts/paper_data.py         writes paper/{numbers,coordinates,rules8f,rules8i,rules9,hashes}.tex
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "verify"))
from polygon import NumberField, multiple_points  # noqa: E402
from search import Rules  # noqa: E402

OUT = ROOT / "paper"
rows = [json.loads(x) for x in (ROOT / "data" / "rules.jsonl").open()]
W = json.loads((ROOT / "data" / "witnesses.json").read_text())


def short(pole, n):
    left = "".join(str(v) for v in range(n) if v not in pole)
    return left or "*"


def statement(r):
    s = " ".join(sorted((short(p, r["n"]) for p in r["if"]), key=lambda x: (len(x), x)))
    s = s.replace("*", "$*$")
    return f"\\textit{{{r['id']}}}~" + s + (f"\\,$\\Rightarrow$\\,{short(r['then'], r['n'])}" if r["then"] else "")


def listing(name, sel, cols):
    body = "\\par\n".join(statement(r) for r in sel)
    (OUT / name).write_text("{\\scriptsize\\setlength{\\parindent}{0pt}\\raggedright\\setlength{\\columnsep}{8pt}\\begin{multicols}{%d}\n%s\n\\end{multicols}}\n" % (cols, body))


def number_field_element(c):
    from fractions import Fraction
    out = []
    for k, x in enumerate(c):
        x = Fraction(x)
        if x:
            mono = {0: "", 1: "\\alpha"}.get(k, f"\\alpha^{{{k}}}")
            a = abs(x)
            coef = "" if a == 1 and k else str(a.numerator) if a.denominator == 1 else f"\\frac{{{a.numerator}}}{{{a.denominator}}}"
            out.append(("-" if x < 0 else "+" if out else "") + coef + mono)
    return "".join(out) or "0"


def coordinates():
    t = []
    for n in map(str, range(3, 10)):
        t.append(f"\\subsection*{{$n={n}$}}\n{{\\footnotesize\\setlength{{\\parindent}}{{0pt}}\\raggedright\n")
        for I, X in W[n].items():
            if isinstance(X, dict):
                F = NumberField(X["polynomial"], *X["interval"])
                found, _ = multiple_points([(F(a), F(b)) for a, b in X["vertices"]])
                if I == "94":
                    pts = "\\ ".join("$\\bigl(" + ",\\,".join(number_field_element(e) for e in p).replace("\\alpha", "\\sqrt2") + "\\bigr)$" for p in X["vertices"])
                else:
                    lo, hi = X["interval"]
                    pts = (f"$\\alpha$ は \\S\\ref{{sec:fields}} の方程式の、${lo}$ と ${hi}$ の間の解。" if LANG == "ja" else
                           f"$\\alpha$ is the root of the equation in \\S\\ref{{sec:fields}} between ${lo}$ and ${hi}$. ")
                    pts += "\\ ".join("$\\bigl(" + ",\\,".join(number_field_element(e) for e in p) + "\\bigr)$" for p in X["vertices"])
            else:
                found, _ = multiple_points([tuple(p) for p in X])
                pts = "\\ ".join(f"$({a},{b})$" for a, b in X)
            s = Counter(len(p) // 2 for p in found)
            t.append(f"\\textbf{{{I}}} [{s[3]},\\,{s[4]}]\\quad {pts}\\par\n")
        t.append("}\n")
    (OUT / "coordinates.tex").write_text("".join(t))


def numbers():
    c = Counter((r["n"], r["kind"]) for r in rows)
    kinds = {"ineq": "inequality", "tree": "equations", "pos": "equations and positive sum"}
    m = {"numRows": len(rows), "numE": sum(r["n"] == 8 for r in rows), "numN": sum(r["n"] == 9 for r in rows),
         "numEi": sum(r["n"] == 8 and bool(r["then"]) for r in rows), "numEf": sum(r["n"] == 8 and not r["then"] for r in rows),
         "numMax": max(len(r["if"]) for r in rows), "numMB": round((ROOT / "data" / "rules.jsonl").stat().st_size / 1e6, 1)}
    m["nonInt"] = ",".join(I for I, X in W["9"].items() if isinstance(X, dict))
    for k, v in kinds.items():
        m["numE" + k], m["numN" + k], m["numA" + k] = c[8, v], c[9, v], c[8, v] + c[9, v]
    R = Rules(9, rows)
    without = lambda *u: [tuple(v for v in range(9) if v != x) for x in u]
    for name, four, need in (("Zero", (), 17), ("One", (0,), 13), ("TwoA", (0, 3), 12), ("TwoB", (0, 4), 12), ("Three", (0, 3, 6), 8)):
        found, m["nodes" + name] = R.exists(without(*four), need)
        assert found is None
    (OUT / "numbers.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in m.items()))
    print(m)


LANG = "ja"
if __name__ == "__main__":
    numbers()
    coordinates()
    listing("rules8f.tex", [r for r in rows if r["n"] == 8 and not r["then"]], 3)
    listing("rules8i.tex", [r for r in rows if r["n"] == 8 and r["then"]], 3)
    listing("rules9.tex", [r for r in rows if r["n"] == 9], 3)
    lines = [x.split() for x in (ROOT / "data" / "SHA256SUMS").read_text().splitlines()]
    (OUT / "hashes.tex").write_text("\\\\\n".join(f"\\texttt{{{f}}}\\\\\n\\hspace*{{2em}}\\texttt{{{h}}}" for h, f in lines) + "\n")
