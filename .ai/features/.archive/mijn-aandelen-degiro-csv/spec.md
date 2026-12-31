# Mijn aandelen bijwerken met CSV van DEGIRO

**Status:** accepted · [roadmap](../../../../docs/roadmap.md#wat-komt-hierna) ·
[Mijn aandelen](../../../../docs/ontwerp/design.md#mijn-aandelen) ·
vervolg op [portefeuille en transacties](../mijn-aandelen-portefeuille-en-transacties/spec.md)

## Resultaat

**Welke aandelen op mijn Kooplijst bezit ik na de laatste transacties bij DEGIRO nog?**
Ik controleer eerst bij welke rekening elk DEGIRO-overzicht hoort. Bij een mogelijke
ISIN-wissel zie ik welke posities onzeker blijven en welke ik al kan overnemen.
Vóór bevestiging zie ik per aandeel wat er op deze rekening en bij alle brokers samen
verandert. Daarna vind ik elke boeking terug bij **⋮ → Transacties**.

In het [voorbeeld van stap 2](../../../../docs/ontwerp/mijn-aandelen-portefeuille-en-transacties/transacties.png)
heb ik 100 Shell bij DEGIRO en 50 bij ING. Na import van de verkoop van 100 staat Shell
alleen nog bij ING. Ook als ik de volgende maand een overlappende periode exporteer,
blijven er samen 50. Had ik de verkoop al met de hand vastgelegd, dan kan ik de bron
aan die boeking koppelen. Mijn eerdere correcties blijven herkenbaar.

## Schermontwerp

[Open de gezamenlijke klikproef](../../../../docs/ontwerp/mijn-aandelen-csv-import/voorbeeld.html)
in een browser. DEGIRO en [ING](../../mijn-aandelen-ing-csv/spec.md#schermontwerp) delen drie stappen.
De proef gebruikt fictieve bestanden en één voorbeeldrekening per broker. Bij DEGIRO
veronderstelt ze een al bevestigde koppeling met de rekening. Bij ING ontbreekt het
rekeningkenmerk. De proef leest geen eigen CSV’s. Bij herladen vervallen mijn wijzigingen.

1. **Bestanden**. Ik controleer de [rekening, bestanden en peildatum](../../../../docs/ontwerp/mijn-aandelen-csv-import/bestanden.png).
   Via **Bestanden kiezen → Betaalrekening.csv** zie ik [waarom dit bestand afvalt](../../../../docs/ontwerp/mijn-aandelen-csv-import/geweigerd.png).
2. **Controleren**. Van de 100 Shell bij DEGIRO heb ik al een verkoop van 50 geboekt.
   Ik kies **Regels controleren** en vergelijk de [twee verkopen van 50](../../../../docs/ontwerp/mijn-aandelen-csv-import/degiro.png)
   met mijn invoer. Op de [telefoon](../../../../docs/ontwerp/mijn-aandelen-csv-import/mobiel-verkoop.png)
   tik ik op een regel voor dezelfde vergelijking. Bij één verkoop kies ik **Aan eigen invoer koppelen**.
3. **Bevestigen**. Via **Voorstel bekijken** zie ik op [desktop](../../../../docs/ontwerp/mijn-aandelen-csv-import/voorstel.png)
   en [telefoon](../../../../docs/ontwerp/mijn-aandelen-csv-import/mobiel-voorstel.png) dat alleen de tweede verkoop
   mijn positie verlaagt. DEGIRO gaat van 50 naar 0, samen van 100 naar 50. De 50 bij ING blijven staan.

Na **Import bevestigen** kan ik in het [verkorte overzicht](../../../../docs/ontwerp/mijn-aandelen-csv-import/resultaat.png)
via **Transacties** het bestand en het regelnummer terugvinden. Bij **Dezelfde bestanden opnieuw controleren**
zie ik nul nieuwe boekingen.

## Van bestand naar boekingen

Vanuit **Mijn aandelen** kan ik **CSV importeren → DEGIRO** kiezen, ook bij een leeg overzicht.
Ik kies of maak één herkenbare DEGIRO-rekening zoals in stap 2. Het importvoorstel
noemt die rekening, de soorten overzichten en de eerste en laatste aangetroffen datum per
bestand. De aangetroffen datums bewijzen geen volledige historie. Ik kan de einddatum
van mijn export opgeven om de stand op die dag te controleren. Latere boekingen en andere
rekeningen blijven buiten die vergelijking. Ze tellen wel mee in de huidige gezamenlijke stand.

| CSV uit Inbox | Wat AIMM overneemt |
|---|---|
| Transactieoverzicht | Elke koop en verkoop met handelsdatum, tijd, ISIN, oorspronkelijke notering, aantal, koers per stuk, handelsvaluta en afzonderlijk vermelde kosten bij de transactie. |
| Rekeningoverzicht | Bruto dividend, ingehouden dividendbelasting en afzonderlijke kosten die aantoonbaar bij een aandeel horen. Bewaar boekingsdatum, eventuele valutadatum, bedrag en oorspronkelijke valuta. |

Ik kan beide bestanden samen of afzonderlijk aanbieden. Met alleen transacties zie ik dat
dividend en inhoudingen kunnen ontbreken. Met alleen rekeningmutaties zie ik voor welke
handelsregels het transactieoverzicht nog nodig is. Een geldbeweging bij een koop of
verkoop verandert nooit het aantal stukken. Dezelfde kosten in beide overzichten tellen
eenmaal, ook als ik de bestanden in omgekeerde volgorde aanbied. Bij twijfel blijft de
koppeling open. Een valutawissel of een saldo is geen extra kostenpost.

Een bestand met een onbekende indeling of onbetrouwbaar leesbare kolommen levert geen
boekingen op. Ik zie welk overzicht nodig is. De inhoud bepaalt het type, ook als de
bestandsnaam veranderd is. Een onleesbare waarde, een ontbrekende valuta of een dubbelzinnig
getal krijgt een reden en vindplaats. Bedragen worden nooit uit een eindsaldo ingevuld.

### Rekening controleren

Voor DEGIRO en ING geldt dezelfde controle vóór het samenvoegen en vergelijken van
boekingen. Ik zie per bestand de gekozen broker en rekening.

- Spreken rekeningkenmerken elkaar tegen of botsen ze met een eerder bevestigde
  koppeling, dan zie ik waar het misgaat. De import stopt tot ik de selectie of
  rekening corrigeer. Ik kan de tegenspraak niet met een vinkje passeren.
- De naam die ik mijn rekening geef, bewijst niet bij welke rekening een bestand
  hoort. Zonder eerder bevestigde koppeling van een eenduidig rekeningkenmerk aan
  deze rekening bevestig ik de keuze per bestand. Dat geldt ook als het kenmerk
  ontbreekt. Bij wisselen van rekening of vervangen van een bestand vervalt de
  bevestiging voor die keuze.
- Zonder rekeningkenmerk zie ik vóór bevestiging op welke andere rekeningen bij dezelfde
  broker al boekingen uit het bestand staan en hoeveel per rekening, ook bij gedeeltelijke
  overlap. Ik kies zelf welke rekening klopt.
- Na de rekeningcontrole vergelijkt AIMM boekingen binnen die rekening. Twee uitgevoerde
  aankopen op verschillende rekeningen blijven afzonderlijk meetellen, ook als datum,
  aantal en koers gelijk zijn.
- Alleen een geslaagde import legt de koppeling met een eenduidig rekeningkenmerk
  vast voor volgende imports bij dezelfde broker. Zonder zo'n kenmerk blijft per
  bestand bevestiging nodig.

### Controleren

Elke bronregel is terug te vinden bij een van deze uitkomsten. Ik zie het aantal regels
en afzonderlijk het aantal boekingen dat erbij komt.

| Uitkomst | Gevolg |
|---|---|
| Nieuw | Ik zie de voorgestelde boeking en de stand vóór en na verwerking. |
| Al verwerkt | Ik kan de bestaande boeking of de bijbehorende transactie in het andere overzicht bekijken. Geen tweede boeking. |
| Te controleren | Ik zie de reden en wat ik kan doen, zoals een notering kiezen, een handmatige boeking vergelijken of de ontbrekende historie aanvullen. |
| Buiten de selectie | Ik zie waarom de regel buiten stap 2 valt, bijvoorbeeld een storting, rente of algemene rekeningkosten. |

- **Aandeel.** Koppel op bevestigd ISIN. Behoud de gekozen AIMM-notering en de oorspronkelijke
  transactiegegevens afzonderlijk. Bij een nieuw aandeel kies ik een bevestigde notering
  via de bestaande zoekfunctie. Een naam, ticker of uitvoeringsplaats alleen volstaat
  niet. Een onzekere koppeling blijft open. Een nieuw aandeel krijgt geen persoonlijke
  lijst en volgt de afspraak van stap 2 voor toevoegen met een positie.
- **Overlap.** Vergelijk binnen de gekozen rekening, ook met eerdere imports en handmatige
  invoer. Twee deeluitvoeringen van één order kunnen dezelfde tijd, koers en hoeveelheid
  hebben. Beide blijven behouden. Binnen één transactieoverzicht kan een bestaande boeking
  maar eenmaal meetellen. Eén handmatige boeking kan na mijn bevestiging de som
  van meerdere deeluitvoeringen verklaren. Iedere uitvoering telt daarin hoogstens eenmaal. De ordercode alleen, het regelnummer of de bestandsnaam
  bewijst geen unieke uitvoering. Herhaling in een andere regelvolgorde voegt niets toe.
  Een mogelijke overeenkomst toont beide boekingen naast elkaar. Ik kan dezelfde boeking
  aanwijzen of een aantoonbaar andere uitvoering apart opnemen. Bij een gewijzigde bronregel
  of eerdere correctie zie ik het verschil. Ook een eerder verwijderde importboeking komt
  alleen met mijn uitdrukkelijke bevestiging terug.
- **Beginpositie.** Ik kies bij de eerste registratie de volledige historie vanaf de eerste
  verkrijging of een beginstand per aandeel en rekening volgens stap 2. Eerdere mutaties
  in stukken tot en met de peildag komen daar nooit bovenop. Bij aanvulling zie ik de vergelijking op
  de peildag en bevestig ik vervanging apart. Bij verschil blijft de beginpositie staan.
  Ontbreken de stukken voor een verkoop, dan zie ik op welke rekening en datum het misgaat.
- **Onzeker bezit.** Een ontbrekend aandeel in een export bewijst geen verkoop. AIMM boekt
  alleen een koop of verkoop als de bron een uitgevoerde order aantoont. Zonder dat bewijs
  blijft een stukmutatie **Te controleren**, ook als de tegenregel ontbreekt of het aantal
  afwijkt. Bij een splitsing of overboeking binnen hetzelfde ISIN kan ik na controle in
  stap 2 de import opnieuw aanbieden en de bijbehorende regels aan die ene boeking koppelen.
  Verklaart de boeking de mutaties op deze rekening, dan zijn de regels **Al verwerkt**
  en blijft de stand gelijk. Bij verschil of twijfel blijven ze open.
- **Mogelijke ISIN-wissel.** Wijzen de bronregels op een mogelijke omzetting tussen
  verschillende ISIN's, dan zie ik onder **Te controleren** per kant het ISIN, het aantal
  en de vindplaats voor zover bekend. Ontbrekende gegevens staan als **Onbekend** vermeld.
  De omzetting valt buiten deze versie. Beide kanten en de mutaties
  die ervan afhangen blijven open. AIMM boekt geen verkoop en heraankoop, sluit geen
  bezitsperiode en voegt de aandelen niet samen. Bij een gedeeltelijke import blijven
  de betrokken posities onzeker. Bevestigde aantallen op andere rekeningen blijven zichtbaar.

### Bevestigen

Ik kan de gecontroleerde aandelen samen overnemen. Blijft een mutatie in stukken onzeker,
dan blijft de afhankelijke reeks voor dat aandeel buiten de bevestiging. Een onduidelijke
dividendregel houdt een zekere positie bruikbaar. Ik zie wat achterblijft en waarom.
Staat het ISIN vast maar ontbreekt een kiesbare notering, dan blijven
alleen de betrokken regels met die reden open. Kan ik een mogelijke mutatie in stukken nog niet aan een aandeel toewijzen, dan blijft
de rekening herkenbaar als onvolledig. Na een gedeeltelijke import blijven de open punten
zichtbaar totdat ze zijn opgehelderd. De laatst bevestigde stand blijft herkenbaar als
zodanig. Voor onzeker bezit en de waarschuwing bij een onvolledige selectie geldt stap 2.

Annuleren laat alles intact. Bij een gewijzigde uitgangsstand moet ik het nieuwe voorstel
eerst zien. Een mislukte opslag laat geen halve import of los toegevoegd aandeel achter.
Na bevestiging zie ik per boeking **DEGIRO · CSV**, de rekening, het soort overzicht en
de vindplaats in de export. Een gekoppelde handmatige boeking behoudt ook haar oorspronkelijke
herkomst. Ik kan de boekingen corrigeren via stap 2. De filters, lijsten, analyses en
besluiten behouden hun betekenis.

## Bewezen oplossing

[DEGIRO](https://www.degiro.nl/helpdesk/belasting/welke-rapportagemogelijkheden-zijn-er-en-waar-kan-ik-de-rapportages-vinden)
biedt aparte CSV's voor de handel en de rekening en een portefeuilleoverzicht op peildatum.
[Sharesight](https://www.sharesight.com/partners/degiro/) gebruikt het transactieoverzicht
voor koop en verkoop. [Portfolio Dividend Tracker](https://help.portfoliodividendtracker.com/article/74-importeer-je-degiro-acties)
gebruikt het rekeningoverzicht en herkent overlap.
[Stonks](https://github.com/sleousis/Stonks/blob/main/docs/design/degiro.md) combineert de
twee bronnen en behoudt gelijke deeluitvoeringen. AIMM kiest die bronverdeling, bewaart de
handelsprijs in de oorspronkelijke valuta en vergelijkt ook met eigen invoer. Het
portefeuilleoverzicht dient bij de proef alleen als onafhankelijke controle van de aantallen.

## Bronproef

In AIMM controleert [Noteringen](../../../../backend/aimm/noteringen.py) vorm en
controlecijfer van een ISIN. De [applicatie](../../../../backend/aimm/app.py) controleert de
koppeling met een notering. [Opslag](../../../../backend/aimm/opslag.py) bewaart één aandeel
per ISIN. De [handmatige registratie van stap 2](../mijn-aandelen-portefeuille-en-transacties/report.md) is in gebruik.

De [gepubliceerde Nederlandse kolomindelingen](https://raw.githubusercontent.com/sleousis/Stonks/main/docs/design/degiro.md)
laten een belangrijk verschil zien. Bij **Koers** volgt de valuta op het bedrag. Bij
**Mutatie** volgt het bedrag op de valuta. In beide gevallen heeft de buurkolom geen kop.
**Saldo** is een ander veld. Controleer die betekenis bij iedere ondersteunde indeling.

Twee openbare DEGIRO-afschriften in het forum van Portfolio Performance maken de bedragen
controleerbaar. De ISIN's komen overeen met het register van de gedeelde broncache.

- [ASML, 16 september 2024](https://forum.portfolio-performance.info/t/degiro-import-transactions/38539/17).
  `ASML.AS`, ISIN `NL0010273215`. Twee stukken tegen € 733,60 geven € 1.467,20.
  Met € 3 kosten is de afschrijving € 1.470,20, gelijk aan het overzicht. De koers blijft
  € 733,60. Het [AIMM-onderzoek naar ISIN's](../../../../docs/onderzoek/isin-bij-zoeken.md)
  bevestigt dat `ASML.US` met `USN070592100` een ander effect is.
  Hetzelfde DEGIRO-overzicht toont op 31 januari 2022 voor Shell tegengestelde aantallen
  van 213 onder twee verschillende ISIN's. Ook de vermelde koers van € 22,7950 en
  de tegengestelde geldwaarden bewijzen geen verkoop met heraankoop.
- [UnitedHealth, december 2025](https://forum.portfolio-performance.info/t/degiro-import-transactions/38539/9).
  `UNH.US`, ISIN `US91324P1021`. De aankopen van 14 en 15 mei omvatten 4 en 3 stukken.
  [UnitedHealth](https://www.unitedhealthgroup.com/newsroom/2025/2025-11-uhg-authorizes-payment-quarterly-dividend.html)
  meldde USD 2,21 per aandeel, betaalbaar op 16 december. Voor 7 stukken is dat
  USD 15,47, precies het geboekte bruto dividend. Na USD 2,32 inhouding resteert USD 13,15.
  Het afschrift noemt 16 december als valutadatum en 17 december als boekingsdatum.
  De europrijzen van de aankopen blijven los van het dividend in dollars.

De [Nederlandse bronproef](../../../../docs/onderzoek/degiro-csv-bronproef.md) legt de werkelijke
kolommen en controles vast. De twee paren exports bevatten geen rekeningkenmerk. Bevestig
dus elk bestand, ook al toont de klikproef een eerder bevestigde rekening. Vanuit de stand
van eind 2024 sluiten beide jaren per ISIN exact aan, ook met de overlap. De geldkant
sluit aan inclusief AutoFX en transactiekosten. Behoud de twee tegengestelde
belastingmutaties bij het dividend. Samen geven die nul inhouding. Laat bij twijfel
over de relatie met een dividend de koppeling open.

## Afbakening en eigenaarschap

Normalisatie herkent de DEGIRO-regels en hun bronvelden. Analyse beoordeelt de
rekeningkenmerken, overlap en mogelijke ISIN-wissels en gebruikt de positieregels
van stap 2. Opslag bewaart bevestigde boekingen, bronverwijzingen en de koppelingen
met rekeningen en eerdere boekingen. De applicatie coördineert de controle
en bevestiging via de publieke interfaces. Rapportage toont de uitkomsten en keuzes.
Persoonlijke exports blijven buiten de gedeelde broncache, Git, logboeken en Duiding.
Werk bij de bouw [Mijn aandelen](../../../../docs/ontwerp/design.md#mijn-aandelen) bij.

Geen brokerlogin, automatische synchronisatie, import van portefeuillestanden, rendement,
geldrekening of nieuwe financiële methode. ING volgt in stap 4.

## Acceptatietest eigenaar

De monitor beproeft de echte bestanden buiten de werkmap van de bouwer in een
afgeschermde omgeving. Deel voor review en acceptatie de versie, route en uitkomsten
zonder persoonlijke gegevens. Gebruik fictieve invoer alleen voor aanvullende proeven.

1. Neem de beginstand en de exports uit de Nederlandse bronproef. Vergelijk op de gekozen
   rekening de aantallen per ISIN met de portefeuille op beide jaareinden, vóór en na
   bevestiging. Annuleer eerst en controleer dat de historie gelijk bleef. Herleid één
   koop inclusief kosten en het dividend met inhouding en tegenboeking tot de regels
   en oorspronkelijke valuta. Beide belastingmutaties blijven zichtbaar en heffen elkaar op.
2. Doe na bevestiging de [rekeningproef](#rekeningproef). Bied op de juiste rekening
   dezelfde bestanden in omgekeerde volgorde en daarna de overlappende periode aan.
   Alleen werkelijk nieuwe boekingen komen erbij. Controleer dat de kosten eenmaal meetellen.
3. Gebruik de fictieve Shell-invoer van stap 2 in de gecontroleerde CSV-indeling.
   Boek bij DEGIRO handmatig een verkoop van 50 van de 100 stuks. Importeer één verkooporder
   met twee gelijke uitvoeringen van 50. Koppel de handmatige verkoop aan één uitvoering.
   Er komt precies één verkoop van 50 bij, bij herhaling nul. **Kooplijst** met **DEGIRO**
   geeft geen Shell, met **ING** zie ik 50. Shell ontbreekt bij **Eerder in portefeuille**.
   Herhaal apart met een handmatige
   verkoop van 100. Koppel beide uitvoeringen aan die verkoop. Er komt ook bij omgekeerde
   regelvolgorde geen verkoop bij. Probeer vanuit de oorspronkelijke beginstand 101 te verkopen. Ik zie een tekort van
   één bij DEGIRO. Beide standen blijven intact.
4. Boots het Shell-geval van 31 januari 2022 uit het afschrift na in de gecontroleerde
   CSV-indeling. Begin waar mogelijk met 213 bevestigde stukken op het oude ISIN.
   Neem voor beide fictieve Shell-regels de koers en geldwaarden uit het afschrift over
   en laat **Uitvoeringsplaats** en **Order ID** leeg. Bied eerst alleen de afboeking
   van 213 aan. De oude positie blijft onzeker en geldt niet als verkocht.
   Bied daarna de afboeking en de bijboeking van 213 op het nieuwe ISIN aan,
   samen met de koop van twee ASML uit de bronproef. Na gedeeltelijke import staan
   alleen de twee ASML erbij. Beide Shell-regels blijven met hun eigen ISIN onder
   **Te controleren**. De oude positie blijft onzeker en geldt niet als verkocht.
   Ontbreekt een bevestigbare oude notering, laat dan die regels met reden open.
   Een bevestigde beginstand van 213 op het nieuwe ISIN vanaf de wissel onderbouwt
   alleen die positie vanaf de peildag.
5. Begin apart met één stuk bij DEGIRO. Bied een fictieve afboeking van één en bijboeking
   van tien op hetzelfde ISIN aan zonder bewijs van handel. Boek de splitsing 10:1 in
   stap 2, bied de regels opnieuw aan en koppel ze aan de splitsing. Beide zijn
   **Al verwerkt**. Ook bij herimport blijft de stand tien bevestigde stukken.

### Rekeningproef

Bied na de eerste import dezelfde bestanden aan op een tweede rekening bij dezelfde
broker. Bij een eerder gekoppeld rekeningkenmerk stopt de import. Ontbreekt zo'n
kenmerk, dan vraagt ieder bestand opnieuw bevestiging. Bevestig in dat geval één
bestand nadat ik de eerdere rekening en het aantal overeenkomsten heb gezien.
Controleer die melding ook met één bekende en één nieuwe boeking. Wissel vóór import terug naar de juiste rekening. Die bevestiging vervalt.
Beide rekeningen zijn ongewijzigd. Bij herimport op de juiste rekening komen er
nul boekingen bij.
