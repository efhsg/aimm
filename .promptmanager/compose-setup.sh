#!/bin/sh
# PromptManager roept dit aan in een nieuwe worktree: geeft die een eigen naam, poort en database.
# Start niets. Contract: docs/techdoc/worktree-details.md in PromptManager.
set -eu
naam=${1:?Gebruik: compose-setup.sh <naam>}
hoofdmap=$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")
if [ "$(git rev-parse --show-toplevel)" = "$hoofdmap" ]; then
    echo "Geweigerd: dit is de hoofdmap; daar draait je eigen AIMM." >&2
    exit 1
fi
umask 077
waarde() { sed -n "s/^$1=//p" "$2" 2>/dev/null | tail -n 1; }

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

# De eerste poort die geen andere worktree heeft en die de Docker-engine vrij heeft.
bezet() {
    git worktree list --porcelain | sed -n 's/^worktree //p' | while IFS= read -r map; do
        cat "$map/.env" 2>/dev/null || true
    done | grep -qx "AIMM_WEB_PORT=$1" || ! docker run --rm -p "127.0.0.1:$1:1" postgres:18.6-trixie true >/dev/null 2>&1
}
poort=$(waarde AIMM_WEB_PORT .env)
if [ -z "$poort" ]; then
    docker info >/dev/null
    poort=8505
    while bezet "$poort"; do
        poort=$((poort + 1))
        [ "$poort" -le 8599 ] || { echo "Geen vrije poort tussen 8505 en 8599." >&2; exit 1; }
    done
fi

aanvullen() {
    [ -n "$2" ] && [ -z "$(waarde "$1" .env)" ] || return 0
    if [ -f .env ] && grep -q "^$1=" .env; then sed -i "/^$1=/d" .env; fi
    if [ -s .env ] && [ -n "$(tail -c 1 .env)" ]; then printf '\n' >> .env; fi
    printf '%s=%s\n' "$1" "$2" >> .env
}
aanvullen COMPOSE_PROJECT_NAME "$naam"
aanvullen AIMM_WEB_PORT "$poort"
aanvullen AIMM_HOSTNAME "$naam.localhost"
aanvullen DB_WACHTWOORD "$(od -An -N24 -tx1 /dev/urandom | tr -d ' \n')"
# Een worktree krijgt geen AI-login.
aanvullen CODEX_VOLUME "${naam}_codex"
aanvullen CODEX_EXTERN false
for veld in EODHD_API_KEY SEC_CONTACT; do
    aanvullen "$veld" "$(waarde "$veld" "$hoofdmap/.env")"
done
sh scripts/setup-env.sh
echo "Klaar: $naam op poort $poort."
