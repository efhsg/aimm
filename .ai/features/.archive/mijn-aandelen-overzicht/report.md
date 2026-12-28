# Verslag Mijn aandelen als overzicht

## Resultaat

Mijn aandelen toont alle dertien aandelen in zeven sectorblokken. Op 1280 × 800 past de hele pagina zonder scrollen.
Eén klik op een aandeel opent Verdienkracht. Details, notering wijzigen en verwijderen staan achter **Beheren**.

## Keuzes

- Alleen Rapportage is gewijzigd. De twee bestaande leesroutes leveren alles.
- `Aandeelvlak` ([aandelenstand.tsx](../../../../frontend/app/aandelenstand.tsx)) beslist wat een aandeel toont en vervangt de drie cellen van de tabel.
- Een signaal over de jaarcijfers staat bij het aandeel. De beslissing herhaalt het niet en meldt alleen “Dit is de laatste bekende stand.”
- Tijdens het laden staat “Beslissing laden…” op de tweede regel, zodat de lijst daarna niet verspringt.
- De voetregel eindigt met “Details en redenen per aandeel staan onder Beheren.” In de beheerstand verwijst een signaal naar “de details”.
- In de beheerstand blijven signalen en beslissingen staan. Het voorbeeld toont ze daar niet, maar de spec verbergt alleen het rendement.
- De pagina houdt de breedte van de app (1280 px), zoals de kop. Het voorbeeld is 1096 px breed.

## Bewijs

Eigen testomgeving, met op 28 december 2026 een kopie van de opgeslagen aandelen, uitkomsten en koersen uit de live app (daar alleen gelezen).

| Proef | Uitkomst |
|---|---|
| 1280 × 800 | Drie kolommen, zeven blokken, dertien aandelen; laatste blok eindigt op 540 px, geen scrollen |
| Zes voorbeelden en voetregel | Gelijk aan de bronproef; de voetregel kreeg één zin over Beheren erbij |
| Openen | Alleen leesverzoeken: sessie, lijst en standen |
| Klik op de koers van Netflix, klik op de rand van een vlak, Enter | Verdienkracht van dat aandeel |
| Tab | Elk aandeel één keer; alleen de beslissing bij Shell heeft een extra stop |
| Shell, besluit buiten de grens | Rand, vette tekst, “2 jaar op rij buiten je grens”; opent Beslissing |
| Nieuwste boekjaar van Shell weggelaten | “2025 ontbreekt in de jaarcijfers.” en bij de beslissing “Dit is de laatste bekende stand.” |
| Shell van Amsterdam naar Londen, daarna Genuine Parts verwijderd | Direct “Koers laden…”, daarna “nog geen koers” zonder beslissing; het rendement blijft. Twaalf aandelen over |
| Beheren | Dertien keer ⋮ met ISIN, beurs, valuta en industrie; Escape en annuleren geven de focus terug aan ⋮ |
| Alibaba | Details noemen “Het ISIN ontbreekt en EODHD bevestigt de notering niet.” bij sector en rendement |
| Herkomst | Dertien aandelen; Netflix met indeling van 27 december en koers van 24 december 2026 |
| 390 px | Eén kolom, dezelfde proeven, geen horizontale overloop |
| Laden, serverfout, onleesbare velden, koers zonder datum, open rendement, lopende opvraag, mislukt vernieuwen, onzekere indeling | Elk een eigen tekst; bekende velden blijven staan |

Het besluit bij Shell is met de eigen functies vastgelegd alsof het in 2023 was genomen. De standen in de laatste rij zijn nagebootst in het antwoord van de server.
Er is geen automatische test toegevoegd: de uitkomst is zichtbaar op het scherm.

## Grenzen

- Met meer signalen of beslissingen wordt de lijst langer; het passen zonder scrollen geldt voor de lijst van nu zonder beslissingen.

## Herstel: ontbrekend rendement

**Aanname: de reden uit de analyse past op de tweede regel.** Zij besliste op één plek, `rendement` in `aandelenstand.tsx`. Redenen zijn hele zinnen:
Airbus werd daardoor 142 px hoog. De toevoeging “, zie Beheren” bij “geen jaarcijfers” was op 390 px ook te breed.
Nu staat er bij een open boekjaar “2025 · staat niet vast” en zonder jaarcijfers “geen jaarcijfers”, voor elke onderneming en elk model.
De reden voluit staat alleen in de details; de voetregel verwijst daarheen.

De tekst “2025 · rendement ontbreekt, zie Beheren” is gemeten en niet gekozen. Zij is 254 px breed, terwijl er naast “AIR · nog geen koers”
224 px (1280) en 169 px (390) over is. Het vlak zou dan drie regels houden.
Ook met de melding rechts over beide regels past zij niet voor elke onderneming: Airbus houdt dan 64 px, maar Travelers groeit naar 86 px (1280)
en 105 px (390). De monitor bevestigde daarna de korte tekst.

| Proef met leveringen uit de broncache | 1280 en 390 px | Details |
|---|---|---|
| Airbus | Twee regels, 64 px: “–”, “2025 · staat niet vast” | De eindbalans van 2025 is onzeker, met de hele uitleg |
| Travelers, verzekeraar | Twee regels, 65 px: “–”, “2025 · staat niet vast” | “De totale groepswinst ontbreekt of is tegenstrijdig.” |
| Tryg, zonder boekjaren | Twee regels, 65 px: “–”, “geen jaarcijfers” | “Geen geconsolideerde XBRL-jaarcijfers voor deze verzekeraar.” |
| De lijst van dertien, daarna | Zeven blokken; op 1280 × 800 geen scrollen, op 390 px geen overloop | Ongewijzigd |

In de broncache hebben ook Progressive, NextEra en LVMH een open laatste boekjaar. Zij volgen dezelfde regel en zijn niet apart op het scherm bekeken.
