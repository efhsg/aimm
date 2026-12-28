#!/bin/sh
# De controle van AIMM: gebruikt door de lus van PromptManager en door release.sh.
# Alles draait in de images van het project; de host heeft alleen Docker nodig.
# Slaagt zij in een werkmap met Git, dan legt zij vast dat deze inhoud is gecontroleerd (scripts/bewijs.sh).
set -eu
cd "$(dirname "$0")/.."
uitvoer=$(mktemp)
# De inhoud vóór de controle. Verandert zij terwijl de controle loopt, dan is niets bewezen.
vooraf=$([ ! -e .git ] || sh scripts/bewijs.sh 2>/dev/null) || vooraf=
trap '[ -z "${db:-}" ] || docker rm -f "$db" >/dev/null; rm -f "$uitvoer"' EXIT
trap 'exit 1' HUP INT TERM

# De frontend-types draaien tegelijk met de backendtests, met de afhankelijkheden uit het deps-image. De bron gaat via
# stdin, want de Docker-proxy van de Loop staat geen koppeling van mappen toe. Hun uitvoer volgt na die van de backend.
(
    deps=$(docker build -q --target deps frontend)
    tar -C frontend --exclude=./node_modules --exclude=./.next -cf - . |
        docker run -i --rm --network none "$deps" sh -ec 'tar -xf - && pnpm exec next typegen && pnpm exec tsc --noEmit'
) >"$uitvoer" 2>&1 &
frontend=$!

backendtests() {
    backend='uv run --locked python -m compileall -q aimm && uv run --locked pytest'
    if [ -f .git ] && grep -q '^COMPOSE_PROJECT_NAME=.' .env 2>/dev/null; then
        # In de Loop draait dezelfde suite op het eigen Compose-netwerk, inclusief PostgreSQL.
        sh scripts/compose.sh run --build --rm -T api sh -ec "export AIMM_TEST_DATABASE_URL=\$DATABASE_URL; $backend"
        return
    fi
    # Elders, ook in de release, met een lege wegwerpdatabase. Zij heeft geen netwerk; de tests delen haar localhost.
    # Zo is de database van de belegger onbereikbaar. De gegevens staan in het geheugen en verdwijnen met de container.
    api=$(docker build -q backend) || return 1
    postgres=$(sed -n 's/^ *image: \(postgres:.*\)$/\1/p' compose.yaml | head -n 1)
    db=$(docker run -d --network none --tmpfs /var/lib/postgresql -e POSTGRES_USER=aimm -e POSTGRES_HOST_AUTH_METHOD=trust "$postgres") ||
        { echo "De testdatabase start niet; de databasetests zijn niet gedraaid." >&2; return 1; }
    poging=0
    until docker exec "$db" pg_isready -q -h 127.0.0.1 -U aimm 2>/dev/null; do
        poging=$((poging + 1))
        [ "$poging" -lt 60 ] || { echo "De testdatabase antwoordt niet; de databasetests zijn niet gedraaid." >&2; return 1; }
        sleep 1
    done
    # De app weigert te laden zonder sleutel en adres. Dit zijn proefwaarden, nooit die uit .env.
    docker run --rm --network "container:$db" -e AIMM_API_KEY="$(printf '%064d' 0)" -e AIMM_WEB_ORIGIN=http://127.0.0.1:8504 \
        -e AIMM_TEST_DATABASE_URL=postgresql://aimm@127.0.0.1/aimm "$api" sh -ec "$backend"
}

# Beide uitslagen in één keer: een fout in de backend verbergt een fout in de types niet.
status=0
backendtests || status=1
wait "$frontend" || { status=1; echo "De typecontrole van de frontend is mislukt." >&2; }
cat "$uitvoer"
[ "$status" -eq 0 ] || exit 1

# Een uitgepakte kopie zonder Git legt niets vast; daar doet release.sh dat. Lukt het vastleggen niet, dan
# controleert de release opnieuw.
if [ -n "$vooraf" ] && [ "$vooraf" = "$(sh scripts/bewijs.sh 2>/dev/null)" ]; then
    mkdir -p "${vooraf%/*}" && touch "$vooraf" || true
fi
