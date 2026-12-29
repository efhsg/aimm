# Schrijf een spec

**Doel.** Een Loop bouwt wat de spec belooft, een review toetst het daaraan en Erwin beproeft de uitkomst.
De spec slaagt als die drie er zonder navraag hetzelfde uit lezen, en de belegger kwaliteit of prijs daarna
beter of met meer vertrouwen beoordeelt. Zoek de beste gegevens, normalisatie en analyse die de bronnen
toelaten. Goed genoeg voor dat oordeel is genoeg.

**Wanneer.** Een nieuwe stap voor de belegger. Of herstel dat een afspraak tussen modules wijzigt of meer dan
één soort beslissing raakt. Is er alleen iets stuk bij één eigenaar, gebruik dan
[schrijf-bugfixrapport](schrijf-bugfixrapport.md).

**Eerst lezen.** [CLAUDE.md](../../CLAUDE.md) beschrijft onder Werkwijze de koppen en de proef van een
conceptspecificatie. Lees daarna de code en de opgeslagen uitkomsten of de gedeelde broncache tot je de
oorzaak kent en weet waarop de werking van nu leunt. Reken elk voorbeeld door op echte publicaties en noteer
het zoals het scherm het toont: met naam, status, afronding en dag. Een nieuwe regel of maat vraagt eigen
bewijs, want de uitkomst van nu bewijst alleen de regel van nu. Wat je vond, gaat mee als bronproef.

**Wat de spec beantwoordt.**

1. *Wat kan de belegger straks dat nu niet kan?* Of wat blijft gelijk. Toon het met bedragen van de
   startversie.
2. *Welke beslissing hoort bij welke module?* Herstel de oorzaak bij haar eigenaar, generiek en zonder regel
   per onderneming. Ook de status, de reden en de conclusie in woorden bij een cijfer zijn beslissingen: zeg
   welke module ze levert. Rapportage toont ze alleen. Vonden eerdere stappen steeds nieuwe gevallen van
   dezelfde soort, dan ontbreekt een afspraak tussen modules. Beschrijf die afspraak, niet de gevallen.
3. *Waaraan zie ik dat het af is?* Kies een proef die kan mislukken en de hele soort dekt. Een lijst of een
   telling mist de volgende variant, want de review toetst het beginsel. Bedenk bij elke belofte de bouw die
   voor de hand ligt en toch fout is, zoals een vermelding die de keuze herhaalt in plaats van wat de dienst
   bevestigde, of een letterlijk overgenomen schets. Slaagt de proef dan ook, dan toetst zij de belofte
   niet. De Loop beproeft in een eigen testomgeving op de gedeelde broncache, zonder Erwins aanmelding en met
   andere aandelen en koersen dan zijn lijst van vandaag. Zeg per proefstap wat zij mag nabootsen, in een
   kopie die de testgegevens ongemoeid laat, en wat alleen Erwin na de livegang kan zien. Een grens in tijd
   meet de proef naast de startversie op dezelfde machine.
4. *Wat botst?* Leg drie dingen naast elkaar. De werking van nu: een regel van een ander scherm, twee
   opvragen die altijd samen liepen, een bestaande controle of een pagina die het onderdeel deelt. De
   beloften onderling, zoals "er verandert niets" tegenover "één eigenaar beslist". En elke proefstap en
   schets tegenover de beloften: een bouw die de beloften volgt, slaagt voor elke proefstap. Zeg welke
   voorgaat. Een zichtbare wijziging of een afwijking van de architectuur beslist Erwin vóór de start.
5. *Waar gaat het het eerst mis, en wat valt erbuiten?* Naast de gevallen uit CLAUDE.md ging het hier het
   vaakst mis tijdens laden of bijwerken, bij twee keuzes tegelijk en bij gegevens van vóór deze stap. Kies
   alleen wat de wijziging raakt. Noem waar het uitgestelde werk heen gaat.

**Houd de Loop licht.** Beschrijf de uitkomst en de reden; de bouwer kiest de bewerking. Vraag geen nieuwe
regel, test of controle waar een helder doel volstaat. Eén zichtbaar resultaat per spec. Review en acceptatie
toetsen de bouw letterlijk aan elke belofte, ook op een bedacht geval. Beloof een zijpad daarom alleen als
het daar een verkeerd bedrag, onterechte zekerheid of gegevensverlies voorkomt, of gewoon gebruik blokkeert.
Zeg bij "geen", "elke" en "altijd" waar de zin geldt.

**Laat toetsen.** Start de specreview met één vraag over de belofte waar je het minst zeker van bent
([start-loop](start-loop.md)). Zij vindt in minuten wat een bouw rondes kost. Zij sluit een bevinding
meestal met een nieuwe zin die alleen tegen de code is gelezen. Beproef daarom vóór de bouwstart elke
toegevoegde zin en proefstap op een bron of het scherm. Haalt een zin de maat voor een zijpad hierboven, dan
blijft zij. Beperk elke andere tot het geval dat de review noemde, of zet haar onder Buiten deze stap.
Na de start leest de acceptatieproef de spec zoals zij toen was.

**Klaar** als de vijf vragen met bronbewijs beantwoord zijn, de spec naar een bestaand `design.md` verwijst,
de roadmap de stap noemt met de stand uit Git en alles op `main` staat.
