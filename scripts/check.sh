#!/bin/sh
# De controle van AIMM: gebruikt door de lus van PromptManager en door release.sh.
# Alles draait in de images van het project; de host heeft alleen Docker nodig.
set -eu
cd "$(dirname "$0")/.."
backend='uv run --locked python -m compileall -q aimm && uv run --locked pytest'
if [ -f .git ] && grep -q '^COMPOSE_PROJECT_NAME=.' .env 2>/dev/null; then
    # In de Loop draait dezelfde suite op het eigen Compose-netwerk, inclusief PostgreSQL.
    sh scripts/compose.sh run --build --rm -T api sh -ec "export AIMM_TEST_DATABASE_URL=\$DATABASE_URL; $backend"
else
    # Elders zonder netwerk en zonder database; de databasetests slaan zichzelf dan over.
    api=$(docker build -q backend)
    # De app weigert te laden zonder sleutel en adres. Dit zijn proefwaarden, nooit die uit .env.
    docker run --rm --network none -e AIMM_API_KEY="$(printf '%064d' 0)" -e AIMM_WEB_ORIGIN=http://127.0.0.1:8504 \
        "$api" sh -ec "$backend"
fi
# De frontend-types, met de afhankelijkheden uit het deps-image. De bron gaat via stdin, want de
# Docker-proxy van de Loop staat geen koppeling van mappen toe.
deps=$(docker build -q --target deps frontend)
tar -C frontend --exclude=./node_modules --exclude=./.next -cf - . |
    docker run -i --rm --network none "$deps" sh -ec 'tar -xf - && pnpm exec next typegen && pnpm exec tsc --noEmit'
