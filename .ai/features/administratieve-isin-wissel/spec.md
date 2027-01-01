# Een administratieve ISIN-wissel herkennen

## Resultaat

Als mijn aandeel alleen een nieuwe naam en ISIN krijgt, herken ik in **Mijn aandelen**
één doorlopende belegging. Bij **CSV importeren** herkent AIMM de administratieve
omzetting automatisch zodra het openbare beursbericht én mijn rekeninggegevens
dezelfde één-op-één-wissel bewijzen. Ik hoef geen tegenrekening, verkoop of
heraankoop te verzinnen. Dit vervangt voor deze bewezen wissels de eerdere afspraak
dat elke mogelijke ISIN-wissel open blijft.

In het [compacte importoverzicht](../.archive/csv-import-per-aandeel/spec.md)
zie ik de wissel met datum, oude en nieuwe ISIN en een link naar het beursbericht.
Beide bronregels kan ik op verzoek terugvinden. Het voorstel verwerkt ze samen
zonder handelsbedrag. Pas bij de gewone importbevestiging wordt iets bewaard.
Een bestaande aankoop houdt datum, prijs, valuta en herkomst. Een onbekende
aankoopprijs en de werkelijke aankoopdatum vóór een beginpositie blijven onbekend.
De wissel onderbreekt de bezitsperiode niet. Een echte latere verkoop doet dat
wel als de stand nul wordt. Dezelfde gegevens nogmaals aanbieden telt niets dubbel.

Bij de [eindcontrole](../.archive/portefeuille-eindstanden-controleren/spec.md)
vergelijk ik vóór de wissel met het oude en vanaf de ingangsdag met het nieuwe
ISIN. Dat werkt ook na opslag wanneer ik alleen de controles opnieuw aanbied.
Een controlebestand levert bewijs voor de herkenning en boekt zelf niets.
De uitkomst geldt voor de betrokken rekening. Een stand bij een andere broker
bewijst geen overboeking. Kies voor een nieuwe registratie de geldige notering
van de opvolger via de gewone keuze. Een vervallen notering mag de import van
de bewezen voorgeschiedenis niet verhinderen. Laat bestaande analyses,
beslissingen en lijsten intact. Geen automatische samenvoeging van twee bestaande
registraties met conflicterende historie.

## Bewijs en grenzen

Gebruik één regel voor beide brokers. De openbare bron moet het oude en nieuwe
ISIN van **het aandeel**, de ingangsdag en de administratieve aard aantonen.
Gebruik controleerbare openbare gegevens met bronverwijzing, los van de beslisregel.
Het onderstaande beursbericht moet beschikbaar zijn bij import. Een uitbreidbare
verzameling geverifieerde beursberichten volstaat. Geen bedrijfsnamen, tickers
of specifieke ISIN’s als uitzonderingen in de verwerking.

Op dezelfde rekening sluiten de tegengestelde aantallen zonder handelsorder op
de ingangsdag eenduidig op elkaar aan. Controleer het bezit ervoor en erna aan de
hand van de portefeuilleoverzichten en tussenliggende boekingen. Bij ING kunnen
de twee transactienamen verschillen en ontbreekt het ISIN in de mutaties. De
overzichten koppelen de namen aan de oude en nieuwe aandelenregel. Gebruik dit
bewijs voor de bijbehorende regels van deze wissel. Herken de wissel ook als de
bestanden in een andere volgorde worden gekozen. Andere onzekere aandelenkeuzes
blijven voor de belegger. Behoud de gewone controle bij tegenstrijdige keuzes.

Zonder afdoende bewijs blijven de betreffende mutaties ter beoordeling en de
afhankelijke standen onzeker. Dezelfde dag, gelijke aantallen of een gelijkende
naam alleen volstaan niet. Geen fusies, splitsingen, ruil met bijbetaling of
echte verplaatsingen tussen rekeningen als administratieve wissel verwerken.
Behoud de modulegrenzen van CLAUDE.md. Analyse beslist op de genormaliseerde
gegevens, Opslag bewaart de bevestigde herkomst en Rapportage toont de uitkomst.
Werk [het ontwerp](../../../docs/ontwerp/design.md) bij.

## Bronproef

Op `0949335d` meldt [Analyse](../../../backend/aimm/analyse/bronimport.py)
een mogelijke wissel en zoekt naar een eigen splitsing of overboeking. Dat
verklaart de volgende administratieve wijziging niet.

- [Eurex, 7 mei 2025, GLDF](https://www.eurex.com/resource/blob/4431906/0a6118f9ea66747008aa72a8036e52f5/data/Info_001_GLDF_en.pdf)
  meldt een naams- en ISIN-wijziging op 9 mei 2025. De onderliggende aandelen
  veranderen van CA0679011084 naar CA06849F1080. DE000A3CQWS0 is het derivaat.
  [Barrick](https://www.barrick.com/English/news/news-details/2025/barrick-announces-name-change-to-barrick-mining-corporation-and-election-of-directors/default.aspx)
  bevestigt de nieuwe naam en de overgang van GOLD naar B op de NYSE.
- De [ING-indeling](../../../docs/onderzoek/ing-csv-bronproef.md) is gecontroleerd
  met een aanvullend historisch overzicht van 31 mei 2025 op dezelfde rekening.
  Eind 2024 staat de oude ISIN bij de naam met toevoeging “Corporation -USD-”.
  Op de ingangsdag staan een afboeking onder die naam en een even grote deponering
  onder “Barrick Mining”, zonder corresponderende geldmutaties. Eind mei staat
  precies dat aantal onder het nieuwe ISIN. De gelijknamige regel zonder ISIN
  en type sluit aan op een toegekend uitkeringsrecht. Een regel van het type
  “Dividenden en coupons” is evenmin een aandelenpositie. De echte verkoop in
  augustus sluit de positie. De standen per ISIN sluiten exact aan eind mei en
  eind 2025 en 2026. De monitor beproeft de privébestanden buiten de bouwomgeving.
  Geen persoonlijke gegevens in Git, logboeken, broncache of Duiding.

## Acceptatietest eigenaar

Gebruik het echte beursbericht en fictieve aantallen in de bewezen CSV-indelingen.

1. ING, begin eind 2024 met tien oude aandelen. Op 9 mei 2025 tien eraf en tien
   erbij onder de nieuwe naam. Controle eind mei met tien nieuwe aandelen en een
   gelijknamig recht. Verkoop tien in augustus. Controle eind 2025 zonder deze
   positie. Ik herken de wissel zonder handmatig de twee kanten te boeken.
   Beide controles sluiten voor dit aandeel aan. Na bevestiging loopt het bezit
   van de beginstand tot de verkoop. Herhaal de controles en de import. Dezelfde
   uitkomst, geen nieuwe boekingen.
2. Controleer met een bekende eerdere koop dat datum, prijs en valuta behouden
   blijven. Beproef ook het weglaten van de deponering of een afwijkend aantal.
   De wissel blijft dan open en de controle meldt geen onterechte aansluiting.
