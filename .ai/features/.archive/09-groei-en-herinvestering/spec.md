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

Volg voor de weergave het [ontwerp van AIMM](../../../../docs/ontwerp/design.md), vooral
[cijfers en taal](../../../../docs/ontwerp/design.md#5-cijfers-en-taal) en
[onzekerheid](../../../../docs/ontwerp/design.md#6-onzekerheid).

## Methode en afbakening

[Morgan Stanley, p. 26–27](https://www.morganstanley.com/im/publication/insights/articles/article_capitalallocation.pdf#page=26)
beschrijft afschrijvingen als benadering. Inflatie en veroudering beperken de
betrouwbaarheid. De omzetmethode viel in de praktijkproef af. Bij Ahold kwam
in 2025 €2.867 miljoen van de €2.996 miljoen extra omzet van de overgenomen
keten Profi. De aankoop van een onderneming valt buiten de kasinvesteringen.

Volg de [bestaande architectuur](../../../../CLAUDE.md#architectuur). Normalisatie
behoudt de [totale afschrijvingen](../../../../docs/theorie/ondernemingen/doel-en-gegevens.md)
en levert voor deze vergelijking afschrijvingen inclusief uitputting, zonder
bijzondere waardeverminderingen en terugnemingen. Neem alleen activasoorten
mee waarvan de aankopen in de bruto kasinvesteringen vallen. Sluit ook
afschrijvingen op gebruiksrechten buiten die investeringen uit. Maak binnen
een passende activasoort geen onderscheid naar herkomst. Kunnen de meegetelde
afschrijvingen ook betrekking hebben op bij overnames verkregen immateriële
activa, meld dan dat de vervangingsbehoefte te hoog en het verschil te laag
kan zijn geschat.

Gebruik in deze volgorde, steeds uit dezelfde ESEF- of SEC/XBRL-publicatie:

1. **Directe post.** Een passende rechtstreeks gerapporteerde XBRL-post gaat altijd voor.
2. **Uitsplitsing.** Ontbreekt die post of blijkt uit de publicatie dat zij iets
   anders omvat, dan telt een uitsplitsing die aansluit op het bijbehorende totaal.
3. **Open.** Anders blijft het bedrag open met de reden, ook als een andere tabel
   de directe post tegenspreekt.

**Uitzondering voor tabeltekst.** Tekst in een XBRL-tekstblok is geen XBRL-bedrag.
Erwin staat haar op 22 december 2026 alleen in stap 09 toe, voor afschrijvingen en de
leaselast. Zo'n bedrag, het verschil en het gemiddelde dat erop rust tonen
**afgeleid uit tabel**. Uit de toelichting moeten betekenis, boekjaar, valuta,
schaal, rij, kolom en eventuele bijbehorende voetnoot eenduidig blijken.
De periode van het tekstblok alleen bewijst het jaar van een vergelijkend
bedrag niet. Geen regels per onderneming.

**Twee fouten die onopgemerkt blijven.** In een bronproef op 22 december 2026 las een
eenvoudige tabellezer twee bedragen verkeerd, zonder foutmelding:

- **Verkeerd jaar.** Heineken zet twee jaren naast elkaar, elk met een eigen totaal.
  De lezer nam voor 2025 de 1.493 van 2024. Juist is 1.483.
- **Bijzondere verliezen meegeteld.** Bij Shell bevat de post van 25.299 ook 3.175 aan
  bijzondere verliezen en 42 aan terugnemingen, in de regels eronder.

Is het jaar, de kolom of de inhoud van een post niet eenduidig, laat het bedrag dan
open met de reden. Een open bedrag is beter dan een verkeerd bedrag.

Analyse vergelijkt per boekjaar dezelfde groep, periode, valuta en grondslag.
Is bij verder gelijke afbakening alleen onzeker of een uit te sluiten
leaselast in de afschrijvingen zit, toon dan op basis van de gerapporteerde
bedragen de schatting als **hoogstens** en het verschil als **minstens**.
Leg uit dat aftrek van de leaselast het verschil alleen kan vergroten.
Een negatieve ondergrens bewijst geen tekort. Jaren met alleen grenzen
tellen voor geen van de gemiddelden mee.

Bereken alle drie de rekenkundige gemiddelden over dezelfde volledige paren
op de grondslag en in de valuta van het recentste geldige paar. Toon de
meetellende jaren. Bij minder dan twee paren volstaan jaarbedragen. Bij
onzekerheid blijven de bekende bedragen zichtbaar met de reden voor het
ontbrekende deel. Staat alleen een deel van de aankopen vast, dan blijven
het brutototaal en het verschil open. Rapportage toont de opgeslagen uitkomst. Geen prognose,
werkkapitaalberekening of rendement op groei in deze stap.

## Proef in de Loop

Gebruik de opgeslagen leveringen uit de broncache, zonder iets op te halen. Shell,
Ahold Delhaize en Apple zitten daarin, net als Nike, TotalEnergies en Airbus uit de
aanvullende praktijkproef. Disney, Johnson & Johnson, Sanofi en Air Liquide ontbreken.
Meld die als niet beproefd. Erwin controleert ze bij de acceptatie.
Een volledig verschil wordt in de cache alleen bij Shell en Ahold Delhaize verwacht.

## Acceptatietest eigenaar

Open na **Opnieuw ophalen** eerst de drie ondernemingen hieronder. Controleer in miljoenen
de jaarbedragen en volg de afschrijvingen van 2025 terug naar de toelichting.
De laatste kolom is een rekencontrole over alleen deze drie boekjaren,
afgerond na berekening. Er is geen extra periodekeuze nodig.

| Onderneming | Bruto 2023 / 2024 / 2025 | Vergelijkbare afschrijvingen 2023 / 2024 / 2025 | Gemiddeld verschil |
|---|---:|---:|---:|
| [Shell](https://www.sec.gov/Archives/edgar/data/1306965/000162828026017024/shel-20251231.htm) · USD | 22.993 / 19.601 / 18.947 | 18.367 / 17.702 / 16.918 | 2.851 |
| [Ahold Delhaize](https://media.aholddelhaize.com/media/xiknotj4/financial-statements-and-sustainability-notes.pdf) · EUR | 2.434 / 2.299 / 2.564 | 2.133 / 2.144 / 2.186 | 278 |
| [Apple](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm) · USD | 10.959 / 9.447 / 12.715 | hoogstens 8.500 / 8.200 / 8.000 | — |

**Bronproef.** Controleer bij Shell en Ahold in **Bekijk bedragen** ook het
boekjaar, de valuta en de schaal van de gebruikte tabelbedragen.
Boekjaar 2023 staat als vergelijkend jaar in de publicatie van 2024.

- **Shell** — [2024](https://filings.xbrl.org/21380068P1DRHMJ8KU70/2024-12-31/ESEF/NL/0/shel-2024-12-31-en.json)
  (f-552, f-572) en [2025](https://filings.xbrl.org/21380068P1DRHMJ8KU70/2025-12-31/ESEF/NL/0/shel-2025-12-31-en.json)
  (f-546, f-570). In `DisclosureOfDepreciationAndAmortisationExpenseExplanatory`
  geeft het groepstotaal na aftrek van bijzondere verliezen en bijtelling van
  terugnemingen 23.105 / 22.703 / 22.166. Trek uit `DisclosureOfLeasesExplanatory`
  de jaarlast op gebruiksrechten af, op dezelfde manier gecorrigeerd via de
  voetnoot bij de jaarlast. Dat is 4.738 / 5.001 / 5.248. In 2025 geeft
  25.299 − 3.175 + 42 − (5.600 − 352) dus 16.918.
  Zonder eenduidige koppeling van de 352 aan de 5.600 blijven schatting
  en verschil voor 2025 open met die reden.
- **Ahold Delhaize** — [2024](https://filings.xbrl.org/724500C9GNBV20UYRX36/2024-12-29/ESEF/NL/0/aholddelhaize-2024-12-29-en.json)
  (f-420, f-466) en [2025](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/aholddelhaize-2025-12-28-en.json)
  (f-418, f-464). Trek van de afschrijvingen uit `DisclosureOfExpensesByNatureExplanatory`
  (3.469 / 3.477 / 3.586) de directe jaarlast op gebruiksrechten uit
  `DisclosureOfLeasesExplanatory` (1.336 / 1.333 / 1.400) af. Het directe totaal
  gaat voor afgeronde deelbedragen. Controleer dat de schatting zichtbaar blijft.

  Vergelijk de bruto bedragen uit de [bronproef](../../../../docs/onderzoek/bruto-kasinvesteringen.md#bronproef-ahold-delhaize)
  met **Van winst naar kas**. De verschillen zijn **301 / 155 / 378** miljoen
  euro. Alle drie tellen mee.
- **Apple** — `us-gaap:Depreciation` in noot 5 geeft 8.500 / 8.200 / 8.000.
  Noot 8 vermeldt financiële gebruiksrechten binnen de materiële activa.
  Hun boekwaarde geeft geen afzonderlijke jaarlast. Controleer dat de
  verschillen **minstens 2.459 / 1.247 / 4.715** miljoen dollar bedragen
  op basis van de gepubliceerde cijfers. Noot 5 rondt af op 0,1 miljard.
  Geen van deze jaren telt mee voor de gemiddelden.

Wissel tussen vijf en tien jaar. Controleer de gemiddelden aan de hand van de
meetellende jaren. Het verschil heet nergens gerealiseerde uitbreidingsinvestering.

Voer daarna de [aanvullende praktijkproef met zeven ondernemingen](../../../../docs/onderzoek/groei-en-herinvestering.md)
uit. Voor Disney 2025 vervangt deze controle de open uitkomst in de proef.
Vergelijk de materiële aankopen van 8.024 met de materiële afschrijvingen
van 3.859, zonder de 1.467 aan immateriële afschrijvingen. Zolang alleen de
opname van de leaselast van 23 onzeker is, blijft het verschil minstens
**4.165** miljoen dollar. Controleer de groepscijfers
rond Kenvue bij Johnson & Johnson en de voortgezette activiteiten na de
afsplitsing van Opella bij Sanofi. Gebruik Air Liquide voor de controle op
verschillende namen voor dezelfde aankoop. Een open schatting is daar ook goed:
de directe post en de mutatiestaat kunnen elkaar door verrekende subsidies tegenspreken.
