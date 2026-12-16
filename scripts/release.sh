#!/bin/sh
# Zet een geaccepteerde branch live: samenvoegen, controleren, pushen, back-up, starten.
# PromptManager roept dit aan in de hoofdmap en leest de regel DEPLOY GESLAAGD uit het log.
# Exit: 0 live, 1 mislukt, 2 geweigerd en niets gewijzigd, 3 samenvoegen geeft een conflict.
set -eu
branch=${1:?Gebruik: sh scripts/release.sh <branch>}
cd "$(dirname "$0")/.."
# Alleen de .env van deze map telt; PromptManager heeft zelf ook een Compose-naam.
unset AIMM_API_KEY AIMM_HOSTNAME AIMM_PRIVATE_ORIGIN AIMM_LOCAL_TRUST AIMM_SESSION_DAYS
unset COMPOSE_PROJECT_NAME COMPOSE_FILE COMPOSE_PROFILES AIMM_WEB_PORT DB_WACHTWOORD CODEX_VOLUME CODEX_EXTERN

weiger() { echo "Geweigerd: $*" >&2; exit 2; }
[ "$(git rev-parse --path-format=absolute --git-dir)" = "$(git rev-parse --path-format=absolute --git-common-dir)" ] ||
    weiger "dit is een worktree, niet de hoofdmap"
[ "$(git symbolic-ref -q --short HEAD)" = main ] || weiger "de hoofdmap staat niet op main"
git rev-parse --verify -q "refs/heads/$branch" >/dev/null || weiger "branch $branch bestaat niet"
[ -z "$(git status --porcelain --untracked-files=no)" ] || weiger "de hoofdmap heeft werk dat nog niet is gecommit"
git fetch -q origin main || weiger "GitHub is niet bereikbaar"
git merge-base --is-ancestor origin/main HEAD || weiger "main loopt achter op GitHub"
sh scripts/setup-env.sh
docker compose exec -T db true </dev/null || weiger "de database van AIMM draait niet op deze Docker-engine"

voor=$(git rev-parse HEAD)
if ! git merge --no-ff -m "Merge branch '$branch'" "$branch"; then
    git merge --abort 2>/dev/null || weiger "samenvoegen kan niet"
    exit 3
fi
terug() { git reset -q --keep "$voor"; echo "$*; main is teruggezet." >&2; exit 1; }
sh scripts/check.sh || terug "De controle is mislukt"
git push -q origin main || terug "Pushen is mislukt"

umask 077
mkdir -p artifacts
tijd=$(date -u +%Y%m%dT%H%M%SZ)
log=artifacts/deploy-$tijd.log
backup=artifacts/backup-$tijd.dump
meld() { echo "$(date -u +%FT%TZ) $*" | tee -a "$log"; }
meld "Log: $log"
docker compose exec -T db pg_dump -U aimm -Fc aimm </dev/null >"$backup" || { meld "DEPLOY MISLUKT: geen back-up"; exit 1; }
meld "Back-up: $backup"
docker compose up -d --build --wait >>"$log" 2>&1 || { meld "DEPLOY MISLUKT: AIMM start niet; zie $log"; exit 1; }
meld "DEPLOY GESLAAGD: aimm op $(git rev-parse --short HEAD); back-up: $backup"
