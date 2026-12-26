# 16 · Positiegrootte

**Status:** accepted · [roadmap](../../../docs/roadmap.md)

## Resultaat

Hoe groot mag mijn belang zijn als het tegenzit? Op **Prijs**, bij de berekening
van [15](../.archive/15-persoonlijke-prijsgrenzen/spec.md), kies ik expliciet
één van mijn vier scenario’s als stresspad. Ik zie wat ik op dat pad per aandeel
verlies, welk deel van mijn portefeuille ik maximaal in dit aandeel kan hebben
en welke van mijn twee grenzen dat bepaalt. Vul ik mijn huidige belang in, dan
zie ik het effect op mijn portefeuille en hoeveel ruimte ik heb of hoeveel ik
boven de grens zit.

In de Ahold-proef past een belang van 8% binnen mijn concentratiegrens van 10%.
Bij een verkoop voor €8 zou ik op dat belang 4,77% van mijn portefeuille
verliezen. Mijn verliesbudget van 4% begrenst het belang dan op ongeveer 6,71%.
Ik zit er 1,29 procentpunt boven. Dit zijn fictieve aannames.

## Wat ik kan controleren

- Ik kies het scenario en kan vastleggen waarom juist die bedrijfsontwikkeling
  en verkoop op mijn horizon een passende stress vormen. Toon de gekozen
  horizon, de toetskoers met datum, de jaarlijkse ontvangsten en de verkoop
  na de laatste uitkering in de rekenvaluta. Verwijs voor de onderbouwing naar
  het pad en de verkoopkeuze. Ik herken een ontbrekende of verouderde motivering.
  Geen vooraf gekozen stresspad, ook niet bij een oudere waardering.
- Ik zie de persoonlijke normen uit het [rekenkader](../../../docs/theorie/ondernemingen/rekenkader.md)
  A.10. Begin met 4% verliesbudget en 10% concentratiegrens. Ik kan ze per
  berekening veranderen en zie de gebruikte waarden terug. Beide en het
  optionele huidige belang zijn percentages van de huidige portefeuillewaarde,
  van 0 tot en met 100. Nul is een keuze. Een ongeldige invoer wordt zichtbaar
  afgewezen. Zonder huidig belang blijft de vergelijking achterwege.
- Toon in één beeld het huidige belang indien ingevuld, de maximale positie en
  de bindende grens of beide bij gelijkheid. Maak de bedragen en de afweging
  ook op een telefoon en zonder kleur navolgbaar, inclusief een overschrijding.
  Bij een belang exact op de limiet is er geen ruimte. Rond pas bij weergave.
  Laat bij kleine verschillen de richting herkenbaar en maak duidelijk als een
  getoonde afgeronde limiet iets boven het rekenkundige maximum ligt.
- Keuze, onderbouwing, normen en huidig belang horen bij de bewaarde waardering.
  Heropenen herstelt de grondslag en de uitkomst. Een gewijzigd pad, andere
  horizon of gewijzigde verkoop vraagt herbeoordeling van een eerdere stresskeuze.
  Toon wat is veranderd. Neem geen oude verkoopprijs voor een ander jaar over.
  Wijzigingen overschrijven geen eerder besluit en raken geen ander aandeel.

## Rekening en grenzen

Gebruik de ongeronde gegevens van [14](../.archive/14-economische-waarde/spec.md)
en 15. De expliciete rol als stresspad staat los van de kansen voor verwacht
rendement, ook bij nul gewicht of ontbrekende gewichten. De stresskeuze, het
huidige belang en de limieten veranderen geen gewichten, prijsgrenzen,
modelzone of economische waarde. Een wijziging van de gedeelde koers, horizon
of verkoopaanname rekent wel door in alle afhankelijke uitkomsten.

1. Tel de uitkeringen per blijvend aandeel tot en met de horizon en de verkoopprijs
   op die horizon eenmaal op. Neem de gekozen verkoop van dat pad, ook een
   expliciete nul. Vergelijk met de positieve toetskoers in dezelfde valuta.
   Het nominale verlies per aandeel is het positieve deel van koers min deze
   ontvangsten. Deel door de koers voor verliesfractie L. Geen weging,
   jaarpercentage of discontering. Dit eindverlies houdt geen rekening met
   tussentijdse koersdalingen. Het werkelijke verlies kan groter zijn.
2. Reken in fracties. Bij L > 0 is de maximale positie het minimum van
   verliesbudget / L en concentratiegrens. Bij L = 0 geldt alleen de
   concentratiegrens, ook bij nul budget. Het verlies op de portefeuille
   door dit belang is huidig belang × L. Ruimte is maximum min huidig belang,
   uitgedrukt in procentpunten. Benoem ook een al overschreden concentratiegrens
   wanneer het stressverlies nog openstaat.
3. Volg de toets van 15 voor het gekozen pad zelf, ook bij gewicht nul.
   Ontbreken koers, passende wisselkoers, ontvangsten of verkoop, houd dan het
   verlies en de daarvan afgeleide limiet open met reden. Behoud zelfstandig
   bekende uitkomsten. Een onbekende krediettoets of ontbrekende tussentijdse
   toets maakt de berekening voorwaardelijk. Een bewezen ongedekt kas- of
   buffertekort of convenantschending blokkeert een bruikbare positielimiet
   en ruimte met dezelfde reden. Maak van een onuitvoerbaar pad geen fictief
   totaalverlies. Een ander geblokkeerd pad doet de afzonderlijke stresstoets
   niet vervallen. Een ontbrekende of verouderde stressonderbouwing laat
   hoogstens een herkenbaar voorwaardelijke proef toe.

Volg het [kwaliteitskader](../../../docs/theorie/kwaliteitskader.md) en het
[ontwerp](../../../docs/ontwerp/design.md). Werk het ontwerp bij. Geen nieuwe
bron of wijziging van jaarcijfers. De bestaande voorrang blijft gelden:
passende directe standaardpost in XBRL eerst, alleen bij ontbreken of bewezen
ongeschiktheid een eenduidig onderbouwde afleiding, anders open.
Beperk dit tot de gewone ondernemingen van 14. Geen portefeuillebeheer,
transacties, inflatie-invoer of persoonlijk koopbesluit. Dat besluit volgt bij 17.

## Bronproef

Op 26 december 2026 via Opslag met AD.AS op `a33b2e1`. De levering voor 2025
geeft 92.352 miljoen EUR omzet en 3.605 miljoen kas. Gebruik de
[vaste invoer van 14](../.archive/14-economische-waarde/spec.md#bronproef)
en de [vijfjaarsproef van 15](../.archive/15-persoonlijke-prijsgrenzen/spec.md#bronproef).
Toetskoers €36,52 op 24 december 2026. Gebruik hier fictieve gewichten
0, 25, 60 en 15 in de volgorde negatief, tegenvaller, basis en positief.
Neem voor alle paden vervolgwaarde, behalve waar hieronder een eigen prijs staat.

Het negatieve pad keert vijfmaal €1,349113402 uit, samen €6,745567010.
Veronderstel voor de zware stress dat de volgende koper na vijf jaar nog maar
€8 betaalt. Bij een huidig belang van 8% en de standaardnormen volgt:

| Stresspad en verkoop | Totaal per aandeel | Verlies | Maximum | Huidig belang |
|---|---:|---:|---:|---|
| Negatief, eigen €8 | €14,745567 | 59,623310% | 6,708785% | 1,291215 procentpunt te veel |
| Negatief, vervolgwaarde €21,680752 | €28,426319 | 22,162325% | 10% | 2 procentpunt ruimte |
| Negatief, eigen €0 | €6,745567 | 81,529116% | 4,906223% | 3,093777 procentpunt te veel |
| Basis, vervolgwaarde €35,425680 | €45,746736 | 0% | 10% | 2 procentpunt ruimte |

De eerste rij verliest €21,774433 per aandeel en 4,769865% van de portefeuille.
Zonder tussentijdse toets en kredietbewijs blijven deze resultaten voorwaardelijk.

## Acceptatietest eigenaar

1. Open op Prijs de bewaarde Ahold-proef zonder stresskeuze. Vul bovenstaande
   gewichten, €8 verkoop voor negatief en 8% belang in. Kies en motiveer negatief.
   Controleer de eerste rij, het voorbehoud, de twee limieten en de herkomst.
   Wissel alleen de stresskeuze naar basis. Controleer de laatste rij en dat
   de uitkomst van 15 gelijk blijft. Bekijk het ook op een telefoon.
2. Probeer de twee andere verkoopprijzen. Controleer bij €8 dat 6,71% belang
   net te groot is. Probeer 0% belang, geen belang ingevuld en een afwijkend
   budget van 0%. Controleer met basis zonder verlies dat de concentratiegrens
   blijft gelden. Bij 10% belang en 10% grens resteert precies nul ruimte.
3. Gebruik de fictieve volledige financieringstoets van 15 (nul tussentijdse
   behoefte en onderbouwd geen beperkende voorwaarden). Controleer dat het
   financieringsvoorbehoud vervalt. Geef alleen negatief in jaar één een
   tussentijdse kasbehoefte van 3.800 miljoen. Bij 3.605 miljoen startkas
   blokkeert 195 miljoen tekort de limiet voor negatief, ook met gewicht nul.
   Basis blijft afzonderlijk toetsbaar. Zonder verkoopaanname geen verzonnen nul.
4. Bewaar en heropen, wijzig horizon en pad en controleer de herbeoordeling.
   Controleer een andere notering met ontbrekende wisselkoers en een bank
   buiten de berekening. Controleer de plaats van 16 in de roadmap.
