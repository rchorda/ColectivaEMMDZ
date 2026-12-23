#!/bin/zsh
# Doble clic en Finder. El servidor termina con Ctrl+C en esta ventana.
set -eu
cd -- "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH:$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/bin/override"
exec python3 entre_cuerdas_local.py --abrir "$@"
