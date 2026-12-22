# Alleen dit fragment bepaalt of deze map een eigen testomgeving van een worktree heeft: geen hoofdmap en een
# eigen projectnaam in de lokale .env, niet leeg en niet aimm. Alleen zo'n omgeving koppelt de broncache.
testomgeving() {
    hoofdmap=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || return 1
    [ "$(git rev-parse --show-toplevel)" != "$(dirname "$hoofdmap")" ] || return 1
    project=$(sed -n 's/^COMPOSE_PROJECT_NAME=//p' .env 2>/dev/null | tail -n 1)
    [ -n "$project" ] && [ "$project" != aimm ]
}
