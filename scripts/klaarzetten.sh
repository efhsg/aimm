#!/bin/sh
# Zet in de eigen testomgeving van deze worktree ondernemingen uit de standaardlijst klaar, zonder bronvraag.
# Gebruik: sh scripts/klaarzetten.sh <noteringscode>...   bijvoorbeeld AD.AS SHEL.LSE NKE.US
# De API moet draaien (sh scripts/compose.sh up -d --build --wait) en koppelt de broncache alleen-lezen.
# In de hoofdmap, of zonder eigen projectnaam in .env, stopt de opdracht zonder Compose aan te roepen.
set -eu
[ "$#" -gt 0 ] || { sed -n 3p "$0" | cut -c3- >&2; exit 2; }
cd "$(dirname "$0")/.."
. scripts/testomgeving.sh
testomgeving || {
    echo "Geweigerd: klaarzetten kan alleen in de eigen testomgeving van een worktree, met een eigen" \
         "COMPOSE_PROJECT_NAME in .env (niet leeg en niet aimm). Er is niets gewijzigd." >&2
    exit 1
}
. scripts/cachemap.sh
exec sh scripts/compose.sh exec -T api .venv/bin/python -c \
    'import sys; from aimm.app import zet_klaar; sys.exit(zet_klaar(*sys.argv[1:]))' \
    "$standaardlijst" "$standaardsha" "$@"
