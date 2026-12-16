#!/bin/sh
# PromptManager roept dit aan om een worktree te starten, zodat Erwin hem kan bekijken.
set -eu
naam=${1:?Gebruik: acceptance-start.sh <naam>}
grep -qx "COMPOSE_PROJECT_NAME=$naam" .env || { echo "Draai eerst compose-setup.sh $naam." >&2; exit 1; }
sh scripts/compose.sh up -d --build --wait
echo "ACCEPTANCE_URL=http://$naam.localhost:$(sed -n 's/^AIMM_WEB_PORT=//p' .env)"
