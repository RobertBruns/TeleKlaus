#!/bin/sh
set -eu

if [ -n "${CI_COMMIT:-}" ]; then
    revision=$(printf '%.7s' "$CI_COMMIT")
else
    revision=$(git -C "$SRCROOT" rev-parse --short HEAD 2>/dev/null || true)
fi

mkdir -p "$(dirname "$SCRIPT_OUTPUT_FILE_0")"
printf '%s\n' "$revision" > "$SCRIPT_OUTPUT_FILE_0"
