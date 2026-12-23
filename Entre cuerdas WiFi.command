#!/bin/zsh
# Doble clic en Finder. Ctrl+C en Terminal desactiva el acceso por wifi.
set -eu
cd -- "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH:$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/bin/override"
exec python3 entre_cuerdas_wifi.py "$@"
