# Verslag stap 09j — Leasebetalingen uit de toelichting

## Resultaat

Verdienkracht toont bij Shell over 2021–2025 **105,0%** (123.617 tegenover 117.780 miljoen USD) en
**Meer kas dan winst**. Voor 2025 resteert 16.507 miljoen USD en blijft het oordeel open wegens 2.625 miljoen
aan niet in te delen ontvangsten. Verhouding, oordeel, bedrag, verandering, waterval en tabel tonen
**afgeleid uit toelichting** en **geschat**. In de tienjaarsweergave staat **vóór leasebetalingen (2019–2020)**.

## Hoe het werkt

- **Lezer** (`lezers/toelichting.py`). Leest alleen een zin die volledig verklaart dat de betaling aflossing en rente
  omvat en onder financiering staat, of in de regels voor aflossing en betaalde rente. De rentelast komt uit de
  bestaande tabellezer.
- **Beslissing** (`ondernemingen/leasebetalingen.py`). Werkt alleen als geen publicatie de aflossing rechtstreeks
  meldt. Betaling en rentelast komen uit hetzelfde verslag en dezelfde periode. De rekenrelaties van de
  kasstroomstaat moeten aflossing en betaalde rente beide binnen financiering aftrekken, en het verslag moet dezelfde
  operationele kasstroom en betaalde rente melden als de kasopgave.
- **Meer verslagen.** De kasopgave over 2021, 2022 en 2023 komt uit de verslagen over 2023, 2024 en 2025. Die noemen de
  leasebetaling van dat jaar niet. Daarom telt elk verslag met dezelfde kasopgave. De kasopgave zelf wijzigt niet.
  Noemt een actueel verslag een ander bedrag, dan blijft de aflossing open.
- **Weergave.** Normalisatie legt de markering eenmaal vast; Analyse geeft haar door aan elke uitkomst die erop rust.

## Bewijs

Leveringen uit `loop-65`, met de code van deze werkmap.

| Boekjaar | Betaald | Rentelast | Aflossing | Feiten |
|---|---:|---:|---:|---|
| 2021 | 6.777 | 1.987 | 4.790 | ESEF 2022, `…a707fdc6d95b` en `…aad0a50a2539` |
| 2022 | 6.280 | 1.724 | 4.556 | ESEF 2022, dezelfde feiten |
| 2023 | 7.512 | 1.772 | 5.740 | ESEF 2023, `f-558` en `f-549` |
| 2024 | 6.891 | 1.722 | 5.169 | ESEF 2024, `f-572` en `f-560` |
| 2025 | 7.127 | 1.866 | 5.261 | ESEF 2025, `f-570` en `f-558` |

- **Scherm.** De vier stappen van de acceptatietest zijn in de browser doorlopen na
  `sh scripts/klaarzetten.sh SHEL.LSE AD.AS ASML.AS`. Op 375 pixels is er geen horizontale overloop.
- **Andere ondernemingen.** `sh scripts/vergelijk.sh 8516f8a` over 20 leveringen: alleen Shell krijgt andere
  bedragen. Bij ASML verandert alleen de reden bij de open leasebetaling, met de 88,7 miljoen EUR als bekende post die
  niet meetelt. Ahold Delhaize houdt 1.944 miljoen EUR zonder markering.
- **Regressietest.** `test_leasebetalingen.py` bewaakt het vergelijkende cijfer uit een ander verslag en zes gevallen die
  open moeten blijven.

## Grenzen

- Alleen de Engelse formulering uit de publicaties van Shell is onderbouwd. Een andere taal of formulering laat de
  aflossing open.
- De rentelast benadert de betaalde leaserente. Hoe groot de afwijking per jaar is, blijkt niet uit de bronnen.
- Shell diende hetzelfde verslag in Nederland en het Verenigd Koninkrijk in. De bronverwijzing opent de Britse
  indiening, zoals bij Shells andere bedragen. De feit-id's zijn gelijk aan die in de spec.
