# Mijn aandelen bijwerken met CSV van ING Nederland

**Status:** accepted · [roadmap](../../../docs/roadmap.md#wat-komt-hierna) ·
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

Heb ik bij een ING-regel de verkeerde aandelenklasse gekozen, dan kan ik die keuze
herzien. Ik kan samenhangende regels zoals een koop en latere verkoop tegelijk
aanwijzen. Vooraf zie ik de gevolgen voor beide aandelen. AIMM toetst beide
transactiereeksen zoals ze na de hele correctie zouden zijn. Na mijn bevestiging
verhuizen de betrokken boekingen met hun kosten en ING-bronverwijzingen in één keer.
Bij een tekort of mislukte correctie blijft alles intact.

## Schermontwerp

[Open de klikproef met ING](../../../docs/ontwerp/mijn-aandelen-csv-import/voorbeeld.html?broker=ING).
Ik doorloop [dezelfde drie stappen als bij DEGIRO](../.archive/mijn-aandelen-degiro-csv/spec.md#schermontwerp)
met fictieve bestanden. Ik vink bij beide bestanden **Hoort bij ING · Beleggen** aan
en kies **Regels controleren**.

Bij [twee aankopen van Alphabet](../../../docs/ontwerp/mijn-aandelen-csv-import/ing.png) ontbreekt het ISIN.
Op de [telefoon](../../../docs/ontwerp/mijn-aandelen-csv-import/mobiel-isin.png) tik ik op de eerste regel
om de aandelenklassen te vergelijken. Stel dat mijn aankoopnota klasse A vermeldt.
Ik kies die klasse, klik op **Keuze toepassen** en laat de tweede regel open.

Via **Voorstel bekijken** zie ik één bevestigd stuk A. De standen van A en C
en hun totalen blijven onzeker.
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

Ik kan **Beleggingen** en **Geld** samen of afzonderlijk aanbieden.
De [Nederlandse bronproef](../../../docs/onderzoek/ing-csv-bronproef.md) legt de ondersteunde
kolommen en relaties vast. Er is geen vaste eigen rekeningkolom. Ik bevestig ieder
bestand, ook als de naam op een bekende rekening wijst.
Een bestand mag op zichzelf alleen de boekingen opleveren die het eenduidig onderbouwt.

| Gebeurtenis | Wat ik vóór bevestiging kan controleren |
|---|---|
| Koop of verkoop | De koop of verkoop telt mee op de handelsdatum (**Transactiedatum** in Beleggingen). Ik zie ook richting, aantal, notering indien vermeld en koers per stuk met handelsvaluta. Een euroafrekening bij een dollartransactie blijft apart van de koers. |
| Dividend en inhouding | Bruto dividend, dividendbelasting, boekingsdatum en valuta per bedrag voor zover afzonderlijk aangetoond. Bij alleen een nettobijschrijving blijft de uitsplitsing open. |
| Kosten | Alleen rechtstreeks aan het aandeel toe te wijzen kosten. Een bedrag dat ook bij de uitvoering staat telt eenmaal. |

Een uitvoering en haar geldafrekening vormen samen één transactie. Een geldbedrag
alleen bewijst geen aantal stukken. Als enkel de geldkant herkenbaar is, zie ik welke
aanvulling nodig is. Ontbrekende kosten of een onduidelijke inhouding maken een bewezen
aantal stukken niet onzeker. Een bestand van een betaalrekening, een positieoverzicht
of een onbekende indeling levert geen transacties op. Ik zie welk bestand ik kan kiezen.

## Welk aandeel bedoelt ING?

- Bij een bevestigd ISIN gebruikt AIMM het bestaande aandeel. De gekozen notering in
  Mijn aandelen blijft staan. De beurs indien vermeld en de valuta van de transactie blijven afzonderlijk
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
  horen. Zolang ik twijfel, kan ik ze openlaten. Bij een open stukmutatie zonder keuze
  blijven voor iedere kandidaat de stand op die rekening en het totaal onzeker, ook
  na gedeeltelijke import. Bevestigde aantallen en bewezen posities elders blijven
  apart zichtbaar. Het positiefilter volgt stap 2.
- De rekeningmelding noemt de bekende kandidaten en meldt een onvoltooide zoekactie.
  Zonder kandidaten blijft de melding op de rekening staan. AIMM voegt kandidaten
  niet vanzelf toe. Ook als ik er later een toevoeg, zie ik de onzekerheid zolang de
  regel openstaat.
- Bij nieuwe regels met dezelfde omschrijving op die ING-rekening zie ik mijn eerdere
  keuze als voorstel. Ik kan die bevestigen of wijzigen.
  Tegenstrijdige gegevens of meerdere eerdere keuzes vragen een nieuwe controle.
  Een keuze voor nieuwe regels wijzigt geen eerdere boekingen.

## Controleren en bevestigen

De [controle](../.archive/mijn-aandelen-degiro-csv/spec.md#controleren) en
[bevestiging](../.archive/mijn-aandelen-degiro-csv/spec.md#bevestigen) van stap 3 gelden ook
hier. Ik zie **Nieuw**, **Al verwerkt**, **Te controleren** en **Buiten de selectie**,
de stand van deze rekening op de gekozen einddatum en de huidige gezamenlijke stand
vóór en na import. Latere boekingen tellen alleen mee in de huidige stand.

Herken overlap binnen dezelfde rekening, ook met handmatige invoer, gecorrigeerde
boekingen en gelijke deeluitvoeringen. Binnen de bevestigde rekening herken ik een
regel aan **Nummer** bij Beleggingen of **Transactienummer** bij Geld en de overeenkomende
gemeenschappelijke bronvelden. Ook in een deelbestand blijft de bevestigde aandeelkeuze
bij die regel. Herimport van dezelfde verzameling regels verandert niets en vraagt
geen nieuwe aandeelkeuze, ook bij een andere regelvolgorde.
Is een regel zonder onderscheidend nummer uit een deelbestand aantoonbaar al verwerkt
maar past ze bij eerdere boekingen van verschillende aandelen, dan blijft alleen de koppeling onder
**Te controleren**. De aantallen blijven bevestigd en er komt geen boeking bij.

Bij een open stukmutatie voor een bekend aandeel geldt de wachtregel van stap 3
op die rekening. Andere aandelen blijven bruikbaar. Alleen een open regel zonder
ISIN én zonder aandeelkeuze blokkeert op zichzelf geen andere boekingen van kandidaten,
ongeacht regelvolgorde of datum. De betrokken standen blijven onzeker.
Een open regel levert geen beschikbare stukken.
Een verkoop waarvoor op de verkoopdatum bevestigde stukken ontbreken blijft open.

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
positieregels.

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

De [ING-bronproef](../../../docs/onderzoek/ing-csv-bronproef.md) vergelijkt zes exports
zonder ISIN met drie historische portefeuilleoverzichten. Bij alle aankopen, verkopen,
deponeringen en uitgaande overboekingen in de zes kopieën zijn **Datum**,
**Transactiedatum** en **Boekdatum** gelijk. Ook bij herhaling op **Transactiedatum**
vanaf eind 2024 zijn de verschillen per ISIN eind 2025 en eind 2026 nul, inclusief
de overlap. De meegetelde deponeringen en overboekingen bewijzen de mutatie op de
ING-rekening, maar geen tegenrekening. De historische standen dienen alleen als
controle. Laat de belegger de aandelenklasse bevestigen,
ook bij tussentijdse posities die op geen enkel overzicht staan.

- **Effecten koop** en **Effecten verkoop** leveren getekende aantallen.
  **Deponering effecten** en **Overboeking effecten buiten ING** vragen controle
  tegen een overboeking uit stap 2. Verzin geen tegenrekening of handel.
- **Toekennen uitkering** en **Uitkeren** leveren geen aandelen. De afzonderlijke
  open uitkering eind 2026 mag de aandelenstand niet verdubbelen. Laat onbewezen
  bedragen of de aard van een uitkering ter controle staan.
- Beide soorten nummers zijn elk uniek binnen elk bijbehorend bestand. Bij overlap
  komen alle gemeenschappelijke velden overeen. Houd rekening met de lege extra belastingvelden die in de overlappende export
  ontbreken. Eén inhouding die in beide belastingparen en bij Geld terugkomt telt
  eenmaal. Behoud de oorspronkelijke koers en de afzonderlijke euroafrekening.
  Vul geen bedrag in op basis van de wisselkoers alleen.

## Afbakening en eigenaarschap

Normalisatie herkent de bewezen ING-indeling en bewaart de betekenis van bronvelden.
De applicatie levert kandidaten via de bestaande noteringscontrole en coördineert
de keuzes. Analyse bepaalt of een eerdere keuze past, welke regels bij elkaar horen
en welke posities een keuze of open mutatie raakt.
Analyse hergebruikt de rekeningcontrole en de regels voor ISIN-wissels, overlap en
posities van stappen 3 en 2. Opslag bewaart bronverwijzingen, bevestigde koppelingen
met rekeningen, aandeelkeuzes per rekening, kandidaten per open regel en boekingen. Rapportage
toont het voorstel en de uitkomsten. Werk bij de bouw
[Mijn aandelen](../../../docs/ontwerp/design.md#mijn-aandelen) bij.

Persoonlijke exports blijven buiten de gedeelde broncache, Git, logboeken en Duiding.
Geen ING-login, synchronisatie, betaalrekeningbeheer, rendementsberekening of wijziging
van de aandelenanalyse.

## Acceptatietest eigenaar

De monitor controleert de echte invoer in een geïsoleerde omgeving buiten de werkmap
van de bouwer. Review en acceptatie delen het bewijs voor dezelfde versie en invoer.
Vermeld alleen versie, route en uitkomsten. Gebruik fictieve invoer voor aanvullende
gedragsproeven, niet als vervanging voor de bronproef.

1. Neem de beginstand en de zes bestanden uit de ING-bronproef. Controleer de
   aandelenkeuzes en koppel de bevestigde overboekingen uit stap 2. Laat onbewezen
   koppelingen herkenbaar open. Vergelijk op beide jaareinden vóór en na bevestiging
   de aandelenstanden per ISIN met ING. Bevestigde standen moeten overeenkomen.
   Bij een open deponering of overboeking zie ik welke stand onzeker is en waarom.
   Is het aandeel bekend, dan wacht latere handel in dat aandeel op die rekening.
   Andere aandelen blijven bruikbaar. Annuleer eerst en controleer dat eerdere
   keuzes intact zijn en nieuwe keuzes niet bewaard. Herleid handel, kosten, uitkering
   en inhouding tot hun bronregels en valuta. Controleer dat uitkeringsrechten geen
   aandelen toevoegen. Doe de [rekeningproef](../.archive/mijn-aandelen-degiro-csv/spec.md#rekeningproef).
   Bied de bestanden in omgekeerde volgorde en met overlap aan. Elke bevestigde
   uitvoering en elk bevestigd bedrag telt precies eenmaal. Open regels boeken niets bij.
2. Gebruik de bevestigde CSV-indeling met twee fictieve gelijke koopregels van elk
   één stuk *Alphabet* zonder ISIN, klasse of onderscheidend nummer.
   - Volg alleen GOOGL, zonder bezit. Wijs de tweede regel aan A toe en laat de
     eerste open. Na gedeeltelijke import zie ik één bevestigd stuk A en de melding
     over beide kandidaten. GOOG is niet toegevoegd. Voeg GOOG zelf toe. Beide
     standen zijn onzeker. Geen van beide valt onder **Niet in portefeuille** of
     **Eerder in portefeuille**. Herhaal apart vanaf nul met ook een latere eenduidige
     koop van één A. Twee stukken A zijn bevestigd, de ING-stand blijft onzeker.
   - Wijs in de oorspronkelijke proef de eerste regel aan C toe. Na omgekeerde
     herimport staat elke klasse op één. Bied één van de regels als deelbestand aan.
     Alleen de koppeling blijft ter controle, beide standen blijven bevestigd op één.
   - Herhaal die koppeling aan C en A apart met twee verschillende ING-nummers in
     **Nummer**. Bij omgekeerde herimport en bij het aanbieden van elk nummer afzonderlijk
     zie ik per nummer de juiste klasse onder **Al verwerkt**. Beide standen blijven
     één, zonder open punt.
   - Herzie de koop van A naar C. Vooraf zie ik A op nul en C op twee. Na bevestiging
     en herimport blijven die aantallen staan, met herkomst en zonder nieuwe keuze.
     Herhaal apart met een koop met kosten en een latere verkoop van dat stuk op A.
     Verplaats beide naar C. Ook na herimport staan koop, kosten en verkoop elk
     eenmaal bij C met ING-herkomst en geen ervan bij A.
3. Begin met 100 Shell bij DEGIRO en de handmatige koop van 50 bij ING uit stap 2.
   Koppel de overeenkomstige ING-regel. Ik zie bij ING 50 van 150. Importeer daarna
   de verkoop van 50 bij ING. Bij DEGIRO blijven er 100, ook na herimport. Shell
   blijft zichtbaar bij **In portefeuille** en ontbreekt bij **Eerder in portefeuille**.
