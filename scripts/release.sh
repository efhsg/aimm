#!/bin/sh
# Zet een geaccepteerde branch live: main bijwerken, samenvoegen, controleren, pushen, starten.
# PromptManager roept dit aan in de hoofdmap en leest de regel DEPLOY GESLAAGD uit het log.
# Exit: 0 live, 1 mislukt, 2 geweigerd en niets live gezet, 3 werk de branch bij met main.
set -eu
branch=${1:?Gebruik: sh scripts/release.sh <branch>}
cd "$(dirname "$0")/.."

weiger() { echo "Geweigerd: $*" >&2; exit 2; }
# Git kan bij een rebase of merge genegeerde bestanden stil overschrijven.
bescherm() {
    beschermd=$(git diff -z --name-only HEAD..."$1" | xargs -0 -r git ls-files -o -i --exclude-standard --)
    [ -z "$beschermd" ] || weiger "lokale bestanden zouden worden overschreven: $beschermd"
}
[ "$(git rev-parse --path-format=absolute --git-dir)" = "$(git rev-parse --path-format=absolute --git-common-dir)" ] ||
    weiger "dit is een worktree, niet de hoofdmap"
[ "$(git symbolic-ref -q --short HEAD)" = main ] || weiger "de hoofdmap staat niet op main"
doel=$(git rev-parse --verify -q "refs/heads/$branch^{commit}") || weiger "branch $branch bestaat niet"
git fetch -q origin main || weiger "GitHub is niet bereikbaar"
sh scripts/setup-env.sh
sh scripts/compose.sh exec -T db true </dev/null || weiger "de database van AIMM draait niet op deze Docker-engine"

# PromptManager verwacht de laatste geslaagde back-up in het releaselog.
[ -s artifacts/laatste-backup ] || weiger "start eerst aimm-backup.service"
backup=$(cat artifacts/laatste-backup)
if ! git merge-base --is-ancestor origin/main HEAD; then
    bescherm origin/main
    # Lokale mergecommits blijven behouden, zodat eerdere branches samengevoegd blijven.
    if ! git rebase -q --rebase-merges origin/main; then
        git rebase --abort 2>/dev/null || true
        weiger "main loopt achter op GitHub en rebasen lukt niet; main is niet gewijzigd"
    fi
    echo "main is gerebased op GitHub."
fi
voor=$(git rev-parse HEAD)
if ! git merge-base --is-ancestor "$doel" HEAD; then
    bescherm "$doel"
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
# Een afgebroken release ruimt haar map niet op; die gaat na een dag weg.
find artifacts -maxdepth 1 -name '.release.*' -mmin +1440 -exec rm -rf {} + || true
map=$(mktemp -d "$PWD/artifacts/.release.XXXXXX")
trap 'rm -rf "$map"' EXIT
versie=$(git rev-parse HEAD)
git archive "$versie" -o "$map/bron.tar" && tar -xf "$map/bron.tar" -C "$map" || terug "Uitpakken mislukt"
# check.sh legt vast welke inhoud zij heeft gecontroleerd, ook vanuit een worktree of de lus. Die inhoud is bewezen;
# gelijke code als de branch alleen niet. Zonder dat bewijs controleert de release zelf.
bewijs=$(sh "$map/scripts/bewijs.sh" "$versie") || terug "Het bewijs van de controle is niet te bepalen"
# Ook bewijs gaat na een dag weg; een inhoud die langer wacht, controleert de release opnieuw.
find "${bewijs%/*}" -type f -mmin +1440 -delete 2>/dev/null || true
if [ -f "$bewijs" ]; then
    echo "Controle overgeslagen: check.sh heeft deze inhoud al gecontroleerd."
else
    sh "$map/scripts/check.sh" || terug "De controle is mislukt"
    mkdir -p "${bewijs%/*}" && touch "$bewijs" || true
fi
if [ "$versie" != "$(git rev-parse origin/main)" ]; then
    git push -q origin "$versie:refs/heads/main" || terug "Pushen is mislukt"
fi

laatste=$(ls -t artifacts/deploy-*.log 2>/dev/null | head -n 1)
if [ -n "$laatste" ] && grep -F " DEPLOY GESLAAGD: aimm op $(git rev-parse --short "$versie"); back-up: " "$laatste"; then
    exit 0
fi
tijd=$(date -u +%Y%m%dT%H%M%SZ)
log=artifacts/deploy-$tijd.log
meld() { echo "$(date -u +%FT%TZ) $*" | tee -a "$log"; }
meld "Log: $log"
meld "Back-up: $backup"
sh scripts/compose.sh --env-file "$PWD/.env" -f "$map/compose.yaml" up -d --build --wait >>"$log" 2>&1 || { meld "DEPLOY MISLUKT: AIMM start niet; zie $log"; exit 1; }
meld "DEPLOY GESLAAGD: aimm op $(git rev-parse --short "$versie"); back-up: $backup"
# Oudere logs gaan pas nu weg: PromptManager leest het nieuwste log als de stand van de app, en dat is dit log.
find artifacts -maxdepth 1 -name 'deploy-*.log' -mmin +1440 -delete || true
