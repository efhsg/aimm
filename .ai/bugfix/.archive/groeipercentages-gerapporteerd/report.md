# D4.3 — Codex noemt berekende groeipercentages gerapporteerd

## Symptoom

In de live proef van 25 december 2026 met Ahold Delhaize (AD, 2021–2025)
schreef de Fundamentele belegger via Codex onder **Hardheid** precies
“Beide groeipercentages zijn gerapporteerd.” De links naar +15,2% en +0,8%
openden wel de juiste cijfers. De belegger kan hierdoor ten onrechte denken
dat het bedrijf deze vergelijking zelf zo heeft gepubliceerd.

## Gewenst gedrag

Houd de herkomst van de jaarbedragen en die van de verandering uit elkaar.
Een groeipercentage dat AIMM berekent uit gerapporteerde bedragen is berekend.
Onderzoek waar dat onderscheid verloren gaat, ook in het cijferpakket en de
werkelijke modelinvoer. Herstel het bij de verantwoordelijke module voor alle
ondernemingen. Behoud de getallen, bronverwijzingen en bestaande gesprekken.

## Acceptatie

Stel in een nieuw vijfjaarsgesprek zonder kaart bij Ahold Delhaize als
Fundamentele belegger dezelfde vraag als in de live proef.

> Waarom groeide de winst per aandeel harder dan de groepswinst? Geef beide groeipercentages en het geschatte aantal aandelen in 2025 met verwijzingen.

Controleer de modelinvoer en een echt nieuw Codex-antwoord. Blijkt ook onder
**Hardheid** dat AIMM de groei berekent uit de gerapporteerde jaarbedragen?
Controleer +15,2% uit 2,17 en 2,50 EUR per aandeel en +0,8% uit 2.246 en
2.264 miljoen EUR groepswinst. Beide verwijzingen blijven controleerbaar.
Het geschatte gemiddelde aantal aandelen in 2025 blijft circa 905,6 miljoen
met het bijbehorende voorbehoud. Leg vast wat de proef bewijst en welke
onzekerheid bij vrije antwoordtekst blijft.

# Reparatie

## Oorzaak

De groeikaart (`frontend/app/verdienkracht/groei.tsx`) zette de status van de twee jaarbedragen zonder onderscheid achter het
percentage: “+15,2% · 2,17 (2021) → 2,50 (2025) EUR · verwaterd · gerapporteerd · hele groep”. Die tekst staat zowel in het
cijferpakket als bij het cijfer waarnaar een gesprek verwijst. De lijst met verwijzingen
(`backend/aimm/duiding/verwijzing.py`) gaf alleen periode en percentage. Codex las dus nergens dat AIMM de groei berekent.

## Herstel

| Wat | Waar |
|---|---|
| Eén regel voor pakket en gesprek: “+15,2% · berekend door AIMM uit 2,17 (2021) → 2,50 (2025) EUR · status van de jaarbedragen: verwaterd · gerapporteerd · hele groep”. “Geschat” staat direct achter het percentage. De kaart zegt boven de balken dat AIMM de groei berekent. | `groei.tsx` |
| “44,5% van de winst (berekend)” bij Betaald voor inkoop. Daar stond “gerapporteerd” ook achter een eigen percentage. | `kapitaalallocatie.tsx` |
| Een link krijgt “(berekend)” als de kaart dat cijfer zo noemt. | `verwijzing.py` |
| Uitleg van “(berekend)” en van het verschil met gerapporteerd. **Hardheid** vraagt beide apart te noemen. Geldt ook bij kopiëren. | `duiding/dialoog.md`, `duiding/sjabloon.md` |
| Een eerder ingevoegd cijfer wordt teruggevonden op cijfer en waarde binnen dezelfde vastgelegde cijfers, niet meer op de hele tekst. Anders zou dit herstel oude gesprekken breken. | `dialoog/bewijs.tsx` |

Er is geen berekening gewijzigd en geen test bijgekomen.

## Bewijs

**Modelinvoer, alle 20 ondernemingen van `loop-65`, 5 en 10 jaar.** De 72 groeicijfers van de groeikaart met een percentage noemen
de berekening en apart de status van de jaarbedragen. Alle 924 cijfers met een percentage of waarde per 100 heten berekend. Bij Ahold,
Shell en Nike zijn cijfers, waarden en volgorde gelijk aan die van vóór het herstel; alleen de tekst bij groei en inkoop veranderde.
De vormen afgeleid, omgerekend voor een splitsing, beperkt vergelijkbaar, geschat, van verlies naar winst en open kwamen voor.

**Browser met de testdienst** (echte Codex-software, nagebootst model; AD.AS uit `loop-65` nr. 2, exacte vraag, nieuw vijfjaarsgesprek
zonder kaart). De invoer die de testdienst ontving, bevat beide groeiregels en beide links met “(berekend)”.

**Bestaand gesprek.** Nagebootst door in de testdatabase de oude tekst in een verstuurde beurt terug te zetten. Bij 1366×768 openen
+15,2% (2,17 en 2,50 EUR), +0,8% (2.246 en 2.264 miljoen EUR) en ≈ 905,6 miljoen aandelen (2.264 / 2,50, bereik 903,6–907,6, met
voorbehoud). Ook het oude ingevoegde cijfer opent zijn herkomst.

**Echte Codex, uitgevoerd en gemeld door Erwin**, niet door de bouwer: gpt-6.3-astra op een geïsoleerde kopie van 13:15, zelfde
levering en vraag. Onder Hardheid stond: “Deels geschat. De groepswinst en verwaterde winst per aandeel zijn gerapporteerd. AIMM
berekende beide groeipercentages en leidde het gemiddelde aantal aandelen af.” Na heropening openden de drie cijfers de juiste bedragen.

*Versievoorbehoud.* Die kopie had een eerdere vorm van de statusregel in `verwijzing.py`. Nagerekend geven beide vormen in alle 40
invoeren dezelfde status bij elke link. Daarna is alleen de plaats van “geschat” gewijzigd; dat verandert de invoer van Genuine Parts en
niet die van Ahold. De kopie zelf is niet vergeleken en de echte proef is niet herhaald op de laatste code.

`check.sh` (314 tests en typecontrole) en `architectuur.sh` slagen op de laatste code. `opslagcontrole.sh` slaagde vóór de laatste
wijziging, die alleen de weergave raakt.

## Routes

| Route | Uitkomst |
|---|---|
| Nieuw gesprek en volgende beurt | Krijgen de nieuwe invoer; zelfde functie. Alleen het nieuwe gesprek is beproefd. |
| Cijferpakket kopiëren, met of zonder specialist | Zelfde pakkettekst en hetzelfde sjabloon; niet apart in de browser beproefd. |
| Cijfer invoegen in een vraag | Gebruikt dezelfde nieuwe tekst. |
| Kaart op het scherm | Beproefd bij Ahold. |
| Cijfers van het tabblad Prijs | In de code hebben berekende rijen de status berekend. Niet beproefd: de testomgeving heeft geen koersen. |

## Open

- **Vrije tekst.** De invoer is nu eenduidig, maar een model kan de herkomst nog steeds verkeerd verwoorden. AIMM controleert bij een
  link getal, eenheid, periode en begrip, niet of de zin “berekend” of “gerapporteerd” klopt. Eén goed antwoord bewijst dat niet voor
  elk volgend antwoord.
- **Oude beurten.** Bewaarde antwoorden en modelinvoer blijven zoals ze waren. **Opnieuw proberen** bij een oude mislukte beurt
  gebruikt daarom nog de oude invoer.
- **Niet verstuurd concept.** Een vooraf ingevoegd groei- of inkoopcijfer met de oude tekst vervalt; **Kies opnieuw** of
  **Verwijder** staat erbij. Zo krijgt de specialist nooit een andere tekst dan de belegger zag.

<!-- promptmanager-loop-run-trace run=780 -->
### Runspoor AIMM #185

Dit runspoor vat het opgeslagen bewijs van AIMM #185 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #185
- Keten: `Bugfix`
- Branch: `delivery/run-780-groeipercentages-gerapporteerd` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `f25d6ea0c369`, spec `de5339f00855`

#### Release

- Automatisch geaccepteerd op 2026-12-25 13:26:08 na een positieve acceptatieproef (item #13389).
- Releasecommit: `9506aec8d21d`
- Mergecommit: `075bcadf3268`
- Gedeployde commit: `075bcadf3268`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `f25d6ea0c369`, spec `de5339f00855`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `f25d6ea0c369`, spec `de5339f00855`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `f25d6ea0c369`, spec `de5339f00855`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `f25d6ea0c369`, spec `de5339f00855`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #13384): controles green in 70 s, review in 48 s

#### Acceptatieproeven

- Versie `9506aec8d21d`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
