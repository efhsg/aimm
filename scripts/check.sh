#!/bin/sh
# De controle van AIMM: gebruikt door de lus van PromptManager en door release.sh.
set -eu
cd "$(dirname "$0")/.."
# In de Loop draait dezelfde suite op het eigen Compose-netwerk, inclusief PostgreSQL.
backend='uv run --locked python -m compileall -q aimm && uv run --locked pytest'
if [ -f .git ] && grep -q '^COMPOSE_PROJECT_NAME=.' .env 2>/dev/null; then
    sh scripts/compose.sh run --build --rm -T api sh -ec "export AIMM_TEST_DATABASE_URL=\$DATABASE_URL; $backend"
else
    (cd backend && sh -ec "$backend")
fi
(
    cd frontend
    pnpm install --frozen-lockfile
    pnpm exec next typegen
    pnpm exec tsc --noEmit
)
