#!/usr/bin/env bash
# Local CI-equivalent check (constitution Principle V; plan.md, Delivery phases).
#
# Usage: scripts/check.sh [--eval]
#
#   (default)  ruff (lint and format check), mypy, lint-imports, pytest (the default group:
#              not eval and not gpu), check_licenses.py (declared and transitive packages),
#              the frontend tests (Vitest) and the frontend static build.
#   --eval     also runs `pytest -m eval` after the default suite. "No tests collected" counts
#              as a pass, so this works in phases that have no eval tests yet. Every phase
#              checkpoint runs this.
#
# The gpu group is never run here: it needs the benchmark machine (`pytest -m gpu`).
#
# Every step runs even if an earlier one fails; the script prints a summary and exits non-zero
# if any step failed. Prerequisites: uv, and Node.js 22 with `npm --prefix frontend ci` done.

set -uo pipefail

RUN_EVAL=0
for arg in "$@"; do
  case "$arg" in
    --eval) RUN_EVAL=1 ;;
    -h | --help)
      sed -n '2,17p' "$0" | sed 's/^# \{0,1\}//'
      exit 0
      ;;
    *)
      echo "check.sh: unknown option: $arg (use --eval or --help)" >&2
      exit 2
      ;;
  esac
done

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"
RUFF_CONFIG="$BACKEND/pyproject.toml"

export NEXT_TELEMETRY_DISABLED=1

declare -a RESULTS=()
FAILED=0

# run_step NAME COMMAND... : runs the command, records PASS or FAIL.
run_step() {
  local name="$1"
  shift
  echo
  echo "==> $name"
  if "$@"; then
    RESULTS+=("PASS  $name")
  else
    RESULTS+=("FAIL  $name")
    FAILED=1
  fi
}

in_backend() { (cd "$BACKEND" && uv run --locked "$@"); }

pytest_eval() {
  local status
  (cd "$BACKEND" && uv run --locked pytest -m eval)
  status=$?
  if [ "$status" -eq 5 ]; then
    echo "(no eval tests collected: counted as a pass)"
    return 0
  fi
  return "$status"
}

if [ ! -d "$FRONTEND/node_modules" ]; then
  echo "check.sh: frontend/node_modules is missing; run 'npm --prefix frontend ci' first." >&2
fi

echo "Tool versions: $(uv --version), node $(node --version 2>/dev/null || echo 'not found')"

# The license check (and its pytest contract test) reads the installed metadata of both Python
# environments; `uv run --locked` syncs the backend one, this syncs the sidecar's.
run_step "uv sync tts-sidecar (locked)" uv sync --locked --project "$ROOT/tts-sidecar"
run_step "ruff check" in_backend ruff check --config "$RUFF_CONFIG" . ../scripts
run_step "ruff format --check" in_backend ruff format --config "$RUFF_CONFIG" --check . ../scripts
run_step "mypy" in_backend mypy
run_step "lint-imports" in_backend lint-imports --no-cache
run_step "pytest (default: not eval and not gpu)" in_backend pytest
if [ "$RUN_EVAL" -eq 1 ]; then
  run_step "pytest -m eval" pytest_eval
fi
run_step "check_licenses.py (declared and transitive)" in_backend python "$ROOT/scripts/check_licenses.py" "$ROOT"
run_step "frontend tests (Vitest)" npm --prefix "$FRONTEND" test
run_step "frontend build (static export)" npm --prefix "$FRONTEND" run build

echo
echo "==> Summary"
for line in "${RESULTS[@]}"; do
  echo "  $line"
done

if [ "$FAILED" -ne 0 ]; then
  echo "check.sh: FAILED"
  exit 1
fi
echo "check.sh: all steps passed"
