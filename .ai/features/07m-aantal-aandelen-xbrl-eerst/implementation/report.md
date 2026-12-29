# Bouwverslag 07m: het aantal aandelen, XBRL eerst

Hoort bij de [spec](../spec.md) en de [bronproef](../bronproef.md).

## Resultaat

Bij een Europese onderneming komt het aantal aandelen nu uit het laatste jaarverslag als dat het in XBRL meldt:
rechtstreeks, en anders als uitgegeven min ingekochte aandelen. Alleen als beide ontbreken, levert EODHD het, met de
reden. Voor Amerikaanse ondernemingen verandert niets.

| Onderneming | Vóór | Nu | Herkomst |
|---|---|---|---|
| ASML | 385.417.742, zonder dag | 385.400.000 per 31 december 2025 | gerapporteerd |
| TotalEnergies | 2.180.379.851, zonder dag | 2.142.883.014 per 31 december 2025 | afgeleid: 2.206.585.543 − 63.702.529 |
| Ahold Delhaize, Shell, LVMH, Air Liquide, Iberdrola, Sligro | EODHD | hetzelfde aantal | EODHD, met de reden |

## Hoe het werkt

- **Normalisatie beslist de bron.** `_uitstaand` in `normalisatie/per_aandeel.py` leest alle indieningen van het laatste
  jaarverslag samen; `_standen` leest er één. De begrippen en onderdelen staan in `tabellen/ifrs.json`.
- **Analyse** behandelt een aantal uit het jaarverslag als dat van het SEC-voorblad: peildatum, splitsingscontrole en geen `≈`.
  Bij open bewijs over de soorten vergelijkt zij het met het EODHD-jaarcijfer, niet met het latere kwartaalcijfer.
- **Rapportage** toont één gedeelde rij `Aantalrij`, ook bij banken en verzekeraars.
- Opgeslagen jaarcijfers en prijzen worden opnieuw berekend: `PUBLICATIEKEUZE` 162 en `PRIJSVERSIE` 35.

Keuzes waar de spec ruimte liet:

- Een afleiding telt alleen als het verslag onder `NumberOfSharesIssued` precies geplaatst kapitaal en ingekochte aandelen
  als onderdelen noemt. Het minteken bij ingekochte aandelen mag ontbreken; de kolom zegt al wat het is.
- Verschillen twee indieningen alleen in afronding, dan spreken zij elkaar niet tegen.
- Meldt een verslag het aantal alleen per soort, dan staan die aantallen in **Herkomst** en blijft het totaal open. AIMM valt
  dan niet terug op EODHD, want dat kan één van de soorten zijn.

## Bewijs

**Bronproef, vóór en na.** Elke levering uit het register en uit `proef-09k` is met commit `87bb0d8` en met deze code
genormaliseerd en geprijsd op dezelfde proefkoers van 100, met de cache alleen-lezen.

- Alleen bij ASML en TotalEnergies veranderen beurswaarde, kasrendement, uitkeringsrendement en vereiste groei.
- Bij Nordea verandert het aantal naar 3.434.000.000; de beurswaarde was en blijft open door het bewijs over de soorten.
- Bij elke andere Europese onderneming verandert alleen de toelichting bij het aantal. Alle Amerikaanse uitkomsten zijn gelijk,
  ook Walmart met 7.918.469.898 per 25 november 2026.
- LVMH houdt 490.630.174 van EODHD, met de reden dat het verslag alleen uitgegeven aandelen meldt.
- Met een nagebootste splitsing op 10 februari 2026 blijft de beurswaarde van ASML en TotalEnergies open, met die datum.

**Scherm.** In de testomgeving, met klaargezette leveringen en de koers van 28 december 2026:

| Proef | Gezien |
|---|---|
| ASML | "Aantal per 31 december 2025; wijkt 0,5% af van het kwartaalcijfer per 30 september 2026"; in **Herkomst** 0,9% onder het EODHD-jaarcijfer over 2025; geen `≈` om het aantal |
| TotalEnergies | 2.142.883.014, afgeleid, beide posten met een eigen link; verschil 5,1%; de beurswaarde staat er |
| Ahold Delhaize | 873.011.999, zonder peildatum; de reden staat in **Herkomst**; `≈` blijft |
| Breedte 320 px | geen horizontaal schuiven op deze drie pagina's |

De feit-id's in de links staan in de opgeslagen rapportpakketten op de regels "Balance at December 31, 2025" (ASML) en
"Au 31 décembre 2025" (TotalEnergies). De viewer zelf is niet geopend.

**Regressietests** in `tests/test_prijs.py`: welk aantal als uitstaand telt, en de vergelijking met het jaarcijfer.

## Wat open blijft

- LVMH en Walmart zijn niet op het scherm bekeken; zij staan niet in de lijst voor de testomgeving. Hun aantallen komen uit de
  bronproef.
- Een aantal per soort, twee strijdige indieningen en een verslag met een ander onderdeel komen in de cache niet voor. De
  laatste twee zijn alleen met nagebootste feiten getoetst; de weergave per soort is niet getoetst.
- Het begrip garandeert niet dat eigen aandelen eraf zijn. Bij Nordea zijn dat er 14,0 miljoen (0,4%). **Herkomst** zegt dat
  AIMM ze niet aftrekt.
