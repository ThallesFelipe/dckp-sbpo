#!/usr/bin/env bash
# Registrar o ambiente atual, sem alterar código, dados ou executáveis.
set -eu
root=$(git rev-parse --show-toplevel) || exit 1
cd "$root"
dir="$root/reprodutibilidade/validacao_4I5"
if [[ ! -d "$dir" ]]; then
  echo 'Extraia a pasta reprodutibilidade na raiz de dckp-sbpo.' >&2
  exit 1
fi
out=$(mktemp "$dir/ambiente_atual_$(date +%Y%m%d_%H%M%S)_XXXXXX.txt")
run() { printf '\n$'; printf ' %q' "$@"; printf '\n'; "$@" || printf '[Comando indisponível ou falhou]\n'; }
{
  echo 'REGISTRO DO AMBIENTE ATUAL — não comprova o ambiente histórico.'
  run date --iso-8601=seconds
  run uname -srmo
  run cat /etc/os-release
  run lscpu
  run free -h
  run git rev-parse HEAD
  run git status --short
  run git diff --stat HEAD
  run g++ --version
  run g++ -print-file-name=libstdc++.so
  run cmake --version
  run ninja --version
  run node --version
  run python --version
  run python -c 'import ortools; print("OR-Tools:", ortools.__version__)'
  run python -m pip freeze
  if [[ -f build/CMakeCache.txt ]]; then
    run grep -E '^(CMAKE_(BUILD_TYPE|CXX_COMPILER|CXX_FLAGS[^:]*|GENERATOR)|DCKP_ENABLE_(SANITIZERS|HARDENING)):' build/CMakeCache.txt
    compiler=$(sed -n 's/^CMAKE_CXX_COMPILER:FILEPATH=//p' build/CMakeCache.txt | head -n 1)
    if [[ -n "$compiler" && -x "$compiler" ]]; then run "$compiler" --version; fi
  fi
  run sha256sum DCKP-instances/DCKP-instances-set-I-100/I1-I10/4I5
  if [[ -f build/dckp_sbpo ]]; then
    run sha256sum build/dckp_sbpo
    run ldd build/dckp_sbpo
  else
    echo 'Binário build/dckp_sbpo ausente; não recompilado.'
  fi
  run sha256sum "$dir/validacao_4I5.js" "$dir/validacao_4I5_cpsat.py"
} > "$out" 2>&1
printf 'Registro salvo em: %s\n' "$out"
