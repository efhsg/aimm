#!/bin/sh
# Speel in de eigen testomgeving van deze worktree de overgang van CIK naar LEI na, zonder bronvraag.
# Gebruik: sh scripts/proef_overgang.sh begin|ververs-b|ververs-a|strijdig|onbruikbaar|toon
# De API moet draaien (sh scripts/compose.sh up -d --build --wait). Zie README, "Een overgang naspelen".
set -eu
case "${1:-}" in
    begin|ververs-b|ververs-a|strijdig|onbruikbaar|toon) ;;
    *) sed -n 3p "$0" | cut -c3- >&2; exit 2 ;;
esac
cd "$(dirname "$0")/.."
. scripts/testomgeving.sh
testapi
exec docker exec -i "$api" .venv/bin/python - "$standaardlijst" "$standaardsha" "$1" < scripts/proef_overgang.py
