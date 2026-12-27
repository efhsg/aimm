# Ontwerp — cijfers eerst

Hoort bij de [spec](spec.md). Het ontwerp is op 27 december 2026 met Erwin op het canvas
gemaakt, met de cijfers van Shell over 2021–2025 zoals ze die dag op het scherm stonden.
De [schets](../../../../docs/ontwerp/verdienkracht-cijfers-eerst/shell-5jaar.html) toont het
eerste scherm bij 1280 px breed. Ze is naslag voor vorm en maten. Voor tekst en
de aanduiding van dalingen, verliezen, grenzen en schattingen geldt de [spec](spec.md#weergave).

| Onderdeel | In de schets |
|---|---|
| Kop met de knoppen rechts | Bovenaan |
| Rij met periode en herkomst | Onder de tabbladen |
| Zes tegels in twee rijen van drie | Midden |
| Regel voor het kwaliteitsoordeel | Onder de tegels |
| Begin van de eerste kaart | Onderaan, afgekapt na twee staven |

## Vaste keuzes

- **Het eerste scherm toont cijfers over het bedrijf.** Erwin stelde op 27 december 2026
  vast dat de bovenkant geen enkel cijfer liet zien. Kop en bediening krijgen daarom
  zo min mogelijk hoogte.
- **Herkomst is één regel, een gebeurtenis een kaart.** Wanneer de cijfers zijn
  opgehaald, is controle-informatie. Ophalen, een gewijzigde uitkomst en een fout
  veranderen wat de belegger mag concluderen en houden hun kaart of melding.
- **De periodekeuze staat bij wat zij bestuurt.** Zij deelt de rij met de herkomst,
  direct boven de tegels.
- **Zes tegels, vier onderwerpen.** Marge en rendement tonen de verdienkracht, de twee
  kastegels de kas, *Winst per aandeel* de kapitaalallocatie en *Resultaat tegenover
  rente* de weerbaarheid. Een tegel voor groei en herinvestering komt er niet bij: de
  eerste kaart onder de tegels beantwoordt die vraag.
- **Een nieuwe tegel vat een bestaande kaart samen.** Getal, zin en herkomst zijn die
  van de kaart, in dezelfde woorden. De tegel rekent niets uit.
- **Staven lopen vanuit één nullijn.** Een stijging loopt omhoog en is dicht. Een daling
  of verlies ligt gearceerd onder de nullijn. Bij verlies geeft de vaste korte staaf
  alleen de richting aan. De kaart geeft voor dat jaar geen verhouding tot de rente.
  Een lichtere staaf met gestreepte rand geeft een grens aan.
- **Het verloop staat naast het getal als de tegel breed genoeg is.** Zes tegels vragen
  zo evenveel hoogte als vier tegels eerder. De link staat dan naast de naam en de
  periode onder het getal. Een smalle tegel houdt de regels onder elkaar.
- **Eerst de cijfers, dan het gesprek.** De regel voor het kwaliteitsoordeel staat onder
  de tegels en toont geen uitkomst van een specialist.

## Wat verandert in het ontwerp van AIMM

De bouwer werkt [design.md](../../../../docs/ontwerp/design.md) in dezelfde stap bij.

| Deel | Nu | Wordt |
|---|---|---|
| [Kop en tabbladen](../../../../docs/ontwerp/design.md#kop-en-tabbladen) | Kruimelpad, naam, notering en daaronder de knoppen | De knoppen staan rechts naast naam en notering; bij te weinig breedte eronder |
| Kop en tabbladen, periodekeuze | Onder de tabbladen of in haar kaart | Op Verdienkracht in één rij met de herkomst en **Opnieuw ophalen** |
| [Opbouw van een tegel](../../../../docs/ontwerp/design.md#opbouw-van-een-tegel) | Zes regels onder elkaar | Bij een brede tegel staat het verloop naast het getal, de periode onder het getal en de link naast de naam |
| Opbouw van een tegel, beeld | Een minigrafiek met een lijn of punten | Ook twee staven vanuit één nullijn, en een staaf per jaar |
| [Onderdelen](../../../../docs/ontwerp/design.md#3-onderdelen), kaart | Het kwaliteitsoordeel is een kaart met uitleg | Eén regel met twee knoppen |

## Niet getekend

- Tien jaar, telefoon en donker.
- De tegels naast een open gesprek.
- De ophaalkaart tijdens en na het ophalen. Die houdt haar huidige vorm.
- Een aandeel met een open rente, een grens of een open aantal aandelen. De spec
  beschrijft die gevallen.
- Een bank of verzekeraar.

Het [canvas](https://claude.ai/artifact/F9X27jqFDiX55WJdkGjTw9) met de schermen "Nu",
"Stap 1" en "Stap 2" is alleen voor Erwin zichtbaar. De schets is de versie voor de bouwer.
