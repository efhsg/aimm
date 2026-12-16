#!/bin/sh
# PromptManager roept dit aan om een worktree te starten, zodat Erwin hem kan bekijken.
set -eu
unset AIMM_API_KEY AIMM_HOSTNAME AIMM_PRIVATE_ORIGIN AIMM_LOCAL_TRUST AIMM_SESSION_DAYS
naam=${1:?Gebruik: acceptance-start.sh <naam>}
grep -qx "COMPOSE_PROJECT_NAME=$naam" .env || { echo "Draai eerst compose-setup.sh $naam." >&2; exit 1; }
docker compose up -d --build --wait
echo "ACCEPTANCE_URL=http://$naam.localhost:$(sed -n 's/^AIMM_WEB_PORT=//p' .env)"
