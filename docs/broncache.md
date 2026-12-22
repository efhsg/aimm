# AIMM — gedeelde broncache

Deze map bevat de bronbestanden van alle rapporterende ondernemingen voor de app, de beheeropdracht op de
host en elke testomgeving. `sh scripts/cacherechten.sh` plaatst deze uitleg vanuit `docs/broncache.md`.

| Map | Inhoud |
|---|---|
| `bronnen/<eerste twee tekens>/<SHA-256>` | Elk bronbestand eenmaal. De naam is de SHA-256 van de inhoud |
| `register/<SHA-256>.json` | Eén volledige levering met haar oorspronkelijke verzoek, ophaaltijden en bestanden. Zo nodig ook de levering die de onderneming bevestigde (`bevestiging`) en haar vorige sleutels (`vervangt`) |
| `selecties/<naam>.json` en `.sha256` | Een vaste lijst voor herhaalbare proeven, met haar controles |
| `overgang.json` | Alleen tijdens de overgang van stap 09l: wat de app per aandeel toonde. Zolang ruimt de app niets op |

Staat een onderneming in het register, dan bepaalt een vaste lijst nooit welke cijfers de app toont.

Een bestand of lijst wijzigt nooit. Alleen Opslag (`backend/aimm/opslag.py`) schrijft hier. De app op `main` en de
hostgebruiker vullen aan; een testomgeving leest alleen. Alleen de app op `main` ruimt oude leveringen op.
Een bestand blijft zolang de database, het register of een vaste lijst het noemt. Het slot `.slot` voorkomt dat
opruimen en bewaren elkaar raken. Zet hier zelf niets neer en wijzig geen rechten; `scripts/cacherechten.sh`
herstelt ze.

De eerste lijst `loop-65` bevat 20 volledige leveringen. Haar SHA-256 is
`6ff48256e093c5b4eb25339391db2c4c37bacb023ad436536857ff88615cbdcd`. Het nummer van een levering geldt alleen binnen haar lijst.
Controleer vanuit deze map met `sha256sum --check --quiet selecties/loop-65.sha256`.

## Herstel op de ontwikkelhost

De dagelijkse back-up staat in `/srv/aimm-backups`: de dump, `documents/` met de bronbestanden, `register/` en
`selecties/`. Herstel de cache met de API gestopt in een lege map en controleer elke SHA-256:

```sh
backup=/srv/aimm-backups cache=/opt/dev/aim/aimm-cache
mkdir -p "$cache/bronnen"
cp -r "$backup/documents/." "$cache/bronnen/"
cp -r "$backup/register" "$backup/selecties" "$cache/"
(cd "$cache/bronnen" && find . -type f | sed 's|.*/\(.*\)|\1  &|' | sha256sum --check --quiet)
sh scripts/cacherechten.sh
```

De back-up houdt ook opgeruimde leveringen. Die mogen mee terug: de app negeert vermeldingen die haar keuze niet raken.
Zet daarna de database terug volgens de README. Oudere back-ups hebben geen `register/`; de dump en `documents/` volstaan dan.
