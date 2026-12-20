# Stap 09f — Bruto kasinvesteringen onderbouwen

**Status:** draft

**Voorstel voor de volgorde.** Na [09e](../.archive/09e-herkomst/spec.md) en vóór
[09](../09-groei-en-herinvestering/spec.md). Onderbouwing en vindplaatsen staan in
de [bronproef](../../../docs/onderzoek/bruto-kasinvesteringen.md).

## Resultaat

**Hoeveel kas blijft er na investeringen over en hoe weet ik dat alle aankopen meetellen?**

In **Verdienkracht → Van winst naar kas** zie ik bij reguliere ondernemingen
de bruto kasinvesteringen, de vrije kasstroom en de kas na leases en rente
zodra de bijbehorende bedragen vaststaan. Onder **Bekijk bedragen → Herkomst**
kan ik ook bij één gecombineerde betaling controleren welke activa zij omvat.
Bij een onvolledige opgave zie ik de onderbouwde tussenstand en wat nog ontbreekt.

Bij Ahold Delhaize 2025 zie ik in miljoenen euro **6.989 − 2.564 = 4.425**
vrije kasstroom volgens Morningstar en **4.425 − 1.944 − 261 = 2.220**
na leases en rente. Dezelfde betaling staat één keer in de berekening.
De kaart noemt 2.564 geen afzonderlijk bewezen uitgave aan uitsluitend
materiële activa. De oorspronkelijke XBRL-tag blijft zichtbaar bij de bron.

## Wanneer de volledige betaling vaststaat

Volg de [architectuur](../../../CLAUDE.md#architectuur) en de [definitie van vrije kasstroom](../../../docs/theorie/ondernemingen/doel-en-gegevens.md#historische-vrije-kasstroom).
Het gaat om bruto betalingen voor bedrijfsmiddelen, inclusief immateriële activa.
Verkoopontvangsten, overnames, financiële beleggingen en niet-betaalde toevoegingen
blijven erbuiten. Dezelfde criteria gelden voor ESEF en SEC, ongeacht onderneming,
taal, beurs, jaar en bestandsnaam.

1. **Behoud de bestaande routes.** Gebruik eerst een economisch passend direct
   totaal of de bewezen samenstelling uit standaardfeiten, verankering en
   rekenrelaties. Behoud de segmentcontrole. Een afzonderlijk bewezen aankoop,
   tegenstrijdige publicaties of een afwijkende consolidatiekring mogen niet
   door een aanvullende controle verdwijnen.
2. **Beperk de aanvullende controle.** Pas haar toe als de kasstroomstaat een
   eenduidige getagde aankoop bevat en alleen de volledigheid onzeker is.
   De aankoop moet als uitgave in de investeringskasstroom zijn bevestigd.
   Een onbekend overig saldo kan aankopen bevatten, ook als het nul of positief is.
   Een extensie telt uitsluitend via verankering of rekenrelaties. Een naam,
   positie, bedragsovereenkomst of tekstverklaring alleen is nooit bewijs.
3. **Controleer de gepubliceerde berekening.** De onderneming verbindt de
   aankoop uit de kasstroomstaat expliciet met haar bruto kasuitgave. Volg
   in dezelfde publicatie de berekening van reguliere toevoegingen naar
   betalingen. Controleer de uitsluiting van overnames, de correcties voor
   gebruiksrechten, investeringscrediteuren en andere niet-kasmutaties voor
   zover van toepassing. Elke gebruikte correctie moet afzonderlijk of als
   duidelijk afgebakend totaal gepubliceerd zijn. Bereken nooit een ontbrekende
   correctie als sluitpost. Controleer de bruto uitgave vóór verkoop en de
   aansluiting met de verkoopontvangsten en het nettobedrag waar die staan.
4. **Toets de reikwijdte onafhankelijk.** Sluit de investeringen vóór
   betalingscorrecties aan op de mutatiestaten van de betrokken activa.
   Controleer materiële én immateriële activa, vastgoed in eigendom waar van
   toepassing en de uitsluiting van gebruiksrechten. Onderscheid toevoegingen
   van overnames, interne overboekingen en herwaarderingen. Controleer de
   gepubliceerde uitsplitsing van de gebruiksrechten. Een tweede weergave van
   hetzelfde kasbedrag is geen onafhankelijke controle.
5. **Beslis per boekjaar.** Alleen als beide controles sluiten en er geen
   tegenbewijs is, krijgt het bestaande XBRL-bedrag de betekenis *bruto
   kasinvesteringen, bevestigd via de toelichting*. Het overige saldo blijft
   onverdeeld. Voeg het saldo of de toevoegingen nooit toe aan de betaling.
   Een expliciete extra aankoop buiten het bevestigde bedrag, een gemengde
   post met mogelijke extra aankopen of een onverklaard verschil blokkeert
   deze route. Behoud dan het zekere deel met zijn eigen betekenis. Geef de
   concrete reden bij het ontbrekende totaal en de afhankelijke uitkomsten.

**Van broncel naar controle.** Bepaal eerst welke bedragen de publicatie met
elkaar verbindt. Gebruik de expliciete definitie, de rij- en kolomkoppen en
de bijbehorende voetnoten om de juiste cellen te vinden. Koppel de mutatiestaat
via de standaardfeiten voor de activaklasse en de aansluiting van de boekwaarden
op de balans. Dit geldt ook voor een oudere toelichting zonder tekstbloktag.
Controleer de aansluiting op de kasstroomstaat met de aankoop en de andere
gepubliceerde kasstromen, zoals de verkoopontvangst. Pas daarna volgen de
rekencontroles. Als de betekenis of relatie meerduidig blijft, blijft het totaal
open, ook als één combinatie van getallen past.

**Gelijke basis.** Alle controles betreffen dezelfde groep, activiteiten,
periode, valuta en schaal. Koppel een vergelijkend cijfer aan zijn eigen
jaarkolom. Respecteer de bestaande keuze bij herzieningen en bevestigingen.
Vul een gat in de gekozen publicatie nooit met een bijpassende regel uit een
andere. Meerdere geldige interpretaties laten het totaal open.

**Afronding.** Vergelijk op de gepubliceerde nauwkeurigheid. Voor een op
miljoenen afgeronde cel is de marge aan elke kant een half miljoen. Gebruik
voor XBRL-feiten hun eigen nauwkeurigheid. Toets of dezelfde onderliggende
bedragen alle betrokken sommen tegelijk kunnen verklaren. Geen vaste
procentuele tolerantie. Reken verder met het oorspronkelijke XBRL-bedrag.

## Verdeling van het werk

- **Ophalen en opslag** blijven gelijk. Gebruik uitsluitend de opgeslagen
  publicatie. ESEF levert het Inline-rapportpakket. Bij SEC zijn de opgeslagen
  feiten, relaties, dimensies en eventuele tekstblokken beschikbaar. Veronderstel
  geen volledig HTML-document bij Companyfacts. Een pdf is geen rekenbron.
- **Normalisatie** bewaart één uitkomst in de gedeelde jaarcijfers. De lezers
  leveren brongetrouwe cellen, contexten, teken, schaal, koppen, voetnoten,
  feit-id’s en vindplaatsen. Ondersteun ook eenduidig gegroepeerde tekstvakken.
  Een lezer beslist nooit dat een rij een investering is. Koppeltabellen bevatten
  alleen standaardbegrippen. De strategie voor de betreffende presentatiewijze
  controleert de economische relaties achter de bestaande interface.
  De presentatie lokaliseert de gegevens. De berekening en de onafhankelijke
  aansluiting leveren het bewijs. Zoek geen passende combinatie van losse getallen.
  Geen lijst met ondernemingen, tagfragmenten, herkenningszinnen of vaste celposities.
- **Herkomst** onderscheidt het getagde kasfeit van de aanvullende controle.
  Bewaar bij het feit de tabelregel, publicatie en bestaande link. Bewaar bij
  elke controle de gebruikte termen met teken, jaar, eenheid, bron en uitkomst.
  Een ongetagde cel in hetzelfde Inline-document dient uitsluitend ter controle.
  Toon daarbij de vindplaats met tabel of noot, rij, kolom en zo nodig voetnoot.
  Verzin geen feit-id. Benoem een afrondingsverschil en laat zien dat het
  overige saldo buiten de berekening blijft.
- **Analyse en rapportage** gebruiken de bestaande formules en dezelfde
  opgeslagen jaarcijfers. Geef de bevestigde reikwijdte door aan de gedeelde
  weergave. Behoud de oorspronkelijke tag in de herkomst zonder het gecombineerde
  bedrag ook als afzonderlijke materiële aankoop te presenteren. Een open
  bedrag toont zijn reden zonder feit of link. De tussenstand blijft beschikbaar
  waar alleen de materiële aankopen bekend zijn. Verhoog de normalisatieversie
  zodat bestaande leveringen bij openen opnieuw worden verwerkt.

## Bescherming van bewezen uitkomsten

Leg vóór de bouw de stand van [06](../.archive/06-winstkwaliteit/spec.md),
de [bronproeven van 09d](../.archive/09d-naamregels/spec.md#resultaat) en de
actuele werkelijke uitkomsten naast elkaar. Een eerder aangetoonde fout hoeft
niet terug te keren. Gebruik in de geïsoleerde werkmap dezelfde opgeslagen
leveringen vóór en na de wijziging. Leg ontbrekende of afwijkende leveringen vast.

Behoud de bestaande negatieve proef met alleen tabeltekst. Voeg in de bestaande
testsuite één kleine, bedrijfsonafhankelijke proef toe met een volledige
aansluiting en een tegenproef waarin de materiële aankoop gelijk blijft,
maar de immateriële toevoegingen de aansluiting verbreken. Controleer ook
de afhankelijke kasuitkomst en de meetellende jaren. De uitkomst blijft gelijk
bij een gelijkwaardige herformulering, andere volgorde en andere identificaties
met behoud van betekenis en verwijzingen.

Gebruik `sh scripts/vergelijk.sh <startcommit>` voor de twintig ondernemingen.
Maak in de vergelijking afzonderlijk zichtbaar welke eerder vastgestelde
bedragen of vergelijkbare jaren verdwijnen, per onderneming, levering,
boekjaar en maat. Onderscheid een vervangen tussenstand van verlies van
informatie. Toon ook verschillen van open naar bedrag met hun bronbewijs.
Laat de vergelijking ontbrekende leveringen en rekenfouten per versie en
levering afzonderlijk melden en afkeuren, ook bij identieke fouten aan beide kanten.

Laat de vergelijking ook na 09f de geaccepteerde kasuitkomsten uit de
eigenaarstest toetsen, onafhankelijk van de gekozen startcommit. Bewaar
alleen de verwachte waarden en de identificatie van de gebruikte bronversies
bij de proefgegevens, buiten de productiecode. Toets op dezelfde broninhoud.
Een nieuw of herzien verslag vraagt een nieuwe broncontrole en overschrijft
de referentie nooit vanzelf. Meld afzonderlijk welke referenties niet konden
worden getoetst. Neem deze vergelijking op in de review van latere wijzigingen
aan de kasberekening. Dit is een controle op uitkomsten, geen regel voor het
normaliseren van een bepaalde onderneming.

Leg dit in `implementation/report.md` naast de vaste bronproeven hieronder.
Bij verlies of inhoudelijke wijziging van een bewezen uitkomst buiten de
afgesproken verandering stopt de oplevering voor beoordeling door Erwin.
Leg oud, nieuw, oorzaak, bron en gevolgen voor de belegger voor. De bouwer
mag de verwachte uitkomst niet zelf laten vervallen. Laat de onafhankelijke
review zowel de bronproeven als de verschillen beoordelen. Laat de
architectuurcontrole, de beschermde scripts en de Loop-inrichting intact.

## Acceptatietest eigenaar

1. Open Ahold Delhaize in **Verdienkracht** zonder opnieuw op te halen.
   Controleer de vijfjaarsweergave en kies daarna **10 jaar**. De proeflevering
   heeft zes jaren. Vergelijk met de [publicaties](../../../docs/onderzoek/bruto-kasinvesteringen.md#bronproef-ahold-delhaize).
   Bedragen in miljoenen euro, uitgaven positief.

   | Jaar | Operationeel | Bruto | Vrij volgens Morningstar | Leases | Rente | Na leases en rente |
   |---|---:|---:|---:|---:|---:|---:|
   | 2020 | 6.343 | 2.659 | 3.684 | 1.584 | 149 | 1.951 |
   | 2021 | 5.468 | 2.371 | 3.097 | 1.569 | 138 | 1.390 |
   | 2022 | 6.110 | 2.490 | 3.620 | 1.755 | 174 | 1.691 |
   | 2023 | 6.466 | 2.434 | 4.032 | 1.815 | 226 | 1.991 |
   | 2024 | 6.224 | 2.299 | 3.925 | 1.743 | 230 | 1.952 |
   | 2025 | 6.989 | 2.564 | 4.425 | 1.944 | 261 | 2.220 |

2. Controleer voor 2021–2025 de totalen **19.099** vrij en **9.244** na
   leases en rente. Operationele kasstroom gedeeld door groepswinst blijft
   **31.257 / 10.694 = 292,3%**. Alle vijf jaren tellen mee. Met 2020 erbij
   zijn de kastotalen **22.783** en **11.195**. Aholds eigen definitie van
   vrije kasstroom (2.600 in 2025) vervangt geen van de AIMM-uitkomsten.
3. Klap bij 2025 de **Herkomst** van de bruto investeringen uit. Volg
   **4.161 − 1.630 + 33 = 2.564** en **1.981 + 544 + 6 = 2.531** terug
   naar de bron. Controleer f-317, de verkoop van 82 en het nettobedrag
   2.482. Controleer de afronding bij de gebruiksrechten van 2020, 2021 en
   2023, de toevoegingen van 2023 en de netto-investeringen van 2020.
   Zonder de sluitende aansluiting blijft de bestaande proef met alleen tabeltekst open.
4. Controleer in miljoenen USD bij **Alphabet 2025** dat de 91.447 aan
   materiële aankopen zichtbaar blijft en de gemengde 1.592 geen bewezen
   totaal oplevert. **Apple 2025** behoudt 12.715 en **Disney 2025** 8.024.
   Controleer bij [Sanofi en Air Liquide](../../../docs/onderzoek/groei-en-herinvestering.md)
   respectievelijk de grens tussen groep en voortgezette activiteiten en
   het eenmaal meetellen van dezelfde aankoop. Leg deze aanvullende proeven
   apart vast als ze buiten de twintig leveringen vallen.
5. Controleer het verschillenoverzicht en het oordeel van de onafhankelijke
   review. Laat in de geïsoleerde proef zien dat een weggevallen bewezen
   betaling ook wordt gemeld als beide vergeleken versies haar missen.
   De bewaarde negatieve proef en de nieuwe positieve proef slagen
   beide. `sh scripts/check.sh` slaagt en `sh scripts/architectuur.sh` meldt
   nul schendingen.

**Overgang naar 09.** Bij acceptatie van 09f moet de eigenaarstest van 09
weer uitgaan van de bewezen bruto bedragen voor 2023–2025. De eerdere
verwachting *open* geldt voor de situatie zonder voldoende bewijs. Bij
afschrijvingen van 2.133 / 2.144 / 2.186 zijn de verschillen 301 / 155 / 378
en het gemiddelde 278. Deze vergelijking en de schatting van de vervangingsbehoefte
blijven onderdeel van 09. Stap 09f verandert de winst, operationele kasstroom,
waardering en andere financiële modellen niet.
