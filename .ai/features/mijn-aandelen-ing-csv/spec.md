# Mijn aandelen bijwerken met CSV van ING Nederland

**Status:** draft · [roadmap](../../../docs/roadmap.md#wat-komt-hierna) ·
[Mijn aandelen](../../../docs/ontwerp/design.md#mijn-aandelen) ·
[portefeuille en transacties](../.archive/mijn-aandelen-portefeuille-en-transacties/spec.md) ·
[CSV-import van DEGIRO](../.archive/mijn-aandelen-degiro-csv/spec.md)

## Resultaat

**Bezit ik via ING hetzelfde aandeel dat ik bij DEGIRO heb en op mijn Kooplijst volg?**
Bij **Mijn aandelen → CSV importeren → ING** zie ik welk aandeel bij elke ING-boeking
hoort. Ontbreekt het ISIN, dan kan ik de voorgestelde koppeling controleren voordat
de boeking mijn positie verandert. Zo kan ik bij een volgende aankoop de prijs van
de juiste aandelenklasse beoordelen.

In het [voorbeeld van stap 2](../../../docs/ontwerp/mijn-aandelen-portefeuille-en-transacties/transacties.png)
heb ik 100 Shell bij DEGIRO. De koop van 50 bij ING brengt het totaal op 150.
In **Kooplijst** met **ING** zie ik 50 van 150. Heb ik die koop al handmatig ingevoerd,
dan kan ik de ING-regel eraan koppelen en blijft het totaal 150.

## Schermontwerp

[Open de klikproef met ING](../../../docs/ontwerp/mijn-aandelen-csv-import/voorbeeld.html?broker=ING).
Ik doorloop [dezelfde drie stappen als bij DEGIRO](../.archive/mijn-aandelen-degiro-csv/spec.md#schermontwerp)
met fictieve bestanden. Ik vink bij beide bestanden **Hoort bij ING · Beleggen** aan
en kies **Regels controleren**.

Bij [twee aankopen van Alphabet](../../../docs/ontwerp/mijn-aandelen-csv-import/ing.png) ontbreekt het ISIN.
Op de [telefoon](../../../docs/ontwerp/mijn-aandelen-csv-import/mobiel-isin.png) tik ik op de eerste regel
om de aandelenklassen te vergelijken. Stel dat mijn aankoopnota klasse A vermeldt.
Ik kies die klasse, klik op **Keuze toepassen** en laat de tweede regel open.

Via **Voorstel bekijken** zie ik [één stuk klasse A en de melding Totaal onzeker](../../../docs/ontwerp/mijn-aandelen-csv-import/gedeeltelijk.png).
De tweede aankoop kan ook klasse A zijn. Pas na **Alleen de gecontroleerde regels overnemen**
kan ik deze gedeeltelijke import bevestigen. In **Mijn aandelen** kan ik daarna via
**Controle hervatten** de tweede aankoop beoordelen.

## Welke ING-gegevens kan ik gebruiken?

Ik kies of maak één ING-beleggingsrekening en bied de Nederlandstalige CSV-bestanden
uit het transactieoverzicht aan. Per bestand zie ik welk overzicht AIMM herkent.
Vóór het samenvoegen geldt de [rekeningcontrole van stap 3](../.archive/mijn-aandelen-degiro-csv/spec.md#rekening-controleren).

Ik kan meerdere perioden aanleveren, ook met overlap. Het voorstel toont per overzicht
de periode uit de export of de grenzen die ik zelf opgeef. Zonder die grenzen zie ik
**Dekking onbekend**. De eerste en laatste boekingsdatum bewijzen geen volledige
dekking en evenmin een gat. Voor de controle van de eindstand kies ik een peildatum.

Voor de eerste bronproef gebruik ik **Beleggingen** en **Geld** over dezelfde periode.
De proef moet uitwijzen welke velden de exports leveren en wanneer één bestand volstaat.
Een bestand mag op zichzelf alleen de boekingen opleveren die het eenduidig onderbouwt.

| Gebeurtenis | Wat ik vóór bevestiging kan controleren |
|---|---|
| Koop of verkoop | Handelsdatum, richting, aantal, notering en koers per stuk met handelsvaluta. Een euroafrekening bij een dollartransactie blijft apart van de koers. |
| Dividend en inhouding | Bruto dividend, dividendbelasting, boekingsdatum en valuta per bedrag voor zover afzonderlijk aangetoond. Bij alleen een nettobijschrijving blijft de uitsplitsing open. |
| Kosten | Alleen rechtstreeks aan het aandeel toe te wijzen kosten. Een bedrag dat ook bij de uitvoering staat telt eenmaal. |

Een uitvoering en haar geldafrekening vormen samen één transactie. Een geldbedrag
alleen bewijst geen aantal stukken. Als enkel de geldkant herkenbaar is, zie ik welke
aanvulling nodig is. Ontbrekende kosten of een onduidelijke inhouding maken een bewezen
aantal stukken niet onzeker. Een bestand van een betaalrekening, een positieoverzicht
of een onbekende indeling levert geen transacties op. Ik zie welk bestand ik kan kiezen.

## Welk aandeel bedoelt ING?

- Bij een bevestigd ISIN gebruikt AIMM het bestaande aandeel. De gekozen notering in
  Mijn aandelen blijft staan. De beurs en valuta van de transactie blijven afzonderlijk
  herkenbaar. Voor een nieuw aandeel geldt de bestaande controle van de notering.
- Zonder ISIN zie ik onder **Te controleren** de oorspronkelijke ING-omschrijving,
  datum, aantal en beschikbare koersgegevens naast de kandidaten met naam, klasse,
  beurs, valuta en ISIN. Ik kan het juiste aandeel kiezen of op een volledig ISIN zoeken.
  Een al gevolgd aandeel krijgt geen voorrang als bewijs. Een strijdig ISIN moet eerst
  worden opgehelderd. Een mogelijke omzetting tussen twee ISIN's blijft volgens
  [stap 3](../.archive/mijn-aandelen-degiro-csv/spec.md#controleren) open. Ik kan die niet
  oplossen door beide regels aan dezelfde aandelenklasse toe te wijzen.
- Ik zie welke regels mijn keuze raakt en kan alleen de bij elkaar horende regels
  samen bevestigen. Twee regels met dezelfde naam kunnen bij verschillende klassen
  horen. Zolang ik twijfel, kan ik ze openlaten. De betrokken positie blijft onzeker
  volgens stap 2. Een bewezen positie bij een andere broker blijft zichtbaar.
- Bij een volgende import zie ik mijn eerdere keuze voor dezelfde omschrijving op die
  ING-rekening als voorstel. Ik kan die voor nieuwe regels bevestigen of wijzigen.
  Tegenstrijdige gegevens of meerdere eerdere keuzes vragen een nieuwe controle.
  Een keuze voor nieuwe regels wijzigt geen eerdere boekingen.

## Controleren en bevestigen

De [controle](../.archive/mijn-aandelen-degiro-csv/spec.md#controleren) en
[bevestiging](../.archive/mijn-aandelen-degiro-csv/spec.md#bevestigen) van stap 3 gelden ook
hier. Ik zie **Nieuw**, **Al verwerkt**, **Te controleren** en **Buiten de selectie**,
de stand van deze rekening op de gekozen einddatum en de huidige gezamenlijke stand
vóór en na import. Latere boekingen tellen alleen mee in de huidige stand.

Herken overlap binnen dezelfde rekening, ook met handmatige invoer, gecorrigeerde
boekingen en gelijke deeluitvoeringen. Herimport van dezelfde verzameling regels
verandert niets en vraagt geen nieuwe aandeelkeuze, ook bij een andere regelvolgorde.
Past een regel uit een deelbestand bij meerdere eerdere boekingen van verschillende
aandelen, dan blijft die onder **Te controleren** zonder nieuwe boeking.

Bij een overboeking van hetzelfde ISIN tussen eigen rekeningen kunnen beide exports
dezelfde verplaatsing beschrijven. Koppel na controle de twee kanten aan één overboeking uit stap 2.
Bij twijfel blijven beide kanten open.

Begint de export met een verkoop waarvoor stukken ontbreken, dan kan ik eerdere
perioden aanleveren of een beginpositie vastleggen. Onbekende aankoopprijzen en aantallen
blijven open. Bij aanvulling geldt de vergelijking op de peildag uit stap 2. Een gat
in de bekende perioden blijft zichtbaar. Een lege periode bewijst geen verkoop.

Na bevestiging vind ik onder **⋮ → Transacties** de herkomst **ING · CSV**, rekening,
overzicht en vindplaats per bronregel. Eigen aanvullingen blijven herkenbaar.
Annuleren bewaart ook geen nieuwe koppelingen. Na een gedeeltelijke import blijven
open punten zichtbaar. Een mislukte opslag laat de eerdere stand en keuzes intact.

## Bewezen oplossing

[Portfolio Dividend Tracker](https://help.portfoliodividendtracker.com/article/338-importeer-je-ing-acties)
beschrijft twee exports uit Mijn ING en perioden van maximaal 365 dagen. Bij
[ontbrekende ISIN's](https://jongbeleggendepodcast.nl/225-deep-dive-interactive-brokers-ibkr)
stelt de dienst een aandeel voor en onthoudt de keuze.
[StockQuarters](https://www.stockquarters.nl/gidsen/ing-abn-amro-rabobank-exporteren-naar-csv)
gebruikt de af- en bijschrijvingen van de beleggingsrekening en meldt eveneens ontbrekende
ISIN's. De twee beschrijvingen bewijzen niet dat de bestanden uitwisselbaar zijn.

AIMM hergebruikt het importvoorstel van stap 3 en vraagt bij ontbrekend ISIN om
bevestiging van het specifieke aandeel. De eerdere keuze bespaart zoekwerk.
De eerste versie ondersteunt alleen de exportindeling die de bronproef bevestigt.
Als één export alle benodigde boekingen dekt, vervalt het tweede bestand als vereiste.

## Bronproef

In AIMM controleert [Noteringen](../../../backend/aimm/noteringen.py) de
geldigheid van het ISIN en de [applicatie](../../../backend/aimm/app.py) de koppeling
met de notering. [Opslag](../../../backend/aimm/opslag.py) bewaart één aandeel per ISIN.
De [portefeuille](../.archive/mijn-aandelen-portefeuille-en-transacties/report.md) en
[CSV-import](../.archive/mijn-aandelen-degiro-csv/report.md) zijn in gebruik.
De [proef met DEGIRO](../../../docs/onderzoek/degiro-csv-bronproef.md) bevestigt de gedeelde
positieregels. De indeling van ING moet afzonderlijk worden vastgesteld.

**De naam en beurs kunnen gelijk zijn.** De gedeelde broncache voor `GOOGL.US`
bevat Alphabets SEC-jaarverslag over 2025. In `0001652044-26-000018_htm.xml`
(begin SHA-256 `03df38b77f4e`) horen de titel, ticker en beurs bij dezelfde XBRL-context.
Het [AIMM-onderzoek naar ISIN's](../../../docs/onderzoek/isin-bij-zoeken.md) bevestigt
de nummers per notering.

| Context | Aandelenklasse | Beurs | Ticker | ISIN |
|---|---|---|---|---|
| c-2 | A | Nasdaq | GOOGL | US02079K3059 |
| c-3 | C | Nasdaq | GOOG | US02079K1079 |

Een omschrijving *Alphabet* met alleen Nasdaq laat twee mogelijkheden open. De cache
bewijst dit onderscheid. De Shell-aantallen komen uit de fictieve invoer van stap 2.
Geen van beide voorbeelden bewijst hoe ING de velden in CSV levert.

**Nog te bewijzen vóór de bouw.** In het project ontbreekt een oorspronkelijke
ING-export. Gebruik geanonimiseerde CSV's van **Beleggingen** en **Geld** voor dezelfde
rekening en periode, een overlappende export en een afzonderlijk ING-overzicht met
ISIN's en aantallen op de einddatum. Neem bij een latere start de beginstand mee.
Kies een periode met een koop of verkoop met kosten en een dividend met inhouding.
Controleer een buitenlandse koers en euroafrekening zodra die voorkomen.

Behoud de koppen, lege velden, tekens, valuta, datums en de samenhang tussen vervangen
referenties. Vervang aanwezige rekeningkenmerken zoals in de
[bronproef van stap 3](../.archive/mijn-aandelen-degiro-csv/spec.md#bronproef) en leg vast welke
kenmerken de export levert. Verwijder persoonsgegevens, echte rekeningnummers en inloggegevens.
Leg per boekingssoort vast welke regel de stukken of het bedrag bewijst, waar beide bestanden
overlappen en hoe de aantallen per ISIN aansluiten. Blijft een soort onbewezen, toon
die ter controle en stel automatische verwerking daarvan uit.

## Afbakening en eigenaarschap

Normalisatie herkent de bewezen ING-indeling en bewaart de betekenis van bronvelden.
De applicatie gebruikt de bestaande noteringscontrole en coördineert de keuzes.
Analyse hergebruikt de rekeningcontrole en de regels voor ISIN-wissels, overlap en
posities van stappen 3 en 2. Opslag bewaart bronverwijzingen, bevestigde koppelingen
met rekeningen, aandeelkeuzes per rekening en boekingen. Rapportage
toont het voorstel en de uitkomsten. Werk bij de bouw
[Mijn aandelen](../../../docs/ontwerp/design.md#mijn-aandelen) bij.

Persoonlijke exports blijven buiten de gedeelde broncache, Git, logboeken en Duiding.
Geen ING-login, synchronisatie, betaalrekeningbeheer, rendementsberekening of wijziging
van de aandelenanalyse.

## Acceptatietest eigenaar

1. Gebruik de gecontroleerde ING-bestanden. Vergelijk op de einddatum per ISIN het
   voorgestelde aantal met het afzonderlijke ING-overzicht. Annuleer en controleer
   dat eerdere keuzes intact zijn en nieuwe keuzes niet zijn opgeslagen. Bied de bestanden
   opnieuw aan en bevestig. Zoek de koop of verkoop met kosten en
   het dividend met inhouding terug tot op de bronregels. Doe de
   [rekeningproef](../.archive/mijn-aandelen-degiro-csv/spec.md#rekeningproef). Bied de bestanden in omgekeerde
   volgorde en met overlap aan. Elke uitvoering en elk bedrag telt precies eenmaal.
2. Gebruik de bevestigde CSV-indeling met twee fictieve gelijke koopregels van elk
   één stuk *Alphabet* zonder ISIN of klasse. Volg vooraf alleen GOOGL, zonder bezit.
   Beide regels vragen controle. Wijs één toe aan A en één aan C. Na herimport in
   omgekeerde volgorde blijft er één stuk per klasse. Bied één van de regels aan in
   een deelbestand zonder onderscheidend kenmerk. De regel blijft open en beide
   aantallen blijven één.
3. Begin met 100 Shell bij DEGIRO en de handmatige koop van 50 bij ING uit stap 2.
   Koppel de overeenkomstige ING-regel. Ik zie bij ING 50 van 150. Importeer daarna
   de verkoop van 50 bij ING. Bij DEGIRO blijven er 100, ook na herimport. Shell
   blijft zichtbaar bij **In portefeuille** en ontbreekt bij **Eerder in portefeuille**.
