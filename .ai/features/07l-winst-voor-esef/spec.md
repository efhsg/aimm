# 07l · Winst vóór ESEF

**Status:** accepted · na [07k](../.archive/07k-koers-over-een-isin-wissel/spec.md) op de [roadmap](../../../docs/roadmap.md)

## Resultaat

**Ging het bedrijf van verlies naar winst terwijl de koers steeg?** Op **Prijs → Volgde de koers de winst?**
zie ik de toen bekende jaarwinst per aandeel ook over jaren vóór het eerste ESEF-boekjaar als een
SEC/XBRL-jaarverslag van dezelfde onderneming op dezelfde grondslag dat bewijst.
Dit geldt ook voor banken en verzekeraars.
Op 27 december 2026 heeft Erwin dit gebruik goedgekeurd. De eerdere beperking van 07k
tot bewijs van de aandeleneenheid vervalt hiervoor. Volg het [ontwerp](../../../docs/ontwerp/design.md)
en de periode-, valuta- en verliesregels van [07j](../.archive/07j-volgde-de-koers-de-winst/spec.md).

## Bronproef

Shell Amsterdam, levering 105 op 27 december 2026. De [liveproef](../../bugfix/.archive/shell-lange-lijn-wacht-op-firds/report.md)
bewijst de doorlopende koers. De opgeslagen 20-F over 2020 (SEC 0001306965-21-000025,
ingediend 11 maart 2021) meldt rechtstreeks in IFRS/XBRL
`DilutedEarningsLossPerShareFromContinuingOperations` van −2,78 USD.
Het ESEF-verslag over 2021 bevestigt dit over 2020 maar staat pas sinds 15 maart 2022
in het register. Nu ontbreekt de SEC-publicatie in de winststrook, terwijl de
aandelenwissel dezelfde publicatie al gebruikt. De kaart beweert onterecht dat op
24 december 2021 geen verslag aantoonbaar bekend was.

De SEC-indieningen vermelden ook XBRL over 2017, 2018 en 2019, ingediend op
15 maart 2018, 14 maart 2019 en 12 maart 2020. De lijst alleen bewijst geen bedrag.
Van twaalf ondernemingen met een actuele levering had er bij de nulmeting één
al een gekoppeld verslag vóór ESEF. Dit zegt niets over de dekking na verversen.

## Bewijs per doel en grens per bron

| Doel | Nodig en herkomst | Wat staat vast en wat blijft open |
|---|---|---|
| Historische winst | SEC-indieningen voor identiteit, formulier, versie, boekjaar en indieningsdag. SEC/XBRL voor grondslag, periode, begrip, activiteiten, bedrag, valuta en aandeel. ESEF voor aansluiting | Shell 2020 bewezen. Zoek ook oudere relevante XBRL-jaarverslagen binnen de koershistorie. Alleen een aantoonbaar passend feit telt vanaf de eigen indiening. |
| Prijs en koers/winst | Bestaande slotkoers en splitsingen uit EODHD, handelsdagen en ISIN uit FIRDS, omruilbewijs uit de verslagen en bestaande dagwisselkoers | Voor Shell is de overgang één op één bewezen. Bij ontbrekende omrekening of aandelenbasis blijft het afhankelijke cijfer open. Bij verlies of nul is koers/winst niet zinvol. |
| Kwaliteit | Bestaande ESEF-jaarrekeningen met onder meer resultaten, balans en kasstromen | Een losse winst per aandeel bewijst geen rendement op kapitaal of kasdekking. Behoud dekking, tekortmeldingen en oordeel. |

## Afspraken

- Laat de normale opvraag, verversing en verwerking van bewaarde leveringen werken zonder
  handwerk. Benut het al aanwezige verslag ook zonder nieuwe opvraag. Haal aanvullende
  jaarverslagen via de bestaande centrale bronlevering op. Bewaar origineel en vindplaats.
  Begrens de zoekvraag tot boekjaren die de grafiek kunnen veranderen, inclusief de
  laatst bekende winst bij aanvang. Geen tweede opvraag voor hetzelfde bewijs.
- Gebruik de bestaande normalisatie van jaarwinst per aandeel. Directe passende standaardpost
  eerst. Alleen bij ontbreken of bewezen ongeschiktheid daarvan een eenduidig onderbouwde
  afleiding volgens de bestaande regels. Anders open. Houd bronvelden en taxonomiekoppelingen
  bij de bronlezers en configuratie. Eén betekenis en één analyse voor alle ondernemingen,
  zonder vaste namen, ISIN's, jaartallen of bronkeuze in de analyse.
- Bewijs de identiteit en gelijke grondslag met de bestaande koppeling en controle
  van overlappende cijfers. Bewaak ook bij eerdere jaren continuïteit van onderneming,
  aandelenbasis, splitsingen en soort winst. Geen ADR-bedrag voor een gewoon aandeel.
  Een vergelijkend cijfer uit een later verslag levert geen eerdere publicatiedag.
  Laat een SEC-jaar geen ESEF-jaar vervangen. Behoud het onafhankelijke bewijs voor 07k.
- Volg 07j en 07b bij correcties en strijdige versies. Bewaar afwijkend bewijs, benoem
  ontbrekende of strijdige gegevens en de getroffen periode. Trek bij een bekend maar
  onbruikbaar nieuw verslag geen oude winst door. Bij een bronstoring blijft eerder
  bewezen informatie met herkomst beschikbaar. Geen stil overschrijven of nul invullen.
- Laat grafiek, bedragen, toelichting, herkomst en het bij de kaart behorende cijferpakket
  dezelfde uitkomst gebruiken. Benoem de SEC-indiening en activiteitengrondslag.
  Een verlies toont wat er met de winst gebeurde. Schrijf de koersstijging dan niet
  in percentages toe aan winstgroei of een veranderde waardering.

## Acceptatietest eigenaar

1. Open Shell Amsterdam, **Prijs → 5 jaar**. Bij slot 24 december 2026 blijft de koers
   19,438 → 45,805 EUR (+135,6% zonder dividend). Begin 24 december 2021 toont 2020,
   −2,78 USD. Einde toont 2025, 3,00 USD. Lees “van verlies naar winst”, zonder
   groeipercentage. Koers/winst begint als niet zinvol en eindigt op 16,3.
   Geen verzonnen lijn of factor over het verlies. Controleer de 20-F en de datum bij de bedragen.
2. Controleer vóór en op 11 maart 2021. De winst over 2020 telt pas vanaf de indiening
   en stopt op 10 maart 2022 bij de [20-F over 2021](https://www.sec.gov/Archives/edgar/data/1306965/000130696522000012/0001306965-22-000012-index.htm).
   Van 10 tot en met 14 maart toont de strook boekjaar 2021 en legt uit dat het ESEF-bedrag
   pas vanaf de registratie op 15 maart aantoonbaar bekend is. Tot dan blijven winst en koers/winst open.
   Controleer 10 jaar en Alles ook na verversen en heropenen.
   Leg per gevonden ouder jaar vast welk bewijs telt of wat ontbreekt. Op 27 december
   2016 ontbreekt in de bronproef toen bekend XBRL. Laat dat begin open.
3. Vergelijk 1 en 3 jaar, de koersen van alle perioden, aandeleneenheid en kwaliteit
   met de nulmeting. Verklaar elk verschil. Controleer bij een bank of verzekeraar met een
   SEC-jaarverslag van vóór ESEF welk bedrag telt of welk bewijs ontbreekt. Controleer ook een
   onderneming zonder passend SEC-bewijs. Herhaal met ontbrekend of tegenstrijdig bewijs
   en controleer dat alleen de afhankelijke uitkomst verandert.
4. Rapporteer per criterium permanent, generiek, robuust en voldoende de uitkomst en
   concrete brondekking, beperkingen en gevolgen voor het oordeel. Volg de testregels van AIMM.

## Grens

Geen handmatige reconstructie uit pdf, webtekst, analistenschattingen of kwartalen.
Geen nieuwe leverancier, uitbreiding van het kwaliteitsoordeel of herberekening van
andere modellen voor extra jaren. Stop zodra meer detail de prijsvergelijking of
het vertrouwen daarin niet verandert. Wijzigingen in veldnamen horen in de koppelingen.
Een nieuw bestandsformaat of gewijzigde economische betekenis kan aanpassing van de lezer vragen.
