#!/usr/bin/env python3
"""Pre-publication lint for a research publication repository (standard library only).

Checks that the repository contains nothing that is meaningless to outside readers:
  - forbidden files/directories (research notes, journals, environments, local caches)
  - traces of the local working environment (absolute home paths, user names, session ids, scratch paths)
  - unfinished-work markers (TODO, FIXME, XXX)
  - Lean: no `sorry`, `admit`, or new `axiom`
  - verify/: imports only from the Python standard library
  - every tracked file is referenced from README.md, CLAIMS.md or an INDEX/README in its directory
  - CLAIMS.md: every row has a status and evidence
Usage: python3 tools/public_lint.py [repo_root]      exit status 0 = clean
"""
import ast
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), ".."))

FORBIDDEN_PARTS = {"journal", "notes", "experiments", "refs", ".mamba", "__pycache__", ".pytest_cache",
                   ".ipynb_checkpoints", "scratchpad", ".lake"}
FORBIDDEN_FILES = {"CLAUDE.md", "AGENTS.md", ".DS_Store"}
TEXT_EXT = {".md", ".py", ".typ", ".lean", ".txt", ".json", ".yml", ".yaml", ".toml", ".cff", ".tsv", ".csv",
            ".sh", ".c", ".bib", ".mdx", ""}
TRACE_PATTERNS = [
    (r"/home/[A-Za-z0-9_.-]+", "absolute home path"),
    (r"/tmp/claude", "scratch path"),
    (r"[A-Za-z0-9._%+-]+@(gmail|yahoo|outlook|hotmail)\.[a-z]+", "personal e-mail address"),
    (r"\b(TODO|FIXME|XXX)\b", "unfinished-work marker"),
    (r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", "session-like UUID"),
    (r"\bscratchpad\b", "scratch reference"),
    (r"(journal|notes)/[0-9A-Za-z_-]+\.md", "reference to research-repository notes"),
]
LEAN_PATTERNS = [(r"\bsorry\b", "sorry"), (r"\badmit\b", "admit"), (r"^\s*axiom\s", "axiom")]
ALLOW_TRACE_FILES = {"tools/public_lint.py"}


def tracked_files():
    try:
        out = subprocess.run(["git", "-C", ROOT, "ls-files", "--cached", "--others", "--exclude-standard"],
                             capture_output=True, text=True, check=True).stdout
        return sorted(set(out.split("\n")) - {""})
    except Exception:
        res = []
        for d, dirs, files in os.walk(ROOT):
            dirs[:] = [x for x in dirs if x != ".git"]
            res += [os.path.relpath(os.path.join(d, f), ROOT) for f in files]
        return sorted(res)


def read(path):
    try:
        with open(os.path.join(ROOT, path), encoding="utf-8") as f:
            return f.read()
    except (UnicodeDecodeError, FileNotFoundError):
        return None


def main():
    problems = []
    files = tracked_files()
    for p in files:
        parts = p.split("/")
        if any(x in FORBIDDEN_PARTS for x in parts[:-1]) or parts[-1] in FORBIDDEN_FILES:
            problems.append((p, "forbidden file or directory for a public repository"))
        size = os.path.getsize(os.path.join(ROOT, p))
        if size > 5_000_000:
            problems.append((p, "file larger than 5 MB (attach to a release instead)"))
        ext = os.path.splitext(p)[1]
        if ext not in TEXT_EXT or p in ALLOW_TRACE_FILES:
            continue
        text = read(p)
        if text is None:
            continue
        for pat, what in TRACE_PATTERNS:
            for m in re.finditer(pat, text):
                line = text.count("\n", 0, m.start()) + 1
                problems.append((f"{p}:{line}", f"{what}: {m.group(0)!r}"))
        if ext == ".lean":
            for pat, what in LEAN_PATTERNS:
                for m in re.finditer(pat, text, flags=re.M):
                    line = text.count("\n", 0, m.start()) + 1
                    problems.append((f"{p}:{line}", f"Lean: {what}"))
        if p.startswith("verify/") and ext == ".py":
            try:
                tree = ast.parse(text)
            except SyntaxError as e:
                problems.append((p, f"syntax error: {e}"))
                continue
            local = {os.path.splitext(f)[0] for f in os.listdir(os.path.join(ROOT, "verify")) if f.endswith(".py")}
            for node in ast.walk(tree):
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name.split(".")[0] for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    names = [node.module.split(".")[0]]
                for n in names:
                    if n not in sys.stdlib_module_names and n not in local:
                        problems.append((f"{p}:{node.lineno}", f"verify/ imports non-standard module {n!r}"))
    # every file referenced somewhere (by path or by name) from the reference documents
    refdocs = [p for p in files if os.path.basename(p) in ("README.md", "README.ja.md", "CLAIMS.md", "INDEX.md")]
    reftext = "\n".join(read(p) or "" for p in refdocs)
    exempt_dirs = ("lean/", "paper/", "article/")  # internal structure documented by their own README/INDEX
    exempt = {"LICENSE", "CITATION.cff", ".gitignore", "README.md", "README.ja.md", "CLAIMS.md"}
    for p in files:
        if p in exempt or p.startswith(exempt_dirs) or os.path.basename(p) in ("INDEX.md", "README.md", "SHA256SUMS"):
            continue
        d = os.path.dirname(p)
        if p not in reftext and os.path.basename(p) not in reftext and (d + "/") not in reftext:
            problems.append((p, "not referenced from README/CLAIMS/INDEX (is it meaningful to readers?)"))
    # CLAIMS.md rows
    claims = read("CLAIMS.md")
    if claims is None:
        problems.append(("CLAIMS.md", "missing"))
    else:
        labels = ("Theorem (formalized)", "Theorem (computer-assisted)", "Theorem", "Numerical", "Conjecture", "Remark")
        for i, line in enumerate(claims.split("\n"), 1):
            if line.startswith("|") and not set(line) <= set("|- :") and not line.startswith("| ID"):
                cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
                if len(cells) < 4 or not any(cells[2].startswith(l) for l in labels) or not cells[3]:
                    problems.append((f"CLAIMS.md:{i}", "row needs: ID | claim | status label | evidence"))
    for where, what in problems:
        print(f"{where}: {what}")
    print(f"public_lint: {len(problems)} problem(s) in {len(files)} file(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
