# 07h — Prijs van Europese banken

**Status:** accepted

## Resultaat

Op **Prijs** kan de belegger bij Europese banken beter beoordelen hoeveel eigen
vermogen en jaarwinst aan gewone aandeelhouders toekomen. De bestaande drie tegels
van [07g](../.archive/07g-koers-tegenover-boekwaarde/spec.md) tonen wat dat voor de
prijs betekent. Een bewezen ondergrens voor het rendement op boekwaarde kan al bruikbaar zijn.
In **Bekijk bedragen → Herkomst** kan de belegger de gebruikte bedragen, eventuele
aftrek en de bron van elk oordeel controleren.

Nu staan bij de vier banken uit de proef zowel winst als boekwaarde alleen als
bovengrens of geheel open. Daarmee blijft hun verhouding open. Onderbouw eerst
de winst voor gewone aandeelhouders en dan waar mogelijk de boekwaarde. De
aandelenklasse volgt de bestaande regel van 07. Behoud elke onafhankelijk bewezen
uitkomst, ook bij een onzekere beurswaarde. Een preciezer bedrag vraagt dat de bron
de economische betekenis zelf aanwijst. Wat zij niet eenduidig aanwijst, blijft op
de grens van 07g. Stop zodra meer detail het oordeel over de prijs niet wezenlijk verbetert.

## Bewijs en grenzen

**Eigenaarsbesluit voor deze stap.** Expliciete tabellen en verklaringen in
ESEF-tekstblokken over winst en eigen vermogen van Europese banken
mogen meetellen, alleen als de bedragen aansluiten op de XBRL-feiten en de bron
zichtbaar blijft. De overige [architectuurregels](../../../CLAUDE.md#architectuur)
blijven gelden. Een passend rechtstreeks XBRL-bedrag gaat voor. Een tabelbedrag
blijft herkenbaar als zodanig, ook na herberekening uit opgeslagen gegevens.

- Toon bij gebruik van een toelichting het verslag, de vindplaats, de gebruikte
  regel of verklaring en de aansluiting op de cijferfeiten. Groep, periode,
  eenheid, valuta, teken en betekenis moeten kloppen. Een gelijk getal alleen
  bewijst geen betekenis. Houd rekening met gerapporteerde afronding.
  Een onleesbare tabel of tegenspraak rechtvaardigt geen preciezer bedrag.
  Beperk de controle op tegenspraak tot de gebruikte toelichting, haar taalversies
  en de relevante XBRL-feiten van hetzelfde verslag. Neem ook bekende afwijkingen
  in die feiten mee. Doorzoek geen andere tekstblokken op mogelijke tegenspraak.
- Gebruik voor de jaarwinst de teller van de gewone winst per aandeel voor het
  hele jaar en alle activiteiten. [IAS 33.10 en 70(a)](https://www.ifrs.org/content/dam/ifrs/publications/pdf-standards/english/2023/issued/part-a/ias-33-earnings-per-share.pdf?bypass=on)
  definiëren de teller en vereisen openbaarmaking en aansluiting op de winst van
  de moeder. Gebruik uit de toelichting op de winst per aandeel alleen het bedrag
  dat de onderneming daar zelf eenduidig als teller aanwijst, in de tabel of de
  bijbehorende verklaring. Dezelfde regel geldt of de teller nu gelijk is aan de
  moederwinst of daarvan afwijkt. Een teller voor één klasse met afwijkende
  winstrechten bewijst geen totaal voor alle gewone aandeelhouders.
  Controleer de aansluiting op de gepubliceerde moederwinst en op de gewone winst
  per aandeel met het gewogen gemiddelde aantal. De afgeronde winst per aandeel
  dient alleen als controle. Zij kan geen teller aanwijzen of vervangen, ook als
  meerdere bedragen bij de afronding passen. Zonder eenduidig bewijs of bij
  tegenspraak blijft de grens van 07g staan. De bestaande koers/winst blijft
  gebaseerd op verwaterde winst per aandeel.
- De boekwaarde betreft de eindstand voor gewone aandeelhouders van de moeder.
  Trek minderheden en andere instrumenten alleen af voor zover aantoonbaar
  inbegrepen en precies eenmaal. Een vergoeding over een jaar is geen balansstand.
  Blijven andere rechten onzeker, behoud de passende grens van 07g. Een grens
  op een verhouding vereist een bewezen richting en positieve noemer.
- De aandelenklasse volgt de bestaande regel van
  [07](../.archive/07-huidige-prijs/spec.md). Deze stap voegt daar geen bewijs
  uit tabellen aan toe. De opbouw van het geplaatste kapitaal bewijst niet dat
  één soort gewone aandelen uitstaat. Behoud de controles van 07 op notering,
  certificaten, aantal, splitsingen en afwijkende kwartaalcijfers. Het gewogen
  jaargemiddelde is geen actuele stand.
- Pas dezelfde economische bewijsregels toe bij verschillende talen, tabelvormen
  en jaren. Geen banknamen, vaste bedragen, rijposities of extensienamen als
  beslisregel. Laat de bouwer de eenvoudigste generieke aanpak kiezen. Meer
  tabelvormen herkennen is geen doel van deze stap. Geen nieuwe
  databron, algemene documentlezer, nieuwe tegel of nieuw waarderingsmodel.
  Gebruik de opgeslagen publicatie. Herbereken bij gewijzigde regels zonder dat
  de belegger opnieuw hoeft op te halen. Behoud Verdienkracht en de andere modellen.

## Bronproef

Op 23 december 2026 met de opgeslagen ESEF-jaarverslagen over 2025, bedragen in
miljoenen EUR behalve de winst per aandeel. De gestandaardiseerde toelichting
`DisclosureOfEarningsPerShareExplanatory` vermeldt de teller en het gewogen
gemiddelde aantal. Controle tegen `BasicEarningsLossPerShare` en de winst van de
moeder. De uitkomsten zijn referenties voor de bronproef, geen invoerregels.

| Bank | Winst moeder → gewone winst | Gemiddeld aantal in miljoenen × gerapporteerde gewone winst per aandeel | Boekwaarde en rendement op de eindstand |
|---|---|---|---|
| [ING](https://filings.xbrl.org/549300NYKK9MWM7GGW15/2025-12-31/ESEF/NL/0/ing-2025-12-31-en.json) | 6.327 → 6.327 | 2.989,7 × 2,12 | hoogstens 49.698 geeft minstens 12,7% |
| [ABN AMRO](https://filings.xbrl.org/BFXS5XCH7N0Y05NIXW11/2025-12-31/ESEF/NL/0/abn-2025-12-31-1-en.json) | 2.252 − 217 = 2.035 | 830 × 2,45 | 27.040 − 3.233 geeft hoogstens 23.807 en minstens 8,5% |
| [Nordea](https://filings.xbrl.org/529900ODI3047E2LIV03/2025-12-31/ESEF/FI/0/nordea-2025-12-31-1-sv.json) | 4.814 → 4.814 | 3.454 × 1,39 | hoogstens 32.419 geeft minstens 14,8% |
| [Santander](https://filings.xbrl.org/5493006QMFDDMYWIAM13/2025-12-31/ESEF/GB/0/5493006QMFDDMYWIAM13-2025-12-31-T01.json) | 14.101 − 622 = 13.479 | 14.890,304840 × 0,905 | 112.748 − 9.578 = hoogstens 103.170 geeft minstens 13,1% |

De bedragen sluiten aan binnen de weergegeven afronding. De teller is rechtstreeks
afgelezen. Een bewezen teller zegt op zichzelf niets over de volledige toerekening
van de boekwaarde. Alleen als ook die vaststaat, kan het rendement exact zijn.
Bij ING bleef één soort uitstaande gewone aandelen in
[07g](../.archive/07g-koers-tegenover-boekwaarde/implementation/report.md)
onbewezen. Voor ING, ABN AMRO, Nordea en Santander legt deze bronproef geen
afzonderlijke toets van de aandelenklasse vast.

- **ING**, noten 28 en 19. De regel *Basic earnings* vermeldt voor 2025 de
  teller 6.327 naast het gewogen aantal en de gewone winst per aandeel.
  De kolommen voor kapitaal en agio samen 17.147,
  overige reserves −3.080 en ingehouden winst 35.630 sluiten op 49.698.
  Bij twijfel over de volledige toerekening geldt minstens 12,7% bij bewezen winst.
- **ABN AMRO**, noten 12 en 33. De winsttabel sluit AT1-vergoedingen uit. De
  vermogenstabel identificeert AT1-kapitaal 3.233 binnen 27.040. De rekenrelatie
  onderbouwt die opname. De vergoeding van 217 is het verschil tussen de twee
  winstbedragen. Zonder bewijs voor de aftrek blijft hoogstens 27.040 en bij
  bewezen gewone winst minstens 7,5%. Er is alleen een basiswinst per aandeel.
- **Nordea**, Zweedse toelichting K2.12. De berekening vóór verwatering noemt
  het jaarresultaat voor de aandeelhouders als teller. De tabel vermeldt daarvoor
  4.814 en voor het gewogen aantal vóór verwatering 3.454. De standaardkolom
  van de moeder meldt 32.419.
- **Santander**, controleer ook de Spaanse versie. De vergoeding van 622 staat
  in de aansluiting op de gewone winst. De geconsolideerde balans telt
  minderheden van 9.578 mee. Het EODHD-aantal in de proef wijkt circa 14,8% af
  van het kwartaalcijfer. Daarmee blijft de beurswaarde open.

## Acceptatietest eigenaar

1. Open **Prijs** bij ING en ABN AMRO voor boekjaar 2025. Controleer in **Bekijk
   bedragen** de gewone winst en het rendement tegen de tabel, of de reden
   waarom een grens van 07g blijft staan. Volg de
   onderbouwing naar de toelichting en de XBRL-feiten. Bij ABN AMRO mag AT1
   nooit tweemaal afgaan. Controleer dat een onzekere notering alleen de
   afhankelijke prijsvergelijkingen beperkt.
2. Controleer Nordea en Santander. Een bewezen positieve gewone winst naast een bovengrens
   voor positieve boekwaarde levert een ondergrens voor het rendement op.
   Bij een onzekere klasse of stand staat de reden bij de beurswaarde.
3. Vergelijk in de Loop per bank de uitkomsten met 07g op dezelfde invoer.
   Het volstaat als de generieke regel bij minstens twee banken het rendement
   op boekwaarde voor het eerst vaststelt of aantoonbaar begrenst. Toon per bank
   ook wat er verandert aan koers/boekwaarde of waarom die openblijft.
   Koers/boekwaarde en rendement op de koers vereisen een betrouwbare beurswaarde,
   dus ook een bewezen aandelenklasse en een betrouwbaar aantal aandelen.
   Een niet eenduidig te lezen publicatie mag met
   concrete reden openblijven. Toets dezelfde tellerregel bij gelijke en
   afwijkende moederwinst, ook met een andere periode en tabelvorm.
   Laat zien dat een strijdig bedrag binnen het afgesproken zoekgebied
   de precisering verhindert, ook als de afgeronde winst per aandeel past.
   Behoud eerder betrouwbare cijfers, ook
   buiten de proef.
