# Groeit de winst mee met de omzet?

**Status:** draft

## Resultaat

**Groeit de winst mee met de omzet, en komt die groei bij mij als aandeelhouder aan?**

Op **Verdienkracht** zie ik bij een reguliere onderneming in één kaart hoe omzet,
bedrijfsresultaat, groepswinst en winst per aandeel over de gekozen periode groeiden.
Ik zie in één oogopslag welke reeks achterblijft bij de omzet en welke harder gaat.
Per reeks zie ik ook het verloop per jaar, zodat één begin- of eindjaar mijn oordeel niet bepaalt.

De vier reeksen staan al in de opgeslagen jaarcijfers. Er komt geen nieuwe bron bij.
De vraag komt uit de [eerste ronde van D3](../../../docs/onderzoek/duiding-oogst/ronde-1/README.md):
bij vijf bedrijven zetten specialisten deze reeksen zelf naast elkaar.

De [schets](../../../docs/ontwerp/groei-naast-elkaar/ahold-en-shell-5jaar.html) toont een
voorstel voor de kaart met de cijfers van Ahold Delhaize en Shell. Zij volgt het
[ontwerp](../../../docs/ontwerp/design.md). Erwin koos deze vorm op 24 december 2026.

## Wat ik zie

- **De groei over de periode.** Van het beginjaar naar het eindjaar, voor de vier
  reeksen op één schaal, met de groei van de omzet als vergelijkingspunt. Bij elke
  groei staan beide bedragen met hun jaar, eenheid en status.
- **Het verloop per jaar.** Per reeks de stand van elk boekjaar tegenover het beginjaar.
- **Wat vaststaat** in één zin, en wat de kaart niet bewijst: tussen bedrijfsresultaat
  en groepswinst staan rente, belasting en overige posten; tussen groepswinst en winst
  per aandeel het aantal aandelen en het deel van minderheden. AIMM toont die posten nog niet.
- **Bekijk bedragen** en **Herkomst** werken zoals bij de andere kaarten.
- De kaart volgt de keuze voor vijf of tien jaar.
- Het cijferpakket en de opdracht voor een specialist bevatten dezelfde uitkomsten als tekst.

## Wat de groei betrouwbaar houdt

- **Zelfde jaren.** Het beginjaar is het eerste boekjaar van de periode met een bekende
  omzet, het eindjaar het laatste. Alle vier de reeksen gebruiken die twee jaren.
  Mist een reeks een van beide bedragen, dan blijft haar groei open met de reden uit
  de jaarcijfers. De andere reeksen blijven staan.
- **Geen percentage vanaf of naar verlies.** Is het bedrag in het begin- of eindjaar
  nul of negatief, dan toont de kaart beide bedragen en zegt zij wat er gebeurde,
  zonder percentage. Een verliesjaar tussenin blijft zichtbaar in het verloop.
- **De status erft.** Rust een bedrag op een afleiding of schatting, dan draagt de
  groei die status. Een grens geeft geen groeicijfer.
- **Vergelijkbaar.** De kaart vergelijkt alleen jaren in dezelfde valuta. De winst
  per aandeel is verwaterd, op gelijke aandelenbasis en met dezelfde winstbasis als
  op **Prijs**; de kaart noemt die basis. Zij komt uit de jaarcijfers van de
  onderneming en hangt niet af van een koers.
- **Geen uitzondering per onderneming.** Dezelfde regels gelden voor publicaties in de EU en de VS.

## Boekjaar van 53 weken

Overal waar AIMM de groei van een boekjaar toont, krijgt een jaar dat een week langer
of korter is dan het vergeleken jaar het voorbehoud "beperkt vergelijkbaar", met beide
lengtes: "2026 telt 53 weken, 2025 telt er 52". Dat geldt voor deze kaart en voor de
bestaande omzetgroei ten opzichte van het jaar ervoor. De lengte volgt uit de begin-
en einddatum in de jaarcijfers. AIMM rekent de groei niet om naar gelijke weken.

Wijkt een boekjaar meer dan een week af van twaalf maanden, dan blijft de groei open
met de lengte als reden. Dit geval komt in de bronproef niet voor.

## Afbakening

Analyse berekent en bewaart de groei, de vergelijkbaarheid en de status volgens de
[architectuur](../../../CLAUDE.md#architectuur). Rapportage toont de opgeslagen uitkomst.
Bestaande cijfers blijven gelijk.

Alleen reguliere ondernemingen. Bij Bank of America groeiden de inkomsten over
2021–2025 met 26,9% en het resultaat vóór belasting met 10,9%; banken en verzekeraars
volgen apart, met hun eigen reeksen.

Geen brug van bedrijfsresultaat naar groepswinst. Geen aantallen aandelen, inkoop of
verwatering; dat is stap 11. Geen uitleg bij de twee aandelenaantallen op de tegel van
een bank. Geen oordeel of de groei goed of slecht is, geen verwachting en geen
vergelijking met andere bedrijven.

## Bronproef

De reeksen hieronder komen uit de cijferpakketten die AIMM op 24 december 2026 op
`main` toont, over vijf jaar, voor de acht ondernemingen in Mijn aandelen.
De percentages zijn nagerekend uit de begin- en eindbedragen.

| Onderneming | Periode | Omzet | Bedrijfsresultaat | Groepswinst | Winst per aandeel | Wat dit geval toetst |
|---|---|---:|---:|---:|---:|---|
| Ahold Delhaize | 2021 → 2025 | +22,2% | +6,7% | +0,8% | +15,2% | De winst blijft achter; de winst per aandeel niet |
| Shell | 2021 → 2025 | +2,1% | +23,8% | −12,2% | +16,7% | Een daling; bedrijfsresultaat afgeleid; winst per aandeel uit voortgezette activiteiten |
| Alphabet | 2021 → 2025 | +56,4% | +63,9% | +73,8% | +92,7% | Elke trede groeit harder dan de vorige |
| Netflix | 2021 → 2025 | +52,1% | +115,1% | +114,6% | +125,9% | De winst groeit ruim twee keer zo hard als de omzet |
| Disney | 2022 → 2026 | +23,7% | +130,2% | +199,7% | +227,3% | 2026 telt 53 weken; bedrijfsresultaat afgeleid |
| ASML | 2021 → 2025 | +75,5% | +71,1% | +66,5% | open | Geen opgeslagen prijs; de winst per aandeel hoort er toch te staan, of open met reden |
| Sligro | 2021 → 2024 | +52,3% | +72,0% | +20,0% | +20,0% | Omzet 2020 is open, dus het beginjaar is 2021; 2025 ontbreekt |
| Micron | 2022 → 2026 | +333,0% | +923,9% | open | +859,1% | Verlies in 2023; groepswinst 2023–2026 is open in de jaarcijfers; 2026 telt 53 weken |

De bedragen achter Ahold Delhaize, in miljoenen EUR: omzet 75.601 en 92.352,
bedrijfsresultaat 3.320 en 3.542, groepswinst 2.246 en 2.264. De winst per aandeel is 2,17 en 2,50 EUR.
Het verloop van het bedrijfsresultaat met 2021 als 100: 100, 113, 86, 84 en 107.
Daaraan zie ik dat 2025 onder 2022 ligt, wat de groei van +6,7% alleen niet toont.

Bij Disney loopt boekjaar 2026 van 28 september 2025 tot en met 3 oktober 2026 en
boekjaar 2025 van 29 september 2024 tot en met 27 september 2025. AIMM toont nu
+8,4% omzetgroei over 2026 zonder voorbehoud. Bij Micron loopt 2026 van 29 augustus
2025 tot en met 3 september 2026.

Bij Shell over tien jaar is het bedrijfsresultaat van 2020 een verlies van 25.530 miljoen USD.
Dat jaar ligt tussen begin en eind en blijft zichtbaar in het verloop.

Niet beproefd: een begin- of eindjaar met verlies, een periode met twee valuta's
en een boekjaar dat meer dan een week afwijkt. De regels daarvoor rusten op de
[principes](../../../CLAUDE.md#principes), niet op een voorbeeld uit de broncache.

## Acceptatietest eigenaar

1. Open Ahold Delhaize op **Verdienkracht**, vijf jaar. De kaart toont +22,2%, +6,7%,
   +0,8% en +15,2% van 2021 naar 2025. Onder **Bekijk bedragen** staan de bedragen
   uit de bronproef. Kies tien jaar: het beginjaar verschuift en alle vier de reeksen volgen.
2. Open Shell en Disney. Bij Shell staat de groepswinst als daling van 12,2% en het
   bedrijfsresultaat als afgeleid. Bij Disney staat bij 2026, in deze kaart en bij de
   omzetgroei van +8,4%, dat het jaar 53 weken telt en 2025 er 52.
3. Open Micron, Sligro en ASML. Een reeks die de jaarcijfers openlaten, blijft open
   met haar reden; de andere reeksen staan er. Bij Sligro loopt de groei van 2021 naar 2024.
4. Open het cijferpakket van Ahold Delhaize. De vier percentages en hun bedragen staan in de tekst.
