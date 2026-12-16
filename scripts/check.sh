#!/bin/sh
# De controle van AIMM: gebruikt door de lus van PromptManager en door release.sh.
set -eu
cd "$(dirname "$0")/.."
(
    cd backend
    uv sync --locked
    uv run --locked python -m compileall -q aimm
    [ ! -d tests ] || uv run --locked pytest
)
(
    cd frontend
    pnpm install --frozen-lockfile
    pnpm exec next typegen
    pnpm exec tsc --noEmit
)
