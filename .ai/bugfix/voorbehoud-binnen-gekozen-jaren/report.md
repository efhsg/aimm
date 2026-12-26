# Voorbehoud bij rendement noemt jaren buiten de gekozen periode

## Bronproef en symptoom

AIMM #195, R1-F1. Lees via Opslag de opgeslagen levering van DIS.US, normaliseer en
analyseer. Kies bij Verdienkracht vijf jaar. Het rendement over 2022–2026 is gemiddeld
5,7%, met 9,0% in 2026. Het voorbehoud over het weggelaten deelnemingsresultaat in
kapitaal.voorbehoud noemt ook 2019 en 2021. De analyse maakt de melding over de hele
reeks. De belegger kan daardoor denken dat oudere jaren meetellen.

## Verwacht en te toetsen

Toon uitsluitend de geraakte jaren uit de gekozen periode, ook naast een tweede aandeel.
Bij Disney blijven alle vijf jaren 2022–2026 in het voorbehoud. Bij de volledige reeks
blijven 2019 en 2021 zichtbaar en blijft 2020 buiten de opsomming. Controleer ook een
periode zonder geraakt jaar en een met slechts enkele geraakte jaren. Behoud de cijfers,
de beperkingen bij Shell en TotalEnergies en de afwezigheid ervan bij Ahold en Walmart.
Leid de jaren af uit de onderbouwing zonder nieuwe bronvraag of regels per bedrijf.

## Reparatie

**Oorzaak.** `backend/aimm/analyse/ondernemingen.py` maakte het voorbehoud eenmaal over alle boekjaren en zette het op
`kapitaal.voorbehoud`. Rapportage kort alleen de jaarrijen in tot de gekozen periode, niet deze tekst.

**Herstel.** Analyse maakt het voorbehoud nu per periode, uit dezelfde jaren als het gemiddelde ernaast:
`kerncijfers.perioden[5 of 10].rendement.voorbehoud`, met de geraakte jaren en de tekst. De regel die een jaar als geraakt
aanwijst en de woorden zijn ongewijzigd. Alle schermen lezen het via één functie, `rendementsvoorbehoud` in
`frontend/app/verdienkracht/index.tsx`. `ANALYSEVERSIE` gaat van 37 naar 38, zodat opgeslagen uitkomsten zonder bronvraag
worden herrekend. De roadmap noemde deze fout nog als open; die regel is aangepast.

**Routes.** Nagelopen in de testomgeving met Disney en Shell uit `proef-09k-28`:

| Route | Uitkomst bij Disney |
|---|---|
| Kaart Rendement en kerncijfertegel, vijf jaar | 2022–2026; gemiddeld 5,7%, laatste jaar 9,0% |
| Dezelfde, tien jaar | 2019 en 2021 tot en met 2026, zonder 2020 |
| Vergelijking met Shell | 2022–2026; bij Shell 2021–2025 |
| Cijferpakket, ook voor een gesprek | Gelijk aan de kaart, bij vijf en tien jaar |
| Openingsvraag bij de kaart Rendement | "met voorbehoud" bij 2026 |

De openingsvraag noemt een cijfer nu alleen "met voorbehoud" als het getoonde jaar zelf is geraakt. Voorheen gebeurde dat
bij elk geraakt jaar in de reeks. Dit volgt uit de code; in de broncache heeft geen onderneming nu een recent rendement
zonder en een ouder rendement met dit voorbehoud.

**Bewijs over alle leveringen.** De 36 leveringen uit `loop-65` en het register zijn met de oude en de nieuwe code
genormaliseerd en geanalyseerd. Buiten dit voorbehoud en het versienummer is elke analyse-uitkomst gelijk. Shell (beide
noteringen) en TotalEnergies houden 2021–2025. Ahold Delhaize en Walmart houden geen voorbehoud.

| Randgeval | Vijf jaar | Tien jaar |
|---|---|---|
| Enkele geraakte jaren: Airbus, ongewijzigde levering | 2021–2022 | 2021–2022 |
| Enkele geraakte jaren: Disney, reeks afgekapt na 2021 | 2019, 2021 | 2019, 2021 |
| Geen geraakt jaar: Disney, reeks afgekapt na 2018 | geen | niet getoetst |
| Geen geraakt jaar in de korte periode: Disney, tegenproef vanaf 2022 weggehaald | geen | 2019, 2021 |

`scripts/check.sh` (417 tests en TypeScript), `scripts/architectuur.sh` en `scripts/opslagcontrole.sh` zijn groen. Er is geen
nieuwe test toegevoegd: de fout is zichtbaar op het scherm en de regel staat op één plek.

**Grens.** Cijfers die al bij een gesprek zijn vastgelegd, wijzigen niet. Zo'n oudere uitkomst heeft alleen de tekst over alle
boekjaren. Rapportage blijft die tonen, omdat de beperking anders zou verdwijnen. In de database van de app geldt dat op
26 december 2026 voor één vastlegging, van Shell. Daar vallen de genoemde jaren 2021–2025 samen met de periode van vijf jaar.
Wie vóór de nieuwe versie een gesprek over Disney vastlegt, houdt daarin de oude tekst tot die overstapt op de cijfers van nu.
