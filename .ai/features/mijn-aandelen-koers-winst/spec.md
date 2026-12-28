# Mijn aandelen: koers / winst in de lijst

**Status:** accepted · op de [roadmap](../../../docs/roadmap.md) · vervolg op
[Mijn aandelen: koersen bijwerken vanuit het overzicht](../.archive/mijn-aandelen-koersen-bijwerken/spec.md)

## Resultaat

**Wat betaal ik voor deze kwaliteit?** In de lijst staat naast het gemiddeld rendement hoeveel
keer de winst per aandeel ik betaal: koers / winst, de p/e. Zo lees ik kwaliteit en prijs in
één regel en kan ik mijn aandelen op prijs sorteren.

```
Aandeel ↑               Industrie       Gem. rendement ↕     Koers / winst ↕   Beslissing ↕
Netflix Inc  NFLX       Entertainment   21,2%   2021–2025    25,9  2025                       ⋮
Shell PLC  SHELL        Oil, Gas & …    11,3%*  2021–2025    16,3  2025                       ⋮
```

Een rendement met voorbehoud herken ik aan het getal zelf: het heeft de waarschuwingskleur en
een sterretje. De woorden “met voorbehoud” verdwijnen uit de kolom, zodat er ruimte is voor
de prijs.

De kale koers verdwijnt uit de lijst: 292,91 USD en 760,19 USD zeggen niets over de prijs en
zijn niet te vergelijken. De koers zelf staat in het venster achter ⋮ en op Prijs.

Het getal is de koers / winst op de laatste jaarwinst uit de opgeslagen uitkomst van Prijs.
Er komt geen nieuwe bron of berekening bij. Analyse levert de indicator, Rapportage toont
haar. Volg het [ontwerp](../../../docs/ontwerp/design.md) en werk daarin de paragraaf Mijn
aandelen bij.

Bij het automatisch bijwerken volgen de lijst en het venster achter ⋮ zonder herladen
de opgeslagen uitkomst van Prijs per aandeel. Zolang de uitkomst bij de nieuwe koers
nog op aanvullende gegevens wacht, lees ik bij Koers / winst “bezig met bijwerken”.
Zodra de aanvulling klaar is, zie ik het getal of de reden waarom het ontbreekt.

## Schermontwerp

De voorbeelden staan op het [canvas](https://claude.ai/artifact/QyetMmqTnmB3TsM6xo13ZV#artboard-PrijsLaatste)
en in de repository. Alle getallen zijn die van AIMM op 28 december 2026, op de slotkoers van
24 december.

- [Lijst](../../../docs/ontwerp/mijn-aandelen-koers-winst/lijst.html): alle twaalf op naam.
- [Gesorteerd](../../../docs/ontwerp/mijn-aandelen-koers-winst/gesorteerd.html): van laag naar
  hoog.

Het canvas toont ook de variant op de gemiddelde winst. Die is niet gekozen, zie de bronproef.

## Afspraken

- **Kolommen van de lijst.** Aandeel met ticker, Industrie, Gem. rendement met de boekjaren,
  Koers / winst met het boekjaar, Beslissing en de knop ⋮. De kolom Koers vervalt.
- **Voorbehoud in het getal.** Heeft het gemiddeld rendement een voorbehoud, dan staat het
  percentage in `--warn` met een sterretje erachter: “11,3%*”. De woorden “· met voorbehoud”
  naast de boekjaren vervallen. Het sterretje hangt buiten de uitlijning: de cijfers van alle
  rijen blijven recht onder elkaar. Een schermlezer leest “met voorbehoud”. Dit geldt in elke
  weergave, dus ook in het vlak van Per sector en op de telefoon. De uitleg per voorbehoud
  blijft in het venster achter ⋮ staan, achter “Let op.”
- **Koers / winst.** Het getal staat met één decimaal en zonder eenheid, in hetzelfde gewicht
  als het rendement. Ernaast staat het boekjaar van de winst, zoals de boekjaren bij het
  rendement: “25,9” en “2025”.
- **Zelfde getal als Prijs.** De lijst toont wat het tabblad Prijs voor dat aandeel toont als
  koers / winst op de winst van het laatste boekjaar, met dezelfde koersdag. Rekent Prijs met
  een eerdere koersdag omdat een wisselkoers ontbreekt, dan doet de lijst dat ook.
- **Zonder getal.** Ontbreekt koers / winst en loopt er geen aanvulling meer, dan vervangt één
  korte tekst in de stille stijl het getal en boekjaar: “nog geen koers” zonder opgeslagen koers, “niet zinvol” als
  de analyse dat zo noemt, zoals bij verlies, en anders “staat niet vast”. De reden voluit
  staat in het venster achter ⋮. Laden en leesfouten houden hun woorden van nu.
- **Sorteren.** Een klik op de kop Koers / winst sorteert van laag naar hoog; een tweede klik
  keert om. Gelijke getallen staan op naam. Wat geen getal heeft, staat altijd onderaan. De
  pijl in de kop werkt als bij de andere koppen.
- **Voetregel.** Er komen twee zinnen bij. Alleen als er een sterretje in beeld is: “* Met
  voorbehoud: zie het venster achter ⋮.” En in de lijst: “Koers / winst: de slotkoers gedeeld
  door de winst per aandeel over het genoemde boekjaar.”
- **Venster achter ⋮.** Onder Koers staat nu ook de koers zelf: “Slotkoers 292,91 USD van
  24 december 2026, bijgewerkt vandaag om 18:04.” Er komt een regel Koers / winst bij: “27,1
  keer de winst per aandeel over 2025. Dat is ≈ 40,5 keer de gemiddelde winst
  over 2021–2025.” Voor het gemiddelde volg ik de afronding en aanduidingen van Prijs (≈,
  minstens, hoogstens). De tweede zin ontbreekt als Prijs geen gemiddelde geeft, zoals bij
  een bank. Wijkt de gebruikte koersdag af van de slotkoersdag onder Koers, dan vermeldt
  Koers / winst de gebruikte dag en de reden uit Prijs. Zonder getal staat hier de reden
  uit de analyse.
- **Niets afkappen.** Op 1280 px passen de langste waarden van nu op één regel, zie de
  bronproef. Een gewone rij blijft 44 px.
- **Per sector en telefoon.** Het vlak houdt ticker en koers en krijgt geen koers / winst. Alleen
  het voorbehoud verandert er, zoals hierboven. In de telefoonweergave biedt “Filter en sorteer” de volgorde op koers / winst niet aan. Stond die
  volgorde nog gekozen, dan staat de lijst daar op naam en zegt de regel eronder dat.
- **Onthouden.** De volgorde op koers / winst blijft staan zoals de andere volgordes.
- **Wat blijft.** Zoeken, de keuzelijst, sorteren op de andere koppen, de koersregel, de
  signalen onder de naam en de beslissing.

## Grenzen

- Analyse beslist wat koers / winst is en wanneer zij niet zinvol is. Zij levert voor Mijn
  aandelen één indicator voor prijs, zoals zij dat voor kwaliteit doet. Rapportage rekent niet.
- Mijn aandelen leest alleen opgeslagen uitkomsten. Een prijs telt alleen bij de jaarcijfers
  waarop zij rust.
- Geen oordeel: een laag getal zegt niet dat het aandeel goedkoop is. De lijst kleurt en
  rangschikt niet op goed of slecht.

## Bronproef

Op 28 december 2026 om 18:04, na het bijwerken van alle koersen, in de opgeslagen uitkomst
van Prijs. Alle getallen rekenen met de slotkoers van 24 december.

De laatste kolom geeft de afgeronde rekenwaarden zonder status ter vergelijking. Voorbeelden van de weergave
in Prijs en achter ⋮ zijn ≈ 40,5 bij Alphabet, ≈ 12,6 bij Shell en ≈ 111 bij Sligro
(zie ook de [schermproef van 07i](../.archive/07i-gemiddelde-winst-per-aandeel/implementation/report.md)).

| Aandeel | Laatste jaarwinst | Gemiddelde winst (rekenwaarde) |
|---|---|---|
| Alphabet | 27,1 over 2025 | 40,5 over 2021–2025 |
| ASML | 48,4 over 2025 | 63,1 over 2021–2025 |
| Bank of America | 12,5 over 2025 | geeft Prijs niet bij een bank |
| Genuine Parts | 254,3 over 2025 | 19,0 over 2021–2025 |
| Ahold Delhaize | 14,6 over 2025 | 15,5 over 2021–2025 |
| Micron | 10,2 over 2026 | 44,7 over 2022–2026 |
| Netflix | 25,9 over 2025 | 41,0 over 2021–2025 |
| Nike | 15,9 over 2026 | 10,7 over 2022–2026 |
| Shell | 16,3 over 2025 | 12,6 over 2021–2025 |
| Sligro | 17,6 over 2024 | 111,1 over 2020–2024 |
| TotalEnergies | 14,6 over 2025 | 11,0 over 2021–2025 |
| Walt Disney | 24,2 over 2026 | 36,6 over 2022–2026 |

**Waarom de laatste jaarwinst.** Het is het getal dat ik elders ook zie en het bestaat voor
elk aandeel met een koers, ook voor de bank. De gemiddelde winst straft groei: Alphabet en
Netflix lijken er anderhalf keer zo duur door. Beide gaan mis bij een uitzonderlijk jaar, elk
bij een ander aandeel: Genuine Parts op de laatste jaarwinst, Sligro op de gemiddelde. Daarom
staat het boekjaar naast het getal en de gemiddelde koers / winst in het venster achter ⋮.

Van laag naar hoog: Micron 10,2 · Bank of America 12,5 · Ahold Delhaize 14,6 · TotalEnergies
14,6 · Nike 15,9 · Shell 16,3 · Sligro 17,6 · Walt Disney 24,2 · Netflix 25,9 · Alphabet 27,1 ·
ASML 48,4 · Genuine Parts 254,3. Ahold Delhaize staat vóór TotalEnergies: 14,608 tegen 14,612.

Bij TotalEnergies is de slotkoers van 28 december, maar rekent Prijs koers / winst met de
koers van 24 december. De winst staat in dollars en de wisselkoers van 28 december ontbrak.

De kolombreedtes van het voorbeeld zijn nagerekend in Inter, het lettertype van de app, op een
tabel van 1230 px. Deze waarden passen op één regel: “Koninklijke Ahold Delhaize NV”,
“Semiconductors & Semiconductor Equipment”, “2021–2022 en 2025”, “2025 · staat niet vast”,
“254,3” en “Houden · buiten je grens”. “2021–2025 · met voorbehoud” was met 180 px de breedste
tekst naast het rendement; zonder die woorden is dat 129 px. Tegenover de lijst van nu wint
de kolom Aandeel 23 px en Beslissing 28 px.

Op 28 december 2026 hebben vijf van de twaalf aandelen een voorbehoud bij het gemiddeld
rendement: Genuine Parts, Nike, Shell, TotalEnergies en Walt Disney.

## Acceptatietest eigenaar

1. Open Mijn aandelen op 1280 × 800 in Lijst als alle koersen aan de beurt zijn. Ik zie alle
   twaalf aandelen zonder scrollen, op naam. Wacht koers / winst bij een nieuwe koers nog op
   de aanvulling, dan zie ik “bezig met bijwerken”. Na de aanvulling verschijnen de uitkomsten
   vanzelf, zonder herladen of eerst Prijs te openen. De kolom Koers is weg. Naast het gemiddeld
   rendement staat Koers / winst met een getal en een boekjaar. Bij Sligro is dat boekjaar
   2024, bij Micron, Nike en Walt Disney 2026 en bij de andere acht 2025.
   Bank of America heeft een getal. Elke rij is één regel, behalve een rij
   met een signaal. Bij Genuine Parts, Nike, Shell, TotalEnergies en Walt Disney is het
   rendement gekleurd met een sterretje; “met voorbehoud” staat nergens meer naast de
   boekjaren. De cijfers van alle rendementen staan recht onder elkaar.
2. Vergelijk bij Netflix en TotalEnergies het getal in de lijst en de koersdag achter ⋮ met
   Prijs voor de winst over 2025. Beide komen overeen. Bij de gegevens van de bronproef zie
   ik bij TotalEnergies onder Koers de slotkoers van 28 december en onder Koers / winst
   14,6 op basis van 24 december omdat de wisselkoers van 28 december ontbreekt.
3. Klik op de kop Koers / winst. De getallen lopen op van boven naar beneden; bij de koersen
   van de bronproef is de volgorde die van de bronproef. Klik nogmaals: de volgorde is
   omgekeerd. Laad de pagina opnieuw: de volgorde staat er nog.
4. Open ⋮ bij Genuine Parts. Onder Rendement lees ik achter “Let op.” waarom het gemiddelde een
   voorbehoud heeft. Onder Koers lees ik de slotkoers met haar dag. Onder Koers / winst
   lees ik het getal uit de lijst over 2025 en de koers / winst op de gemiddelde winst over
   2021–2025. Bij Sligro zie ik achter ⋮ dezelfde schatting en afronding als op Prijs
   (≈ 111 bij de koersen van de bronproef). Bij Bank of America ontbreekt de zin over
   de gemiddelde winst.
5. De voetregel bevat de zin over het sterretje en de zin over koers / winst. De koersregel
   erboven is ongewijzigd.
6. Kies Per sector: de vlakken tonen ticker en koers zoals voorheen, en bij Shell het
   rendement gekleurd met een sterretje. Open de lijst op 390 px breed: de blokken tonen de
   koers en hetzelfde sterretje, en “Filter en sorteer” biedt koers / winst niet aan.
7. Een aandeel zonder koers of met verlies kan ik niet zelf oproepen. Als bewijs volstaat een
   browserproef van de bouwer met een notering zonder opgeslagen koers en een met een uitkomst
   die de analyse niet zinvol noemt. Die toont “nog geen koers” en “niet zinvol” in de lijst,
   beide onderaan bij sorteren, en de reden voluit achter ⋮.
