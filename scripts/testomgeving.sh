# Alleen dit fragment bepaalt of deze map een eigen testomgeving van een worktree heeft: geen hoofdmap en een
# eigen projectnaam in de lokale .env, niet leeg en niet aimm. Zo'n omgeving koppelt de broncache alleen-lezen.
# Compose leest .env anders dan sed (aanhalingstekens, commentaar, `export`, verwijzingen). Daarom telt alleen
# precies één regel die de naam noemt, letterlijk in de vorm van een Compose-projectnaam; scripts/compose.sh
# geeft die naam met -p door, zodat Compose geen andere kan kiezen. Al het andere geldt als geen testomgeving.
hoofdmap() {
    gemeen=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || return 1
    [ "$(git rev-parse --show-toplevel)" = "$(dirname "$gemeen")" ]
}

testomgeving() {
    git rev-parse --git-common-dir >/dev/null 2>&1 && ! hoofdmap || return 1
    [ "$(grep -c COMPOSE_PROJECT_NAME .env 2>/dev/null)" = 1 ] || return 1
    project=$(sed -n 's/^COMPOSE_PROJECT_NAME=\([a-z0-9][a-z0-9_-]*\)$/\1/p' .env)
    [ -n "$project" ] && [ "$project" != aimm ]
}

# Zet `api` op de draaiende API-container van deze testomgeving, met de gedeelde broncache alleen-lezen
# gekoppeld; `cache`, `standaardlijst` en `standaardsha` komen mee. Anders stopt de aanroeper met de reden.
testapi() {
    testomgeving || {
        echo "Geweigerd: dit kan alleen in de eigen testomgeving van een worktree, met een eigen" \
             "COMPOSE_PROJECT_NAME in .env (niet leeg en niet aimm). Er is niets gewijzigd." >&2
        exit 1
    }
    . scripts/cachemap.sh
    # Een draaiende container houdt de koppeling van haar start. Alleen een API die de gekozen cache
    # alleen-lezen koppelt, telt.
    api=$(sh scripts/compose.sh ps -q api)
    [ -n "$api" ] || { echo "Ontbreekt: de API draait niet. Start haar met sh scripts/compose.sh up -d --wait." >&2; exit 1; }
    gekoppeld=$(docker inspect -f "{{range .Mounts}}{{if eq .Destination \"$koppelpunt\"}}{{.Source}} {{.RW}}{{end}}{{end}}" "$api")
    [ "$gekoppeld" = "$cache false" ] || {
        echo "Geweigerd: de draaiende API koppelt ${gekoppeld:-geen broncache} op $koppelpunt, gekozen is $cache" \
             "(alleen-lezen). Start haar opnieuw met sh scripts/compose.sh up -d --wait. Er is niets gewijzigd." >&2
        exit 1
    }
}
