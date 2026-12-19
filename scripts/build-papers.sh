#!/usr/bin/env bash
# Build the PDFs with a TeX Live image (needs Docker):  scripts/build-papers.sh [ja en]
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
[ $# -gt 0 ] || set -- ja en
PDI_TEX_IMAGE=${PDI_TEX_IMAGE:-paperist/texlive-ja@sha256:04533709a59d74fd5810654322ffe73cd233686525f9e53873f1598422b28a33}
for l in "$@"; do
  [ -f "paper/$l/main.tex" ] || continue
  docker run --rm --memory 3g --cpus 2 -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD":/w -w "/w/paper/$l" \
    "$PDI_TEX_IMAGE" sh -c 'for i in 1 2 3; do lualatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null || { tail -30 main.log; exit 1; }; done
      grep -E "undefined|multiply|Overfull" main.log | sort | uniq -c | sort -rn | head -20 || true'
  ls -la "paper/$l/main.pdf"
done
