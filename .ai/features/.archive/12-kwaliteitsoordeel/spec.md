# 12 · Kwaliteitsoordeel

**Status:** accepted · [roadmap](../../../../docs/roadmap.md)

## Resultaat

Hoe sterk is deze onderneming en wat zou dat oordeel veranderen? Vanaf Verdienkracht
kan ik voor een reguliere onderneming in één gesprek een onderbouwd kwaliteitsoordeel
vragen. Het is een herkenbare interpretatie door Duiding. De sterkte van de onderneming
en de bewijskracht van de conclusie zijn twee afzonderlijke vragen.

Bij Ahold Delhaize kan ik bijvoorbeeld concluderen dat het bedrijf zijn kapitaal
winstgevend inzet, terwijl de bescherming tegen prijsconcurrentie onzeker is.
Klanten gebruiken het loyaliteitsprogramma. Of zij ook zonder korting blijven, is open.
De hogere winst per aandeel komt vooral door minder aandelen. Dat is geen bewijs dat
het bedrijf klanten beter vasthoudt. Een ander oordeel kan ook, als het bewijs het draagt.

## Wat de belegger kan doen

- Op Verdienkracht herken ik de ingang **Kwaliteitsoordeel**. Eén keuze zet de vraag
  met de relevante bestaande kaarten klaar. Ik zie vooraf welke onderneming, periode,
  cijfers en eventuele passages meetellen. Ik hoef geen losse gesprekken samen te voegen.
  Alleen uitdrukkelijk verzenden start een beurt. Zonder gesprek blijft alles bruikbaar.
- Ik krijg één korte conclusie met de doorslaggevende reden, de kwetsbaarheid en apart
  hoe stevig het bewijs is en waarom. Onbekend is geen zwakte. Bij onvoldoende bewijs
  blijft de conclusie begrensd, met wat wel is aangetoond en wat ontbreekt.
- De specialist legt uit wat klanten aan dit bedrijf hebben, welke alternatieven ze
  hebben en wat daarvan zichtbaar is in marge en rendement op kapitaal. Verbind de
  verklaring met kas tegenover winst en de dekking van rente en aflopende schuld.
  Weeg waar relevant herinvestering en de verdeling van kapitaal mee. Onderscheid de groei
  van de onderneming van het effect van het aantal aandelen.
  Gebruik per kaart de vergelijkbare jaren die de kaart toont. Noem de periode,
  grenzen, schattingen en onzekerheden bij de conclusie die ze raken.
- Ik lees de sterkste plausibele andere verklaring of het sterkste tegenbewijs,
  wat beide verklaringen kan dragen en welke concrete waarneming in een volgend
  verslag het oordeel zou veranderen, inclusief de richting. Ontbreekt die waarneming
  in de meegestuurde gegevens, benoem dat en geef waar mogelijk ook een signaal
  dat ik nu al kan volgen. Geen lijst losse ratio’s,
  score, automatisch koersoordeel, groeiprognose of koopadvies.
- Ik kan vanuit het antwoord de gebruikte cijfers en hun Herkomst controleren en bij
  elke dragende uitspraak over het verslag de bijbehorende passage terugvinden.
  Waarneming, interpretatie en voorwaarde blijven onderscheiden. Bij heropenen
  blijven de oorspronkelijke onderbouwing en periode herkenbaar.

## Grenzen

Volg het [kwaliteitskader](../../../../docs/theorie/kwaliteitskader.md), de
[architectuur](../../../../CLAUDE.md#architectuur) en het [ontwerp](../../../../docs/ontwerp/design.md).
Werk het ontwerp bij. Het tabblad Overzicht valt buiten deze stap.
Geen nieuwe bron, berekening, tekstextractie of automatisch oordeel
in modus 1. Gebruik uitsluitend wat de belegger via de bestaande kaarten meestuurt.
De klantvraag blijft de [kaart van 08](../08-klant-en-concurrentie/spec.md)
binnen Duiding. Alleen daar kan verslagbewijs met vindplaats meekomen. Stap 12 geeft
geen eigen toestemming om XBRL-tekstblokken te lezen of als invoer voor cijfers te gebruiken.
Bij ontbrekend tekstbewijs geen citaat of verondersteld klantvoordeel. Een gesprek
haalt niets op. De prijs is geen voorwaarde. De losse klantvraag van 08 blijft zonder
eindoordeel werken. Banken en verzekeraars houden hun eigen model buiten deze stap.

## Bronproef

Ahold Delhaize, AD.AS, 2021–2025 via Opslag. Bedragen in miljoenen EUR.
De cijfers zijn op de oorspronkelijke levering nagerekend en de passages in 08 gecontroleerd.

| Waarneming | Hoe ver het bewijs reikt |
|---|---|
| Annual Report 2025, p. 27, *Growing loyalty through personalization*, meer dan één miljoen Premium-abonnees, 80% loyaliteitsomzet als ambitie voor 2028. P. 68, *Competitive environment*, sterkere concurrentiedruk. | Gebruik van één programma en een doel. De passages laten open of klanten ook bij minder korting verlengen. Blijven verlengingen dan op peil, dan wordt klantbinding als verklaring sterker. |
| Kostprijs per 100 omzet 72,64 → 73,46. Marge 2025 3,8%. Rendement op kapitaal 10,6%, gemiddeld 10,1%. | Het rendement is meetbaar. De oorzaak volgt niet uit de kostprijs. Een dalende marge bij aanhoudende concurrentiedruk in het volgende boekjaar zou het vertrouwen in bescherming tegen prijsdruk verzwakken. |
| Winst voor de moeder +0,8%, winst per aandeel +15,2%, geschat effect van minder aandelen +14,3% over de periode. | Vrijwel alle groei per aandeel komt uit de verdeling. Of inkoop gunstig geprijsd was, blijft open. |
| Kas 9.940 tegenover 10.694 groepswinst over vijf jaren, circa 93%. In 2021 en 2022 respectievelijk 64% en 70%, over 2023–2025 samen 114%. | Zelfs met 598 mogelijke extra ontvangsten blijft de kas over vijf jaar onder de winst. In de laatste drie jaar samen lag de kas juist boven de winst. |
| Bedrijfsresultaat 3.542 tegenover rentelast 815 in 2025, dekking 4,3 keer. Kas 3.605. Binnen een jaar vervalt hoogstens 12.591 aan financiering. | De rentedekking staat vast. De bovengrens omvat ook handels- en overige schulden en bewijst geen kastekort. Een zekere ondergrens ontbreekt. |

Tegenproef uit 08 bij Apple. De onderzochte SEC-levering geeft geen bruikbaar
klantbewijs. De financiële onderbouwing blijft beschikbaar. Bij Shell ontbreekt
de kostprijs en zijn er wel passages, waaronder het concurrentierisico op p. 126.

## Acceptatietest eigenaar

1. Kies bij Ahold vijf jaren zonder eerst Prijs te openen. Controleer de klaargezette
   onderbouwing en verstuur. Toets in een echte specialistbeurt de kern van de bronproef:
   gebruik en tegenbewijs met vindplaats, rendement, winst per aandeel tegenover
   onderliggende winst, de omslag in kas tegenover winst en onzekere schulddekking.
   Ik kan de conclusie en bewijskracht aanwijzen en zie welke concrete waarneming in
   het volgende verslag het oordeel zou versterken of verzwakken. Formulering en oordeel mogen variëren.
2. Open een cijfer en een passage vanuit het antwoord, ook op een telefoon. Heropen het
   gesprek na een periodewissel. De oude beurt blijft controleerbaar. Een vervolgvraag
   houdt de gespreksperiode tot ik **Overstappen** kies. Daarna geldt de schermperiode,
   net als bij een nieuw gesprek. Een losse bespreking van 08 vraagt geen kwaliteitsoordeel.
3. Probeer Apple en Shell. Het oordeel respecteert de verschillende hiaten. Bij Shell
   telt ook bij de keuze voor vijf jaar het verlies van 2020 op Weerbaarheid mee. Geen
   bronverzoek of stilzwijgende verzending. Bij ING ontbreekt dit ondernemingsaanbod.
4. De browser mag voor de bediening de bestaande proefdienst gebruiken. Toets de inhoud
   apart met een echte beurt via Duiding op dezelfde versie met opgeslagen openbare cijfers
   en de geselecteerde passages. Leg vast wat is bekeken en welke beperkingen overblijven.
