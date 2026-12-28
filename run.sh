#!/bin/zsh
set -euo pipefail
cd "${0:A:h}"
./build.sh
open London.app
