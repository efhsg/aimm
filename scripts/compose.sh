#!/bin/sh
# Gebruik de .env van deze projectmap, ook als de runner zelf in Compose draait.
# De API koppelt de gedeelde broncache: in de hoofdmap met schrijfrecht, in de testomgeving van een worktree alleen-lezen.
# Elke andere map wordt geweigerd, want alleen die koppeling houdt een worktree tegen.
set -eu
cd "$(dirname "$0")/.."
unset COMPOSE_PROJECT_NAME COMPOSE_FILE COMPOSE_PROFILES AIMM_WEB_PORT DB_WACHTWOORD CODEX_VOLUME CODEX_EXTERN
unset AIMM_API_KEY AIMM_HOSTNAME AIMM_PRIVATE_ORIGIN AIMM_LOCAL_TRUST AIMM_SESSION_DAYS AIMM_BRONCACHE AIMM_CLAUDE_TOKEN
. scripts/testomgeving.sh
. scripts/cachemap.sh
export AIMM_BRONCACHE="$cache"
if testomgeving; then
    exec docker compose -p "$project" -f compose.yaml -f compose.broncache.yaml "$@"
fi
hoofdmap || {
    echo "Geweigerd: dit is niet de hoofdmap en ook geen worktree met een eigen COMPOSE_PROJECT_NAME in .env." >&2
    exit 1
}
exec docker compose "$@"
