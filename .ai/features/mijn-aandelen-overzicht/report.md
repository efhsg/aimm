# Verslag Mijn aandelen als overzicht

## Resultaat

Mijn aandelen toont alle dertien aandelen in zeven sectorblokken. Op 1280 × 800 past de hele pagina zonder scrollen.
Eén klik op een aandeel opent Verdienkracht. Details, notering wijzigen en verwijderen staan achter **Beheren**.

## Keuzes

- Alleen Rapportage is gewijzigd. De twee bestaande leesroutes leveren alles.
- `Aandeelvlak` ([aandelenstand.tsx](../../../frontend/app/aandelenstand.tsx)) beslist wat een aandeel toont en vervangt de drie cellen van de tabel.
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
- Een verzekeraar staat niet in de lijst en is niet op het scherm bekeken.
