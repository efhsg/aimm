#!/bin/sh
# Voeg bij installatie of upgrade alleen een ontbrekende sleutel toe.
set -eu
cd "$(dirname "$0")/.."
umask 077
if ! grep -q '^AIMM_API_KEY=.' .env 2>/dev/null; then
    if [ -f .env ]; then sed -i '/^AIMM_API_KEY=$/d' .env; fi
    sleutel=$(od -An -N32 -tx1 /dev/urandom | tr -d ' \n')
    [ "${#sleutel}" = 64 ] || exit 1
    printf '\nAIMM_API_KEY=%s\n' "$sleutel" >> .env
fi
