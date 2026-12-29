# De rollen en het sjabloon staan naast de modules in de projectmap; compose.yaml vervangt deze lege laag door die map.
# De architectuurcontrole bouwt zonder Compose en heeft de teksten niet nodig.
FROM scratch AS duiding
FROM python:3.15.2-slim-trixie
COPY --from=ghcr.io/astral-sh/uv:0.13.6 /uv /usr/local/bin/
# De programma's van Codex en Claude, voor de AI-koppeling. Hun versies staan vast, omdat codex.py en claude.py in aimm/duiding
# per versie bepalen welk gereedschap het model krijgt. Codex zoekt op het web via het hulpprogramma codex-code-mode-host.
# Claude telt en leest de bladzijden van een pdf met poppler-utils; zonder dat breekt een lang document de beurt af.
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates poppler-utils \
    && rm -rf /var/lib/apt/lists/* \
    && for deel in codex codex-code-mode-host; do \
        curl -fsSL "https://github.com/openai/codex/releases/download/rust-v0.180.0/$deel-x86_64-unknown-linux-musl.tar.gz" | tar -xz -C /tmp \
        && mv "/tmp/$deel-x86_64-unknown-linux-musl" "/usr/local/bin/$deel" || exit 1; done \
    && curl -fsSL https://claude.ai/install.sh | HOME=/opt/claude bash -s 2.1.358 \
    && cp -L /opt/claude/.local/bin/claude /usr/local/bin/claude && rm -rf /opt/claude \
    && codex --version && claude --version
RUN useradd --uid 1000 --create-home aimm && install -d -o aimm /app && install -d -o aimm -m 700 /data/codex /data/claude
USER aimm
WORKDIR /app
# Ook afzonderlijke Python-interpreters moeten de lokale AIMM-modules vinden.
ENV PYTHONPATH=/app
COPY --chown=aimm pyproject.toml uv.lock ./
# De pakketten zijn bij het bouwen al vertaald; anders doet elke wegwerpcontainer van een controle dat opnieuw.
RUN uv sync --frozen --no-install-project --compile-bytecode
# Het koppelpunt voor de tijdelijke opslag van een testomgeving; op main blijft het leeg en ongebruikt.
RUN mkdir /app/eigen
COPY --chown=aimm . .
# Het releasearchief kan alleen voor de eigenaar leesbaar zijn (umask 077).
COPY --from=duiding --chown=aimm / /duiding
# De back-up draait als root zonder extra rechten en moet deze code kunnen lezen, ook na een bouw met krappe bestandsrechten.
RUN chmod -R go+rX aimm
CMD [".venv/bin/uvicorn", "aimm.app:app", "--host", "0.0.0.0", "--port", "8000"]
