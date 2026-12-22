# Verslag — koersverloop

## Resultaat

**Prijs** begint met de koersgrafiek: laatste slotkoers, Alles, 10, 5, 3 of 1 jaar, begin, einde en verandering zonder
dividend. Ook banken, verzekeraars en noteringen zonder jaarcijfers krijgen haar. Ontbreekt alleen de dagwisselkoers, dan
toont koers / winst de laatst berekenbare dag. De beurswaarde kan ook op verklaringen elders in het jaarverslag rusten.

| Beslissing | Waar |
|---|---|
| Begin van de notering, splitsingen en welk deel vergelijkbaar is | `normalisatie/koersreeks.py` |
| Verandering per periode en de terugval van koers / winst | `analyse/prijs.py` |
| Bewijs van één klasse in het volledige verslag | `normalisatie/lezers/jaarverslag.py` |
| Volledige koersreeks en handel per ISIN | `ophalen/eodhd.py`, `handel` in `ophalen/esef.py` |
| Scherm | `koersgrafiek.tsx`, `prijs.tsx` |

**Begin van de lijn.** De automatische bron is ESMA FIRDS, met alle aandelen en certificaten van dezelfde LEI.

1. Noemt FIRDS de beurs zelf, dan begint de lijn op haar eerste handelsdag.
2. Zo niet, dan telt of andere handelsplaatsen een eerdere ISIN op één dag door deze ISIN vervingen. Dat bewijst een
   wisseling, niet de eerste dag op deze beurs. De lijn begint daarom pas de dag erna.
3. Zonder datum en zonder aanwijzing blijft de reeks staan met een zichtbaar voorbehoud.

De vroegste datum over alle markten telt nooit: voor de certificaten in New York is dat 27 januari 2022, vóór de wisseling.

**Splitsingen.** Per splitsing moeten de geleverde koers én de verhouding met de gecorrigeerde koers van EODHD hetzelfde
uitwijzen: nog niet verwerkt of al verwerkt. Anders begint de lijn na de splitsing, met de reden.

## Bewijs

Echte leveringen van EODHD, FIRDS en `loop-65`, op 22 december 2026:

| Notering | Lijn begint | Verandering | Grond |
|---|---|---:|---|
| Shell Amsterdam | 31 januari 2022, 22,57 EUR | +102,4% | XAMS in FIRDS |
| Shell Londen | 1 februari 2022, 19,466 GBP | +95,8% | wisseling op 26 handelsplaatsen op 31 januari |
| Shell New York | 1 februari 2022, 52,68 USD | +80,9% | wisseling op 10 handelsplaatsen op 31 januari |
| Unilever Londen | 10 december 2025 | +5,1% | wisseling op 26 handelsplaatsen op 9 december |
| ING Amsterdam | 22 juli 2016 | +166,4% | XAMS in FIRDS |
| Netflix, Apple | eerste koers | zichtbaar | met voorbehoud |

De koersen van 28 januari 2022 vallen in Londen en New York weg, en ook die van 31 januari.

- **Controlevenster** Shell Amsterdam, 23 november tot en met 22 december: 42,83 naar 45,675 EUR, dus +6,6%.
- **Koers / winst** Shell Amsterdam: 15,9 op 21 december (44,62 EUR, 1,07044). Met 1,07000 op 22 december: 16,3 op die dag.
  Zonder passende wisselkoersen valt alleen koers / winst weg.
- **Beurswaarde** met de Londense levering: 45,675 × 5.602.185.325 = 255.880 miljoen EUR. De spec noemt 255.983 miljoen bij
  het aantal uit de Amsterdamse levering.
- **Eén klasse** in het echte verslag van Shell: bewezen, met beide passages onder **Herkomst**. Aangepaste verslagen zonder de
  verklaring, met de tabel over 2024, met een preferente regel, met uitstaande preferente aandelen in een zin of met twee
  klassen bewijzen haar niet. Alleen een bevoegdheid om preferente aandelen uit te geven verandert niets.
  TotalEnergies blijft bewezen; Ahold, Heineken, ASML en Airbus blijven open.
- **Netflix** bij de splitsing van tien voor één: geleverd 1.112,17 en 110,29, in de lijn 111,217 en 110,29. Met al verwerkte
  koersen volgt geen tweede deling. Zonder splitsingshistorie begint de lijn op 17 november 2025.
- **Scherm** op 1280 en 375 pixels: geen overloop, de tegels blijven gelijk en een andere periode geeft nul verzoeken.

`backend/tests/test_prijs.py` bewaakt de begindag, splitsingen, de terugval en het bewijs van één klasse.

Herhalen: `sh scripts/klaarzetten.sh SHEL.LSE INGA.AS`, wijzig Shell naar Amsterdam en open **Prijs**.

## Wat overblijft

- **Eén dag minder in Londen en New York.** Geen gebruikte bron koppelt de koers van 31 januari 2022 aan de nieuwe effecten.
- **Buiten FIRDS.** Een ISIN-wissel op een Amerikaanse beurs die geen Europese handelsplaats meldt, blijft onzichtbaar. Het
  voorbehoud staat dan in beeld. Dat geldt ook als FIRDS bij de eerste opvraag niet antwoordt; een volgende keer openen vraagt opnieuw.
- **Bewijs van één klasse blijft streng en Engelstalig.** Een andere formulering laat de beurswaarde open.
- **Kleine splitsingen.** Bij een splitsing als negen voor acht kan de gewone dagbeweging de controle vertroebelen. Dan wordt de
  lijn korter, zoals bij Air Liquide in 2002.
- **Zwaardere bestanden.** De volledige koersreeks en wisselkoersen zijn elk ongeveer 1 MB per opvraag. Zolang de
  dagwisselkoers ontbreekt, haalt elk openen die reeks opnieuw op.
