#!/usr/bin/env bash
# Builds decagon/paper/{ja,en}/main.pdf.  Needs LuaLaTeX with luatexja (TeX Live), or Docker with PDI_TEX=docker.
#   decagon/scripts/build-paper.sh [ja] [en]
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
[ $# -gt 0 ] || set -- ja en
for lang in "$@"; do
  run="cd decagon/paper/$lang && for i in 1 2 3; do lualatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null || { tail -30 main.log; exit 1; }; done; grep -E 'undefined|multiply|Overfull' main.log | sort | uniq -c || true"
  if [ "${PDI_TEX:-}" = docker ]; then
    docker run --rm -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD":/w -w /w \
      paperist/texlive-ja@sha256:04533709a59d74fd5810654322ffe73cd233686525f9e53873f1598422b28a33 sh -c "$run"
  else
    bash -c "$run"
  fi
done
