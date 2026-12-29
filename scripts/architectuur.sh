#!/bin/sh
# Architectuurcontrole van AIMM (regels A1-A6). Zonder argument de projectmap, anders de opgegeven map
# met dezelfde opbouw. Status 0 alleen als alle regels volledig draaiden en niets vonden.
# De controle draait in het backend-image, zonder netwerk; de host heeft daarvoor alleen Docker nodig.
# Controle en doelmap gaan via stdin, want de Docker-proxy van de Loop staat geen koppeling van mappen toe.
# Alleen A1 gebruikt ook de Python-scripts direct onder scripts/ van de doelmap, alleen A6 de schermcode onder frontend/app.
set -eu
doel=$(cd "${1:-.}" && pwd)
cd "$(dirname "$0")/.."
image=$(docker build -q backend)
# De scriptnamen gaan met een nulteken gescheiden naar tar, zodat ook namen met spaties meegaan.
{ [ ! -d "$doel/scripts" ] || (cd "$doel" && find scripts -maxdepth 1 -type f -name '*.py' -print0)
  [ ! -d "$doel/frontend/app" ] || (cd "$doel" && find frontend/app -type f \( -name '*.ts' -o -name '*.tsx' \) -print0); } |
    tar --exclude=__pycache__ -cf - -C scripts architectuur -C "$doel" backend/aimm --null -T - |
    docker run -i --rm --network none "$image" sh -ec \
    'mkdir /tmp/w && tar -xf - -C /tmp/w && exec .venv/bin/python -I /tmp/w/architectuur/controle.py /tmp/w'
