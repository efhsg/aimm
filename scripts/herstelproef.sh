#!/bin/sh
# Herstel de laatste back-up van database en broncache samen in een lege omgeving en controleer elke levering,
# ook die alleen in het register of een vaste lijst staat.
# Gebruik: sh scripts/herstelproef.sh   Raakt de app, haar database en de broncache niet aan; ruimt de proef zelf op.
set -eu
cd "$(dirname "$0")/.."
dump=$(basename "$(cat artifacts/laatste-backup)")
backup=${AIMM_BACKUP_DIR:-/srv/aimm-backups}
case $backup in /*) soort=bind ;; *) soort=volume ;; esac
proef=aimm-herstelproef-$$
image=$(docker build -q backend)
trap 'docker rm -f "$proef-db" >/dev/null 2>&1; docker volume rm "$proef" >/dev/null 2>&1; docker network rm "$proef" >/dev/null 2>&1' EXIT
docker network create --internal "$proef" >/dev/null
docker volume create "$proef" >/dev/null
echo "Herstel van $dump uit $backup"
# De bestanden komen onder de gebruiker van de app te staan, in dezelfde indeling als de broncache.
docker run --rm --network none --user 0 --mount "type=$soort,source=$backup,target=/backup,readonly" -v "$proef:/broncache" postgres:18.6-trixie sh -ec '
    mkdir -p /broncache/bronnen /broncache/register /broncache/selecties
    cp -r /backup/documents/. /broncache/bronnen/
    for m in register selecties; do [ ! -d "/backup/$m" ] || cp -r "/backup/$m" /broncache/; done
    chown -R 1000:1000 /broncache'
docker run -d --name "$proef-db" --network "$proef" --network-alias db -e POSTGRES_USER=aimm -e POSTGRES_DB=aimm -e POSTGRES_HOST_AUTH_METHOD=trust \
    --mount "type=$soort,source=$backup,target=/backup,readonly" postgres:18.6-trixie >/dev/null
for _ in $(seq 60); do docker exec "$proef-db" pg_isready -q -h 127.0.0.1 -U aimm -d aimm && break; sleep 1; done
docker exec "$proef-db" pg_restore --exit-on-error -U aimm -d aimm "/backup/$dump"
status=0
docker run -i --rm --network "$proef" -e DATABASE_URL=postgresql://aimm@db:5432/aimm \
    -v "$proef:/broncache" "$image" .venv/bin/python - herstelcontrole < scripts/overgang.py || status=$?
[ "$status" = 0 ] && echo "Herstel geslaagd: database en broncache horen bij elkaar." || echo "Herstel mislukt." >&2
exit "$status"
