#!/bin/sh
# Vergelijk per onderneming van een selectie uit de gedeelde broncache de uitkomsten van de werkmap
# met die van een referentiecommit. Gebruik: sh scripts/vergelijk.sh <commit> [<lijst> <sha256>]
# Zonder lijstkeuze geldt de standaardlijst uit cachemap.sh, dat ook bepaalt waar de cache staat.
# De vergelijking draait in het api-image zonder netwerk en zonder database, met de cache alleen-lezen gekoppeld.
# Beide codeversies gaan via stdin mee en verdwijnen met de container. Alleen de huidige Opslag leest en
# controleert de selectie.
# Met AIMM_REKENUITVOER=1 volgt aan het eind ook de rekenuitvoer van beide versies, voor een bronproef.
# Is alles gelijk, dan staat alleen `huidig` erin; die geldt dan ook voor de referentie.
set -eu
gebruik="Gebruik: sh scripts/vergelijk.sh <referentiecommit> [<lijst> <sha256>]"
ref=${1:?$gebruik}
[ "$#" = 1 ] || [ "$#" = 3 ] || { echo "$gebruik" >&2; exit 2; }
cd "$(dirname "$0")/.."
. scripts/cachemap.sh
selectie=${2:-$standaardlijst}
sha256=${3:-$standaardsha}
git rev-parse -q --verify "$ref^{commit}" >/dev/null || { echo "Onbekende commit: $ref" >&2; exit 2; }
case $selectie in */*|.*|'') echo "Ongeldige lijst: $selectie" >&2; exit 2 ;; esac
map=$(mktemp -d)
trap 'rm -rf "$map"' EXIT
mkdir -p "$map/referentie" "$map/huidig"
git archive "$ref" backend/aimm | tar -x -C "$map/referentie" --strip-components=1
tar -C backend --exclude=__pycache__ -cf - aimm | tar -x -C "$map/huidig"
cp scripts/vergelijk.py "$map/"
# Alles wat de vergelijking van de werkmap gebruikt: dezelfde bestanden als hierboven gekopieerd,
# ook nieuwe en door Git genegeerde, plus de vergelijkingscode en dit script.
lokaal=$(git status --porcelain --untracked-files=all --ignored -- backend/aimm scripts/vergelijk.py \
    scripts/vergelijk.sh scripts/cachemap.sh ':(exclude,glob)backend/aimm/**/__pycache__/**')
echo "Referentie $(git rev-parse "$ref"), werkmap $(git rev-parse HEAD)${lokaal:+ met lokale wijzigingen:}"
[ -z "$lokaal" ] || printf '%s\n' "$lokaal" | sed 's/^/  /'

echo "Broncache $cache"
image=$(docker build -q backend)
status=0
tar -C "$map" -cf - . |
    docker run -i --rm --memory 5g --network none --mount "$koppeling" -e AIMM_REKENUITVOER "$image" sh -ec \
    'mkdir -p /tmp/v && tar -C /tmp/v -xf - && exec .venv/bin/python /tmp/v/vergelijk.py /tmp/v "$0" "$1" "$2"' \
    "$koppelpunt" "$selectie" "$sha256" || status=$?
echo "Exitstatus $status"
exit "$status"
