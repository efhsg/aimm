# Mijn aandelen: pijltjestoetsen

**Status:** accepted · op de [roadmap](../../../../docs/roadmap.md) · vervolg op
[Mijn aandelen: zoeken en lijst](../mijn-aandelen-lijst/spec.md)

## Resultaat

**Kan ik elk aandeel openen zonder de muis?** Met ↓ en ↑ verplaats ik de markering die de
bovenste treffer nu al heeft, en Enter opent het gemarkeerde aandeel. Zo is “/”, een paar keer
↓ en Enter de kortste weg naar elk van mijn aandelen.

| Toets | Wat er gebeurt | Stand |
|---|---|---|
| `/` | Zet de cursor in het zoekveld | Bestaat |
| `↓` `↑` | Verplaats de markering naar het volgende of het vorige aandeel | Nieuw |
| `Enter` | Open het gemarkeerde aandeel op Verdienkracht | Bestaat; nu ook zonder zoekterm |
| `Esc` | Wis de zoekterm en de markering | Bestaat; wist nu ook de markering |

Nu markeert zoeken alleen de bovenste treffer. Wil ik de tweede, dan typ ik verder of pak ik
de muis. Zonder zoekterm is er geen markering en opent Enter niets. ↓ en ↑ verplaatsen in het
zoekveld alleen de tekstcursor.

Er komt geen nieuwe kleur, vorm of knop bij. De markering is de bestaande: het vlak in
`--elevated` met links de streep in `--brand`. Dit is een wijziging in Rapportage alleen; geen
bedrag, berekening of volgorde verandert. Volg het
[ontwerp](../../../../docs/ontwerp/design.md#mijn-aandelen) en werk daarin de regel **Zoeken** bij.

## Schermontwerp

De voorbeelden staan op het [canvas](https://claude.ai/artifact/QyetMmqTnmB3TsM6xo13ZV#artboard-PijlZoek)
en in de repository. De aandelen en getallen zijn die van de live app op 29 december 2026.

- [Gezocht op “al”, één keer ↓](../../../../docs/ontwerp/mijn-aandelen-pijltjestoetsen/gezocht.html):
  drie treffers, de markering op TotalEnergies.
- [Zonder zoekterm, drie keer ↓](../../../../docs/ontwerp/mijn-aandelen-pijltjestoetsen/zonder-zoekterm.html):
  de volledige lijst, de markering op Bank of America.
- [Per sector, zes keer ↓](../../../../docs/ontwerp/mijn-aandelen-pijltjestoetsen/per-sector.html):
  de markering op Ahold Delhaize, bovenaan de tweede kolom.
- [De toetsen](../../../../docs/ontwerp/mijn-aandelen-pijltjestoetsen/toetsen.html).

De voorbeelden zijn schetsen. Bij een verschil met de live lijst geldt de live lijst.

## Afspraken

- **Eén markering.** Hoogstens één aandeel is gemarkeerd. Dat is het aandeel dat Enter opent.
- **Met zoekterm** staat de markering op de bovenste treffer, zoals nu. Typ ik verder of wis ik
  een teken, dan staat zij weer op de bovenste treffer.
- **Zonder zoekterm** is er geen markering tot ik ↓ druk. De eerste ↓ markeert het eerste
  aandeel. ↑ doet zonder markering niets.
- **Volgorde.** ↓ gaat naar het volgende aandeel in beeld, ↑ naar het vorige. In de Lijst is
  dat van boven naar beneden, in de gekozen sortering en keuze. In Per sector loopt zij per
  kolom omlaag, sector na sector. Een groepskop of sectorkop is geen aandeel en wordt
  overgeslagen.
- **Aan het einde** blijft de markering staan: ↓ op het laatste en ↑ op het eerste aandeel
  doen niets.
- **Waar de pijltjes werken.** In het zoekveld. En buiten elk veld zolang er een markering is,
  zoals Enter nu ook werkt na terugkeer met een zoekterm. Zonder markering schuift ↓ buiten het
  veld de pagina, zoals nu.
- **Wat de pijltjes niet overnemen.** ← en → blijven van de tekstcursor. In de keuzelijst, op
  een knop en in een open venster houden de toetsen hun eigen werking.
- **In beeld.** Valt het gemarkeerde aandeel buiten het venster, dan schuift de pagina tot het
  helemaal zichtbaar is.
- **Esc** wist de zoekterm en de markering. Zonder zoekterm wist Esc alleen de markering.
  Staat er een kaartje met uitleg bij een licht rendement open, dan sluit Esc eerst dat, zoals nu.
- **Bij automatische verversing** blijft het aandeel dat ik met de pijltjes koos gemarkeerd,
  ook als het van plaats verandert.
- **De markering vervalt** als dat aandeel uit de lijst verdwijnt of als ik de weergave,
  de sortering of de keuze wijzig. Met een zoekterm staat zij daarna op de bovenste treffer,
  zonder zoekterm is zij weg.
- **Toetshint.** “Enter” zodra er een markering is, “/” bij een leeg veld zonder markering,
  niets bij een term zonder treffer. Op een aanraakscherm en in de telefoonweergave ontbreekt
  de hint, zoals nu.
- **Schermlezer.** Het veld zegt na elke verplaatsing welk aandeel Enter opent, zoals nu bij de
  bovenste treffer.
- **Wat blijft.** Filteren bij elke toets, de kaart zonder treffer, de rij onder de muis,
  klikken op een rij, ⋮, de sorteerkoppen, de volgorde van Tab en het kaartje bij een licht rendement,
  dat alleen bij aanwijzen verschijnt en niet bij de markering.

## Grenzen

- Geen sprong opzij: in Per sector kan ik niet met een toets naar de kolom ernaast.
- Geen terugloop van het laatste naar het eerste aandeel.
- Na terugkeer van een aandeel zonder zoekterm is er geen markering; AIMM onthoudt haar niet.
- Op de telefoon verandert niets zichtbaars. Met een los toetsenbord werken de toetsen wel.
- ⋮ openen met een toets vanaf de markering hoort hier niet bij; Tab bereikt de knop.

## Bronproef

Op 29 december 2026 in de live app, in `frontend/app/aandelenlijst.tsx` en
`frontend/app/overzicht.ts`:

- Het aandeel dat Enter opent is de eerste rij van het eerste blok, en alleen met een zoekterm.
- Enter en Esc werken als het zoekveld de focus heeft of als niets de focus heeft. Een open
  venster houdt zijn eigen toetsen.
- De markering is één klasse op de rij of het vlak. De rij onder de muis heeft hetzelfde vlak
  zonder streep.
- Per sector zet de blokken in hooguit drie kolommen die elk van boven naar beneden lopen.
  Op 1280 × 800 is dat: Communication Services en Consumer Discretionary, dan Consumer Staples
  en Energy, dan Financials en Information Technology.

De twaalf aandelen op naam: Alphabet, ASML, Bank of America, Genuine Parts, Ahold Delhaize,
Micron, Netflix, Nike, Shell, Sligro, TotalEnergies, Walt Disney. “al” geeft drie treffers:
Alphabet, TotalEnergies en Walt Disney.

Gesorteerd op gemiddeld rendement, hoog naar laag, staat Bank of America onderaan in een eigen
groep onder de kop “Andere maat”. Daar gaat de volgorde het eerst mis: de kop is geen aandeel.

Op de proefpagina's van het ontwerp is elke rij zonder signaal 44 px, zoals nu, en is er op
1280 px geen schuifbalk opzij.

## Acceptatietest eigenaar

1. Open Mijn aandelen op 1280 × 800 in Lijst, op naam, zonder zoekterm. Geen aandeel is
   gemarkeerd, zoals nu. Druk `/` en drie keer ↓. Bank of America is gemarkeerd en in het veld
   staat “Enter”. Nu verplaatst ↓ hier alleen de tekstcursor. Druk Enter: Verdienkracht van
   Bank of America opent.
2. Ga terug, druk `/` en typ “al”. Er staan drie aandelen en Alphabet is gemarkeerd, zoals nu. Druk ↓:
   TotalEnergies is gemarkeerd. Druk ↓ drie keer: de markering blijft op Walt Disney. Druk ↑:
   weer TotalEnergies. Druk ← en →: de tekstcursor beweegt en de markering blijft staan.
3. Typ “p” erbij. Alleen Alphabet staat er en is gemarkeerd. Druk Esc: de zoekterm is weg, er
   staan twaalf aandelen en geen is gemarkeerd.
4. Typ “al”, druk ↓ en Enter: TotalEnergies opent. Ga terug zonder ergens te klikken. De term
   staat er nog en Alphabet is gemarkeerd. Druk ↓: TotalEnergies is gemarkeerd.
5. Wis de term, kies Per sector, druk `/` en zes keer ↓. Koninklijke Ahold Delhaize is
   gemarkeerd, bovenaan de tweede kolom. Enter opent Ahold Delhaize.
6. Kies Lijst en sorteer op Gem. rendement, hoog naar laag. Druk `/` en twaalf keer ↓. De
   markering staat op Bank of America, onder de kop “Andere maat”. De kop zelf was nooit
   gemarkeerd.
7. Maak het venster 1280 × 500 en druk in de Lijst op naam `/` en twaalf keer ↓. Na elke toets
   is het gemarkeerde aandeel helemaal zichtbaar; aan het einde is dat Walt Disney.
8. Open ⋮ bij een aandeel en druk ↓: de markering in de lijst verandert niet. Sluit het menu,
   zet de focus in de keuzelijst en druk ↓. De keuze wijzigt en de markering verdwijnt
   zonder naar een ander aandeel te springen.
9. Open het overzicht op 375 × 812. Het scherm is als vóór deze stap.
10. Voor de schermlezer volstaat een proef van de bouwer: na ↓ in stap 2 meldt het veld dat
    Enter TotalEnergies SE opent.
