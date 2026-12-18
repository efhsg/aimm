# Stap 09 — Groei en herinvestering

**Status:** draft

## Resultaat

**Hoeveel investeert de onderneming boven of onder wat vermoedelijk nodig is om haar capaciteit op peil te houden?**

Bij reguliere ondernemingen zie ik in **Verdienkracht** onder **Van winst naar kas**
één tabel **Groei en herinvestering**. Voor de gekozen vijf of tien boekjaren
zie ik per jaar en gemiddeld, in dezelfde eenheid als de kasstromen,

- de bruto kasinvesteringen uit de gedeelde jaarcijfers,
- de vergelijkbare afschrijvingen als **schatting van de vervangingsbehoefte**,
- het **verschil** van bruto kasinvesteringen min vergelijkbare afschrijvingen, ook als het negatief is.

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
SEC/XBRL-publicatie, inclusief eenduidige tabellen in de toelichting.
Geen regels per onderneming.

Analyse vergelijkt per boekjaar dezelfde groep, periode, valuta en grondslag.
Bereken alle drie de rekenkundige gemiddelden over dezelfde volledige paren
op de grondslag en in de valuta van het recentste geldige paar. Toon de
meetellende jaren. Bij minder dan twee paren volstaan jaarbedragen. Bij
onzekerheid blijven de bekende bedragen zichtbaar met de reden voor het
ontbrekende deel. Rapportage toont de opgeslagen uitkomst. Geen prognose,
werkkapitaalberekening of rendement op groei in deze stap.

## Acceptatietest eigenaar

Open na **Opnieuw ophalen** de drie ondernemingen. Controleer in miljoenen
de jaarbedragen en volg de afschrijvingen van 2025 terug naar de toelichting.
De laatste kolom is een rekencontrole over alleen deze drie boekjaren,
afgerond na berekening. Er is geen extra periodekeuze nodig.

| Onderneming | Bruto 2023 / 2024 / 2025 | Vergelijkbare afschrijvingen 2023 / 2024 / 2025 | Gemiddeld verschil |
|---|---:|---:|---:|
| [Shell](https://www.sec.gov/Archives/edgar/data/1306965/000162828026017024/shel-20251231.htm) · USD | 22.993 / 19.601 / 18.947 | 18.367 / 17.702 / 16.918 | 2.851 |
| [Ahold Delhaize](https://media.aholddelhaize.com/media/xiknotj4/financial-statements-and-sustainability-notes.pdf) · EUR | 2.434 / 2.299 / 2.564 | 2.134 / 2.143 / 2.186 | 278 |
| [Apple](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm) · USD | 10.959 / 9.447 / 12.715 | 8.500 / 8.200 / 8.000 | 2.807 |

In 2025 kom ik bij Shell op 25.299 − 3.175 + 42 − (5.600 − 352) = 16.918,
bij Ahold op 3.586 − 1.378 − 22 = 2.186 en bij Apple rechtstreeks op 8.000
uit noot 5. Wissel tussen vijf en tien jaar. Controleer de gemiddelden aan de
hand van de getoonde jaren en controleer dat het verschil nergens als
gerealiseerde uitbreidingsinvestering wordt gepresenteerd.
