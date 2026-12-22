#!/bin/sh
# Dagelijks vanuit de hoofdmap: de database en de gedeelde broncache. In een worktree blijft de kopie op een eigen volume.
set -eu
cd "$(dirname "$0")/.."
naam=aimm-$(date +%Y%m%d)-daily.dump
sh scripts/compose.sh run --rm --no-deps -T backup bash -es -- "$naam" <<'BACKUP'
cd /backup
# Zolang de back-up loopt, ruimt de app niets op en blijft elk bestand uit de dump beschikbaar.
if [ -e /broncache/.slot ]; then exec 9</broncache/.slot; flock -s 9; fi
# Een onleesbare map is geen lege map: find geeft dan een fout en de back-up stopt.
find /broncache > /dev/null || { echo "Geen back-up: de broncache is niet volledig leesbaar." >&2; exit 1; }
pg_dump -Fc -f .database.tmp
klopt() { [ -f "$1" ] && echo "$2  $1" | sha256sum -c - --status; }
kopieer() {
    mkdir -p "${2%/*}"
    cp "$1" .bron.tmp
    klopt .bron.tmp "$3" && mv -f .bron.tmp "$2"
}
fout=0 ontbreekt=0 nieuw=0
# De naam van een bronbestand of registervermelding is haar SHA-256. Een goede kopie wordt nooit overschreven.
for bron in /broncache/bronnen/??/* /broncache/register/*.json; do
    [ -f "$bron" ] || continue
    case $bron in
        */bronnen/*) doel=documents/${bron#/broncache/bronnen/} ;;
        *) doel=register/${bron##*/} ;;
    esac
    digest=${bron##*/} digest=${digest%.json}
    if klopt "$doel" "$digest"; then
        klopt "$bron" "$digest" || { echo "Beschadigd in de broncache, goede kopie behouden: $digest" >&2; fout=1; }
    elif kopieer "$bron" "$doel" "$digest"; then
        nieuw=$((nieuw + 1))
    else
        echo "Beschadigd in de broncache en geen goede kopie: $digest" >&2; fout=1 ontbreekt=1
    fi
done
# Een vaste lijst wijzigt nooit. Haar controlebestand noemt haar SHA-256.
for controle in /broncache/selecties/*.sha256; do
    [ -f "$controle" ] || continue
    lijst=selecties/$(basename "$controle" .sha256).json
    digest=$(sed -n "s|^\([0-9a-f]\{64\}\)  $lijst\$|\1|p" "$controle")
    mkdir -p selecties
    if klopt "$lijst" "$digest"; then :
    elif kopieer "/broncache/$lijst" "$lijst" "$digest"; then nieuw=$((nieuw + 1))
    else echo "Beschadigd in de broncache en geen goede kopie: $lijst" >&2; fout=1 ontbreekt=1; continue; fi
    # Alleen een volledig controlebestand dat bij de goede lijst hoort, komt erbij.
    [ -f "selecties/${controle##*/}" ] || { cp "$controle" .bron.tmp && mv .bron.tmp "selecties/${controle##*/}"; }
done
rm -f .bron.tmp
# Publiceer de dump pas als alle bijbehorende bestanden een goede kopie hebben.
[ "$ontbreekt" = 0 ] || { echo "Geen nieuwe dump: de broncache is niet volledig te kopiëren." >&2; exit 1; }
chmod 644 .database.tmp
mv .database.tmp "$1"
echo "Back-up $1, $nieuw nieuwe bestanden."
exit "$fout"
BACKUP
mkdir -p artifacts
printf '%s/%s\n' "${AIMM_BACKUP_DIR:-backups}" "$naam" > artifacts/.backup.tmp
mv artifacts/.backup.tmp artifacts/laatste-backup
cat artifacts/laatste-backup
