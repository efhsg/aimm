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
3. Geeft FIRDS geen datum of geen antwoord, dan telt een voltooide vervanging van aandelen met datum uit het nieuwste
   opgeslagen jaarverslag. Die datum is geen eerste beursdag. De lijn begint daarom pas na de zeven dagen waarbinnen beurzen overgaan.
4. Ontbreekt ook die aanwijzing, dan blijft de hele reeks staan met een zichtbaar voorbehoud.

De vroegste datum over alle markten telt nooit: voor de certificaten in New York is dat 27 januari 2022, vóór de wisseling.

**Splitsingen.** Per splitsing moeten de geleverde koers én de verhouding met de gecorrigeerde koers van EODHD hetzelfde
uitwijzen: nog niet verwerkt of al verwerkt. Anders begint de lijn na de splitsing, met de reden. De opvraag loopt net als de
koersen vanaf 1900. Buiten de gedekte periode, of als EODHD's correctie zonder gemelde splitsing meer dan een factor 1,2
verspringt, begint de lijn erna. Een eerder opgeslagen splitsingsbestand telt pas vanaf 1990 als gedekt.

**Eén klasse.** Het bewijs is de verklaring over één klasse plus de kapitaaltabel op het verslageinde. Noemt het verslag
preferente of uitgestelde aandelen, dan blijft de beurswaarde open, behalve in drie vormen: ze zijn van een dochter of deelneming,
er staan er nul uit, of er is alleen een bevoegdheid tot uitgifte (`normalisatie/lezers/aandelensoort.py`). De lezer hoeft dus geen
bezit te herkennen. Een onbekende formulering levert geen bewijs op.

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

- **Zonder antwoord van FIRDS** begint Shell op 7 februari 2022: Amsterdam +87,2%, Londen +84,9%, New York +71,0%. Het scherm
  noemt de vervanging op 29 januari 2022 met citaat. Zonder die passage blijft de reeks vanaf 1986 staan, met voorbehoud.
- **Splitsing buiten de dekking.** Slotkoersen 100 en 50 met tweemaal 50 gecorrigeerd geven geen daling meer: de lijn begint
  bij 50. Apple loopt met de splitsing van 1987 vanaf 1980; met een splitsingsbestand vanaf 1990 pas vanaf 26 oktober 1987.
- **Mislukte koersopvraag** bij winst in dollars: Prijs toont 3,00 USD winst per aandeel over 2025 en bij koers, wisselkoers,
  koers / winst en beurswaarde de reden.
- **Controlevenster** Shell Amsterdam, 23 november tot en met 22 december: 42,83 naar 45,675 EUR, dus +6,6%.
- **Koers / winst** Shell Amsterdam: 15,9 op 21 december (44,62 EUR, 1,07044). Met 1,07000 op 22 december: 16,3 op die dag.
  Zonder passende wisselkoersen valt alleen koers / winst weg.
- **Beurswaarde** met de Londense levering: 45,675 × 5.602.185.325 = 255.880 miljoen EUR. De spec noemt 255.983 miljoen bij
  het aantal uit de Amsterdamse levering.
- **Eén klasse** in het echte verslag van Shell: bewezen, met beide passages onder **Herkomst**. Aangepaste verslagen zonder de
  verklaring, met de tabel over 2024, met een preferente regel, met uitstaande preferente aandelen in een zin, ook
  zonder stemrecht, of met twee klassen bewijzen haar niet. Alleen een bevoegdheid om preferente aandelen uit te geven verandert niets.
  TotalEnergies blijft bewezen; Ahold, Heineken, ASML en Airbus blijven open.
- **Echte vermeldingen.** Beide pakketten van Shell over 2025 (GB en NL) noemen zulke aandelen vijftien keer: dertien keer bij
  deelnemingen, eenmaal in de legenda daarvan en eenmaal als bevoegdheid. Alle vijftien zijn verklaard; de stand is bewezen.
- **Vergelijkende proef** met de tekst van dat verslag, dezelfde verklaring en tabel en één toegevoegde zin:

  | Toegevoegde zin | Beurswaarde |
  |---|---|
  | geen | 255.880 miljoen EUR |
  | The Company has 10 million preference shares outstanding with no voting rights. | open, met reden |
  | No voting rights attach to preference shares in issue. | open, met reden |
  | The Company has 10 million preference shares, none of which were issued during the year. | open, met reden |
  | The Company has 10 million 6% cumulative preference shares. | open, met reden |
  | The subsidiary has 10 million preference shares outstanding. | 255.880 miljoen EUR |
  | ABC, a wholly owned subsidiary of the Company, has 10 million preference shares outstanding. | 255.880 miljoen EUR |
  | No preference shares are outstanding. | 255.880 miljoen EUR |
  | The Board may issue preference shares. | 255.880 miljoen EUR |
- **Netflix** bij de splitsing van tien voor één: geleverd 1.112,17 en 110,29, in de lijn 111,217 en 110,29. Met al verwerkte
  koersen volgt geen tweede deling. Zonder splitsingshistorie begint de lijn op 17 november 2025.
- **Scherm** op 1280 en 375 pixels: geen overloop, de tegels blijven gelijk en een andere periode geeft nul verzoeken.

`backend/tests/test_prijs.py` bewaakt de begindag, splitsingen, de vervanging uit het verslag, de terugval en het bewijs van één klasse.

Herhalen: `sh scripts/klaarzetten.sh SHEL.LSE INGA.AS`, wijzig Shell naar Amsterdam en open **Prijs**.

## Wat overblijft

- **Eén dag minder in Londen en New York.** Geen gebruikte bron koppelt de koers van 31 januari 2022 aan de nieuwe effecten.
- **Buiten FIRDS.** Een ISIN-wissel op een Amerikaanse beurs die geen Europese handelsplaats meldt, blijft onzichtbaar. Het
  voorbehoud staat dan in beeld, tenzij het jaarverslag een vervanging meldt.
- **Vervanging uit het jaarverslag.** Alleen het nieuwste Engelstalige ESEF-verslag telt, en niet bij banken en verzekeraars.
  Antwoordt FIRDS niet, dan vraagt een volgende keer openen het opnieuw.
- **Bewijs van één klasse blijft streng en Engelstalig.** Een andere formulering laat de beurswaarde open, ook als er niets uitstaat. Voorbeelden:
  "has not issued any preference shares", ingetrokken aandelen en een dochter die alleen bij naam wordt genoemd. Soorten met een
  andere naam, zoals prioriteitsaandelen, herkent de lezer alleen in de kapitaaltabel.
- **Kleine splitsingen.** Bij een splitsing als negen voor acht kan de gewone dagbeweging de controle vertroebelen. Dan wordt de
  lijn korter, zoals bij Air Liquide in 2002.
- **Zwaardere bestanden.** De volledige koersreeks en wisselkoersen zijn elk ongeveer 1 MB per opvraag. Zolang de
  dagwisselkoers ontbreekt, haalt elk openen die reeks opnieuw op.
