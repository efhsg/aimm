# Bij Codex ontbreekt welke pagina's niet gelezen konden worden

## Symptoom

Kon Claude een opgevraagde pagina niet lezen, dan staat zij onder het antwoord bij *Opgevraagd, maar niet gelezen*.
Bij Codex staat daar nooit iets, ook niet als een bron onbereikbaar was. De belegger kan dan denken dat elke
opgevraagde bron is gelezen.

Nagespeeld op 29 december 2026 met de live code, het echte Codex 0.180.0 en `gpt-6.3-astra`. Codex kreeg de opdracht
`https://www.jumbo.com/nieuws/deze-pagina-bestaat-niet-12345/` te openen en zei zelf dat dit mislukte. AIMM legde vast:
`"ongelezen": []`.

In de proefbeurten van 27 december gebeurde hetzelfde met het volledige jaarverslag 2025 van Ahold Delhaize en een
marktbericht van NielsenIQ. In de live gesprekken sinds 28 december mislukte geen enkele opening.

## Oorzaak en bronproef

Duiding heeft één plek voor wat niet is gelezen: `miste` in [raadpleging.py](../../../backend/aimm/duiding/raadpleging.py).
Die kwam er met [D7](../../features/.archive/d7-claude-als-dienst/report.md), maar alleen Claude meldt daar iets.
[codex.py](../../../backend/aimm/duiding/codex.py) slaat in `_neem_op` elk resultaat zonder adres over. Dat was juist zolang
AIMM alleen geopende pagina's kende: een mislukte opening is geen geopende pagina. Zij is wel een gemiste.

Dit ontvangt AIMM van Codex, ingekort:

```json
{"action": {"type": "openPage", "url": "https://www.jumbo.com/nieuws/deze-pagina-bestaat-niet-12345/"},
 "results": [{"type": "text_result", "ref_id": "turn1view0", "title": "Internal Error"}]}

{"action": {"type": "findInPage", "url": "https://media.aholddelhaize.com/media/um1hqw4v/annual-report-2025.pdf", "pattern": "758"},
 "results": [{"type": "text_result", "ref_id": "turn20view0", "title": "Internal Error"}]}

{"action": {"type": "findInPage", "url": null, "pattern": "zebrapad"},
 "results": [{"type": "text_result", "ref_id": "turn3view0", "title": "QR - 2026 Q3 DOC", "url": "https://media.aholddelhaize.com/media/voehurnq/ahold-delhaize-q3-2026-interim-report.pdf"}]}

{"action": {"type": "openPage", "url": "https://nielseniq.com/global/nl/bestaat-niet-1/"},
 "results": [{"type": "text_result", "ref_id": "turn4view0", "title": "Internal Error"}, {"type": "text_result", "ref_id": "turn4view1", "title": "Internal Error"}]}

{"action": {"type": "other"}, "results": []}
```

- Eerste en tweede: niet gelezen. Het adres staat bij de opdracht, niet bij het resultaat.
- Derde: gelezen, alleen zonder treffer voor het zoekwoord.
- Vierde: Codex kreeg de opdracht ook `https://nielseniq.com/global/nl/bestaat-niet-2/` te openen. De opdracht noemt alleen het
  eerste adres. Welk resultaat bij welk adres hoort, staat er niet.
- Vijfde: een afbeelding van een bladzijde. Dat is geen mislukte opening.

Alle webstappen buiten het zoeken, uit de bewaarde Codex-sessies van december:

| Stap | Aantal |
|---|---:|
| Met het adres van de gelezen pagina | 485 |
| Mislukt, met adres bij de opdracht | 11 |
| Mislukt, zonder adres (`other`) | 2 |
| Zonder resultaat (afbeelding van een bladzijde) | 5 |

## Gewenst gedrag

De belegger ziet bij Codex, net als bij Claude, welke opgevraagde bron niet is gelezen. De lezer van Codex in Duiding
beslist wat een mislukte opening is. Het vastleggen, het scherm en de kopie bestaan al en gelden voor beide diensten.

- Een pagina die Codex opvroeg en niet kon lezen, staat met haar adres bij *Opgevraagd, maar niet gelezen* en in de kopie.
- Las Codex dezelfde pagina in die beurt wel, eerder of later, dan staat zij alleen bij de geopende pagina's.
- AIMM noemt nooit een pagina als niet gelezen op een gok. Is niet vast te stellen welk adres mislukte, dan blijft die opening
  onvermeld. Dat is een bekende grens en gaat vóór volledigheid.
- Zoeken zonder treffer in een gelezen pagina, een afbeelding van een bladzijde en een gewone zoekopdracht zijn geen gemiste pagina.
- Geopende pagina's, hun titel, tijdstip en herkomst, de zoekopdrachten en alles bij Claude blijven gelijk.

## Acceptatie

De webstappen van Codex zijn in de testomgeving niet op te roepen zonder abonnement. Verwerk daarom de vijf stappen hierboven, zoals
Codex ze gaf, met de lezer van Codex.

1. Na stap 1 en 2 staan het Jumbo-adres en het Ahold-jaarverslag bij de niet gelezen pagina's. Nu blijft die lijst leeg.
2. Stap 3 en 5 voegen daar niets aan toe. Het kwartaalbericht `QR - 2026 Q3 DOC` staat bij de geopende pagina's.
3. Stap 4 noemt `bestaat-niet-1` en niet `bestaat-niet-2`.
4. Slaagt een opening van het Jumbo-adres in dezelfde beurt, vóór of na de mislukking, dan staat het alleen bij de geopende pagina's.
5. Lukt in één stap het eerste adres en mislukt het tweede, dan staat het eerste niet bij de niet gelezen pagina's.
6. Een antwoord van Codex met de uitkomst van stap 1 toont het Jumbo-adres op het scherm onder *Opgevraagd, maar niet gelezen*.
   **Kopieer antwoord** noemt het ook.

Al bewaarde antwoorden blijven zoals ze zijn. Een nieuwe automatische test is niet nodig volgens
[CLAUDE.md](../../../CLAUDE.md#automatische-tests).
