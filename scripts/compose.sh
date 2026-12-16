#!/bin/sh
# Gebruik de .env van deze projectmap, ook als de runner zelf in Compose draait.
set -eu
cd "$(dirname "$0")/.."
unset COMPOSE_PROJECT_NAME COMPOSE_FILE COMPOSE_PROFILES AIMM_WEB_PORT DB_WACHTWOORD CODEX_VOLUME CODEX_EXTERN
unset AIMM_API_KEY AIMM_HOSTNAME AIMM_PRIVATE_ORIGIN AIMM_LOCAL_TRUST AIMM_SESSION_DAYS
exec docker compose "$@"
