#!/usr/bin/env bash
# Build the PDFs with a TeX Live image (needs Docker):  scripts/build-papers.sh [ja en]
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
[ $# -gt 0 ] || set -- ja en
for l in "$@"; do
  [ -f "paper/$l/main.tex" ] || continue
  docker run --rm --memory 3g --cpus 2 -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD":/w -w "/w/paper/$l" \
    paperist/texlive-ja:latest sh -c 'for i in 1 2 3; do lualatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null || { tail -30 main.log; exit 1; }; done
      grep -E "undefined|multiply|Overfull" main.log | sort | uniq -c | sort -rn | head -20 || true'
  ls -la "paper/$l/main.pdf"
done
