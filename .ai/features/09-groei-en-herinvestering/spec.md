# Stap 09 — Groei en herinvestering

**Status:** accepted

## Resultaat

**Hoeveel investeert de onderneming boven of onder wat vermoedelijk nodig is om haar capaciteit op peil te houden?**

Bij reguliere ondernemingen zie ik in **Verdienkracht** onder **Van winst naar kas**
één tabel **Groei en herinvestering**. Ik zie jaarbedragen en gemiddelden
over de gekozen vijf of tien boekjaren in dezelfde eenheid als de kasstromen.

- **Bruto kasinvesteringen** komen uit de gedeelde jaarcijfers.
- **Geschatte vervangingsbehoefte** is gelijk aan de vergelijkbare afschrijvingen.
- **Verschil** is bruto kasinvesteringen min vergelijkbare afschrijvingen, ook als het negatief is.

Een positief verschil kan op uitbreiding wijzen. Ook duurdere vervanging kan
het verklaren. Een tekort kan tijdelijk zijn. Het verschil bewijst geen groei
of onderinvestering. Via **Bekijk bedragen** zie ik de publicatie, bronposten,
periode, valuta en berekening. De vrije kasstroom blijft ongewijzigd.

## Methode en afbakening

[Morgan Stanley, p. 26–27](https://www.morganstanley.com/im/publication/insights/articles/article_capitalallocation.pdf#page=26)
beschrijft afschrijvingen als benadering. Inflatie en veroudering beperken de
betrouwbaarheid. De omzetmethode viel in de praktijkproef af. Bij Ahold kwam
in 2025 €2.867 miljoen van de €2.996 miljoen extra omzet van de overgenomen
keten Profi. De aankoop van een onderneming valt buiten de kasinvesteringen.

Volg de [bestaande architectuur](../../../CLAUDE.md#architectuur). Normalisatie
behoudt de [totale afschrijvingen](../../../docs/theorie/ondernemingen/doel-en-gegevens.md)
en levert voor deze vergelijking de afschrijvingen op de betrokken activa,
inclusief uitputting, zonder bijzondere waardeverminderingen, terugnemingen
en afschrijvingen op gebruiksrechten buiten de kasinvesteringen. Gebruik de
passende directe post of een sluitende uitsplitsing uit dezelfde ESEF- of
SEC/XBRL-publicatie. Gebruik in een XBRL-tekstblok alleen een eenduidige
combinatie van boekjaar, rij, kolom en eventuele gekoppelde voetnoot.
De periode van het tekstblok alleen bewijst het jaar van een vergelijkend
bedrag niet. Geen regels per onderneming.

Analyse vergelijkt per boekjaar dezelfde groep, periode, valuta en grondslag.
Bereken alle drie de rekenkundige gemiddelden over dezelfde volledige paren
op de grondslag en in de valuta van het recentste geldige paar. Toon de
meetellende jaren. Bij minder dan twee paren volstaan jaarbedragen. Bij
onzekerheid blijven de bekende bedragen zichtbaar met de reden voor het
ontbrekende deel. Rapportage toont de opgeslagen uitkomst. Geen prognose,
werkkapitaalberekening of rendement op groei in deze stap.

## Acceptatietest eigenaar

Open na **Opnieuw ophalen** eerst de drie ondernemingen hieronder. Controleer in miljoenen
de jaarbedragen en volg de afschrijvingen van 2025 terug naar de toelichting.
De laatste kolom is een rekencontrole over alleen deze drie boekjaren,
afgerond na berekening. Er is geen extra periodekeuze nodig.

| Onderneming | Bruto 2023 / 2024 / 2025 | Vergelijkbare afschrijvingen 2023 / 2024 / 2025 | Gemiddeld verschil |
|---|---:|---:|---:|
| [Shell](https://www.sec.gov/Archives/edgar/data/1306965/000162828026017024/shel-20251231.htm) · USD | 22.993 / 19.601 / 18.947 | 18.367 / 17.702 / 16.918 | 2.851 |
| [Ahold Delhaize](https://media.aholddelhaize.com/media/xiknotj4/financial-statements-and-sustainability-notes.pdf) · EUR | open voor alle drie jaren | 2.133 / 2.144 / 2.186 | — |
| [Apple](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm) · USD | 10.959 / 9.447 / 12.715 | onbekend voor alle drie jaren | — |

**Bronproef.** De ESEF-verwijzingen zijn controlepunten voor deze proef.
Boekjaar 2023 staat als vergelijkend jaar in de publicatie van 2024.

- **Shell** — [2024](https://filings.xbrl.org/21380068P1DRHMJ8KU70/2024-12-31/ESEF/NL/0/shel-2024-12-31-en.json)
  (f-552, f-572) en [2025](https://filings.xbrl.org/21380068P1DRHMJ8KU70/2025-12-31/ESEF/NL/0/shel-2025-12-31-en.json)
  (f-546, f-570). In `DisclosureOfDepreciationAndAmortisationExpenseExplanatory`
  geeft het groepstotaal na aftrek van bijzondere verliezen en bijtelling van
  terugnemingen 23.105 / 22.703 / 22.166. Trek uit `DisclosureOfLeasesExplanatory`
  de jaarlast op gebruiksrechten af, op dezelfde manier gecorrigeerd via de
  voetnoot bij de jaarlast. Dat is 4.738 / 5.001 / 5.248. In 2025 geeft
  25.299 − 3.175 + 42 − (5.600 − 352) dus 16.918.
- **Ahold Delhaize** — [2024](https://filings.xbrl.org/724500C9GNBV20UYRX36/2024-12-29/ESEF/NL/0/aholddelhaize-2024-12-29-en.json)
  (f-420, f-466) en [2025](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/aholddelhaize-2025-12-28-en.json)
  (f-418, f-464). Trek van de afschrijvingen uit `DisclosureOfExpensesByNatureExplanatory`
  (3.469 / 3.477 / 3.586) de directe jaarlast op gebruiksrechten uit
  `DisclosureOfLeasesExplanatory` (1.336 / 1.333 / 1.400) af. Het directe totaal
  gaat voor afgeronde deelbedragen. Controleer dat de schatting zichtbaar blijft.

  Ahold rapporteert 2.434 / 2.299 / 2.564 als [bruto kasinvesteringen](https://media.aholddelhaize.com/media/toibtcys/ahold-delhaize-annual-report-2025-interactive.pdf#page=64).
  Controleer onder **Van winst naar kas** dat AIMM deze bedragen bij de materiële
  aankopen toont. Het XBRL-begrip is `ifrs-full:PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities`
  (2023 in f-318 van de publicatie van 2024, 2024 en 2025 in f-318 en f-317 van 2025).
  De [rekenrelaties en verankering](../.archive/09d-naamregels/implementation/report.md#veldverschillen-en-hun-reden)
  bevestigen niet dat dit alle aankopen omvat. In [noot 28](https://media.aholddelhaize.com/media/toibtcys/ahold-delhaize-annual-report-2025-interactive.pdf#page=258)
  schrijft Ahold €60 miljoen van de €61 miljoen netto-uitstroom onder overige
  investeringskasstromen in 2025 toe aan de mutatie in verstrekte leningen (f-539).

  Controleer dat AIMM bij de bruto kasinvesteringen vermeldt “De overige
  investeringskasstromen zijn niet uitgesplitst”. De bruto kasinvesteringen,
  het verschil en de vrije kasstroom van AIMM blijven voor 2023–2025 open.
  Controleer dat AIMM deze jaren bij alle drie de gemiddelden uitsluit.
- **Apple** — `us-gaap:Depreciation` in noot 5 geeft 8.500 / 8.200 / 8.000.
  Noot 8 vermeldt financiële gebruiksrechten binnen de materiële activa.
  Hun boekwaarde geeft geen afzonderlijke jaarlast. Toon de kasinvesteringen
  en die beperking. Laat de schatting en het verschil voor deze jaren open.

Wissel tussen vijf en tien jaar. Controleer de gemiddelden aan de hand van de
meetellende jaren. Het verschil heet nergens gerealiseerde uitbreidingsinvestering.

Voer daarna de [aanvullende praktijkproef met zeven ondernemingen](../../../docs/onderzoek/groei-en-herinvestering.md)
uit. Controleer vooral de leaseafschrijvingen bij Disney, de groepscijfers
rond Kenvue bij Johnson & Johnson en de voortgezette activiteiten na de
afsplitsing van Opella bij Sanofi. Gebruik Air Liquide voor de controle op
bruto afschrijvingen en verschillende namen voor dezelfde aankoop.
