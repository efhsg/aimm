#!/bin/sh
# Vergelijk per onderneming van een selectie uit de gedeelde broncache de uitkomsten van de werkmap
# met die van een referentiecommit. Gebruik: sh scripts/vergelijk.sh <commit> [<lijst> <sha256>]
# Zonder lijstkeuze gelden loop-65 en haar oorspronkelijke SHA-256. Waar de cache staat, bepaalt cachemap.sh.
# De vergelijking draait in het api-image zonder netwerk en zonder database. Docker ziet de paden van
# de runner niet; beide versies en de bestanden van de selectie gaan daarom via stdin mee en verdwijnen
# met de container. Daar is de set alleen-lezen en leest en controleert alleen de huidige Opslag haar.
# Met AIMM_REKENUITVOER=1 volgt aan het eind ook de rekenuitvoer van beide versies, voor een bronproef.
set -eu
gebruik="Gebruik: sh scripts/vergelijk.sh <referentiecommit> [<lijst> <sha256>]"
ref=${1:?$gebruik}
[ "$#" = 1 ] || [ "$#" = 3 ] || { echo "$gebruik" >&2; exit 2; }
selectie=${2:-loop-65}
sha256=${3:-6ff48256e093c5b4eb25339391db2c4c37bacb023ad436536857ff88615cbdcd}
cd "$(dirname "$0")/.."
git rev-parse -q --verify "$ref^{commit}" >/dev/null || { echo "Onbekende commit: $ref" >&2; exit 2; }
case $selectie in */*|.*|'') echo "Ongeldige lijst: $selectie" >&2; exit 2 ;; esac
. scripts/cachemap.sh
# De bestanden van de selectie staan in haar controlebestand; Opslag controleert ze in de container.
lijst=$cache/selecties/$selectie.sha256
[ -r "$lijst" ] || { echo "Ontbreekt: $lijst" >&2; exit 1; }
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
{ tar -C "$map" -cf - . && cut -c67- "$lijst" | tar -C "$cache" --dereference --transform 's,^,cache/,' -cf - -T - ; } |
    docker run -i --rm --network none -e AIMM_REKENUITVOER "$image" sh -ec \
    'mkdir -p /tmp/v/cache && tar -C /tmp/v -xif - && chmod -R a-w /tmp/v/cache &&
     exec .venv/bin/python /tmp/v/vergelijk.py /tmp/v "$0" "$1"' "$selectie" "$sha256" || status=$?
echo "Exitstatus $status"
exit "$status"
