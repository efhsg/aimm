# Schrijf een spec

**Doel.** Een Loop bouwt wat de spec belooft, een review toetst het daaraan en Erwin beproeft de uitkomst.
De spec slaagt als die drie er zonder navraag hetzelfde uit lezen, en de belegger kwaliteit of prijs daarna
beter of met meer vertrouwen beoordeelt. Zoek de beste gegevens, normalisatie en analyse die de bronnen
toelaten. Goed genoeg voor dat oordeel is genoeg: review en acceptatie toetsen de bouw letterlijk aan elke
zin, ook op een bedacht geval, dus beloof wat het oordeel nodig heeft.

**Wanneer.** Een nieuwe stap voor de belegger. Of herstel dat een afspraak tussen modules wijzigt of meer dan
één soort beslissing raakt. Is er alleen iets stuk bij één eigenaar, gebruik dan
[schrijf-bugfixrapport](schrijf-bugfixrapport.md).

**Eerst lezen.** [CLAUDE.md](../../CLAUDE.md) beschrijft onder Werkwijze de koppen en de proef van een
conceptspecificatie. Lees daarna de code en de opgeslagen uitkomsten of de gedeelde broncache tot je de
oorzaak kent en weet waarop de werking van nu leunt. Reken elk voorbeeld door op echte publicaties. Wat je
vond, gaat mee als bronproef.

**Wat de spec beantwoordt.**

1. *Wat kan de belegger straks dat nu niet kan?* Of wat blijft gelijk. Toon het met bedragen van de
   startversie.
2. *Welke beslissing hoort bij welke module?* Herstel de oorzaak bij haar eigenaar, generiek en zonder regel
   per onderneming. Vonden eerdere stappen steeds nieuwe gevallen van dezelfde soort, dan ontbreekt een
   afspraak tussen modules. Beschrijf die afspraak, niet de gevallen.
3. *Waaraan zie ik dat het af is?* Kies een proef die de hele soort dekt en mislukt bij de bouw die voor de
   hand ligt en toch fout is. Een lijst of een telling mist de volgende variant, want de review toetst het
   beginsel. De Loop beproeft op de gedeelde broncache, zonder Erwins aanmelding en zonder zijn lijst.
4. *Welke eisen kunnen botsen?* Onderling, met een proefstap of met wat nu al werkt. Zoals "er verandert
   niets" tegenover "één eigenaar beslist". Zeg welke voorgaat. Een zichtbare wijziging of een afwijking
   van de architectuur beslist Erwin vóór de start.
5. *Waar gaat het het eerst mis, en wat valt erbuiten?* Noem waar het uitgestelde werk heen gaat.

**Houd de Loop licht.** Beschrijf de uitkomst en de reden; de bouwer kiest de bewerking. Vraag geen nieuwe
regel, test of controle waar een helder doel volstaat. Eén zichtbaar resultaat per spec.

**Laat toetsen.** Start de specreview met één vraag over de belofte waar je het minst zeker van bent
([start-loop](start-loop.md)). Zij vindt in minuten wat een bouwlus rondes kost. Zij wijzigt de spec ook:
wat zij toevoegt, belooft de spec daarna, en de spec blijft de jouwe. Na de start leest de acceptatieproef
de spec zoals zij toen was.

**Klaar** als de spec zoals zij de bouw ingaat de vijf vragen met bronbewijs beantwoordt, naar een bestaand
`design.md` verwijst, de roadmap de stap noemt met de stand uit Git en alles op `main` staat.
