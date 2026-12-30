# Bouwverslag: het bankmodel achter de strategie-interface

Startversie `d60d4a2`, 30 december 2026.

## Resultaat

Elke bank geeft dezelfde jaarcijfers, kostenratio, herkomst en redenen als de startversie. Een bank met een andere
presentatie vraagt een nieuw bestand in `backend/aimm/normalisatie/banken/strategieen/` en een plek in de volgorde.

| Onderdeel | Taak |
|---|---|
| `banken/__init__.py` (was `banken.py`) | Bepaalt de inkomsten, kiest de eerste passende kostenstrategie, rekent en legt de herkomst vast |
| `strategieen/gerapporteerd.py` | Het kostentotaal staat er rechtstreeks |
| `strategieen/lasten_met_kredietlast.py` | Het lastentotaal bevat de kredietlast: totaal min die post |
| `strategieen/beheer_en_afschrijving.py` | Geen totaal: beheerskosten plus afschrijvingen |
| `banken/rekenrelaties.py` | Begrippen en rekenrelaties die het model en de strategieën delen |

Elke strategie krijgt `(staat, ankers)` en geeft de termen van de bedrijfskosten, of niets. Het model kiest een strategie
alleen als elke rekenstaat van de publicatie dezelfde termen geeft. Is een passend totaal aangewezen maar het bedrag
niet leesbaar, dan blijven de kosten open en volgt geen afleiding, zoals in de startversie. De naam
`kosten_volgens_verankering` in de herkomst is gebleven.

De map staat bij `verplicht` in `regels.toml`. Het voorbeeld `schoon` heeft dezelfde opbouw gekregen.

## Per bank

| Bank | Inkomstentotaal | Kostenstrategie | Jaren met bedrijfskosten |
|---|---|---|---|
| ING | `Revenue` | `lasten_met_kredietlast` | 2020, 2021, 2023–2025 |
| ABN AMRO | `RevenueAndOperatingIncome` | `gerapporteerd` | 2020–2025 |
| Nordea | `RevenueAndOperatingIncome` | `gerapporteerd` | 2023–2025 |
| Santander | `GrossProfit` | `beheer_en_afschrijving` | 2018–2025 |
| Bank of America | SEC-koppeltabel | SEC-koppeltabel | 2007–2025 |

In de overige jaren van ING (2019, 2022) en Nordea (2019–2022) zijn inkomsten en kosten open, net als in de startversie.

## Bewijs

| Stap | Uitkomst |
|---|---|
| 1. Vergelijking `loop-65` met `d60d4a2` | `alles gelijk`: 20 van 20 leveringen, 140 van 140 onderdelen, met ING, ABN AMRO, Nordea, Santander en Bank of America. Twee eerdere pogingen brak de machine af door geheugengebrek, omdat er meer proeven tegelijk liepen. Deze liep alleen. |
| 2. Bank of America, zelfde prijsgegevens uit de app (koers van 28 december), elke versie eigen normalisatie | Jaarcijfers, analyse en Prijs gelijk. Het cijferpakket van Verdienkracht en Prijs is over 5 jaar (438 cijfers) en 10 jaar (503 cijfers) letterlijk gelijk. |
| 3. Eén strategie uit de volgorde | Zonder `gerapporteerd` vervallen de kosten van ABN AMRO en Nordea, zonder `lasten_met_kredietlast` die van ING, zonder `beheer_en_afschrijving` die van Santander. Inkomsten en hun bronposten, de overige jaren en de andere banken blijven gelijk. |
| 4. Omgekeerde volgorde | `alles gelijk` voor dezelfde 20 leveringen |
| 5. Architectuurcontrole | Project en `schoon`: geen schendingen. Met één strategie in de map: A2, "1 strategiemodules". |

Bij stap 3 geldt de bestaande reden: ING, ABN AMRO en Nordea melden dat de kosten onzeker zijn, met het jaarverslag erbij.
Santander meldt bij de jaarcijfers geen reden: de publicatie bevat geen standaardpost voor het kostentotaal, en
`jaarreeks` bewaart een reden alleen bij een gemelde post. Analyse noemt dan dat de bedrijfskosten ontbreken. Die code
is niet gewijzigd.

Vier banken bewijzen niet dat de voorwaarden zelf gelijk bleven. Daarom zijn op hun echte rekenstaten willekeurig
gewichten, posten, ankers en bedragen gewijzigd en is de uitkomst van oude en nieuwe code vergeleken: 7.469 gevallen,
geen verschil, ook niet met omgekeerde volgorde. In 1.440 daarvan bleef geen rekenstaat over; die tellen nauwelijks mee.

**Waarom de volgorde niet uitmaakt.** De voorwaarden sluiten elkaar uit. Het rechtstreekse totaal mag geen kredietlast
bevatten, `lasten_met_kredietlast` eist er precies één. `beheer_en_afschrijving` verwerpt elke staat waarin het
kostentotaal voorkomt.

## Grenzen

- De proeven bij stap 3 vergeleken de jaarcijfers van de vier Europese banken, in één proces met een aangepaste volgorde.
- De link naar `banken.py` in de bronproef wijst naar het oude pad. De bouwer wijzigt dat invoerbestand niet.
- Er is geen test toegevoegd. De bestaande `test_esef.py` slaagt (20 tests).
