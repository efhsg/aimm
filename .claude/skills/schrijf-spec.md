# Schrijf een spec

**Doel.** Een Loop bouwt wat de spec belooft, een review toetst het daaraan en Erwin beproeft de uitkomst.
De spec slaagt als die drie er zonder navraag hetzelfde uit lezen, en de belegger kwaliteit, prijs of eigen
bezit daarna beter of met meer vertrouwen beoordeelt. Zoek de beste gegevens, normalisatie en analyse die de bronnen
toelaten. Goed genoeg voor dat oordeel is genoeg. De review toetst de bouw aan elke zin en de acceptatie volgt
de proef: beloof wat het oordeel nodig heeft.

**Wanneer.** Een nieuwe stap voor de belegger. Of herstel dat een afspraak tussen modules wijzigt of meer dan
één soort beslissing raakt. Is er alleen iets stuk bij één eigenaar, gebruik dan
[schrijf-bugfixrapport](schrijf-bugfixrapport.md).

**Vorm.** `.ai/features/<naam>/spec.md`, met in elk geval `## Resultaat` en `## Acceptatietest eigenaar`.

**Eerst lezen.** Lees de code en de opgeslagen uitkomsten of de gedeelde broncache tot je de oorzaak kent en
weet waarop de werking van nu leunt. Reken elk voorbeeld door op echte publicaties. Wat je vond, gaat mee als
bronproef. Geef mee wat je al hebt uitgezocht, zoals een inventaris: bouwer en review hoeven het dan niet
opnieuw te vinden.

**Wat de spec beantwoordt.**

1. *Wat kan de belegger straks dat nu niet kan?* Beschrijf onder `## Resultaat` wat de belegger straks kan
   (of wat gelijk blijft) en waarop dat berust, met bedragen van de startversie. De bouwer beslist welke
   bewerking de software daarvoor nodig heeft.
2. *Welke beslissing hoort bij welke module?* Herstel de oorzaak bij haar eigenaar, generiek en zonder regel
   per onderneming. Vonden eerdere stappen steeds nieuwe gevallen van dezelfde soort, dan ontbreekt een
   afspraak tussen modules. Beschrijf die afspraak, niet de gevallen.
3. *Waaraan zie ik dat het af is?* Geef onder `## Acceptatietest eigenaar` de kleinste controleerbare proef
   die mislukt bij de bouw die voor de hand ligt en toch fout is, te bewijzen met de leveringen in de gedeelde
   broncache (buiten Erwins app en zonder zijn aanmelding). Laat zien wat de belegger straks anders ziet dan
   nu, of dat alles gelijk blijft. Neem ook het geval op waarin het gewijzigde onderdeel het eerst misgaat
   (zoals een onderneming met een andere opbouw, een ontbrekend bedrag of een mislukte lezing, de langste
   periode of de smalste schermbreedte — kies alleen wat de wijziging raakt). Vraagt een stap nieuwe
   brongegevens, noem dan welk bewijs volstaat. De hele soort staat als beginsel in het resultaat, niet als
   lijst of telling; daar toetst de review haar aan.
4. *Welke eisen kunnen botsen?* Onderling, met een proefstap of met wat nu al werkt. Zoals "er verandert
   niets" tegenover "één eigenaar beslist". Zeg welke voorgaat. Een zichtbare wijziging of een afwijking
   van de architectuur beslist Erwin vóór de start.
5. *Waar gaat het het eerst mis, en wat valt erbuiten?* Noem waar het uitgestelde werk heen gaat.

**Laat toetsen.** Start de specreview ([start-loop](start-loop.md)). Zij vindt in minuten wat een bouw rondes
kost. Zij wijzigt de spec ook: wat zij toevoegt, belooft de spec daarna. Wijzigt de spec na de start van de
bouw, dan weegt de acceptatieproef ook wat het origineel beloofde.

**Klaar** als de spec zoals zij de bouw ingaat de vijf vragen met bronbewijs beantwoordt, naar `design.md`
verwijst waar dat bestaat, de roadmap de stap noemt met de stand uit Git en alles op `main` staat.
