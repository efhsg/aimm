#!/bin/sh
# Zonder argumenten alleen de toegangssleutel. PromptManager geeft worktreenaam en poort mee.
set -eu
cd "$(dirname "$0")/.."
umask 077
waarde() { sed -n "s/^$1=//p" "$2" 2>/dev/null | tail -n 1; }

aanvullen() {
    [ -n "$2" ] && [ -z "$(waarde "$1" .env)" ] || return 0
    if [ -f .env ] && grep -q "^$1=" .env; then sed -i "/^$1=/d" .env; fi
    if [ -s .env ] && [ -n "$(tail -c 1 .env)" ]; then printf '\n' >> .env; fi
    printf '%s=%s\n' "$1" "$2" >> .env
}

geheim() {
    sleutel=$(od -An -N32 -tx1 /dev/urandom | tr -d ' \n')
    [ "${#sleutel}" = 64 ] || exit 1
    aanvullen "$1" "$sleutel"
}

if [ "$#" -gt 0 ]; then
    naam=$1
    poort=${2:?Poort ontbreekt}
    hoofdmap=$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")
    if [ "$(git rev-parse --show-toplevel)" = "$hoofdmap" ]; then
        echo "Geweigerd: dit is de hoofdmap; daar draait je eigen AIMM." >&2
        exit 1
    fi
    # Een gekopieerde configuratie kan naar de werkomgeving verwijzen.
    if [ -L .env ]; then
        echo "Geweigerd: .env is een symbolische link." >&2
        exit 1
    fi
    if [ -f .env ] && [ "$(waarde COMPOSE_PROJECT_NAME .env)" != "$naam" ]; then
        backup=.env.voor-compose-setup
        if [ -e "$backup" ] || [ -L "$backup" ]; then
            echo "Andere projectnaam en $backup bestaat al. Beide bestanden blijven behouden." >&2
            exit 1
        fi
        mv .env "$backup"
    fi

    aanvullen COMPOSE_PROJECT_NAME "$naam"
    # PromptManager controleert de projectnaam met docker compose config, buiten scripts/compose.sh.
    # Laat ook die opdracht de worktreeconfiguratie met alleen-lezen broncache gebruiken.
    . scripts/cachemap.sh
    aanvullen COMPOSE_FILE compose.yaml:compose.broncache.yaml
    aanvullen AIMM_BRONCACHE "$cache"
    if [ -z "$(waarde DB_WACHTWOORD .env)" ]; then
        # PostgreSQL gebruikt het ingestelde wachtwoord alleen bij de eerste initialisatie.
        volume=$(docker volume ls -q --filter "label=com.docker.compose.project=$naam" --filter label=com.docker.compose.volume=db-data)
        if [ -n "$volume" ]; then
            echo "De database van $naam bestaat al. Herstel het oorspronkelijke DB_WACHTWOORD in .env." >&2
            exit 1
        fi
        geheim DB_WACHTWOORD
    fi
    aanvullen AIMM_WEB_PORT "$poort"
    aanvullen AIMM_HOSTNAME "$naam.localhost"
    # De worktree krijgt een eigen volume zonder persoonlijke AI-login.
    aanvullen CODEX_VOLUME "${naam}_codex"
    aanvullen CODEX_EXTERN false
    for veld in EODHD_API_KEY SEC_CONTACT; do
        aanvullen "$veld" "$(waarde "$veld" "$hoofdmap/.env")"
    done
fi
if [ -z "$(waarde AIMM_API_KEY .env)" ]; then geheim AIMM_API_KEY; fi
