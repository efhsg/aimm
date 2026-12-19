#!/bin/sh
# Architectuurcontrole van AIMM (regels A1-A5). Zonder argument de projectmap, anders de opgegeven map
# met dezelfde opbouw. Status 0 alleen als alle regels volledig draaiden en niets vonden.
set -eu
doel=$(cd "${1:-.}" && pwd)
cd "$(dirname "$0")/.."
exec uv run --quiet --locked --project backend python -I scripts/architectuur/controle.py "$doel"
