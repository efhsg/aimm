#!/bin/sh
# De eenmalige overgang van het eigen volume van de app naar de gedeelde broncache, op de host (README, "Overgang").
# Gebruik: sh scripts/overgang.sh voorbereiden|overnemen|registreren|vergelijken|opruimen [akkoord]|herstelproef|terug
# Vóór de release: voorbereiden, overnemen en vergelijken; de draaiende app merkt daar niets van.
# Direct na de release: overnemen, registreren, vergelijken, opruimen, na akkoord `opruimen akkoord` en dan herstelproef.
# Wijkt een aandeel dan af van de vastgelegde uitgangssituatie, dan start de vorige versie met de oude opslag (`terug`).
set -eu
stap=${1:-}
cd "$(dirname "$0")/.."
. scripts/cachemap.sh
project=${AIMM_OVERGANG_PROJECT:-aimm}
api=$project-api-1 vorige=$project-api:voor-overgang
stop() { echo "Gestopt: $*" >&2; exit 1; }
[ -d "$cache" ] || stop "de gedeelde broncache $cache staat niet op deze host"

op_broncache() { docker inspect -f "{{range .Mounts}}{{.Destination}} {{.RW}} {{end}}" "$api" | grep -q "$koppelpunt true"; }
nieuwe_versie() { op_broncache || stop "$api gebruikt de gedeelde broncache niet; doe eerst de release"; }

# Eén stap van overgang.py. Alleen `terugzetten` schrijft in het oude volume.
python() {
    docker volume inspect "${project}_bronnen" >/dev/null || stop "het oude volume ${project}_bronnen bestaat niet"
    DATABASE_URL=$(docker exec "$api" printenv DATABASE_URL)
    export DATABASE_URL
    image=$(docker build -q backend)
    [ "$1" = terugzetten ] && oud= || oud=,readonly
    docker run -i --rm --cap-drop ALL --network "${project}_default" -e DATABASE_URL \
        --mount "type=bind,source=$cache,target=$koppelpunt" --mount "type=volume,source=${project}_bronnen,target=/oud/bronnen$oud" \
        "$image" .venv/bin/python - "$1" < scripts/overgang.py
}

# De uitgangssituatie blijft staan. Daardoor ruimt ook een latere start van de nieuwe versie niets op.
terug() {
    docker image inspect "$vorige" >/dev/null || stop "de vorige versie $vorige ontbreekt"
    python terugzetten || echo "Let op: niet elk bestand kon terug; zie hierboven." >&2
    sh scripts/compose.sh -f compose.yaml -f compose.terug.yaml up -d --no-build --no-deps --wait api
    ! op_broncache || stop "$api gebruikt nog steeds de gedeelde broncache"
    echo "De vorige versie draait weer op de oude opslag. Er wordt niets opgeruimd."
}

# Bij een verschil (status 3) gaat de app na de release terug naar de oude opslag.
bewaakt() {
    status=0
    "$@" || status=$?
    [ "$status" != 3 ] || if op_broncache; then terug; else echo "De app gebruikt nog de oude opslag. Geef niet vrij." >&2; fi
    [ "$status" = 0 ] || [ "$status" = 3 ] || ! op_broncache ||
        echo "De stap is niet voltooid. Herhaal haar, of ga terug met: sh scripts/overgang.sh terug" >&2
    exit "$status"
}

case $stap in
voorbereiden)
    ! op_broncache || stop "$api gebruikt de gedeelde broncache al; de uitgangssituatie van vóór de release blijft gelden"
    # De bestaande back-up omvat vóór de release de database, het volume en via de host ook de cache.
    systemctl --user start aimm-backup.service || stop "de back-up is mislukt; er is niets gewijzigd"
    sh scripts/cacherechten.sh
    docker tag "$(docker inspect -f '{{.Image}}' "$api")" "$vorige"
    python vastleggen ;;
overnemen) python "$stap" ;;
registreren) nieuwe_versie; python "$stap" ;;
vergelijken) bewaakt python "$stap" ;;
opruimen)
    # Alleen de app op main ruimt op, met de cache en de database die zij zelf gebruikt.
    nieuwe_versie
    in_app() { docker exec -i "$api" .venv/bin/python - opruimen "$1" < scripts/overgang.py; }
    bewaakt in_app "${2:-}" ;;
herstelproef)
    nieuwe_versie
    # Tot het opruimen noemt de database ook oude leveringen die bewust niet zijn overgenomen. De back-up keurt dat terecht af.
    [ ! -e "$cache/overgang" ] || stop "de overgang is niet afgerond; doe eerst opruimen akkoord"
    systemctl --user start aimm-backup.service || stop "de back-up is mislukt"
    exec sh scripts/herstelproef.sh ;;
terug) op_broncache || stop "$api draait al op de oude opslag"; terug ;;
*) sed -n 3p "$0" | cut -c3- >&2; exit 2 ;;
esac
