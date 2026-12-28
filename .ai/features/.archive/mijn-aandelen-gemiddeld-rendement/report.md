# Verslag Mijn aandelen: gemiddeld rendement en beheer per aandeel

## Resultaat

Mijn aandelen toont per aandeel het gemiddelde rendement over de bekende jaren in de laatste vijf boekjaren, met die jaren eronder.
Bij elk aandeel staat ⋮ met details, notering wijzigen en verwijderen. De knop Beheren en de beheerstand zijn weg.

## Keuzes

- **Eén regel.** `gemiddelde` en `PERIODEN` in [kerncijfers.py](../../../../backend/aimm/analyse/kerncijfers.py) gelden voor de tegel op Verdienkracht en voor de lijst.
  `kwaliteit` in [analyse](../../../../backend/aimm/analyse/__init__.py) past ze toe op de opgeslagen jaarrendementen, voor elk model. Er verandert geen opgeslagen uitkomst.
- **Voorbehoud.** Analyse bepaalt welke redenen gelden en voor welke jaren. Het scherm toont ze alleen. Een overgang telt als beide jaren meetellen.
- **Eén reden, één melding.** De tekst over deelnemingen noemde haar eigen jaar en zou bij Shell vijf keer verschijnen. Voor de lijst noemt `reeksrendement` geen jaar in de tekst.
  De tekst bij een besluit blijft gelijk.
- **Nieuwste boekjaar open.** De derde regel luidt “Rendement 2025 staat niet vast, zie details.”

## Bewijs

Eigen testomgeving, met een kopie van de opgeslagen aandelen, uitkomsten en koersen uit de live app van 28 december 2026 (daar alleen gelezen).

| Proef | Uitkomst |
|---|---|
| Dertien aandelen | Alle gemiddelden en boekjaren gelijk aan de bronproef in de spec; Bank of America 12,2% over 2021–2022 en 2025 |
| 1280 × 800 | Dertien aandelen met ⋮ van minstens 44 px; de pagina past zonder scrollen, het laatste blok eindigt op 541 px |
| 390 × 844 | Eén kolom, geen horizontale overloop; de boekjaren met voorbehoud staan waar nodig op een eigen regel |
| Uitlijning | Per kolom eindigen “Gem. rendement” en alle getallen op dezelfde pixel |
| Verdienkracht bij 5 jaar | De tegel noemt bij Netflix 21,2% en bij Micron 21,5% |
| Details | Netflix: 21,2% over 2021–2025 en 30,5% over 2025. Alibaba: waarom de identificatie mislukte en de sector ontbreekt |
| Toetsenbord | Tab gaat van aandeel naar zijn ⋮; Enter opent het venster, Escape sluit het en geeft de focus terug |
| Openen | Alleen leesverzoeken |
| Beheer | Verwijderen in drie klikken; annuleren geeft de focus terug aan ⋮; Shell gewijzigd van SHELL in Amsterdam naar een notering met ticker SHEL |

Nagebootst in de testkopie, tenzij anders vermeld:

| Variant | Lijst | Details |
|---|---|---|
| Netflix, voorbehoud alleen bij 2023 | 21,2%, “2021–2025 · met voorbehoud” | “Let op. 2023: …” |
| Alphabet, alleen overgang 2022–2023 | 28,8%, “met voorbehoud” | “Let op. Overgang 2022–2023: …” |
| Micron, overgang van 2021 naar 2022 | Geen voorbehoud, want 2021 telt niet mee | Geen melding |
| Bank of America, voorbehoud bij de hele analyse | “met voorbehoud” | De reden zonder jaren |
| Ahold Delhaize, één bekend jaar | “alleen 2025” | “Eén bekend jaar: 10,6% over 2025.” |
| Airbus, echte levering uit de broncache | 8,5%, “2021–2022 · met voorbehoud” en “Rendement 2025 staat niet vast, zie details.” | De reden over de eindbalans van 2025 |
| Travelers, echte levering uit de broncache | Streep, “2025 · staat niet vast” | De reden over de groepswinst |

Er is geen automatische test toegevoegd: de lijst en de tegel delen de rekenregel en de uitkomst is zichtbaar.

## Grenzen

- Met de huidige gegevens van de dertien aandelen komt geen voorbehoud voor dat alleen een ouder jaar of een overgang raakt. Die twee zijn daarom nagebootst.
- Het vervallen voorbeeld `beheren.html` staat er nog, omdat de spec en het archief ernaar verwijzen.
- De regel op de roadmap over deze stap noemt nog de specreview als volgende stap.
