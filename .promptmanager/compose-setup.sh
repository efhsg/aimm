#!/bin/sh
# PromptManager roept dit aan in een nieuwe worktree: geeft die een eigen naam, poort en database.
# Start niets. Contract: docs/techdoc/worktree-details.md in PromptManager.
set -eu
naam=${1:?Gebruik: compose-setup.sh <naam>}
# Een herstelde werkmap kan al eigen wijzigingen bevatten. Neem alleen een versie van main als start.
start=$(git rev-parse --git-path aimm-start)
if [ ! -e "$start" ] && git merge-base --is-ancestor HEAD refs/heads/main; then
    git rev-parse --verify HEAD > "$start"
fi

# De eerste poort die geen andere worktree heeft en die de Docker-engine vrij heeft.
bezet() {
    git worktree list --porcelain | sed -n 's/^worktree //p' | while IFS= read -r map; do
        cat "$map/.env" 2>/dev/null || true
    done | grep -qx "AIMM_WEB_PORT=$1" || ! docker run --rm --memory 64m -p "127.0.0.1:$1:1" postgres:18.6-trixie true >/dev/null 2>&1
}
poort=
if [ ! -L .env ] && grep -Fqx "COMPOSE_PROJECT_NAME=$naam" .env 2>/dev/null; then
    poort=$(sed -n 's/^AIMM_WEB_PORT=//p' .env 2>/dev/null | tail -n 1)
fi
if [ -z "$poort" ]; then
    docker info >/dev/null
    poort=8505
    while bezet "$poort"; do
        poort=$((poort + 1))
        [ "$poort" -le 8599 ] || { echo "Geen vrije poort tussen 8505 en 8599." >&2; exit 1; }
    done
fi

sh scripts/setup-env.sh "$naam" "$poort"
echo "Klaar: $naam op poort $poort."
