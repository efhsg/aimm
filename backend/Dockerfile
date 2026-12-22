FROM python:3.15.2-slim-trixie
COPY --from=ghcr.io/astral-sh/uv:0.13.6 /uv /usr/local/bin/
# De programma's van Codex en Claude, voor de AI-koppeling.
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && curl -fsSL https://github.com/openai/codex/releases/latest/download/codex-x86_64-unknown-linux-musl.tar.gz | tar -xz -C /tmp \
    && mv /tmp/codex-x86_64-unknown-linux-musl /usr/local/bin/codex \
    && curl -fsSL https://claude.ai/install.sh | HOME=/opt/claude bash \
    && cp -L /opt/claude/.local/bin/claude /usr/local/bin/claude && rm -rf /opt/claude \
    && codex --version && claude --version
RUN useradd --uid 1000 --create-home aimm && install -d -o aimm /app && install -d -o aimm -m 700 /data/codex
USER aimm
WORKDIR /app
# Ook afzonderlijke Python-interpreters moeten de lokale AIMM-modules vinden.
ENV PYTHONPATH=/app
COPY --chown=aimm pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project
# Het koppelpunt voor de tijdelijke opslag van een testomgeving; op main blijft het leeg en ongebruikt.
RUN mkdir /app/eigen
COPY --chown=aimm . .
# De back-up draait als root zonder extra rechten en moet deze code kunnen lezen, ook na een bouw met krappe bestandsrechten.
RUN chmod -R go+rX aimm
CMD [".venv/bin/uvicorn", "aimm.app:app", "--host", "0.0.0.0", "--port", "8000"]
