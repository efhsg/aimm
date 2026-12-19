#!/bin/sh
# Architectuurcontrole van AIMM (regels A1-A5). Zonder argument de projectmap, anders de opgegeven map
# met dezelfde opbouw. Status 0 alleen als alle regels volledig draaiden en niets vonden.
# De controle draait in het backend-image, zonder netwerk; de host heeft daarvoor alleen Docker nodig.
# Controle en doelmap gaan via stdin, want de Docker-proxy van de Loop staat geen koppeling van mappen toe.
set -eu
doel=$(cd "${1:-.}" && pwd)
cd "$(dirname "$0")/.."
image=$(docker build -q backend)
tar --exclude=__pycache__ -cf - -C scripts architectuur -C "$doel" backend/aimm |
    docker run -i --rm --network none "$image" sh -ec \
    'mkdir /tmp/w && tar -xf - -C /tmp/w && exec .venv/bin/python -I /tmp/w/architectuur/controle.py /tmp/w'
