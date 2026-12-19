#!/bin/sh
# Architectuurcontrole van AIMM (regels A1-A5). Zonder argument de projectmap, anders de opgegeven map
# met dezelfde opbouw. Status 0 alleen als alle regels volledig draaiden en niets vonden.
# De controle draait in het backend-image, zonder netwerk en met alleen-lezen mappen; de host heeft
# daarvoor alleen Docker nodig.
set -eu
doel=$(cd "${1:-.}" && pwd)
cd "$(dirname "$0")/.."
image=$(docker build -q backend)
exec docker run --rm --network none -v "$PWD/scripts/architectuur:/controle:ro" -v "$doel:/doel:ro" \
    "$image" .venv/bin/python -I /controle/controle.py /doel
