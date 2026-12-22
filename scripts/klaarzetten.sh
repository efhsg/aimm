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
# Een draaiende container houdt de koppeling van haar start. Klaarzetten gebruikt alleen een API die de
# gekozen cache alleen-lezen koppelt, en draait in precies die container.
api=$(sh scripts/compose.sh ps -q api)
[ -n "$api" ] || { echo "Ontbreekt: de API draait niet. Start haar met sh scripts/compose.sh up -d --wait." >&2; exit 1; }
gekoppeld=$(docker inspect -f "{{range .Mounts}}{{if eq .Destination \"$koppelpunt\"}}{{.Source}} {{.RW}}{{end}}{{end}}" "$api")
[ "$gekoppeld" = "$cache false" ] || {
    echo "Geweigerd: de draaiende API koppelt ${gekoppeld:-geen broncache} op $koppelpunt, gekozen is $cache" \
         "(alleen-lezen). Start haar opnieuw met sh scripts/compose.sh up -d --wait. Er is niets gewijzigd." >&2
    exit 1
}
exec docker exec -i "$api" .venv/bin/python -c \
    'import sys; from aimm.app import zet_klaar; sys.exit(zet_klaar(*sys.argv[1:]))' \
    "$standaardlijst" "$standaardsha" "$@"
