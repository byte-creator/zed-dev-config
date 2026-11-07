#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/common.sh"
selected="${1:-all}"
ZED_BIN="$(find_zed)"
if [[ "$selected" == all ]]; then
    exec "$ZED_BIN" --new \
        "$CONFIG_ROOT/templates/c-cpp" "$CONFIG_ROOT/templates/rust" \
        "$CONFIG_ROOT/templates/go" "$CONFIG_ROOT/templates/ts-js" \
        "$CONFIG_ROOT/templates/python" "$CONFIG_ROOT/templates/java"
fi
case "$selected" in
    c-cpp|rust|go|ts-js|python|java) exec "$ZED_BIN" --new "$CONFIG_ROOT/templates/$selected" ;;
    config) exec "$ZED_BIN" --new "$CONFIG_ROOT" ;;
    *) echo "Usage: bash scripts/open.sh [all|c-cpp|rust|go|ts-js|python|java|config]"; exit 2 ;;
esac
