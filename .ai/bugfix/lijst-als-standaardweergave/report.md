# Mijn aandelen opent in Per sector in plaats van in de lijst

## Symptoom en bronproef

Mijn aandelen opent zonder bewaarde keuze in de weergave Per sector. Erwin koos op
28 december 2026 de lijst als standaard: een aandeel snel vinden gaat in de lijst beter dan
via de sector. Dit wijzigt de keuze uit
[Mijn aandelen: zoeken en lijst](../../features/.archive/mijn-aandelen-lijst/spec.md).

Gelezen in `frontend/app/overzicht.ts` op `main` (commit `5880114`): de beginwaarde van de
weergave is Per sector. Het scherm bewaart weergave en sortering bovendien meteen bij het
openen, ook als ik niets koos. Een browser die het scherm al opende, heeft daardoor Per sector
bewaard zonder dat ik die koos. Alleen de beginwaarde wijzigen verandert in zo'n browser niets.

## Gewenst gedrag

Zonder eigen keuze opent Mijn aandelen in de lijst, op naam oplopend. Dat geldt ook in een
browser die het scherm al opende maar waarin ik nooit een weergave koos. Een keuze die ik vóór
deze wijziging maakte, mag daarbij eenmalig vervallen, samen met de bewaarde sortering.

Kies ik daarna zelf een weergave of sortering, dan blijft die staan, ook na het sluiten van de
browser, zoals nu. Onder 1000 px breed geldt dezelfde standaard, in de telefoonweergave van de
lijst. Zoeken, de keuzelijst en alles in de twee weergaven zelf blijven gelijk. Werk de
paragraaf Mijn aandelen in het ontwerp bij.

## Acceptatie

1. Open Mijn aandelen op 1280 × 800 in een browser zonder bewaarde gegevens van AIMM. De
   lijst staat er, op naam oplopend, en de knop Lijst is gekozen.
2. Kies Per sector en herlaad: Per sector blijft staan. Kies Lijst, sorteer op gemiddeld
   rendement en herlaad: de lijst en die sortering blijven staan.
3. Zet de browser in de toestand van vóór deze wijziging: het scherm is geopend met de code
   van commit `5880114` en er is geen weergave gekozen. Open het scherm met de nieuwe code:
   de lijst staat er.
4. Herhaal stap 1 op 390 px breed: de aandelen staan als één lijst op naam, zonder
   sectorkoppen.
