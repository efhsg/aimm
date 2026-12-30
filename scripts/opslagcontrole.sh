#!/bin/sh
# Controleer na een bouw dat Opslag de jaarcijfers en analyse-uitkomst van elke levering van de standaardlijst
# en van de gekozen leveringen uit het register als JSON kan bewaren, met de code van de werkmap. Gebruik: sh scripts/opslagcontrole.sh [<lijst> <sha256>]
# Draait in het api-image zonder netwerk en zonder database; de cache is alleen-lezen gekoppeld (cachemap.sh).
# Groen betekent verwerkt en omzetbaar, ook als bedragen veranderen; of dat klopt, beoordelen review en bronproef.
set -eu
[ "$#" = 0 ] || [ "$#" = 2 ] || { sed -n 3p "$0" | cut -c3- >&2; exit 2; }
cd "$(dirname "$0")/.."
. scripts/cachemap.sh
lijst=${1:-$standaardlijst}
sha256=${2:-$standaardsha}
echo "Werkmap $(git rev-parse HEAD)$(git status --porcelain -- backend/aimm scripts/opslagcontrole.py | grep -q . && echo ' met lokale wijzigingen'), broncache $cache"
image=$(docker build -q backend)
docker run -i --rm --memory 4g --network none --mount "$koppeling" "$image" \
    .venv/bin/python - "$koppelpunt" "$lijst" "$sha256" < scripts/opslagcontrole.py
