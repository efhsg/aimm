# Nauwkeurigheid van afschrijvingen en leaselasten uit de bron

## Symptoom

Bij de aansluiting op een mutatiestaat kan AIMM een tegenspraak wegmiddelen.
Op 074ceef accepteert de vergelijking in
[afschrijvingen](../../../backend/aimm/normalisatie/ondernemingen/afschrijvingen.py)
1.240.000 tegenover 1.000.000 bij een stap van één in de staat, ook als het
rechtstreekse feit tot op de eenheid is gerapporteerd. De eindnullen geven
het feit onterecht een half miljoen speling. Dit is een tegenproef. Een
verkeerd beleggersoordeel bij een echte publicatie is nog niet aangetoond.

## Oorzaak

De ESEF-lezer levert de gerapporteerde nauwkeurigheid. De kasopgave kent de
marges per feit. Bij selectie voor de vergelijkbare afschrijvingen verdwijnt
die informatie. De vergelijking schat de nauwkeurigheid van het andere
bedrag uit deelbaarheid door machten van tien. Dat raakt zowel afschrijvingen
als de jaarlast op gebruiksrechten, ook bij bedragen uit toegestane tabellen.

## Gewenst gedrag

- Vergelijk met de precisie die hoort bij de werkelijk gebruikte bronposten
  van dezelfde publicatie, periode, eenheid en groep. Gebruik bij XBRL de
  opgegeven nauwkeurigheid. Hergebruik de aanwezige berekening van de marge
  waar de betekenis gelijk is. Exacte feiten krijgen geen extra ruimte.
  Ga bij tabellen uit van de bewezen schaal en weergegeven precisie.
  Onbekende precisie en eindnullen rechtvaardigen geen extra marge.
- Direct bewijs houdt voorrang. Ontbrekend bewijs mag worden aangevuld.
  Bij een materiële tegenspraak blijft alleen de afhankelijke uitkomst open
  met herkomst en reden. Een mutatiestaat volstaat dan alleen als die de
  tegenspraak aantoonbaar oplost. Voor hetzelfde boekjaar en dezelfde groep
  gaat een volledige, sluitende publicatie voor als die volgens de bestaande
  [publicatievolgorde](../../../backend/aimm/normalisatie/publicaties.py)
  aantoonbaar later is. Een eerdere publicatie of een publicatie met
  onzekere volgorde heft de tegenspraak niet op.
- Beperk het werk tot de aansluiting van deze lasten en dezelfde fout waar
  die bij aansluitingen in Normalisatie aantoonbaar terugkeert.
  Geen nieuwe tabelvormen, teksttoestemmingen of
  uitzonderingen per onderneming. Geen uitbreiding van de bronopvraag.
  Geef de voorkeur aan de kleinste oplossing die voor kwaliteit en prijs volstaat.

## Acceptatie

1. Toon met dezelfde bedragen maar verschillende bronprecisie dat de afwijking
   bij nauwkeurige rapportage wordt ontdekt en een door beide bronnen verklaarde
   afronding blijft toegestaan. Laat zien dat dezelfde regel geldt voor de
   leaselast en dat nullen, ook bij nul zelf, de marge niet bepalen.
   Toon dat bij een onverklaarde tegenspraak in de nieuwste publicatie de
   vervangingsbehoefte en het verschil met de investeringen openblijven met
   reden, ook als de mutatiestaat of een eerdere publicatie een bedrag biedt.
   De vaststaande investeringen blijven zichtbaar. Keer voor dezelfde groep
   en hetzelfde boekjaar de publicatievolgorde om en toon dat beide uitkomsten
   dan volgen uit de aantoonbaar latere, volledige en sluitende publicatie.
   Behoud het bestaande bewijs voor sluitende tabellen en tegenstrijdige posten.
   Breid alleen de kleinste relevante proef uit.
2. Vergelijk op de opgeslagen selectie en het register normalisatie en gevolgen
   voor Verdienkracht en Prijs. Verklaar iedere gewijzigde beleggersuitkomst
   vanuit de bron, inclusief eventuele grenzen. Controleer bij Shell en Ahold
   het verschil tussen investeringen en vervanging met zijn tabelvoorbehoud.
   Geen verandering op echte invoer is een geldige uitkomst van deze correctie.
3. Laat zien dat ook bestaande opgeslagen reeksen de correctie bij de gebruikelijke
   herberekening krijgen. Gebruik bij acceptatie het bewijs van dezelfde versie.
