#!/bin/sh
# Vergelijk per onderneming van een selectie uit de gedeelde broncache de uitkomsten van de werkmap
# met die van een referentiecommit. Gebruik: sh scripts/vergelijk.sh <commit>
# Alleen dit script bepaalt waar de set staat: de ontwikkelhost en de PromptManager-runner lezen
# dezelfde cache via een eigen pad; AIMM_CACHE kiest een andere map, bijvoorbeeld een tijdelijke kopie.
# De vergelijking draait in het api-image zonder netwerk en zonder database. Docker ziet de paden van
# de runner niet; beide versies en de bestanden van de selectie gaan daarom via stdin mee en verdwijnen
# met de container. Daar is de set alleen-lezen en leest en controleert alleen de huidige Opslag haar.
# Met AIMM_REKENUITVOER=1 volgt aan het eind ook de rekenuitvoer van beide versies, voor een bronproef.
set -eu
ref=${1:?Gebruik: sh scripts/vergelijk.sh <referentiecommit>}
selectie=loop-65
sha256=6ff48256e093c5b4eb25339391db2c4c37bacb023ad436536857ff88615cbdcd
cd "$(dirname "$0")/.."
git rev-parse -q --verify "$ref^{commit}" >/dev/null || { echo "Onbekende commit: $ref" >&2; exit 2; }
cache=${AIMM_CACHE:-}
for kandidaat in /opt/dev/aim/aimm-cache /projects/aim/aimm-cache; do
    [ -n "$cache" ] || [ ! -d "$kandidaat" ] || cache=$kandidaat
done
[ -n "$cache" ] && [ -d "$cache" ] || { echo "Ontbreekt: de gedeelde broncache is niet bereikbaar" >&2; exit 1; }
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
    scripts/vergelijk.sh ':(exclude,glob)backend/aimm/**/__pycache__/**')
echo "Referentie $(git rev-parse "$ref"), werkmap $(git rev-parse HEAD)${lokaal:+ met lokale wijzigingen:}"
[ -z "$lokaal" ] || printf '%s\n' "$lokaal" | sed 's/^/  /'

echo "Broncache $cache"
image=$(docker build -q backend)
status=0
{ tar -C "$map" -cf - . && cut -c67- "$lijst" | tar -C "$cache" --transform 's,^,cache/,' -cf - -T - ; } |
    docker run -i --rm --network none -e AIMM_REKENUITVOER "$image" sh -ec \
    'mkdir -p /tmp/v/cache && tar -C /tmp/v -xif - && chmod -R a-w /tmp/v/cache &&
     exec .venv/bin/python /tmp/v/vergelijk.py /tmp/v "$0" "$1"' "$selectie" "$sha256" || status=$?
echo "Exitstatus $status"
exit "$status"
