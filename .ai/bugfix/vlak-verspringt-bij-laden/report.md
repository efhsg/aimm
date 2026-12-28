# Het vlak verspringt als de gegevens binnenkomen

## Symptoom en bronproef

Live app op 28 december 2026, na
[koers / winst in het vlak](../../features/.archive/mijn-aandelen-koers-winst-in-het-vlak/spec.md)
(AIMM #279), in de Browser-pane. Ik heb Mijn aandelen opnieuw geladen en elke 100 ms de hoogte
van elk blok gemeten, tot de standen waren gelezen. Dat lezen duurde 3 tot 5,6 seconden. Al
die tijd staan de namen er en kan ik een aandeel aantikken.

**Telefoonweergave, 375 × 812, Lijst op naam.** Tijdens het laden staat op de tweede regel
“GOOGL · Koers laden…” met rechts “Beslissing laden…”.

| Aandeel | Tijdens laden | Daarna | Verschil |
|---|---|---|---|
| Alphabet | 101 px | 84 px | −17 px |
| ASML | 102 px | 104 px | +2 px |
| Bank of America | 83 px | 104 px | +21 px |
| Genuine Parts | 83 px | 85 px | +2 px |
| Ahold Delhaize | 105 px | 107 px | +2 px |
| Micron | 102 px | 104 px | +2 px |
| Netflix, Nike, Shell, TotalEnergies, Walt Disney | 83 px | 85 px | +2 px |
| Sligro | 83 px | 124 px | +41 px |

De lijst is tijdens het laden 1074 px hoog en daarna 1137 px. Elk blok onder het eerste
verschuift dus terwijl ik kijk of wil tikken.

Er zijn drie oorzaken:

1. **De wachttekst past niet.** Bij Alphabet passen “GOOGL · Koers laden…” en “Beslissing
   laden…” niet naast elkaar in 257 px. De tweede zakt naar een eigen regel en het blok is 17 px
   hoger dan straks.
2. **De wachtregel is lager.** Elk blok groeit 2 px zodra het rendement er staat. De eerste
   regel is tijdens het laden lager dan met het getal.
3. **De gegevens vragen een regel.** Bij Bank of America komen de boekjaren op een eigen
   regel, bij Sligro ook een signaal. Dat is pas bekend als de standen zijn gelezen.

**Per sector, 1280 × 800.** Elk vlak groeit van 62 of 63 px naar 64 of 65 px: oorzaak 2.
Sligro groeit door het signaal naar 84,5 px: oorzaak 3. De wachtteksten passen hier wel.

**Lijst, 1280 × 800.** Elke rij is tijdens en na het laden 44 px. Alleen Sligro groeit door
het signaal naar 58 px. Hier is niets te herstellen.

## Gewenst gedrag

Tijdens het laden is een vlak al even hoog als het straks is, zolang de gelezen gegevens geen
extra regel vragen. Dat geldt in de telefoonweergave en in Per sector, voor elke ticker en
elke naam. De wachttekst mag daarvoor korter of anders worden, zolang ik lees dat er nog
geladen wordt. Een vlak mag alleen nog van hoogte wisselen door wat pas na het lezen bekend
is: boekjaren die niet naast de tekst passen, een signaal, een beslissing of een foutmelding.

De lijst op een breed scherm blijft zoals zij is. Er komt geen regel per aandeel. De namen
blijven meteen zichtbaar en aan te tikken; het vlak wacht niet met tonen tot alles is gelezen.

## Acceptatie

1. Laad Mijn aandelen opnieuw op 375 × 812 in Lijst, op naam, en meet de hoogte van elk blok
   tijdens het laden en daarna. Alphabet, Genuine Parts, Netflix, Nike, Shell, TotalEnergies
   en Walt Disney zijn tijdens het laden even hoog als daarna. ASML, Ahold Delhaize en Micron
   ook; bij hen breekt alleen de naam of de industrie, en dat is vooraf bekend.
2. Bank of America en Sligro mogen groeien: bij de een komen de boekjaren op een eigen regel,
   bij de ander ook een signaal. Geen ander blok wisselt van hoogte.
3. Herhaal stap 1 in Per sector op 1280 × 800. Elk vlak zonder signaal is tijdens het laden even
   hoog als daarna.
4. Tijdens het laden lees ik in elk vlak dat er nog geladen wordt, en kan ik een naam aantikken
   die Verdienkracht opent.
5. De lijst op 1280 × 800 is ongewijzigd: elke rij 44 px tijdens en na het laden, Sligro 58 px
   erna.
