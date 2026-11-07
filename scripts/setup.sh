#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/common.sh"
selected="${1:-all}"
case "$selected" in all|c-cpp|rust|go|ts-js|python|java) ;; *) echo "Usage: bash scripts/setup.sh [all|c-cpp|rust|go|ts-js|python|java]"; exit 2 ;; esac
python3 "$CONFIG_ROOT/scripts/configure.py"
source "$LOCAL_DIR/env.sh"
failures=0
step() {
    local name="$1"
    shift
    echo "[SETUP] $name"
    if (cd "$CONFIG_ROOT/templates/$name" && "$@"); then
        echo "[OK] $name"
    else
        echo "[FAIL] $name" >&2
        failures=$((failures + 1))
    fi
}
if [[ "$selected" == all || "$selected" == c-cpp ]]; then step c-cpp cmake --preset debug; fi
if [[ "$selected" == all || "$selected" == rust ]]; then step rust cargo fetch --locked; fi
if [[ "$selected" == all || "$selected" == go ]]; then step go go mod download; fi
if [[ "$selected" == all || "$selected" == ts-js ]]; then step ts-js npm ci; fi
if [[ "$selected" == all || "$selected" == python ]]; then step python uv sync --locked; fi
if [[ "$selected" == all || "$selected" == java ]]; then step java mvn -B -ntp -DskipTests package; fi
python3 "$CONFIG_ROOT/scripts/validate-config.py"
echo "Setup failures: $failures"
[[ "$failures" -eq 0 ]]
