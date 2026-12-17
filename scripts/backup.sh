#!/bin/sh
# Dagelijks vanuit de hoofdmap. In een worktree blijft de kopie op een eigen volume.
set -eu
cd "$(dirname "$0")/.."
naam=aimm-$(date +%Y%m%d)-daily.dump
sh scripts/compose.sh run --rm --no-deps -T backup sh -es -- "$naam" <<'BACKUP'
cd /backup
# Publiceer de dump pas als alle bijbehorende bestanden beschikbaar zijn.
pg_dump -Fc -f .database.tmp
# Het volume is append-only. Ook een intussen verwijderde registratie blijft herstelbaar.
for bron in /bronnen/??/*; do
    [ -f "$bron" ] || continue
    doel=documents/${bron#/bronnen/}
    [ ! -f "$doel" ] || continue
    mkdir -p "${doel%/*}"
    cp "$bron" .bron.tmp
    echo "${bron##*/}  .bron.tmp" | sha256sum -c - --status
    mv .bron.tmp "$doel"
done
chmod 644 .database.tmp
mv .database.tmp "$1"
BACKUP
mkdir -p artifacts
printf '%s/%s\n' "${AIMM_BACKUP_DIR:-backups}" "$naam" > artifacts/.backup.tmp
mv artifacts/.backup.tmp artifacts/laatste-backup
cat artifacts/laatste-backup
