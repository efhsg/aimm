# Mijn aandelen met portefeuille en transacties

**Status:** accepted · [roadmap](../../../../docs/roadmap.md#wat-komt-hierna) ·
[Mijn aandelen](../../../../docs/ontwerp/design.md#mijn-aandelen) ·
vervolg op [persoonlijke lijsten](../mijn-aandelen-persoonlijke-lijsten/spec.md)

## Resultaat

**Welke aandelen op mijn Kooplijst bezit ik nog en welke heb ik eerder verkocht?**
Ik kan mijn selectie op bezit en broker beperken en de kwaliteit en prijs van hetzelfde
aandeel opnieuw beoordelen. Bij Shell zie ik bijvoorbeeld **150 stuks**, waarvan 100 bij
DEGIRO en 50 bij ING. Verkoop ik alle 100 bij DEGIRO, dan houd ik 50 bij ING.
Pas na verkoop van de laatste 50 staat Shell bij **Eerder in portefeuille**.

Bij een nieuwe aankoop zie ik de eerdere bezitsperiode en alle boekingen nog terug.
Zo kan ik bij een volgende beoordeling nagaan wanneer en tegen welke prijs ik eerder
handelde. Per aandeel en rekening kan ik mijn handmatig geboekte bruto dividend,
ingehouden dividendbelasting en losse kosten in de oorspronkelijke valuta vergelijken
met mijn rekeningoverzicht. Een transactie wijzigt geen analyse, eerder besluit of
persoonlijke lijst.

## Schermontwerp

[Open de klikproef](../../../../docs/ontwerp/mijn-aandelen-portefeuille-en-transacties/voorbeeld.html)
in een browser. Kies in het [overzicht](../../../../docs/ontwerp/mijn-aandelen-portefeuille-en-transacties/overzicht.png)
**150 st.** bij Shell. Het aantal opent dezelfde
[transacties](../../../../docs/ontwerp/mijn-aandelen-portefeuille-en-transacties/transacties.png)
als **⋮ → Transacties**. De naam van het aandeel opent nog steeds Verdienkracht.
De balk verdeelt de stukken over de brokers. Onder de balk staan de aantallen per
rekening en de bezitsperiode. De laatste kolom met aantallen toont de gezamenlijke
stand na iedere boeking.

Kies **+ Transactie** en voer een [verkoop](../../../../docs/ontwerp/mijn-aandelen-portefeuille-en-transacties/verkoop.png)
van 100 stuks bij DEGIRO in. Al vóór het opslaan zie ik dat er 50 bij ING overblijven.
Bij [101 stuks](../../../../docs/ontwerp/mijn-aandelen-portefeuille-en-transacties/tekort.png)
zie ik op welke rekening ik één stuk tekortkom. Via **Voorbeeld instellen → Na heraankoop**
kan ik meteen de [twee perioden en vijf boekingen](../../../../docs/ontwerp/mijn-aandelen-portefeuille-en-transacties/heraankoop.png)
van Shell bekijken.

Op 1280 px past het [positiefilter](../../../../docs/ontwerp/mijn-aandelen-portefeuille-en-transacties/positie.png)
in de compacte kop. Op de [telefoon](../../../../docs/ontwerp/mijn-aandelen-portefeuille-en-transacties/mobiel.png)
staan de drie filters naast elkaar. Bij [Netflix](../../../../docs/ontwerp/mijn-aandelen-portefeuille-en-transacties/selectie.png)
zie ik zo 4 van 10 stuks bij DEGIRO. In de
[mobiele historie](../../../../docs/ontwerp/mijn-aandelen-portefeuille-en-transacties/telefoon.png)
staat de gezamenlijke stand onder elke boeking.

**Voorbeeld instellen → Begin zonder registraties** zet Shell en Netflix alvast op
**Kooplijst** voor de acceptatieproef. De klikproef bewaart fictieve boekingen lokaal,
apart van het ontwerp van stap 1. Ze gebruikt de vijf voorbeeldaandelen en de verkorte
analyse van die stap. Het aanvullen van de historie is hier beperkt tot één oorspronkelijke
aankoop via **Wijzigen** bij de beginpositie. Overboeken kan in de proef alleen na beide
peildagen. De proef verwerkt een splitsing alleen op de gekozen rekening en volgt
de ingevoerde dagvolgorde. Vóór een latere beginpositie rekent ze die rekening als
nul, waardoor een bezitsperiode ten onrechte kan sluiten. Voor de bouw geldt het volgende.

## Mijn aandelen

Het **positiefilter** staat naast de filters voor persoonlijke lijst en sector of industrie
in de [compacte kop](../../../../docs/ontwerp/mijn-aandelen-persoonlijke-lijsten/compact.png).
De drie keuzes en de zoekterm gelden tegelijk in **Lijst**, **Per sector** en **Per groep**.
Ze blijven zichtbaar bij wisselen van weergave en behouden bij terugkeer uit een aandeel.
De kop mag over meer regels lopen. Ook op 375 px blijft alles bereikbaar zonder zijwaarts schuiven.
**Filters wissen** herstelt de drie standaardkeuzes en behoudt de zoekterm.

| Positie | Selectie op basis van mijn registraties |
|---|---|
| Standaard | Mijn aandelen, inclusief de verkochte aandelen die ik blijf volgen |
| In portefeuille | Aandelen die ik nu op ten minste één rekening bezit |
| ↳ DEGIRO of ING | Daarvan alleen de aandelen die ik bij de gekozen broker bezit |
| Niet in portefeuille | Geen open positie geregistreerd, ook aandelen die ik alleen volg |
| Eerder in portefeuille | Eerder in bezit en nu op alle betrokken rekeningen op nul |

Een brokerkeuze toont het aantal bij die broker met het gezamenlijke aantal ernaast.
Zonder brokerkeuze zie ik het gezamenlijke aantal en kan ik de verdeling openen.
**Kooplijst** met **Niet in portefeuille** geeft dus ook eerder verkochte kandidaten.
Met **Eerder in portefeuille** houd ik daarvan alleen de mogelijke heraankopen over.

In **Per groep** komt bij **Alle lijsten** het automatische blok **In portefeuille** boven
de persoonlijke lijsten. Bij **Eerder in portefeuille** komt daar het blok met die naam
voor in de plaats. Elk blok bevat alleen treffers. Bij één gekozen lijst of **Zonder lijst**
blijft alleen dat blok staan. **Zonder lijst** kijkt uitsluitend naar persoonlijke lijsten.
Een positie kan zo op meer plekken staan. De teller telt elk ISIN eenmaal. Automatische
blokken zijn herkenbaar als positie en blijven onderscheiden van een gelijknamige eigen lijst.

### Na de laatste verkoop

- Een gesloten positie verdwijnt standaard, behalve zolang het aandeel op een persoonlijke
  lijst staat of ik het zelf blijf volgen. Via **Eerder in portefeuille** vind ik het altijd
  terug, ook op naam of ticker. Opnieuw toevoegen opent hetzelfde aandeel.
- Bij de eerste registratie kan ik **Blijven volgen** kiezen. Voor al handmatig gevolgde
  aandelen staat dit aan, voor een aandeel dat ik direct met een positie toevoeg uit.
  Ik kan dit later wijzigen. Zonder eigen volgkeuze vervalt de uitzondering zodra ik het
  aandeel van mijn laatste lijst haal. Bij heraankoop verschijnt het vanzelf weer.
- Alleen zonder beginpositie en zonder transacties werkt verwijderen als in stap 1.
  Een beginpositie op zichzelf is al historie. Bij open of onzekere posities is
  verwijderen geblokkeerd met uitleg.
  Bij gesloten posities kan ik na bevestiging het volgen stoppen en het aandeel van alle
  lijsten halen. De transacties en het aandeel blijven bereikbaar via de historie.

## Transacties per aandeel

Via **⋮ → Transacties** zie ik per aandeel de perioden van bezit, het aantal per broker
en rekening en alle boekingen op volgorde met het aantal na elke mutatie. Ik kan daar
handmatig invoeren en corrigeren. Ook via **+ Aandeel** kan ik direct beginnen met een
positie. Ik herken een rekening aan de broker en een eigen naam, zonder inloggegevens.
Eén ISIN blijft één aandeel bij meerdere rekeningen of een wissel van beursnotering.
De oorspronkelijke notering en valuta van een transactie blijven staan. Verschillende
ISIN's blijven apart, ook als de onderneming dezelfde is. Splitsingen, samenvoegingen
en overboekingen in deze stap gaan steeds over hetzelfde ISIN. Een omzetting van
het ene ISIN in het andere valt buiten deze stap.

Per aandeel en rekening kies ik hoe de registratie begint.

- **Volledige historie** begint met de eerste verkrijging vanuit nul.
- **Beginpositie** legt het aantal aan het einde van een gekozen dag vast. De eerdere
  aankoopdatum en prijs mogen onbekend zijn. Ik zie **Bekend vanaf** met de datum.
  De beginstand is geen aankoop. Alleen latere mutaties tellen erbij. Vul ik de voorgeschiedenis
  aan, dan zie ik eerst of die op de peildag op hetzelfde aantal uitkomt. Alleen bij aansluiting
  en na bevestiging vervangt de reeks de beginstand. Bij verschil blijft de oude stand gelden.

Bij elke boeking zie ik datum, soort, rekening en herkomst **Handmatig**. Bedragen houden
hun eigen valuta. De stand volgt de transactiedatum, ook als ik achteraf een eerdere
transactie toevoeg. Ik kan de volgorde binnen een dag vastleggen als die ertoe doet.

| Boeking | Wat ik vastleg en wat er verandert |
|---|---|
| Koop of verkoop | Handelsdatum, notering, aantal en prijs per stuk. Het aantal komt erbij of gaat eraf. |
| Splitsing of samenvoeging | De ingangsdatum is de eerste handelsdag op de nieuwe basis. Vóór de handel van die dag geldt de verhouding nieuw tegenover oud eenmaal voor de aanwezige stukken op alle rekeningen van dit ISIN, behalve waar de omzetting al in de beginstand zit. De koershistorie veroorzaakt geen tweede boeking. |
| Overboeking tussen eigen rekeningen | Eén verplaatsing met bron, bestemming en aantal. Beide kanten wijzigen samen. Gezamenlijk aantal en bezitsperiode blijven gelijk. |
| Dividend, dividendbelasting en kosten bij het aandeel | Ik zie elk geboekt bedrag eenmaal in de historie, met soort en boekingsdatum. Deze geldbedragen veranderen het aantal stukken niet. |

Ook bij een overboeking geldt de peildag per rekening. Zitten vier ontvangen stukken al
in de beginstand bij DEGIRO, dan komen ze daar bij aanvulling van de ING-historie geen
tweede keer bij. Ik zie welke kant al in de beginstand zit. Bij twijfel over die aansluiting
blijft de wijziging open en blijven beide standen intact.

Een bezitsperiode loopt zolang er gezamenlijk stukken zijn. Alleen een vaststaande overgang
naar nul sluit de periode. Een aankoop daarna begint een nieuwe. Zolang de stand van een
rekening vóór haar beginpositie onbekend is, zie ik na elke boeking het bekende deel.
Het gezamenlijke aantal en een mogelijke onderbreking blijven dan open.
Aantallen mogen fracties bevatten. Een positieve rest blijft zichtbaar, ook als
afronding nul zou suggereren.

Ik kan een foutieve boeking wijzigen of na bevestiging weghalen. Ik zie de gevolgen voor
de daaropvolgende standen en perioden. Een verkoop of overboeking die ergens in de reeks
meer stukken vraagt dan die rekening heeft, wordt geweigerd met datum, rekening en tekort.
Ook bij een mislukte correctie blijven de vorige boekingen en standen samen intact.

De selectie geldt voor mijn invoer. Ook bij **Niet in portefeuille** zie ik dat de dekking
afhangt van de rekeningen die ik bijhoud. Bij ontbrekende of onleesbare gegevens van een
begonnen registratie staat **Positie onbekend** met reden. Een bekende positieve deelpositie
blijft zichtbaar. Het onzekere totaal blijft open. Onzekerheid bewijst geen verkoop en leidt
nooit tot automatisch verbergen of indeling bij **Niet in portefeuille** of **Eerder in
portefeuille**. Bij een onvolledige selectie zie ik dat ook boven de treffers.

## Bewezen oplossing

[Portfolio Performance](https://help.portfolio-performance.info/en/reference/transaction/transfer/)
verplaatst stukken tussen effectenrekeningen in één handeling met twee kanten.
[Sharesight](https://help.sharesight.com/eu/open-positions-and-open-and-closed-positions/)
onderscheidt open en gesloten posities. AIMM gebruikt dit onderscheid voor de selectie
van aandelen, combineert de rekeningen per ISIN en houdt de persoonlijke lijsten onafhankelijk.
Voor deze groepsindeling volstaan aantallen en boekingen in de oorspronkelijke valuta.

## Afbakening en eigenaarschap

Opslag bewaart de registraties en volgkeuze bij het aandeel. Analyse bepaalt uit de
ingevoerde reeks de geldigheid, aantallen, perioden en positiestatus. De applicatie
coördineert controle en opslag via de publieke interfaces. Rapportage toont die uitkomsten
en past de gekozen filters en weergave toe. Werk bij de bouw het
[schermontwerp](../../../../docs/ontwerp/design.md#mijn-aandelen) bij.

Geen geldrekening, stortingen, opnamen, rente, algemene rekeningkosten, losse valutawissels,
shortposities, portefeuillewaarde, rendement, signalen of automatische invulling van
**Huidig belang**. CSV-import volgt apart voor DEGIRO (stap 3) en ING (stap 4).
Voor elke import zijn geanonimiseerde originele exports en een controleerbare eindstand
nodig om herkenning en overlap met bestaande boekingen te toetsen. Geen live brokerkoppeling.

## Bronproef

Op `b4186399` bewaart [Opslag](../../../../backend/aimm/opslag.py) één aandeel per ISIN.
Een noteringswissel behoudt het nummer, verwijderen wist het aandeel. De
[proef met Shell](../mijn-aandelen-per-sector/report.md) bevestigt de wissel
van Amsterdam naar Londen. [Mijn aandelen](../../../../frontend/app/overzicht.ts) kent
geen bezit per broker. [Huidig belang](../../../../frontend/app/waardering/positie.tsx)
is een handmatig percentage. Daaruit is het aantal stukken niet af te leiden.

De gedeelde broncache levert de identiteit en indeling. Aantallen en geldbedragen in
de eigenaarsproef zijn fictieve invoer.

| Register en EODHD-bestand (begin SHA-256) | ISIN | Sector | Industrie | Noteringsvaluta |
|---|---|---|---|---|
| SHELL.AS · `c70c2efde778` | GB00BP6MXD84 | Energy | Oil, Gas & Consumable Fuels | EUR |
| NFLX.US · `cf045fe186cf` | US64110L1061 | Communication Services | Entertainment | USD |

[Netflix](https://ir.netflix.net/investor-news-and-events/financial-releases/press-release-details/2025/Netflix-Announces-Ten-For-One-Stock-Split/default.aspx)
kondigde voor elk stuk op 10 november 2025 negen extra stukken aan na beurs op 14 november.
De eerste handelsdag op de nieuwe basis was 17 november. EODHD vermeldt onder
`SplitsDividends` diezelfde handelsdag en verhouding 10:1. Eén doorlopend gehouden stuk
geeft dus 1 + 9 = 10 stuks, gelijk aan 1 × 10. De verschillende data betreffen
registratie, uitgifte en handel.

## Acceptatietest eigenaar

1. Begin zonder registraties. Zet Shell en Netflix op **Kooplijst**. Registreer voor
   Shell zonder **Blijven volgen** op 2 januari 2026 een beginpositie van 100 bij DEGIRO
   zonder aankoopprijs en op 5 januari een koop van 50 bij ING voor € 30 per stuk.
   Kies **Kooplijst**, **In portefeuille** en **Energy**. Alleen Shell staat er, met 150.
   Kies DEGIRO en wissel naar **Per groep**. Ik zie 100 van 150 en de teller blijft één.
2. Verkoop op 6 januari 100 bij DEGIRO voor € 31 per stuk. DEGIRO en **Eerder in portefeuille**
   geven elk nul treffers. ING toont 50. Wijzig de verkoop naar 101. Er ontbreekt één bij
   DEGIRO, ondanks de 50 bij ING. Na heropenen staat de verkoop nog op 100 en de gezamenlijke
   positie op 50.
3. Verkoop op 7 januari de laatste 50 bij ING voor € 31 per stuk. **Kooplijst** samen met
   **Eerder in portefeuille** toont Shell. Wis de filters. Shell blijft zichtbaar totdat ik
   het van de lijst haal. Open het via **Eerder in portefeuille** en koop op 8 januari 10
   bij ING voor € 30 per stuk. Shell verdwijnt uit deze selectie. Na **Filters wissen**
   zie ik 10 stuks, twee perioden en de oude boekingen.
   Boek voor Shell bij ING op 9 januari € 4 bruto dividend, € 0,60 ingehouden
   dividendbelasting en € 1 losse kosten. Na heropenen zie ik elk bedrag eenmaal
   met de juiste soort, datum en rekening. Na elke boeking blijft de stand 10 stuks
   en de tweede bezitsperiode loopt door.
4. Begin op 10 november 2025 met één stuk Netflix bij ING en één bij DEGIRO.
   Voer eerst een koop van vijf bij ING op 17 november in en daarna de splitsing
   10:1 met diezelfde ingangsdatum. Na de koop zie ik 15 bij ING en 10 bij DEGIRO.
   Verplaats op 18 november vier stuks van ING naar DEGIRO. Ik zie 11 bij ING,
   14 bij DEGIRO, samen 25 en één periode. Op 375 px vind ik met **Kooplijst**,
   **DEGIRO** en **Entertainment** alleen Netflix.
5. Begin opnieuw voor Shell. Koop op 5 januari 2026 bij ING 50 stuks en verkoop ze
   op 8 januari allemaal. Voeg bij DEGIRO een beginpositie van 100 op 10 januari toe.
   Bij de verkoop zie ik nu ING op nul en het totaal onbekend. Of mijn bezit onderbroken
   was, blijft open. Op 10 januari zijn de 100 stuks wel zeker.
