# AIMM

AIMM beantwoordt twee vragen van de belegger:

- Is het een goed aandeel?
- Hoe is het aandeel geprijsd?

Voor beide ligt het theoretisch kader vast. Daaruit volgt de analyse. Die heeft genormaliseerde data nodig, en die
heeft weer betrouwbare bronnen nodig. Niets meer, niets minder.

We bouwen in kleine, controleerbare stappen. Elke stap is zichtbaar op het scherm en levert de belegger iets op.

## Starten

```bash
sh scripts/setup-env.sh
export DOCKER_HOST=unix:///run/pma-docker/docker.sock
docker compose up -d --build --wait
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

De eerste stap is [Mijn aandelen](.ai/features/01-mijn-aandelen/spec.md).
Daarna volgt [Verdienkracht](.ai/features/.archive/02-verdienkracht/spec.md).
Zie [CLAUDE.md](CLAUDE.md) voor de werkwijze.

Zet lokaal `DB_WACHTWOORD` (hex) en `EODHD_API_KEY` in `.env`. Zet voor een nieuwe
installatie zonder bestaand Codex-volume ook `CODEX_EXTERN=false`.
Controleer de backend en de TypeScript-types met `sh scripts/check.sh` in een omgeving met uv en pnpm.

De PromptManager-runner voert geen programma’s uit vanuit `/tmp`. Maak tijdelijke builds en virtuele omgevingen
in de worktree of onder `$HOME`.

Gebruik voor SQL de draaiende databasecontainer van je eigen omgeving. De host heeft geen `psql` nodig.
Kies de Docker-engine zoals bij [Starten](#starten) en voer in de projectmap dit commando uit.

```bash
docker compose exec db psql -U aimm -d aimm
```

## Toegang

Open de webpagina op het adres van deze installatie. Ontgrendel AIMM met
`AIMM_API_KEY` uit de lokale `.env`. Deel deze sleutel niet via chat of logs.
`sh scripts/setup-env.sh` maakt alleen een ontbrekende sleutel aan. Een eigen sleutel
bevat minimaal 64 tekens. De browser ontvangt na ontgrendeling een HttpOnly-cookie.
De sessie geldt standaard 30 dagen (`AIMM_SESSION_DAYS`). Vergrendelen wist de cookie.
De sleutel vervangen en de API opnieuw starten maakt bestaande sessies ongeldig.

- Op de eigen computer is het standaardadres `http://127.0.0.1:8504`.
  `AIMM_LOCAL_TRUST=1` geeft de browser rechtstreeks op die lokale origin toegang
  zonder sleutel. Laat deze instelling uit op gedeelde computers en in testomgevingen.
- Voor een ander apparaat in het eigen tailnet wijst Tailscale Serve naar de lokale webpoort.
  Vul de exacte HTTPS-origin uit `tailscale serve status` in bij `AIMM_PRIVATE_ORIGIN`,
  inclusief een afwijkende poort en zonder pad of afsluitende slash. Via deze ingang blijft
  de sleutel nodig. Gebruik geen publieke Funnel. Herstart na aanpassing met
  `docker compose up -d --wait api` op dezelfde Docker-engine.
- Een API-client gebruikt de sleutel als bearer-token. De interne gezondheidscontrole loopt
  rechtstreeks naar de API. Alleen `/api/v1/` gaat via de webserver.

## Browserproef in de worktree

PromptManager geeft elke worktree een eigen adres, database en sleutel. Maak voor de proef alleen de
testgegevens aan die je nodig hebt, via AIMM zelf. Voeg bijvoorbeeld een aandeel toe via **Zoeken**.

Gebruik bij een draaiende acceptatieomgeving de Playwright-service op het eigen Compose-netwerk.
Voer vanaf de worktree-root uit op de Docker-engine van die omgeving.

```bash
docker compose --profile tools run --build --rm --no-deps -T e2e node --input-type=module - < scripts/toegang.mjs
```

[De proef](scripts/toegang.mjs) opent het lokale adres via de service `web`. Ze controleert
ontgrendelen, herladen en vergrendelen zonder een sleutel in de uitvoer te tonen.
