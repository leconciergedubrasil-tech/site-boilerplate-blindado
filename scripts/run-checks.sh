#!/usr/bin/env bash
# Roda todas as validações do repositório.
# Uso: bash scripts/run-checks.sh [diretório]    (STRICT_PLACEHOLDERS=1 para exigir
# que nenhum placeholder reste — use nos projetos derivados antes do deploy)
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DIR="$(cd "${1:-.}" && pwd)"

for check in encoding worker_url assets html video images audio social_meta governance; do
  python3 "$HERE/check_${check}.py" "$DIR"
done
echo "OK: todas as validações passaram."
