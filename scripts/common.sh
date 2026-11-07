#!/usr/bin/env bash
set -euo pipefail
CONFIG_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOCAL_DIR="$CONFIG_ROOT/.local"
mkdir -p "$LOCAL_DIR/bin" "$LOCAL_DIR/cache" "$LOCAL_DIR/reports"
export PATH="$LOCAL_DIR/bin:$HOME/.cargo/bin:/opt/homebrew/opt/node@24/bin:/opt/homebrew/bin:/usr/local/go/bin:$PATH"
export GOBIN="$LOCAL_DIR/bin"
export GOPATH="$LOCAL_DIR/go"
export GOCACHE="$LOCAL_DIR/cache/go-build"
export STATICCHECK_CACHE="$LOCAL_DIR/cache/staticcheck"
export npm_config_cache="$LOCAL_DIR/cache/npm"
export UV_CACHE_DIR="$LOCAL_DIR/cache/uv"
export UV_PYTHON_DOWNLOADS=never
if [[ -f "$LOCAL_DIR/env.sh" ]]; then source "$LOCAL_DIR/env.sh"; fi

find_zed() {
    if command -v zed >/dev/null 2>&1; then
        command -v zed
    elif [[ -x /Applications/Zed.app/Contents/MacOS/cli ]]; then
        printf '%s\n' /Applications/Zed.app/Contents/MacOS/cli
    else
        echo "Install Zed first." >&2
        return 1
    fi
}
