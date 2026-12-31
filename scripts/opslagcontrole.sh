#!/bin/sh
# Controleer na een bouw dat Opslag de jaarcijfers en analyse-uitkomst van elke levering van de standaardlijst
# en van de gekozen leveringen uit het register als JSON kan bewaren, met de code van de werkmap.
# Gebruik: sh scripts/opslagcontrole.sh [--bij-wijziging | <lijst> <sha256>]
# Draait in het api-image zonder netwerk en zonder database; de cache is alleen-lezen gekoppeld (cachemap.sh).
# Groen betekent verwerkt en omzetbaar, ook als bedragen veranderen; of dat klopt, beoordelen review en bronproef.
set -eu
cd "$(dirname "$0")/.."

# De controle leest jaarleveringen. De opvraag en normalisatie van noteringsprijzen staan daar los van.
# Gedeelde code (ook analyse/prijs.py) telt wel. Bij twijfel draait de volledige controle.
ongewijzigd() {
    start=$(git rev-parse --git-path aimm-start) && [ -f "$start" ] &&
        read -r basis < "$start" && git merge-base --is-ancestor "$basis" HEAD || return 1
    nieuw=$(git ls-files --others --exclude-standard -- backend scripts) || return 1
    [ -z "$nieuw" ] || return 1
    git diff --quiet "$basis" -- backend scripts .ai/loop.json .promptmanager \
        ':!backend/tests' ':!backend/aimm/app.py' ':!backend/aimm/normalisatie/__init__.py' \
        ':!backend/aimm/normalisatie/prijs.py' ':!backend/aimm/normalisatie/lezers/prijs.py' \
        ':!backend/aimm/analyse/koerskaart.py' ':!backend/aimm/analyse/prijskaart.py' &&
        git diff --quiet -I '^from \.prijs import [a-zA-Z0-9_ (),]+$' "$basis" -- backend/aimm/normalisatie/__init__.py
}

if [ "$#" = 1 ] && [ "$1" = --bij-wijziging ]; then
    if ongewijzigd; then
        echo "Opslagcontrole overgeslagen: de verwerking van jaarleveringen is ongewijzigd sinds $basis."
        exit 0
    fi
    shift
fi
[ "$#" = 0 ] || [ "$#" = 2 ] || { sed -n 4p "$0" | cut -c3- >&2; exit 2; }
. scripts/cachemap.sh
lijst=${1:-$standaardlijst}
sha256=${2:-$standaardsha}
echo "Werkmap $(git rev-parse HEAD)$(git status --porcelain -- backend/aimm scripts/opslagcontrole.py | grep -q . && echo ' met lokale wijzigingen'), broncache $cache"
image=$(docker build -q backend)
docker run -i --rm --memory 4g --network none --mount "$koppeling" "$image" \
    .venv/bin/python - "$koppelpunt" "$lijst" "$sha256" < scripts/opslagcontrole.py
