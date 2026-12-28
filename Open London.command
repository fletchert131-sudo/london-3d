#!/bin/zsh
set -euo pipefail
app="${0:A:h}/London.app"
if (( $# )); then
    exec "$app/Contents/MacOS/London" "$@"
fi
exec /usr/bin/open -n "$app"
