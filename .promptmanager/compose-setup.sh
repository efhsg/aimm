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
if grep -qx "COMPOSE_PROJECT_NAME=$naam" .env 2>/dev/null; then
    sh scripts/setup-env.sh
    grep -q '^AIMM_HOSTNAME=' .env || printf '\nAIMM_HOSTNAME=%s.localhost\n' "$naam" >> .env
    exit 0
fi

# De eerste poort die geen andere worktree heeft en die de Docker-engine vrij heeft.
poort=8505
bezet() {
    git worktree list --porcelain | sed -n 's/^worktree //p' | while IFS= read -r map; do
        cat "$map/.env" 2>/dev/null || true
    done | grep -qx "AIMM_WEB_PORT=$1" || ! docker run --rm -p "127.0.0.1:$1:1" postgres:18.6-trixie true >/dev/null 2>&1
}
docker info >/dev/null
while bezet "$poort"; do
    poort=$((poort + 1))
    [ "$poort" -le 8599 ] || { echo "Geen vrije poort tussen 8505 en 8599." >&2; exit 1; }
done

umask 077
{
    echo "COMPOSE_PROJECT_NAME=$naam"
    echo "AIMM_WEB_PORT=$poort"
    echo "AIMM_HOSTNAME=$naam.localhost"
    echo "DB_WACHTWOORD=$(od -An -N24 -tx1 /dev/urandom | tr -d ' \n')"
    # Een worktree krijgt geen AI-login: daar draait nog niet beoordeelde code.
    echo "CODEX_VOLUME=${naam}_codex"
    echo "CODEX_EXTERN=false"
    grep -E '^(EODHD_API_KEY|SEC_CONTACT)=' "$hoofdmap/.env" || true
} > .env
sh scripts/setup-env.sh
echo "Klaar: $naam op poort $poort."
