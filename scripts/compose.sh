#!/bin/sh
# Gebruik de .env van deze projectmap, ook als de runner zelf in Compose draait.
# Alleen in de eigen testomgeving van een worktree koppelt de API de gedeelde broncache alleen-lezen.
set -eu
cd "$(dirname "$0")/.."
unset COMPOSE_PROJECT_NAME COMPOSE_FILE COMPOSE_PROFILES AIMM_WEB_PORT DB_WACHTWOORD CODEX_VOLUME CODEX_EXTERN
unset AIMM_API_KEY AIMM_HOSTNAME AIMM_PRIVATE_ORIGIN AIMM_LOCAL_TRUST AIMM_SESSION_DAYS AIMM_BRONCACHE
. scripts/testomgeving.sh
if testomgeving; then
    . scripts/cachemap.sh
    export AIMM_BRONCACHE="$cache"
    exec docker compose -p "$project" -f compose.yaml -f compose.broncache.yaml "$@"
fi
exec docker compose "$@"
