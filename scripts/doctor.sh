#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/common.sh"
report="$LOCAL_DIR/reports/toolchain-versions.txt"
printf 'Inventory date: %s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" > "$report"
failures=0
check() {
    local name="$1"
    shift
    if command -v "$name" >/dev/null 2>&1 && "$name" "$@" >> "$report" 2>&1; then
        echo "[OK] $name"
    else
        echo "[MISSING/FAILED] $name"
        failures=$((failures + 1))
    fi
}
check clang --version
check clangd --version
check clang-format --version
check clang-tidy --version
check cmake --version
check ninja --version
check rustc --version
check cargo --version
check go version
check gopls version
check dlv version
check staticcheck -version
check node --version
check npm --version
check uv --version
check java -version
check javac -version
check mvn -version
if find_zed >> "$report"; then echo "[OK] Zed"; else failures=$((failures + 1)); fi
python3 "$CONFIG_ROOT/scripts/validate-config.py" || failures=$((failures + 1))
echo "Report: $report"
echo "Failures: $failures"
[[ "$failures" -eq 0 ]]
