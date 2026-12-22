# Alleen dit fragment bepaalt of deze map een eigen testomgeving van een worktree heeft: geen hoofdmap en een
# eigen projectnaam in de lokale .env, niet leeg en niet aimm. Alleen zo'n omgeving koppelt de broncache.
# Compose leest .env anders dan sed (aanhalingstekens, commentaar, `export`, verwijzingen). Daarom telt alleen
# precies één regel die de naam noemt, letterlijk in de vorm van een Compose-projectnaam; scripts/compose.sh
# geeft die naam met -p door, zodat Compose geen andere kan kiezen. Al het andere geldt als geen testomgeving.
testomgeving() {
    hoofdmap=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || return 1
    [ "$(git rev-parse --show-toplevel)" != "$(dirname "$hoofdmap")" ] || return 1
    [ "$(grep -c COMPOSE_PROJECT_NAME .env 2>/dev/null)" = 1 ] || return 1
    project=$(sed -n 's/^COMPOSE_PROJECT_NAME=\([a-z0-9][a-z0-9_-]*\)$/\1/p' .env)
    [ -n "$project" ] && [ "$project" != aimm ]
}
