# Mijn aandelen toont seconden lang “Laden…”

## Symptoom en bronproef

Live app op 28 december 2026, rond 22:40, met twaalf aandelen. Bij elke opening van Mijn
aandelen staan de namen er meteen, maar rendement, koers / winst en beslissing verschijnen
pas na seconden. Tot dan lees ik in elk vlak “Laden…”.

**Gemeten in de browser**, tien keer na elkaar, zonder andere handeling:

- `GET /api/v1/aandelen` antwoordt in 0,15 tot 0,28 seconde.
- `GET /api/v1/aandelen/standen` antwoordt in 2,8 tot 8,0 seconde. De machine draaide intussen
  ook andere lussen; dat verklaart de uitschieters, niet de ondergrens.

**Gemeten in de API-container**, alleen lezend, met de functies van `backend/aimm/app.py` op
`main` (commit `1d00a47`). `_stand` voor alle twaalf aandelen kost 2,2 seconde, twee keer
achter elkaar gemeten: 2179 en 2238 ms. Per onderdeel, opgeteld over de twaalf:

| Onderdeel van `_stand` | Tijd | Wat het leest | Sinds |
|---|---|---|---|
| `_opgeslagen_verdienkracht` | 902 ms | de volledige uitkomst van Verdienkracht, samen 8,6 MB | eerder |
| `_aan_de_beurt` op alle prijsbestanden | 612 ms | ontleedt de hele koersreeks, samen 17,9 MB | AIMM #271 |
| `_opgeslagen_prijs` | 527 ms | de volledige uitkomst van Prijs, samen 4,4 MB | AIMM #273 |
| `Prijzen.bronnen` | 137 ms | haalt die 17,9 MB uit de database | AIMM #271 |
| `Prijzen.koers` | 22 ms | alleen de koers uit de uitkomst | eerder |
| `analyse.kwaliteit` en `analyse.prijsindicator` | 5 ms | rekenen op wat al gelezen is | |

De server leest dus megabytes per aandeel om er een handvol velden uit te halen: één
rendement met zijn boekjaren, één koers / winst, en het antwoord op de vraag of de koers aan
bijwerken toe is. `Prijzen.koers` laat zien dat een gericht veld in 2 ms per aandeel te lezen
is. De twee stappen van vandaag voegden samen 1,3 seconde toe aan een lezing die al 0,9
seconde kostte.

Het scherm leest de standen bij elke opening, en opnieuw nadat een uitkomst is aangevuld.

## Gewenst gedrag

Mijn aandelen toont rendement, koers / winst en beslissing vrijwel direct na de namen. Met
twaalf aandelen antwoordt `GET /api/v1/aandelen/standen` op een rustige machine binnen een
halve seconde, en de tijd groeit niet met de lengte van de koershistorie of het aantal
boekjaren van een aandeel.

Het antwoord zelf verandert niet: voor dezelfde opgeslagen gegevens geeft de server veld voor
veld dezelfde standen als nu, ook voor een aandeel zonder koers, zonder jaarcijfers, met een
leesfout, met een beslissing en met een uitkomst die nog wordt aangevuld. De ophaalregel van
Prijs blijft dezelfde regel op dezelfde plek; alleen wat de server ervoor leest, wordt minder.

De modulegrenzen blijven: alleen Opslag leest de tabellen, Analyse beslist wat de indicatoren
zijn, en het lezen van de standen haalt niets op en rekent niets opnieuw. De bouwer kiest hoe.

## Acceptatie

1. Meet in de eigen testomgeving, met dezelfde opgeslagen gegevens vóór en na het herstel, het
   antwoord van `GET /api/v1/aandelen/standen`. Het is veld voor veld gelijk. Doe dit met
   minstens: een aandeel met alle gegevens, een bank, een aandeel zonder opgeslagen koers, een
   aandeel zonder jaarcijfers en een aandeel met een actieve beslissing.
2. Meet op dezelfde gegevens de tijd van `_stand` voor alle aandelen, vóór en na. Na het herstel
   kost het per aandeel hoogstens een vijfde van vóór, en geen onderdeel leest nog een volledig
   prijsbestand of een volledige uitkomst om er één veld uit te halen.
3. Verdubbel in een proef de koershistorie van één aandeel: de tijd van zijn stand verandert
   niet merkbaar.
4. Open Mijn aandelen op 1280 × 800 en op 375 × 812. Rendement, koers / winst en beslissing
   staan er zonder dat ik seconden “Laden…” lees. Koersen bijwerken, sorteren, het venster
   achter ⋮ en Prijs werken als voorheen.
5. Live, na de oplevering, antwoordt `GET /api/v1/aandelen/standen` met twaalf aandelen op een
   rustige machine binnen een halve seconde.
