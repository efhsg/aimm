# Een juiste cijferlink krijgt de waarschuwing ‘ander begrip’

Vervangt [Cijfercontrole bij kaartnaam en kaspost](../cijfercontrole-bij-kaart-en-kaspost/report.md).

## Symptoom

Shell PLC, SHELL.AS, Euronext Amsterdam, 2021–2025. De Sectorkenner legt uit hoeveel belasting Shell betaalt.
AIMM zet *niet te controleren* bij juiste bedragen, met als reden ‘hier staat een ander begrip’.
Dit zijn drie opgeslagen fragmenten. De sleutels horen bij deze levering; neem bij naspelen die van het eigen pakket.

```md
De daadwerkelijk betaalde operationele winstbelasting bedroeg [−11.638 miljoen USD](aimm:31c8-285) in 2025, tegenover 6.589 miljoen bij BP en 9.622 miljoen bij TotalEnergies.

| Daadwerkelijk betaald in 2025 | Bedrag |
|---|---|
| Winstbelasting op operationele activiteiten | [−11.638 miljoen USD](aimm:31c8-285) |

Op de kaart [Van bedrijfsresultaat naar groepswinst](aimm:winstbrug) staat voor 2025 een geboekte winstbelasting van [−11.637 miljoen USD](aimm:31c8-40).
```

De links zijn juist. In Shells ESEF 2025 is −11.637 de belastinglast (f-40) en −11.638 het operationele deel van
de betaling (f-402), zie de [bronproef van D9](../../../features/.archive/d9-actieve-beurt/spec.md#bronproef).

**Het gebeurt vaker, en de controle ving niets.** Op 31 december 2026 zijn alle 291 cijferlinks in de opgeslagen
antwoorden nagerekend met `uitspraak.ts` van `166853b3` en de cijfers die bij elk antwoord horen. Tien links
sneuvelden op het begrip. Alle tien waren juist. Het gaat ook om Ahold Delhaize (kostprijs 73,46 per 100 omzet
in 2025) en bij Shell om *Overig*, winst per aandeel in euro en koers / gemiddelde winst. De controle op jaar
wees er negen af, die op waarde, eenheid of status vijftien. Die 24 zijn hier niet beoordeeld.

## Oorzaak

Rapportage leidt uit de zin af welk begrip de specialist bedoelt. `anderBegrip` in
`frontend/app/dialoog/uitspraak.ts` zoekt namen uit het pakket in de tekst en leest een andere naam als tegenspraak.
Een kaartnaam, een Nederlandse omschrijving van een Engelse post of een kortere naam telt dan als een ander begrip.
Betekenis is zo niet vast te stellen. Lus #337 breidde de woordregels in acht rondes uit.
Alle negen reviews keurden de uitkomst af.

De belegger kan het zelf ook niet zien. De naam van de bronpost staat alleen in de aanwijzer en achter een klik.
Op de telefoon ontbreekt zij bij het getal.

## Gewenst gedrag

Bij elk bevestigd cijfer in een antwoord lees ik zonder klik of aanwijzer welke bronpost en periode het is,
bijvoorbeeld *Winstbelasting 2025*. De naam komt uit het vastgelegde cijfer en is herkenbaar als toevoeging van AIMM.
Zij staat bij haar eigen getal, ook als er meer getallen in een zin of tabel staan, en gaat mee in de kopie.
In een citaat uit het antwoord hoort zij niet.

AIMM oordeelt niet meer of de zin het juiste begrip noemt. De uitleg onder het antwoord zegt dat: AIMM bevestigt
het getal en noemt de post, en of de zin die post goed omschrijft, beoordeel ik zelf. Noemt de specialist de
belastinglast ‘groepswinst’, dan volgt dus geen waarschuwing (akkoord Erwin, 31 december 2026).

De controles op waarde, teken, jaar, eenheid en status houden hun huidige uitkomst. Opgeslagen antwoorden,
jaarcijfers en berekeningen veranderen niet. Code die alleen het begrip beoordeelde, vervalt,
ook in de beschrijving in de README.

## Acceptatie

Speel in de testomgeving één antwoord na met de Shell-cijfers uit de gedeelde levering.

1. De drie fragmenten uit het symptoom geven geen waarschuwing. Bij −11.637 miljoen USD staat *Winstbelasting 2025*.
   Bij −11.638 miljoen USD staat in zin en tabel *Income taxes paid, classified as operating activities 2025*.
2. Noem −11.637 miljoen USD in een zin de groepswinst van 2025. Er komt geen waarschuwing en bij het getal staat
   *Winstbelasting 2025*.
3. Zet −11.637 miljoen USD in een zin bij 2024 en schrijf in een andere zin −11.673 miljoen USD met dezelfde link.
   Beide getallen houden het teken *niet te controleren* met hun reden.
4. Op 375 px zijn de namen in zin en tabel volledig te lezen en blijft zichtbaar bij welk getal ze horen.
   In de gekopieerde tekst staan dezelfde namen bij dezelfde getallen.

## Reparatie

**Oorzaak weg.** `anderBegrip` en de regels die alleen het begrip dienden, zijn uit `frontend/app/dialoog/uitspraak.ts` verwijderd.
Zij stond als laatste in de rij controles. De controles op waarde, teken, eenheid, status en jaar stonden ervoor en houden dezelfde
regels en volgorde. `weerlegd` leest nu alleen nog jaren.

**De naam bij het getal.** `duid` in `frontend/app/dialoog/antwoord.tsx` geeft bij een bevestigd cijfer de naam uit het vastgelegde
cijfer (`cijfernaam`: begrip en periode). Die ene beslissing bereikt elke plek waar de belegger het antwoord leest:

- zin, lijst, kop en tabelcel: kleiner en tussen haakjes achter het getal, in een cel eronder;
- de kolomkop die een smalle tabel bij elke cel herhaalt, en de eerste zin in de ingeklapte rij, allebei via `Zin`;
- de kopie, daar als `(AIMM: Winstbelasting 2025)`, want zonder opmaak zijn haakjes van AIMM en van de specialist niet te onderscheiden.

De naam is een toevoeging zoals een webadres en valt dus buiten elk citaat. De uitleg onder het antwoord, **Let op** in de kopie en de
README zeggen dat AIMM de post noemt en dat de belegger zelf beoordeelt of de zin die goed omschrijft.

**Bewijs.** Eigen testomgeving, SHELL.AS toegevoegd via Zoeken, cijfers uit het register van de gedeelde cache, periode 2021–2025.
De nagebootste modeldienst van `scripts/proef_dialoog.py` gaf één antwoord met de fragmenten en varianten hieronder.

| Invoer | Uitkomst |
|---|---|
| Drie fragmenten uit het symptoom | Geen waarschuwing. *Winstbelasting 2025* bij −11.637; *Income taxes paid, classified as operating activities 2025* bij −11.638, in zin en tabel |
| −11.637 als groepswinst van 2025 | Geen waarschuwing, *Winstbelasting 2025* |
| −11.637 bij 2024 | *Niet te controleren*: de verwijzing gaat over 2025 |
| −11.673 met dezelfde link | *Niet te controleren*: AIMM legde −11.637 miljoen USD vast |
| Twee getallen in één zin, cel of kolomkop | Elk getal zijn eigen naam |
| 375 px en 760 px, tabellen met 2, 3, 4 en 6 kolommen | Namen volledig leesbaar, geen horizontale overloop |
| Kopie | Dezelfde namen bij dezelfde getallen |
| Citaat over een zin en een tabel, daarna verstuurd | Zonder namen, door de server aanvaard |

De typecontrole en `scripts/architectuur.sh` slagen. De typecontrole liep vóór de laatste stijlwijziging; daarna is alleen CSS gewijzigd
en de webapp opnieuw gebouwd. De backend is niet gewijzigd en haar tests zijn niet gedraaid. Er is geen automatische test toegevoegd.

**Open.**

- De 291 opgeslagen cijferlinks zijn niet opnieuw nagerekend. Dat de andere controles gelijk blijven, volgt uit de code.
- De 24 afwijzingen op jaar, waarde, eenheid of status uit het symptoom blijven zoals zij waren.
- De levering `SHEL.LSE` uit de standaardlijst noemt de betaling *Income Taxes Paid Classified As Operating Activities*. Voor de naam
  uit de acceptatie is dus SHELL.AS uit het register nodig.

<!-- promptmanager-loop-run-trace run=938 -->
### Runspoor AIMM #343

Dit runspoor vat het opgeslagen bewijs van AIMM #343 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #343
- Keten: `Bugfix`
- Branch: `delivery/run-938-naam-bij-cijferlink` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `d7d2d57ffa9f`, spec `6e1c3643904a`

#### Release

- Automatisch geaccepteerd op 2026-12-31 02:50:25 na een positieve acceptatieproef (item #16323).
- Releasecommit: `3d7a2ed5d06e`
- Mergecommit: `a950f3d3d8df`
- Gedeployde commit: `a950f3d3d8df`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `d7d2d57ffa9f`, spec `6e1c3643904a`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `d7d2d57ffa9f`, spec `6e1c3643904a`
- Opdracht `sh scripts/opslagcontrole.sh --bij-wijziging`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `d7d2d57ffa9f`, spec `6e1c3643904a`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `d7d2d57ffa9f`, spec `6e1c3643904a`, bevindingen: 1
  - middel: Bij '\[−11.637\](aimm:31c8-40) miljoen USD' bevestigt de bestaande controle terecht het bedrag, maar scherm en kopie plaatsen de postnaam tussen −11.637 en miljoen USD, waardoor de belegger de schaal en valuta minder gemakkelijk bij het bedrag leest.
  - Tegelijk met de controles (item #16318): controles green in 32 s, review in 54 s

#### Acceptatieproeven

- Versie `3d7a2ed5d06e`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
