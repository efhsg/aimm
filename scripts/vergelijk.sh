#!/bin/sh
# Vergelijk per onderneming van de proefset de uitkomsten van de werkmap met die van een
# referentiecommit, op dezelfde opgeslagen leveringen. Gebruik: sh scripts/vergelijk.sh <commit>
# Draait in het api-image van deze werkmap, met de eigen database en bronbestanden.
# Docker ziet de paden van de runner niet; beide versies gaan daarom via stdin mee.
set -eu
ref=${1:?Gebruik: sh scripts/vergelijk.sh <referentiecommit>}
cd "$(dirname "$0")/.."
git rev-parse -q --verify "$ref^{commit}" >/dev/null || { echo "Onbekende commit: $ref" >&2; exit 2; }
map=$(mktemp -d)
trap 'rm -rf "$map"' EXIT
mkdir -p "$map/referentie" "$map/huidig"
git archive "$ref" backend/aimm | tar -x -C "$map/referentie" --strip-components=1
tar -C backend --exclude=__pycache__ -cf - aimm | tar -x -C "$map/huidig"
cp scripts/vergelijk.py "$map/"
echo "Referentie $(git rev-parse --short "$ref"), werkmap $(git rev-parse --short HEAD)$(git diff --quiet HEAD -- backend/aimm || echo ' met wijzigingen')"
sh scripts/compose.sh build -q api
tar -C "$map" -cf - . | sh scripts/compose.sh run --rm -T api sh -ec \
    'mkdir /tmp/vergelijk && tar -C /tmp/vergelijk -xf - && exec .venv/bin/python /tmp/vergelijk/vergelijk.py /tmp/vergelijk'
