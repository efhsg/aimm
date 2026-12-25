# Beurswaarde blijft open terwijl het jaarverslag alle aandelenklassen noemt

## Symptoom

Ahold Delhaize (AD.AS), tabblad Prijs. AIMM toont geen beurswaarde, kasrendement en
uitkeringsrendement, met als reden: "Niet bewezen dat er één soort aandelen uitstaat." Ook de
tabel van [Vereiste groei](../../features/13-vereiste-groei/spec.md) blijft daardoor leeg.

Het jaarverslag over 2025 beantwoordt die vraag wel. De belegger mist zo de prijs van het hele
bedrijf, terwijl koers, aantal en kas bekend zijn. Er staat nergens een verkeerd bedrag.

## Bronproef

Gelezen op 25 december 2026 op `f42dc1e`, in de actuele levering van Ahold. Noot 21 staat als
geheel in `ifrs-full:DisclosureOfShareCapitalReservesAndOtherEquityInterestExplanatory`:

| Vraag | Tekst in noot 21, verslag over 2025 |
|---|---|
| Welke klassen kent het kapitaal? | "Authorized share capital comprises the following classes of shares": common shares, cumulative preferred shares en cumulative preferred financing shares (2025: nil) |
| Wat is uitgegeven? | "As of December 28, 2025, and December 29, 2024, the common shares comprise 100% of the issued share capital." |
| Staan er preferente aandelen uit? | "Ahold Delhaize had no cumulative preferred shares and no cumulative preferred financing shares outstanding as of December 28, 2025, and December 29, 2024." |

De opsomming noemt één klasse gewone aandelen. Samen met de andere twee zinnen volgt dat er op
het verslageinde één soort uitstond. De verslagen over 2022 tot en met 2024 hebben dezelfde opbouw.

XBRL spreekt dit niet tegen: de winst per aandeel is zonder uitsplitsing naar klasse gemeld.
[IAS 33.66](https://www.ifrs.org/content/dam/ifrs/publications/html-standards/english/2026/issued/ias33.html)
vraagt een eigen bedrag voor elke klasse gewone aandelen met een ander recht op winst. Dat is
steun en geen bewijs: klassen die alleen in stemrecht verschillen, vallen erbuiten.

## Oorzaak

Dit is geen gemiste zin, maar een bewuste keuze die te smal uitviel.

- [`enige_soort`](../../../backend/aimm/normalisatie/lezers/toelichting.py) aanvaardt alleen de
  letterlijke zin "There is only one category (of: class) of shares."
- [`_klassen`](../../../backend/aimm/normalisatie/lezers/jaarverslag.py) zoekt in het hele verslag
  alleen naar "The Company has one class of (ordinary) shares".
- De bouw van [07 · Huidige prijs](../../features/.archive/07-huidige-prijs/implementation/report.md)
  aanvaardde de zin over 100% eerst wel. De review wees dat af: gewone aandelen kunnen klassen A en B
  hebben. Dat bezwaar klopt voor de losse zin. De tegenvoorbeelden waren nagebootst. Het rapport
  noemt Ahold sindsdien als bekende grens, en `test_prijs.py` legt "100%" vast als onvoldoende.

De opsomming van klassen die het bezwaar wegneemt, is toen niet meegewogen. In het verslag over
2025 staat zij niet in het smallere tekstblok `DisclosureOfIssuedCapitalExplanatory` dat AIMM leest.

## Gewenst gedrag

1. Eén soort is ook bewezen als dezelfde noot, voor het verslageinde, alle drie zegt:
   - een opsomming van alle klassen, met precies één klasse gewone aandelen;
   - het hele geplaatste kapitaal bestaat uit die klasse;
   - van elke andere genoemde klasse staan er nul uit.
2. Ontbreekt een onderdeel, geldt het voor een andere datum, of noemt het verslag een tweede klasse
   gewone aandelen, dan blijft de beurswaarde open of geldt "meer". Alleen "100% gewone aandelen"
   blijft dus onvoldoende.
3. De reden noemt welk onderdeel ontbreekt. **Herkomst** toont de drie passages.
4. Een bevoegdheid of optie om preferente aandelen uit te geven, houdt het bewijs niet tegen.
5. Normalisatie beslist, met één regel voor alle ondernemingen. De tekst levert alleen dit bewijs,
   nooit een bedrag.

Blijkt de regel alleen met steeds meer uitzonderingen houdbaar, stop dan en leg dat voor. Dat was
in stap 07 de reden om te versmallen.

## Besluit van Erwin

**Open.** Mag AIMM voor dit ene bewijs ook de volledige noot over het aandelenkapitaal lezen? De
[architectuur](../../../CLAUDE.md#architectuur) laat tekst alleen per stap toe. Voor het smallere
tekstblok en het rapportpakket gebeurt dit al. Advies: ja, onder de grenzen hierboven.

## Acceptatie

1. Open Ahold, tabblad Prijs. Bij de slotkoers van 24 december 2026 (36,52 EUR) en 873.011.999
   aandelen is de beurswaarde circa 31.882 miljoen EUR. Kas na leases en rente over 2025 (2.378
   miljoen) geeft circa 7,5%, de uitkering over 2025 (2.078 miljoen) circa 6,5%. **Herkomst** toont
   de drie passages. Bij een nieuwere koers geldt dezelfde berekening.
2. Controle met echte leveringen: Shell blijft bewezen en Alphabet blijft "meer". Sligro blijft open:
   de noot verdeelt het kapitaal in aandelen zonder klassen te noemen.
3. Beoordeel ASML apart. De noot somt twee klassen op, met één klasse gewone aandelen, en meldt "No
   cumulative preference shares have been issued." Leg vast of alle drie onderdelen er staan.
4. Laat uit de noot van Ahold om beurten de opsomming, de zin over 100% en de nulstand weg, en voeg
   een tweede klasse gewone aandelen toe, in een zin en in een tabel. Geen variant is bewezen.
5. `sh scripts/vergelijk.sh <startcommit>`: jaarcijfers en verdienkracht blijven gelijk.

Vervang of breid de bestaande test in `test_prijs.py` uit. Meer dan de kleinste test voor een valse
"bewezen" is niet nodig.

## Grenzen

- Het bewijs geldt tot het verslageinde, 28 december 2025. Stichting Continuïteit Ahold Delhaize
  heeft een optie op cumulatief preferente aandelen. Uitoefening daarna blijft onzichtbaar tot een
  volgend verslag. Deze grens bestaat al voor elke onderneming.
- Het aantal en zijn controlecijfer (881 miljoen op 30 september 2026) komen beide van EODHD.
- Disney en Micron zijn ook open, om een andere reden: de SEC-verslagen melden geen aantal preferente
  aandelen. Dat valt buiten dit rapport.
