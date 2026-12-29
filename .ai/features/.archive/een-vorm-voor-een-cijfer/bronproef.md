# Bronproef: bestaat er al één vorm voor een getoond cijfer?

29 december 2026, op `a25f006` (de versie die live draait). De proef leest alleen; zij wijzigt niets
in de app of de gedeelde broncache.

## Opzet

1. Een wegwerpkopie van de database van de app, in een afgesloten netwerk zonder toegang tot bronnen.
2. Met de API van de te meten versie: per aandeel `werk_bij` en `_werk_prijs_bij`, daarna de
   gespreksbasis via `lees_gespreksbasis` en `dialoog._inhoud`.
3. Met de webversie van dezelfde versie: die basis door `/api/gesprekspakket`, over 5 en 10 jaar.
4. Het antwoord bevat de pakkettekst en de lijst `cijfers`.

Twee metingen met dezelfde versie geven per veld dezelfde uitkomst.

## Wat het scherm nu teruggeeft

`/api/gesprekspakket` tekent de kaarten en leest de cijfers terug uit die weergave
([dialoog/cijfers.tsx](../../../../frontend/app/dialoog/cijfers.tsx), `vasteGegevens` en `leesCijfers`).
Elke kaart wijst een cijfer aan met `cijfer(...)` uit
[cijferkenmerk.ts](../../../../frontend/app/cijferkenmerk.ts). Elk cijfer heeft daarna dezelfde vorm:

| Gegeven | Voorbeeld, Ahold Delhaize 2025 |
|---|---|
| `kaart` | Herinvestering |
| `begrip` | Geschatte vervangingsbehoefte |
| `jaar` | 2025 |
| `tekst` | 2.186 miljoen EUR · afgeleid uit tabel · geschat |
| `geschat` | ja |
| `toelichting` | de bronposten, de strategie met haar berekening (3.586 − 1.400), de toelichting en het voorbehoud |

De openingsvraag bij een kaart stelt haar cijfers apart samen in
[dialoog/kaartcijfers.ts](../../../../frontend/app/dialoog/kaartcijfers.ts). Voor Herinvestering is dat het
gemiddelde verschil over de periode.

## Omvang

Twaalf aandelen: `AD.AS`, `ASML.AS`, `BAC.US`, `DIS.US`, `GOOGL.US`, `GPC.US`, `MU.US`, `NFLX.US`,
`NKE.US`, `SHELL.AS`, `SLIGR.AS`, `TTE.PA`.

| | 5 jaar | 10 jaar |
|---|---|---|
| Cijfers, alle kaarten | 7.455 | 9.716 |
| Cijfers op de kaart Herinvestering | 165 | 276 |

Cijfers per kaart over 5 jaar:

| Kaart | Cijfers |
|---|---|
| Koers en jaarwinst | 2.546 |
| Winst en kas | 715 |
| Brug van winst naar kas | 645 |
| Weerbaarheid | 644 |
| Rendement op kapitaal | 480 |
| Prijsmaatstaven | 395 |
| Van bedrijfsresultaat naar groepswinst | 385 |
| Uitkering en kas | 330 |
| Groei van omzet tot winst | 260 |
| Jaarcijfers en marge | 260 |
| Aandelen en winst per aandeel | 229 |
| Klant en concurrentie | 165 |
| Herinvestering | 165 |
| Prijs door de jaren | 132 |
| Vereiste groei | 93 |
| Kerncijfers | 11 |

## Waarom Herinvestering als eerste

Elf van de twaalf aandelen hebben de kaart; de bank niet. Over 5 jaar heeft elk aandeel 15 cijfers:
drie begrippen maal vijf jaar. Samen dekken zij elke eigenschap van de vorm:

| Begrip | Grens | Status | Aantal |
|---|---|---|---|
| Bruto kasinvesteringen | geen | gerapporteerd | 33 |
| Bruto kasinvesteringen | geen | afgeleid uit meerdere posten | 2 |
| Bruto kasinvesteringen | minstens | gerapporteerd | 11 |
| Bruto kasinvesteringen | minstens | afgeleid uit meerdere posten | 6 |
| Bruto kasinvesteringen | open | — | 3 |
| Geschatte vervangingsbehoefte | geen | afgeleid uit tabel · geschat | 9 |
| Geschatte vervangingsbehoefte | hoogstens | geschat | 5 |
| Geschatte vervangingsbehoefte | open | — | 41 |
| Verschil | geen | afgeleid uit tabel · geschat | 9 |
| Verschil | minstens | geschat | 5 |
| Verschil | open | — | 41 |

Voorbeelden uit de meting:

| Aandeel en jaar | Begrip | Tekst |
|---|---|---|
| Ahold Delhaize 2025 | Bruto kasinvesteringen | 2.564 miljoen EUR · gerapporteerd |
| Ahold Delhaize 2025 | Geschatte vervangingsbehoefte | 2.186 miljoen EUR · afgeleid uit tabel · geschat |
| Ahold Delhaize 2025 | Verschil | 378 miljoen EUR · afgeleid uit tabel · geschat |
| Disney 2026 | Geschatte vervangingsbehoefte | hoogstens 4.419 miljoen USD · geschat |
| Disney 2026 | Verschil | minstens 4.279 miljoen USD · geschat |
| Sligro 2024 | Bruto kasinvesteringen | minstens 52 miljoen EUR · afgeleid uit meerdere posten |
| Sligro 2024 | Geschatte vervangingsbehoefte | open |

Het verschil is een berekening uit de twee andere cijfers. Zijn toelichting herhaalt hun herkomst en
voorbehoud. Dat toetst of de vorm "de cijfers waaruit het volgt" draagt.

## Wat de proef niet toont

- Of één vorm ook past op een verhouding, een groei over een periode, een cijfer met een eigen
  peildatum en de koersgrafiek. De telling per kaart laat zien waar dat het eerst speelt:
  Koers en jaarwinst is veruit de grootste.
- De twaalf aandelen bevatten één bank en geen verzekeraar.
- De gemiddelden bovenaan de kaart Herinvestering staan niet als cijfer in de lijst. Alleen de
  openingsvraag noemt het gemiddelde verschil.

## Bekende verschillen op de startversie

- Bij Sligro en Micron over 5 jaar staat "miljoenen undefined" in de toelichting van het open
  kerncijfer voor kas tegenover winst.
- Op de kaart Aandelen en winst per aandeel staat de groei van mijn deel per aandeel met `≈` in de
  bedragenlijst en zonder in het verloop, onder meer bij Ahold Delhaize, Alphabet en Shell. Stap 2a
  herstelt dit.
