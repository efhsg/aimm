# AIMM

AIMM beantwoordt twee vragen van de belegger:

- Is het een goed aandeel?
- Hoe is het aandeel geprijsd?

Voor beide ligt het theoretisch kader vast. Daaruit volgt de analyse. Die heeft genormaliseerde data nodig, en die
heeft weer betrouwbare bronnen nodig. Niets meer, niets minder.

We bouwen in kleine, controleerbare stappen. Elke stap is zichtbaar op het scherm en levert de belegger iets op.

## Starten

```bash
DOCKER_HOST=unix:///run/pma-docker/docker.sock docker compose up -d --build --wait
```

Daarna staat AIMM op http://127.0.0.1:8504. De sleutels staan in `.env` (niet in Git).

## Wat er staat

- `frontend`: het scherm, met de huisstijl in `app/globals.css`
- `backend/aimm/koppelingen`: ophalen bij EODHD, ESEF, SEC en de AI-modellen. Alleen ophalen; het antwoord blijft
  ongewijzigd.
- `docs/theorie`: het kwaliteitskader, het rekenkader en de gegevens die daaruit volgen
- `.ai/loop.json` en `.promptmanager`: de aansluiting op PromptManager. `/start-loop` start een lus via MCP.
- `scripts/check.sh` controleert; `scripts/release.sh` voegt samen, pusht naar main, maakt een back-up en zet de branch live. Back-ups staan in
  `artifacts/`.

## Ontwikkelen

De [eerste spec](.ai/features/01-verdienkracht/spec.md) beschrijft de verdienkracht van Ahold Delhaize.
Zie [CLAUDE.md](CLAUDE.md) voor de werkwijze.

Zet lokaal `DB_WACHTWOORD` (hex) en `EODHD_API_KEY` in `.env`. Zet voor een nieuwe
installatie zonder bestaand Codex-volume ook `CODEX_EXTERN=false`.
Controleer de backend en de TypeScript-types met `sh scripts/check.sh` in een omgeving met uv en pnpm.
