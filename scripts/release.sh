#!/bin/sh
# Zet een geaccepteerde branch live: samenvoegen, controleren, pushen, back-up, starten.
# PromptManager roept dit aan in de hoofdmap en leest de regel DEPLOY GESLAAGD uit het log.
# Exit: 0 live, 1 mislukt, 2 geweigerd en niets gewijzigd, 3 werk de branch bij met main.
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
doel=$(git rev-parse --verify -q "refs/heads/$branch^{commit}") || weiger "branch $branch bestaat niet"
git fetch -q origin main || weiger "GitHub is niet bereikbaar"
git merge-base --is-ancestor origin/main HEAD || weiger "main loopt achter op GitHub"
sh scripts/setup-env.sh
docker compose exec -T db true </dev/null || weiger "de database van AIMM draait niet op deze Docker-engine"

voor=$(git rev-parse HEAD)
if ! git merge-base --is-ancestor "$doel" HEAD; then
    # Git kan genegeerde bestanden stil overschrijven.
    beschermd=$(git diff -z --name-only HEAD..."$doel" | xargs -0 -r git ls-files -o -i --exclude-standard --)
    [ -z "$beschermd" ] || weiger "de merge zou lokale bestanden overschrijven: $beschermd"
    git diff --quiet --diff-filter=U || weiger "er zijn al onopgeloste conflicten"
    if ! git merge --no-ff -m "Merge branch '$branch'" "$doel"; then
        conflicten=$(git diff --name-only --diff-filter=U)
        [ -n "$conflicten" ] || weiger "Git kon niet samenvoegen"
        git merge --abort
        echo "Mergeconflict met main: $conflicten" >&2
        exit 3
    fi
fi
terug() { git reset -q --keep "$voor"; echo "$*; main is teruggezet." >&2; exit 1; }

# Controle en Docker gebruiken uitsluitend de vastgelegde versie.
umask 077
mkdir -p artifacts
map=$(mktemp -d "$PWD/artifacts/.release.XXXXXX")
trap 'rm -rf "$map"' EXIT
versie=$(git rev-parse HEAD)
git archive "$versie" -o "$map/bron.tar" && tar -xf "$map/bron.tar" -C "$map" || terug "Uitpakken mislukt"
if [ "$versie" != "$(git rev-parse origin/main)" ]; then
    if ! git diff --quiet "$doel" "$versie" -- . ':(exclude,glob)**/*.md'; then
        sh "$map/scripts/check.sh" || terug "De controle is mislukt"
    fi
    git push -q origin "$versie:refs/heads/main" || terug "Pushen is mislukt"
fi

laatste=$(ls -t artifacts/deploy-*.log 2>/dev/null | head -n 1)
if [ -n "$laatste" ] && grep -F " DEPLOY GESLAAGD: aimm op $(git rev-parse --short "$versie"); back-up: " "$laatste"; then
    exit 0
fi
tijd=$(date -u +%Y%m%dT%H%M%SZ)
log=artifacts/deploy-$tijd.log
backup=artifacts/backup-$tijd.dump
meld() { echo "$(date -u +%FT%TZ) $*" | tee -a "$log"; }
meld "Log: $log"
docker compose exec -T db pg_dump -U aimm -Fc aimm </dev/null >"$backup" || { meld "DEPLOY MISLUKT: geen back-up"; exit 1; }
meld "Back-up: $backup"
docker compose --env-file "$PWD/.env" -f "$map/compose.yaml" up -d --build --wait >>"$log" 2>&1 || { meld "DEPLOY MISLUKT: AIMM start niet; zie $log"; exit 1; }
meld "DEPLOY GESLAAGD: aimm op $(git rev-parse --short "$versie"); back-up: $backup"
