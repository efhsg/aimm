#!/bin/sh
# Dagelijks vanuit de hoofdmap: de database en de gedeelde broncache. In een worktree blijft de kopie op een eigen volume.
set -eu
cd "$(dirname "$0")/.."
# Met de tijd in de naam vervangt een extra back-up nooit een eerdere, zoals die van vóór de overgang.
naam=aimm-$(date +%Y%m%d-%H%M).dump
bronnen() { sh scripts/compose.sh run --rm --no-deps -T broncopie .venv/bin/python - "$@" < scripts/backup.py; }
# Eerst de cache en dan pas de dump: wat de app daartussen opruimt, heeft zo al een kopie.
bronnen
sh scripts/compose.sh run --rm --no-deps -T backup bash -euc '
    cd /backup
    pg_dump -Fc -f .database.tmp
    pg_restore -a -t bestanden -t bronbestanden -f .tabellen.tmp .database.tmp
    { grep -oE "\b[0-9a-f]{64}\b" .tabellen.tmp || true; } | sort -u > .verwijzingen.tmp
    rm .tabellen.tmp'
# Daarna wat intussen is bijgekomen. Opslag toetst alles, ook tegen de dump, en publiceert die alleen als zij compleet is.
status=0
bronnen "$naam" || status=$?
sh scripts/compose.sh run --rm --no-deps -T backup test ! -e /backup/.database.tmp || exit 1
mkdir -p artifacts
printf '%s/%s\n' "${AIMM_BACKUP_DIR:-backups}" "$naam" > artifacts/.backup.tmp
mv artifacts/.backup.tmp artifacts/laatste-backup
cat artifacts/laatste-backup
exit "$status"
