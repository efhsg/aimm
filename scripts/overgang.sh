#!/bin/sh
# De eenmalige overgang van het eigen volume van de app naar de gedeelde broncache, op de host (README, "Overgang").
# Gebruik: sh scripts/overgang.sh voorbereiden|overnemen|registreren|vergelijken|opruimen [akkoord]|herstelproef
# Vóór de release: voorbereiden en overnemen; de draaiende app merkt daar niets van.
# Direct na de release: overnemen, registreren, vergelijken, herstelproef, opruimen en na akkoord `opruimen akkoord`.
set -eu
stap=${1:-}
cd "$(dirname "$0")/.."
. scripts/cachemap.sh
project=${AIMM_OVERGANG_PROJECT:-aimm}
api=$project-api-1
stop() { echo "Gestopt: $*" >&2; exit 1; }
[ -d "$cache" ] || stop "de gedeelde broncache $cache staat niet op deze host"

case $stap in
voorbereiden)
    # De bestaande back-up omvat vóór de release de database, het volume en via de host ook de cache.
    systemctl --user start aimm-backup.service || stop "de back-up is mislukt; er is niets gewijzigd"
    exec sh scripts/cacherechten.sh ;;
overnemen|registreren|vergelijken)
    [ "$stap" = overnemen ] || docker inspect -f "{{range .Mounts}}{{.Destination}} {{.RW}} {{end}}" "$api" | grep -q "$koppelpunt true" ||
        stop "$api gebruikt de gedeelde broncache nog niet; doe eerst de release"
    docker volume inspect "${project}_bronnen" >/dev/null || stop "het oude volume ${project}_bronnen bestaat niet"
    DATABASE_URL=$(docker exec "$api" printenv DATABASE_URL)
    export DATABASE_URL
    image=$(docker build -q backend)
    # `overnemen` leest alleen in de database; het oude volume is altijd alleen-lezen.
    exec docker run -i --rm --cap-drop ALL --network "${project}_default" -e DATABASE_URL \
        --mount "type=bind,source=$cache,target=$koppelpunt" --mount "type=volume,source=${project}_bronnen,target=/oud/bronnen,readonly" \
        "$image" .venv/bin/python - "$stap" < scripts/overgang.py ;;
opruimen)
    # Alleen de app op main ruimt op, met de cache en de database die zij zelf gebruikt.
    exec docker exec -i "$api" .venv/bin/python - opruimen "${2:-}" < scripts/overgang.py ;;
herstelproef)
    systemctl --user start aimm-backup.service || stop "de back-up is mislukt"
    exec sh scripts/herstelproef.sh ;;
*) sed -n 3p "$0" | cut -c3- >&2; exit 2 ;;
esac
