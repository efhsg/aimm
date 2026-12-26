# 07j · Volgde de koers de winst?

**Status:** accepted · [roadmap](../../../docs/roadmap.md)

## Resultaat

**Kwam de koersverandering uit winst of uit een andere koers / winst?** Op
**Prijs** vervangt deze vraag “Hoe verliep de koers?” boven de koersgrafiek.
Ik zie voor de gekozen periode drie dingen onder elkaar op dezelfde tijdas: de
koers, de jaarwinst per aandeel en koers / winst. Elk heeft zijn verandering
ernaast. Eén zin zegt waar de koersverandering vandaan kwam. Bij koers / winst
toont een grijze strook wat de laatste vijf jaareinden lieten zien.

Bij TotalEnergies in Parijs steeg de koers in het jaar tot 24 december 2026
met 41,9%. De jaarwinst per aandeel daalde van 6,69 naar 5,78 USD. Koers / winst
ging van 9,8 naar 14,6, hoger dan aan elk van de laatste vijf jaareinden
(6,4 tot 11,3). De kaart zegt: “De stijging kwam geheel uit een hogere
koers / winst. De winst daalde.” Ik weet dan welke aanname de koers draagt: de
winst moet nog groeien om deze prijs waar te maken.

De kaart vergelijkt met het begin van de periode en met eerdere jaareinden. Zij
zegt niet of het aandeel duur of goedkoop is. Dat volgt uit de vereiste groei
en de waardering verderop op de pagina.

De winst is de jaarwinst uit het jaarverslag. Bij TotalEnergies is dat op
24 december 2026 de winst over 2025, van een boekjaar dat bijna twaalf maanden
eerder eindigde. De markt kent dan al drie kwartalen van 2026. De kaart toont
daarom per dag welke jaarwinst telde en hoe oud de laatste is.

Ook na een aandelensplitsing kan ik de winst per aandeel vergelijken op
dezelfde basis als de koerslijn. In **Bekijk bedragen** zie ik het gemelde
bedrag en de toegepaste splitsingsfactor.

Deze stap vervangt het voorstel in de roadmap dat de winst in groepswinst en
aantal aandelen splitste, vanaf elk boekjaareinde. Die splitsing staat al bij
[11 · Kapitaalallocatie](../.archive/11-kapitaalallocatie/spec.md). De
periodekeuze van de kaart toont de verschillende beginpunten.

## Wat de kaart toont

Alles uit [07a](../.archive/07a-koersverloop/spec.md) en
[07e](../.archive/07e-uitkering-in-de-prijs/spec.md) blijft: de laatste
slotkoers, de periodekeuze met één jaar als begin, de verandering zonder en met
dividend, splitsingen, het begin van de notering, **Bekijk bedragen** en
Herkomst. Nieuw is:

- **Leeszin.** Eén regel naast de periodekeuze, volgens de tabel hieronder.
- **Koers.** De bestaande koerslijn, even hoog als nu. Links staat de
  verandering als grootste getal, met begin en einde en de verandering met
  dividend. Het bedrag van nu staat aan het lijneinde.
- **Winst per aandeel.** Een smalle strook onder de koers, met één vak per
  jaarwinst vanaf de dag dat zij bekend was. In elk vak staan het boekjaar en
  het bedrag in de valuta van het jaarverslag. Het laatste vak noemt ook hoeveel
  maanden geleden het boekjaar eindigde. Past de tekst niet, dan kort zij in tot
  boekjaar en bedrag. Links staat de verandering met begin en einde.
- **Koers / winst.** Een lijn per dag onder de strook. Een grijze strook loopt
  van de laagste tot de hoogste beschikbare koers / winst uit beide reeksen
  van de tegel over de laatste vijf boekjaareinden. Een jaareinde telt één
  keer mee als de verhouding op de winst van het jaar zelf, die van het jaar
  ervoor of beide vaststaan. Noem het aantal meegetelde jaareinden.
  Links staan de verandering, begin en
  einde, of koers / winst nu hoger of lager is dan aan elk van die jaareinden
  of ertussen ligt, en wat de grijze strook is, met haar grenzen. De as mag
  hoger dan nul beginnen; de beginwaarde staat dan bij de schaal.
- **Stippellijnen.** Op elke dag dat een nieuwe jaarwinst bekend werd, loopt
  een stippellijn door de drie delen. Daar begint een nieuw vak en verspringt
  koers / winst.
- **Aanwijzer.** De bestaande aanwijzer toont naast datum en koers ook
  koers / winst van die dag, ook bij aanraken en met de pijltjes. Wat het beeld
  betekent, staat in de leeszin en bij de getallen; aanwijzen is daarvoor niet
  nodig.
- **Verwijzing.** De kaart vermeldt altijd dat zij geen oordeel geeft over de
  hoogte van de prijs. Staat “Welke groei vraagt de koers?” op de pagina,
  dan linkt de regel naar die kaart.

Elk getal heeft een teken voor de richting dat ook zonder kleur leest. In de
grafieken staat geen andere tekst dan waarden en de vakken van de strook.

De leeszin vergelijkt de winst per aandeel in de koersvaluta. Bij verschillende
valuta noemt zij de koersvaluta en het effect van de wisselkoers als de winst
de koersbeweging helpt verklaren of de richting afwijkt van die in de
verslagvaluta. Bijvoorbeeld “De winst daalde in USD maar steeg in EUR door
de wisselkoers. Koers / winst daalde.”

| Koers | Winst per aandeel in koersvaluta | Koers / winst | Leeszin |
|---|---|---|---|
| steeg | steeg | steeg | De stijging kwam uit meer winst en uit een hogere koers / winst. |
| steeg | steeg | daalde | De stijging kwam geheel uit meer winst. Koers / winst daalde. |
| steeg | daalde | steeg | De stijging kwam geheel uit een hogere koers / winst. De winst daalde. |
| daalde | daalde | daalde | De daling kwam uit minder winst en uit een lagere koers / winst. |
| daalde | daalde | steeg | De daling kwam geheel uit minder winst. Koers / winst steeg. |
| daalde | steeg | daalde | De daling kwam geheel uit een lagere koers / winst. De winst steeg. |

Een getal dat afgerond 0,0% is, telt als gelijk gebleven; de bouwer kiest de
zin die dan klopt. De schetsen voor
[1 jaar](../../../docs/ontwerp/prijs-07j/totalenergies-1-jaar.html) en
[3 jaar](../../../docs/ontwerp/prijs-07j/totalenergies-3-jaar.html) tonen de vorm.

## Welke winst telt

- Gebruik de jaarwinst per aandeel en de voorbehouden uit
  [07](../.archive/07-huidige-prijs/spec.md). Bij een splitsing gebruikt de
  kaart de bestaande omrekening van Normalisatie naar de aandelenbasis van
  de koerslijn zodra die aantoonbaar is. Waar de tegel en de kaart voor
  dezelfde dag koers / winst op de jaarwinst tonen, zijn die waarden gelijk.
- Per boekjaar geldt de keuze van Normalisatie uit
  [07b](../.archive/07b-prijs-in-perspectief/spec.md). Bij tegenstrijdige
  versies telt alleen het bedrag dat het volgende verslag op dezelfde
  aandelenbasis bevestigt. Zonder uitsluitsel blijft dat jaar open met de reden.
  Een latere bevestiging verschuift de begindag van het gekozen bedrag niet.
- Op elke dag telt het nieuwste boekjaar waarvoor aantoonbaar een jaarverslag
  bekend is. Voor het vak en de stippellijn telt de datum van het pakket dat
  het gekozen bedrag meldde. Staat de winst niet vast, dan telt de eerste
  aantoonbare datum van het verslag over dat boekjaar.
  Bij de SEC is dat de indieningsdatum en bij ESEF de
  gemelde publicatiedatum. Ontbreekt die bij ESEF, gebruik dan de eerste
  registratie van dat pakket en vermeld “in het register sinds”. Dat bewijst
  wanneer het verslag uiterlijk bekend was. De publicatiedag blijft onzeker,
  ook voor de splitsingscontrole uit 07. Zonder bewijs blijft de betrokken
  vergelijking open.
- De strook toont de winst in de valuta van het jaarverslag. Staat de koers in
  een andere valuta, dan rekent koers / winst om met de wisselkoers van dezelfde
  dag. **Bekijk bedragen** toont voor begin en einde de winst in beide valuta
  en de wisselkoers. Bij positieve winsten geeft de winstfactor in koersvaluta
  maal de factor voor koers / winst de koersfactor. Elke factor is de eindwaarde
  gedeeld door de beginwaarde.
- Geen tussentijdse winst in deze stap. Begin en einde gebruiken zo een winst
  van vergelijkbare leeftijd. Toont de tegel koers / winst een winst over de
  laatste twaalf maanden uit [07d](../.archive/07d-winst-sinds-het-jaarverslag/spec.md),
  dan verwijst het laatste vak van de strook daarnaar.

## Als de vergelijking niet kan

De koerslijn en de verandering zonder en met dividend blijven altijd staan.

| Situatie | Wat ik zie |
|---|---|
| Aan het begin is nog geen jaarverslag aantoonbaar bekend | De strook begint bij het eerste bekende verslag, koers / winst bij de eerste berekenbare waarde. De leeszin en de veranderingen van winst per aandeel en koers / winst blijven open met de datum van dat verslag als reden |
| Het jaarverslag is bekend maar de winst staat niet vast | Het vak toont het boekjaar en de reden. De vorige winst telt niet door. Koers / winst is onderbroken tot de volgende vaststaande jaarwinst. Bij zo’n begin of einde blijven de leeszin en de veranderingen van winst per aandeel en koers / winst open |
| Verlies of geen winst in een jaar | Het vak toont het verlies of de nul. Koers / winst is over die dagen onderbroken. Bij zo’n begin of einde toont de kaart beide winstbedragen en zoals bij Groei de verandering in woorden, bijvoorbeeld “van verlies naar winst”, zonder percentage. De leeszin en de verandering van koers / winst blijven dan open |
| Minder dan drie bruikbare jaareinden | Geen grijze strook, met de reden bij koers / winst |
| Wisselkoers van een dag ontbreekt | Koers / winst is die dag onderbroken. Aan het begin of einde blijven dan ook de leeszin en de verandering van koers / winst open met de dag en het valutapaar. Een eerdere waarde op de tegel geldt alleen voor de daar vermelde datum |
| Aandelenbasis van koers en winst niet aantoonbaar gelijk | Het gemelde bedrag blijft zichtbaar. Koers / winst is op die dagen onderbroken, met de bestaande reden. Bij zo’n begin of einde blijven de leeszin en de veranderingen van winst per aandeel en koers / winst open |
| Begin en einde verschillen in verslagvaluta of winstbegrip (totaal of alleen voortgezette activiteiten) | Elk vak toont het eigen bedrag en de valuta. De winstverandering in verslagvaluta blijft open met de reden. Bij een ander winstbegrip blijven ook de leeszin en de verandering van koers / winst open. Bij alleen een valutawissel blijven die mogelijk als beide winsten in koersvaluta vaststaan |
| Kortere reeks of één koers | De bestaande melding uit 07a |

Op een telefoon staat elk getal boven zijn eigen grafiek en korten de vakken
van de strook in. Een bank of verzekeraar krijgt dezelfde kaart, want ook daar
bestaat koers / winst.

## Grenzen

Volg het [kwaliteitskader](../../../docs/theorie/kwaliteitskader.md), het
[kengetallenonderzoek](../../../docs/onderzoek/fundamentele-kengetallen.md#83-koers-of-winst-waardoor-verandert-het-getal)
en het [ontwerp](../../../docs/ontwerp/design.md). Werk het ontwerp bij: de
koerskaart krijgt een strook met jaarwinsten en een grafiek van koers / winst.

Analyse berekent koers / winst per dag, de vakken en de grenzen van de grijze
strook uit de opgeslagen jaarcijfers, koersen en wisselkoersen. Rapportage toont
die uitkomst. Het cijferpakket en “Bespreek deze kaart” dragen dezelfde
getallen, leeszin en voorbehouden. De tekstvorm noemt per periode de drie
veranderingen.

Geen nieuwe bron. De bronvolgorde blijft: passende directe standaardpost in XBRL
eerst, alleen bij ontbreken of bewezen ongeschiktheid een eenduidig onderbouwde
afleiding, anders open. Kwartaalwinst van een koersleverancier is geen XBRL en
telt niet. Geen regels per onderneming.

Niet in deze stap: de waarde per aandeel als lijn, percentages op de
periodeknoppen, een andere beginperiode dan één jaar, perioden korter dan één
jaar en een oordeel over duur of goedkoop. Binnen een jaar verandert de
jaarwinst niet; de kaart zou dan alleen de wisselkoers en koers / winst tonen.

Een uitgerekende lijn of band op de koersschaal is overwogen en afgevallen. De
koers als koers / winst gelijk was gebleven, vraagt uitleg voordat het beeld
leest. De kaart toont daarom alleen grootheden die de belegger al kent.

## Bronproef

Op 26 december 2026 nagerekend buiten AIMM. De winst per aandeel komt uit de
ESEF-bestanden van TotalEnergies in de gedeelde broncache
(`LEI:529900S21EQ1BO4ESM68`, begrip `ifrs-full:DilutedEarningsLossPerShare`).
Slotkoers, wisselkoers en dividend komen van EODHD (`TTE.PA`, `EURUSD.FOREX`).

| Boekjaar | Verwaterde winst per aandeel | Pakket in het ESEF-register sinds | Slotkoers aan het jaareinde | Koers / winst op het jaar zelf | op het jaar ervoor |
|---|---:|---|---:|---:|---:|
| 2020 | −2,90 USD | 28 maart 2023, als vergelijkend cijfer | | | |
| 2021 | 5,92 USD | 28 maart 2023, als vergelijkend cijfer | 44,63 EUR | 8,5 | verlies |
| 2022 | 7,85 USD | 28 maart 2023 | 58,65 EUR | 8,0 | 10,6 |
| 2023 | 8,67 USD | 2 april 2024 | 61,60 EUR | 7,8 | 8,7 |
| 2024 | 6,69 USD | 15 april 2025 | 53,37 EUR | 8,3 | 6,4 |
| 2025 | 5,78 USD | 7 april 2026 | 55,59 EUR | 11,3 | 9,8 |

De grijze strook loopt daarmee van 6,4 tot 11,3.

Twee versies van het verslag over 2022 melden 0,0785 en 7,85 USD.
Het verslag over 2023 bevestigt 7,85 USD (zie 07b). Op 26 december 2026 in
de levering nagegaan: het ESEF-register noemt beide versies met
`date_added` 28 maart 2023, de Britse met 7,85 USD om 11:22 en de Franse
met 0,0785 USD om 11:26, zonder publicatiedatum. De versie met 7,85 USD was
dus ruim vóór 27 december 2023 in het register. Laat de Loop dit via Opslag
bevestigen.

| Periode tot 24 december 2026 | Koers | Winst per aandeel | Koers / winst | Met dividend |
|---|---|---|---|---|
| 1 jaar, vanaf 24 december 2025 | 55,61 → 78,89 EUR · +41,9% | 2024 → 2025 · 6,69 → 5,78 USD · −13,6% | 9,8 → 14,6 · +49,2% | 3,45 EUR · +48,1% |

De wisselkoers was 1,1785 USD per EUR op 24 december 2025 en 1,0705 op
24 december 2026. In EUR daalde de winst over één jaar 4,9%.
Voor de Franse pakketten over 2024 en 2025 vermeldt het ESEF-register ook
de publicatiedata 31 maart 2025 en 27 maart 2026. Vanaf die dagen telt
de nieuwe jaarwinst. De tabel hierboven noemt de latere registratiedata.
Koers / winst verspringt van 13,6 op 26 maart naar 15,6 op 27 maart 2026.
Op 2 en 7 april 2026 is zij respectievelijk 15,8 en 15,9.

Voor 3 jaar telt volgens 07a de eerste handelsdag vanaf 24 december 2023,
dus 27 december 2023. De schets begint op 22 december en toont alleen de vorm.
Bij het tweede punt op 27 december zijn circa 62,5 EUR en een koers / winst
van circa 8,8 af te lezen. De winst daalde van 7,85 USD (2022) naar 5,78 USD
(2025), met 26,4%. De leeszin blijft dezelfde als bij 1 jaar. Gebruik voor
de precieze veranderingen, ook met dividend, de levering vanaf 27 december.

De leeftijd van de winst bepaalt hier de uitkomst. De aangepaste kwartaalwinst
van EODHD over de laatste twaalf maanden steeg in het laatste jaar van 7,07 naar
10,89 USD. Daarmee zou de leeszin omkeren. AIMM gebruikt die cijfers niet. De
proef laat zien waarom het laatste vak de leeftijd noemt.

Laat de Loop dezelfde uitkomsten via Opslag, Normalisatie en Analyse tonen en
het verschil met deze tabellen verklaren. Bewijs daarnaast in het bouwverslag
vijf andere gevallen:

- Netflix (`NFLX.US`), 3 jaar met de splitsing binnen de periode. Op
  17 november 2025 kreeg de belegger tien aandelen voor één. De toen bekende
  winst over 2024 van 19,83 USD is op de basis van de koerslijn 1,983 USD
  per aandeel. Afgerond is dat de 1,98 USD die het verslag over 2025
  later voor 2024 vermeldt (zie de bronproef van 07).
- een onderneming met koers en winst in dezelfde valuta, zoals Ahold Delhaize;
- een onderneming met SEC-cijfers en een gebroken boekjaar, zoals Walmart;
- een periode met een verliesjaar aan het begin of binnen de periode;
- een bank of verzekeraar.

Voor het begin van 5 en 10 jaar heeft AIMM bij TotalEnergies geen eerder
verslag in deze levering. De strook en koers / winst beginnen dan later.
Het bouwverslag noemt de eerste dag en de reden.

## Acceptatietest eigenaar

Gebruik voor TotalEnergies de levering uit de bronproef met slotkoers en
wisselkoers op 24 december 2026.

1. Open TotalEnergies (`TTE.PA`) → Prijs, 1 jaar. De kaart heet “Volgde de
   koers de winst?”. Ik zie de koers, de strook met jaarwinsten en
   koers / winst onder elkaar. De leeszin is “De stijging kwam geheel uit een
   hogere koers / winst. De winst daalde.” De strook heeft twee vakken: winst
   2024 met 6,69 USD en winst 2025 met 5,78 USD en haar leeftijd. Koers / winst
   aan het einde is gelijk aan de tegel koers / winst op de jaarwinst en ligt
   boven de grijze strook van 6,4 tot 11,3.
2. Open **Bekijk bedragen**. De winst staat er in USD en in EUR, met beide
   wisselkoersen. De winst daalde in USD met 13,6% en na omrekening in EUR
   met 4,9%. Met de stijging van koers / winst van 49,2% verklaart dat de
   koersstijging van 41,9%.
3. Kies 3 jaar. De eerste koers is van 27 december 2023. De strook heeft
   vier vakken, van 2022 met 7,85 USD tot en met 2025. Drie
   stippellijnen lopen door alle delen, telkens in het voorjaar. Koers / winst
   ligt tot begin 2026 grotendeels in de grijze strook, zakt eind 2024 kort
   eronder en komt er in 2026 boven. Vanaf 31 maart 2025 telt de winst over
   2024. Het laagste punt in april 2025 ligt binnen de strook, op 9 april
   bij 7,9. Vanaf 27 maart 2026 telt de winst over 2025. Wijs een dag aan
   om de datum, de koers en koers / winst van die dag te zien.
4. Kies 5 jaar en 10 jaar. De koerslijn en haar verandering blijven staan. De
   strook en koers / winst beginnen later. De leeszin is open met de reden.
5. Open Ahold Delhaize (`AD.AS`): koers en winst staan in dezelfde valuta en de
   winstfactor maal de factor voor koers / winst geeft de koersfactor. Open Walmart
   (`WMT.US`) en een bank. De kaart werkt daar ook.
   Kies bij Netflix (`NFLX.US`) 3 jaar. Aan weerszijden van 17 november 2025
   staat in hetzelfde vak 1,98 USD voor 2024. **Bekijk bedragen** toont
   de gemelde 19,83 USD en de deling door tien.
6. Bekijk in de Loop-proef een onderneming met een verliesjaar. Het vak toont
   het verlies en koers / winst is over die dagen onderbroken.
7. Bekijk de kaart op een telefoon en zonder kleur. Elk getal staat boven zijn
   grafiek. Aanraken toont dezelfde aanwijzer. Open “Bespreek deze kaart” en
   controleer dat het gesprek dezelfde drie getallen en dezelfde leeszin kent.
8. Controleer de plaats van 07j in de roadmap en dat de kaart nergens zegt of
   het aandeel duur of goedkoop is.
