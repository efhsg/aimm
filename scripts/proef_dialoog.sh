#!/bin/sh
# Beproef in de eigen testomgeving van deze worktree de dialoog met een nagebootste modeldienst, zonder abonnement.
# Gebruik: sh scripts/proef_dialoog.sh aan|uit|invoer|nieuwe-versie|uitval
# De API en het werkproces moeten draaien (sh scripts/compose.sh up -d --build --wait). Zie README, "De dialoog".
set -eu
stap=${1:-}
case "$stap" in
    aan|uit|invoer|nieuwe-versie|uitval) ;;
    *) sed -n 3p "$0" | cut -c3- >&2; exit 2 ;;
esac
cd "$(dirname "$0")/.."
. scripts/testomgeving.sh
testapi
if [ "$stap" = nieuwe-versie ]; then
    exec docker exec -i "$api" .venv/bin/python - "$stap" < scripts/proef_dialoog.py
fi
werkproces=$(sh scripts/compose.sh ps -q duiding)
[ -n "$werkproces" ] || { echo "Ontbreekt: het werkproces draait niet." >&2; exit 1; }
if [ "$stap" = uitval ]; then
    docker kill "$werkproces" >/dev/null
    docker start "$werkproces" >/dev/null
    echo "Het werkproces viel weg en is opnieuw gestart. Een lopende beurt staat nu op Onderbroken. Zet de dienst weer aan met: aan"
    exit 0
fi
if [ "$stap" = aan ]; then
    docker exec -i "$werkproces" sh -c 'cat > /data/codex/proefdienst.py && .venv/bin/python /data/codex/proefdienst.py aan' < scripts/proef_dialoog.py
    exec docker exec -d "$werkproces" .venv/bin/python /data/codex/proefdienst.py dienst
fi
exec docker exec -i "$werkproces" .venv/bin/python - "$stap" < scripts/proef_dialoog.py
