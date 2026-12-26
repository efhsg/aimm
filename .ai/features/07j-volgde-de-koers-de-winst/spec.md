# 07j · Volgde de koers de winst?

**Status:** concept · [roadmap](../../../docs/roadmap.md)

## Resultaat

**Kwam de koersverandering uit winst of uit een andere waardering?** Op
**Prijs** vervangt deze vraag “Hoe verliep de koers?” boven de koersgrafiek.
Ik zie voor de gekozen periode in één regel de koersverandering, de verandering
van de winst per aandeel en de verandering van koers / winst. Eén zin zegt waar
de verandering vandaan kwam. In de grafiek loopt naast de koers een
**winstspoor**: de koers als koers / winst gelijk was gebleven aan het begin.

Bij TotalEnergies in Parijs steeg de koers in het jaar tot 24 december 2026
met 41,9%. De laatst gepubliceerde jaarwinst per aandeel daalde in euro met 4,9%.
Koers / winst ging van 9,8 naar 14,6. De kaart zegt: “De stijging kwam geheel
uit een hogere waardering. De winst daalde.” Ik weet dan welke aanname de koers
draagt: de winst moet nog groeien om deze prijs waar te maken.

De kaart vergelijkt met het begin van de periode. Zij zegt niet of het aandeel
duur of goedkoop is. Dat volgt uit koers / winst in perspectief, de vereiste
groei en de waardering verderop op de pagina.

De winst is de jaarwinst uit het jaarverslag. Bij TotalEnergies is dat op
24 december 2026 de winst over 2025, van een boekjaar dat bijna twaalf maanden
eerder eindigde. De markt kent dan al drie kwartalen van 2026. De kaart toont
daarom altijd over welk boekjaar de winst gaat en sinds wanneer zij bekend is.

Deze stap vervangt het voorstel in de roadmap dat de winst in groepswinst en
aantal aandelen splitste, vanaf elk boekjaareinde. Die splitsing staat al bij
[11 · Kapitaalallocatie](../.archive/11-kapitaalallocatie/spec.md). De
periodekeuze van de kaart toont de verschillende beginpunten.

## Wat de kaart toont

Alles uit [07a](../.archive/07a-koersverloop/spec.md) en
[07e](../.archive/07e-uitkering-in-de-prijs/spec.md) blijft: de laatste
slotkoers, de periodekeuze, de verandering zonder en met dividend, splitsingen,
het begin van de notering, **Bekijk bedragen** en Herkomst. Nieuw is:

- **Antwoordregel.** Koers = winst per aandeel × waardering. Elk getal heeft
  zijn verandering in procenten, zijn begin en einde en een teken voor de
  richting dat ook zonder kleur leest. Bij de winst staat van welk boekjaar
  naar welk boekjaar. Bij de waardering staat “koers / winst” met begin en einde.
- **Leeszin.** Eén regel onder de antwoordregel, volgens de tabel hieronder.
- **Leeftijd van de winst.** Eén regel met het boekjaar van de laatste winst en
  de dag sinds wanneer zij bekend is.
- **Grafiek.** De slotkoers als doorgetrokken lijn en het winstspoor als
  streeplijn, op een verhoudingsschaal: gelijke afstand is gelijk percentage.
  Het winstspoor verspringt op de dag dat een nieuwe jaarwinst bekend is. Het
  vlak tussen beide lijnen is de verandering van de waardering. De legenda
  noemt het “verschil in waardering sinds het begin”; in het vlak staat geen
  tekst. Aan het lijneinde staat bij de koers het bedrag met koers / winst
  van nu, bij het winstspoor alleen de koers / winst van het begin. Het
  winstspoor krijgt geen bedrag: het is geen waarde en geen koersdoel.
- **Aanwijzer.** De bestaande aanwijzer toont naast datum en koers ook
  koers / winst van die dag, ook bij aanraken en met de pijltjes. Is
  koers / winst die dag open, dan toont hij alleen datum en koers. Wat het
  beeld betekent, staat in de leeszin en de legenda; aanwijzen is daarvoor
  niet nodig.
- **Verwijzing.** Eén vaste regel: de kaart vergelijkt met het begin en geeft
  geen oordeel over de hoogte van de prijs, met een link naar “Welke groei
  vraagt de koers?”.

| Koers | Winst per aandeel | Koers / winst | Leeszin |
|---|---|---|---|
| steeg | steeg | steeg | De stijging kwam uit meer winst en uit een hogere waardering. |
| steeg | steeg | daalde | De stijging kwam geheel uit meer winst. De waardering daalde. |
| steeg | daalde | steeg | De stijging kwam geheel uit een hogere waardering. De winst daalde. |
| daalde | daalde | daalde | De daling kwam uit minder winst en uit een lagere waardering. |
| daalde | daalde | steeg | De daling kwam geheel uit minder winst. De waardering steeg. |
| daalde | steeg | daalde | De daling kwam geheel uit een lagere waardering. De winst steeg. |

Een getal dat afgerond 0,0% is, telt als gelijk gebleven; de bouwer kiest de
zin die dan klopt. De schetsen voor
[1 jaar](../../../docs/ontwerp/prijs-07j/totalenergies-1-jaar.html) en
[3 jaar](../../../docs/ontwerp/prijs-07j/totalenergies-3-jaar.html) tonen de vorm,
met de aanwijzer op één dag als voorbeeld.

## Welke winst telt

- Dezelfde winst per aandeel als onder koers / winst op de jaarwinst uit
  [07](../.archive/07-huidige-prijs/spec.md), met dezelfde aandelenbasis,
  splitsingsregels en voorbehouden. Koers / winst aan het einde is gelijk aan
  de tegel koers / winst op de jaarwinst van dezelfde dag.
- Op elke dag telt de laatste jaarwinst die toen bekend was. Een winst telt
  nooit vóór de dag waarop zij bekend werd. Is die dag niet vast te stellen,
  dan beslist de bouwer met bronbewijs; anders blijft de vergelijking open.
- Staat de winst in een andere valuta dan de koers, dan rekent AIMM haar om
  met de wisselkoers van dezelfde dag. De antwoordregel toont de winst in de
  koersvaluta. **Bekijk bedragen** toont haar ook in de valuta van het
  jaarverslag, met beide wisselkoersen.
- De drie veranderingen vermenigvuldigen onafgerond tot de koersverandering.
- Geen tussentijdse winst in deze stap. Begin en einde gebruiken zo een winst
  van vergelijkbare leeftijd. Toont de tegel koers / winst een winst over de
  laatste twaalf maanden uit [07d](../.archive/07d-winst-sinds-het-jaarverslag/spec.md),
  dan verwijst de regel over de leeftijd daarnaar.

## Als de vergelijking niet kan

De koerslijn en de verandering zonder en met dividend blijven altijd staan.

| Situatie | Wat ik zie |
|---|---|
| Verlies of geen winst aan het begin of het einde | Antwoordregel en leeszin open, met de reden en de winst per aandeel |
| Verliesjaar binnen de periode | Het winstspoor is over dat jaar onderbroken |
| Aan het begin is nog geen jaarwinst bekend | Open, met de dag vanaf wanneer de vergelijking kan |
| Wisselkoers van begin of einde ontbreekt | Open, met de dag en het valutapaar |
| Aandelenbasis van koers en winst niet aantoonbaar gelijk | Open, met de bestaande reden |
| Kortere reeks of één koers | De bestaande melding uit 07a |

Een bank of verzekeraar krijgt dezelfde kaart, want ook daar bestaat koers / winst.

## Grenzen

Volg het [kwaliteitskader](../../../docs/theorie/kwaliteitskader.md), het
[kengetallenonderzoek](../../../docs/onderzoek/fundamentele-kengetallen.md#83-koers-of-winst-waardoor-verandert-het-getal)
en het [ontwerp](../../../docs/ontwerp/design.md). Werk het ontwerp bij: de
koerskaart krijgt een verhoudingsschaal, een tweede lijn en een vlak.

Analyse berekent de splitsing en het winstspoor uit de opgeslagen jaarcijfers,
koersen en wisselkoersen. Rapportage toont die uitkomst. Het cijferpakket en
“Bespreek deze kaart” dragen dezelfde getallen, leeszin en voorbehouden. De
tekstvorm noemt per periode de drie veranderingen.

Geen nieuwe bron. De bronvolgorde blijft: passende directe standaardpost in XBRL
eerst, alleen bij ontbreken of bewezen ongeschiktheid een eenduidig onderbouwde
afleiding, anders open. Kwartaalwinst van een koersleverancier is geen XBRL en
telt niet. Geen regels per onderneming.

Niet in deze stap: koers / winst van toen en nu op de gemiddelde winst, de
waarde per aandeel als lijn, percentages op de periodeknoppen, een andere
beginperiode dan één jaar, perioden korter dan één jaar en een oordeel over
duur of goedkoop. Binnen een jaar verandert de
jaarwinst niet; de kaart zou dan alleen de wisselkoers en de waardering tonen.

## Bronproef

Op 26 december 2026 nagerekend buiten AIMM. De winst per aandeel komt uit de
ESEF-bestanden van TotalEnergies in de gedeelde broncache
(`LEI:529900S21EQ1BO4ESM68`, begrip `ifrs-full:DilutedEarningsLossPerShare`).
Slotkoers, wisselkoers en dividend komen van EODHD (`TTE.PA`, `EURUSD.FOREX`).

| Boekjaar | Verwaterde winst per aandeel | Pakket in het ESEF-register sinds |
|---|---:|---|
| 2020 | −2,90 USD | 28 maart 2023, als vergelijkend cijfer |
| 2021 | 5,92 USD | 28 maart 2023, als vergelijkend cijfer |
| 2022 | 7,85 USD | 28 maart 2023 |
| 2023 | 8,67 USD | 2 april 2024 |
| 2024 | 6,69 USD | 15 april 2025 |
| 2025 | 5,78 USD | 7 april 2026 |

| Periode tot 24 december 2026 | Koers | Winst per aandeel | Koers / winst | Met dividend |
|---|---|---|---|---|
| 1 jaar, vanaf 24 december 2025 | 55,61 → 78,89 EUR · +41,9% | 2024 → 2025 · 5,68 → 5,40 EUR · −4,9% | 9,8 → 14,6 · +49,2% | 3,45 EUR · +48,1% |
| 3 jaar, vanaf 22 december 2023 | 62,30 → 78,89 EUR · +26,6% | 2022 → 2025 · 7,13 → 5,40 EUR · −24,2% | 8,7 → 14,6 · +67,2% | 9,79 EUR · +42,3% |

De wisselkoers was 1,1785 USD per EUR op 24 december 2025, 1,1014 op
22 december 2023 en 1,0705 op 24 december 2026. In USD daalde de winst over één
jaar 13,6%. Op 7 april 2026 verspringt het winstspoor: koers / winst was 13,7 op
2 april en 15,9 op 7 april, bij een koers van 79,42 en 79,26 EUR.

De leeftijd van de winst bepaalt hier de uitkomst. De aangepaste kwartaalwinst
van EODHD over de laatste twaalf maanden steeg in dezelfde periode van 7,07 naar
10,89 USD. Daarmee zou de leeszin omkeren. AIMM gebruikt die cijfers niet. De
proef laat zien waarom de regel over de leeftijd nodig is.

Laat de Loop dezelfde uitkomsten via Opslag, Normalisatie en Analyse tonen en
het verschil met deze tabel verklaren. Bewijs daarnaast in het bouwverslag:

- een onderneming met koers en winst in dezelfde valuta, zoals Ahold Delhaize;
- een onderneming met SEC-cijfers, zoals Walmart of Netflix;
- een periode met een verliesjaar aan het begin of binnen de periode;
- een bank of verzekeraar.

Over 5 en 10 jaar is bij TotalEnergies aan het begin geen gepubliceerde
jaarwinst bekend. De splitsing blijft dan open; het bouwverslag noemt de reden.

## Acceptatietest eigenaar

1. Open TotalEnergies (`TTE.PA`) → Prijs, 1 jaar. De kaart heet “Volgde de
   koers de winst?”. De antwoordregel toont een stijging van de koers, een
   daling van de winst van 2024 naar 2025 en een stijging van koers / winst.
   De leeszin is “De stijging kwam geheel uit een hogere waardering. De winst
   daalde.” Eronder staat dat de winst over 2025 gaat en sinds wanneer zij
   bekend is. Koers / winst aan het einde is gelijk aan de tegel koers / winst
   op de jaarwinst.
2. Open **Bekijk bedragen**. De winst per aandeel is 6,69 USD over 2024 en
   5,78 USD over 2025, met beide wisselkoersen. De drie veranderingen
   vermenigvuldigen tot de koersverandering.
3. Kies 3 jaar. Het winstspoor verspringt drie keer, telkens in het voorjaar.
   In het vlak staat geen tekst; de legenda noemt het “verschil in waardering
   sinds het begin”. Bij het winstspoor staat geen bedrag. Wijs een dag aan:
   ik zie de datum, de koers en koers / winst van die dag.
4. Kies 5 jaar en 10 jaar. De koerslijn en de verandering blijven staan. De
   splitsing is open met de reden.
5. Open Ahold Delhaize (`AD.AS`). Er staat geen wisselkoers. Open een bank.
   De kaart werkt daar ook.
6. Bekijk de kaart op een telefoon en zonder kleur. Aanraken toont dezelfde
   aanwijzer. Open “Bespreek deze kaart”
   en controleer dat het gesprek dezelfde drie getallen en dezelfde leeszin kent.
7. Controleer de plaats van 07j in de roadmap en dat de kaart nergens zegt of
   het aandeel duur of goedkoop is.
