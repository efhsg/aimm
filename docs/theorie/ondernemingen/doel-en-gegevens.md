# Wat AIMM moet weten

Voor reguliere ondernemingen. Voor [banken](../banken/doel-en-gegevens.md) geldt een eigen model. Verzekeraars vallen buiten dit kader.

AIMM beantwoordt twee vragen: **is het een goed bedrijf, en hoe is het aandeel geprijsd?** Deze pagina leidt uit het
[kwaliteitskader](../kwaliteitskader.md) en het [rekenkader](rekenkader.md) af
welke gegevens per berekening nodig zijn.

## Van vraag naar gegeven

| Vraag | Antwoord komt uit | Gegevens |
|---|---|---|
| **Goed bedrijf?** Wie is de klant, wat krijgt die, en waarom hier? | Lezen, niet rekenen | Jaarverslag |
| Wat houdt het bedrijf van de omzet over? | Operationele marge | 1, 2 |
| Wat verdient het op zijn kapitaal? | [Historische ROCE vóór belasting](rekenkader.md#rendement-op-kapitaal) | 2, 25, 26. Alleen voor de ontleding ook 1 |
| Kan het groeien, en wat kost dat? | Groei; investeringen tegenover afschrijvingen; werkkapitaal | 1, 8, 9, 16 |
| Wordt winst kas? | [Groepswinst en historische vrije kasstroom](#historische-vrije-kasstroom), met aandelenbeloning als toelichting | 7, 8, 10, 11, 27 |
| Kan het bedrijf een klap aan? | Beschikbare kas, bruto schuld en rentedekking | 2, 6, 14, 15 |
| Verdeelt het bestuur geld goed? | Dividend, inkoop, vrije kasstroom per aandeel | 7, 8, 10, 12, 13, 19 |
| **Hoe geprijsd?** Wat betaal je nu? | Beurswaarde en ondernemingswaarde | 14, 15, 18, 19, 20 |
| Hoeveel kapitaal is geïnvesteerd? | [Geïnvesteerd kapitaal voor de waardering](rekenkader.md#waardering) | 14, 15, 17 |
| Hoeveel moet de kas blijvend groeien om die koers te verklaren? | [Vereiste blijvende groei](rekenkader.md#vereiste-blijvende-groei) bij vier rendementseisen, naast de eigen groei | 5, 7, 8, 10, 19–21, 27 |
| Welke groei of marge vraagt die koers bij onderbouwde kapitaalkosten? | Omgekeerde berekening met [onderbouwde kapitaalkosten](rekenkader.md#kapitaalkosten) | 1–4, 6–11, 14–16, 19–24, 28–29 |
| Is dat aannemelijk? | Aannames, getoetst aan de kwaliteit hierboven | geen nieuwe |

## Wanneer volstaat een bedrag?

Gebruik de geconsolideerde jaarrekening. Een totaal volstaat als uit de publicatie blijkt
wat het omvat. Bij een optelling moeten de onderdelen samen volledig zijn en elkaar uitsluiten.
Bij bruto schuld volstaat een aantoonbaar volledig totaal inclusief leases.
Bij een uitsplitsing bewijst een gedeelde XBRL-ouder geen volledigheid.
Zo missen 44 aan leningen en 6 aan leases de 20 aan converteerbare leningen
uit de [proef van stap 04](../../../.ai/features/.archive/04-rendement-op-kapitaal/implementation/report.md).
Bij twijfel blijven het totaal en afhankelijke maten open met reden.
Kas en rentedekking blijven afzonderlijk bruikbaar als hun eigen gegevens volstaan.
Het [bronnenonderzoek](../../onderzoek/normalisatie-aandelenanalyse.md) laat zien waarom
optellen op basis van alleen veldnamen tot dubbeltelling kan leiden.

## Benodigde gegevens

Verdienkracht toont standaard vijf en maximaal tien boekjaren, in de valuta van het jaarverslag. Staat de koers in een andere valuta, dan hoort de
wisselkoers van de koersdatum erbij.

| # | Gegeven | Betekenis | Ontbreekt het? |
|---|---|---|---|
| 1 | Omzet | Netto-omzet uit de bedrijfsvoering, exclusief afgedragen accijnzen | Geen marge of omzet per 100 aangewend kapitaal. ROCE kan wel |
| 2 | Bedrijfsresultaat | Gerapporteerd of afgeleid operationeel resultaat na afschrijvingen en aandelenbeloning, vóór financiering en winstbelasting | Geen operationele marge of ROCE |
| 3 | Resultaat vóór belasting | Groepsresultaat na financiering, vóór winstbelasting | Geen waargenomen effectieve belastingdruk |
| 4 | Belasting | Winstbelasting over het resultaat onder 3, inclusief latente belasting | Geen waargenomen effectieve belastingdruk |
| 5 | Nettowinst | Toerekenbaar aan gewone aandeelhouders na preferente aanspraken | Geen winst per gewoon aandeel uit deze post |
| 6 | Rentelasten | Rentelast over het jaar, afzonderlijk van betaalde rente | Geen gemeten rentedekking |
| 7 | Operationele kasstroom | Kas uit bedrijfsvoering en het bedrag aan betaalde leningrente dat daar nog buiten valt | Geen historische kasbrug |
| 8 | Investeringen | Bruto uitgaven voor materiële en immateriële activa, zonder overnames of verrekening van verkoopopbrengsten | Geen vrije kasstroom op deze basis |
| 9 | Afschrijvingen | Afschrijvingen inclusief gebruiksrechten, los van bijzondere waardeverminderingen | Geen vergelijking van investeringen met afschrijvingen |
| 10 | Leasebetalingen | Leasebetalingen buiten de operationele kasstroom, na aftrek van al meegetelde leaserente | Bij onduidelijke overlap blijft de aflossing open. Bij een bekende kasmaat geldt dan “vóór leasebetalingen”. |
| 11 | Aandelenbeloning | In het resultaat verwerkte kosten over het jaar | Toelichting ontbreekt, kasstroom blijft bruikbaar |
| 12 | Dividend | Uitgekeerd bedrag aan gewone aandeelhouders | Uitkering onbekend |
| 13 | Inkoop en uitgifte | Betaalde inkoop vóór verrekening van emissies. Voor verwatering ook aantallen ingekochte en uitgegeven aandelen op dezelfde splitbasis | Zonder bedrag blijft de inkoopsom open, zonder aantallen het effect op verwatering |
| 14 | Kas en kortlopende beleggingen | Geldmiddelen, kasequivalenten en kortlopende financiële beleggingen zonder overlap. Dit saldo is niet vanzelf vrij uitkeerbaar | Geen geïnvesteerd kapitaal of volledige brug naar ondernemingswaarde |
| 15 | Bruto schuld | Kort- en langlopende rentedragende leningen en alle leaseverplichtingen, elk precies eenmaal. Een volledig totaal volstaat | Bij onzekere volledigheid geen geïnvesteerd kapitaal of volledige brug naar ondernemingswaarde |
| 16 | Werkkapitaal | Voorraden plus handelsdebiteuren min handelsschulden | Geen gemeten verandering in werkkapitaal |
| 17 | Eigen vermogen | Totaal geconsolideerd eigen vermogen inclusief minderheidsbelangen, passend bij het groepsresultaat | Geen geïnvesteerd kapitaal |
| 18 | Minderheidsbelangen | Deel van 17 dat aan derden toekomt. Voor de brug naar gewone aandelen afzonderlijk nodig | Geen volledige waardebrug als deze aanspraak onzeker is. Een bekend groepstotaal blijft bruikbaar |
| 19 | Aantal aandelen | Uitstaand per aandelenklasse op de peildatum, exclusief eigen aandelen. Een jaargemiddelde voor winst per aandeel volstaat niet | Geen beurswaarde uit koers maal aantal |
| 20 | Koers | Slotkoers per notering met datum, valuta en aantal onderliggende aandelen per verhandelde eenheid | Geen koersvergelijking voor deze notering |
| 21 | Risicovrije rente | Rente in de waarderingsvaluta met peildatum en looptijd | Vereist rendement onbepaald zonder onderbouwde aanname. De vereiste blijvende groei blijft bekend, maar is niet aan de rente te toetsen |
| 22 | Risicopremie | Extra rendement boven de risicovrije rente voor de gekozen markt en peildatum | Geen marktrendementseis op deze basis |
| 23 | Bèta van de sector | Bèta zonder financieringshefboom met vergelijkingsgroep en peildatum | Geen sectorbasis voor het bedrijfsrisico |
| 24 | Wettelijk belastingtarief | Tarief per rechtsgebied en periode. Gebruik als toekomstig tarief is een aanname | Geen belastingraming op deze basis |
| 25 | Totale activa | Geconsolideerd balanstotaal aan het begin en einde van het boekjaar | Geen ROCE of omzet per 100 aangewend kapitaal |
| 26 | Kortlopende verplichtingen | Alle kortlopende verplichtingen op beide balansdatums, inclusief kortlopende financiering | Geen ROCE of omzet per 100 aangewend kapitaal |
| 27 | Groepswinst | Geconsolideerd resultaat na belasting inclusief minderheidsbelangen, vóór verdeling over aandeelhouders | Geen vergelijking met kas, de kasstroom zelf kan wel |
| 28 | Financieringsverhouding | Onderbouwde marktwaarden of doelgewichten van eigen vermogen en rentedragende schuld inclusief leases | Geen onderbouwde hefboom of gewogen kapitaalkosten |
| 29 | Kredietopslag | Actuele opslag voor vergelijkbare looptijd, valuta en kredietrisico | Geen schuldkosten via deze route |

Voor ROCE volstaan drie rechtstreeks gerapporteerde XBRL-begrippen.

| Gegeven | IFRS | US GAAP |
|---|---|---|
| Bedrijfsresultaat | `ifrs-full:ProfitLossFromOperatingActivities` | `us-gaap:OperatingIncomeLoss` |
| Totale activa | `ifrs-full:Assets` | `us-gaap:Assets` |
| Kortlopende verplichtingen | `ifrs-full:CurrentLiabilities` | `us-gaap:LiabilitiesCurrent` |

Voor **Groei en herinvestering** ([stap 09](../../../.ai/features/.archive/09-groei-en-herinvestering/spec.md))
levert Normalisatie naast gegeven 9 de afschrijvingen op dezelfde activasoorten als de aankopen onder 8:

- **IFRS.** Alle afschrijvingen zonder bijzondere waardeverminderingen, min de last op gebruiksrechten. Een
  directe XBRL-post gaat voor, zolang niets in de publicatie op meegetelde waardeverminderingen wijst. Anders
  telt een Engelse of Franse tabel in een XBRL-tekstblok die aansluit op het XBRL-totaal, of een mutatiestaat
  waarvan alle kolommen en regels sluiten. Elke kop, voetnoot en onderdeelregel die het bedrag raakt, moet
  verklaard zijn. Spreekt de staat een directe post tegen, dan blijft het bedrag open. Een bedrag uit een tabel
  heet overal “afgeleid uit tabel”. Deze toestemming geldt voor de afschrijvingen in stap 09.
- **US GAAP.** `us-gaap:Depreciation` bij alleen materiële aankopen. Staat niet vast dat een last op financiële
  gebruiksrechten erbuiten valt, dan is het bedrag een bovengrens. Lichten de verslagen
  [geen financiële leases toe](#geen-financiele-leases), dan is er geen bovengrens.

Het kwaliteitsoordeel rust op de beschikbare, vergelijkbare jaren binnen de getoonde periode.

Een passend gerapporteerd bedrijfsresultaat gaat voor, ook bij nul of verlies.
Ontbreekt dat en bevatten de totale lasten vóór winstbelasting ook rente, dan
leidt AIMM het af ([09g](../../../.ai/features/.archive/09g-bedrijfsresultaat/spec.md)):

- **Bedrijfsresultaat = netto-omzet − (totale lasten vóór winstbelasting − uitgesloten lasten).**
  Uitgesloten zijn de rentelasten en posten die de verslaggevingsstandaard
  uitdrukkelijk buiten het bedrijfsresultaat plaatst, zoals onder US GAAP de
  pensioen- en uitkeringskosten buiten de diensttijd
  ([ASC 715-20-45-3A](https://storage.fasb.org/ASU%202017-07.pdf#page=12)).
  Afschrijvingen, afwaarderingen en aandelenbeloning blijven in de lasten.
- **Tegenproef.** Winst vóór belasting plus dezelfde uitgesloten lasten, min alle
  baten buiten de netto-omzet met hun eigen teken, inclusief deelnemingen.
  Beide routes moeten binnen de bronprecisie gelijk zijn.
- **Afbakening van de omzet.** Heeft de groepsstaat winst vóór belasting = totale
  baten − totale lasten, dan bepaalt AIMM de netto-omzet eenmaal uit de batenkant,
  los van de kostensoorten in de lasten. Het batentotaal is zelf geen netto-omzet,
  ook niet als een uitsplitsing ontbreekt. Een smal omzetbegrip als totaal, zoals
  contractomzet, is wel omzet, ongeacht zijn uitsplitsing. Een uitsplitsing in alleen
  omzetposten bewijst het totaal alleen als ze sluit. Toont de groepsstaat onder de baten
  meer dan één onafhankelijke post die omzet kan zijn, dan blijft de omzet open, ook als
  een rekenrelatie ontbreekt. Een onderdeel van een sluitende uitsplitsing van een andere
  omzetpost is geen extra omzet. Een onderdeel is een direct deel van een getoonde, sluitende optelling
  van een bewezen omzetpost, ook als het een eigen post is. Extra omzet telt alleen in de
  regels vóór het batentotaal of het brede totaal. Toont de staat precies één onafhankelijke omzetpost, dan is die de omzet.
  Een onderdeel is bij geen enkele omzetkeuze de volledige omzet; zonder ander bewijs
  blijft de omzet open. Anders moet de uitsplitsing precies één netto-omzet aanwijzen en mag naast die omzet geen post staan die omzet
  kan zijn, ook niet in de rekenrelaties onder een overige batenpost: een omzetbegrip,
  een eigen post die de verankering aan omzet koppelt of een standaardbegrip dat de
  koppeltabel niet buiten de omzet plaatst. Het brede US GAAP-begrip `Revenues` telt
  alleen als netto-omzet als de rekenrelaties van de groepsstaat het als deel van de
  brutowinst of het bedrijfsresultaat bevestigen, als de sluitende afleiding van het
  bedrijfsresultaat ermee begint en er geen herkende niet-operationele baten in zitten,
  of als de uitsplitsing van de baten het aanwijst. Afleiding, marge en omloop gebruiken dezelfde uitkomst, inclusief de
  gewone controle op accijnzen en verkoopbelastingen. Een afgewezen omzet krijgt geen
  tweede schatting en laat het bedrijfsresultaat open.
- **Omzet uit de groepsstaat.** Blijft de omzet zo open, dan telt een gemelde standaardpost voor omzet als zij in de
  rekenrelaties optelt in de gemelde brutowinst of het gemelde bedrijfsresultaat, rechtstreeks of via tussentotalen die
  sluiten. Een onderdeel van een sluitend omzettotaal is nooit de volledige omzet. De omzet blijft open bij tegenspraak:
  de staat trekt accijns of verkoopbelasting af, tussen omzet en brutowinst staat een aftrek die AIMM niet als kosten
  kan verklaren, een andere post die omzet kan zijn telt los mee tot en met het gemelde
  bedrijfsresultaat, ook na de brutowinst of een eigen tussentotaal, of de controle op accijnzen faalt.
  Ontbreekt de brutowinst en is alleen een aftrek vóór het bedrijfsresultaat onverklaard, dan telt de omzet met het
  voorbehoud dat de aftrek ook belasting kan zijn. Dat geldt ook voor marge, omloop en omzetgroei.
- **Afbakening van de lasten.** De resterende lasten zijn erkende bedrijfskosten uit
  de koppeltabel. Is dat niet zo, dan blijft alleen het bedrijfsresultaat open.

Morningstar Operating Income ([veld 20109](https://morningstardirect.morningstar.com/clientcomm/DataDefinitions-EquityandExecutive.pdf#page=25))
sluit beleggingsinkomsten uit. Alle baten buiten de netto-omzet weglaten is een
keuze van AIMM; de samenstelling van een volledig weggelaten batenpost hoeft dan
niet bekend te zijn. Dezelfde netto-omzet geldt voor afleiding, marge en omloop.
Het aangewende kapitaal voor ROCE kan wel deelnemingen bevatten. Dat beperkt de
vergelijkbaarheid met een bedrijf dat dezelfde activiteiten zelf uitvoert.
Bij ROCE staat die beperking als voorbehoud. Een overgang tussen gerapporteerd en
afgeleid in opeenvolgende jaren wordt bij de marge en bij ROCE gemeld.

## Historische vrije kasstroom

Vergelijk de groepswinst (27) met de operationele kasstroom van dezelfde groep,
activiteiten en periode. Gebruik bij uitsluitend voortgezette kasstromen ook het
groepsresultaat uit voortgezette activiteiten. De winst voor gewone aandeelhouders
(5) heeft een eigen doel. Bij onzekere aansluiting blijven afzonderlijke bedragen
zichtbaar met hun grondslag en blijft het verschil open.

**Kas na leases en rente** = operationele kasstroom − bruto investeringen − leasebetalingen
− betaalde rente + ontvangen rente + ontvangen dividend. Dit is de hoofdmaat voor winstkwaliteit.
De groepswinst houdt rekening met huur en met betaalde én ontvangen rente; de kas moet dat ook doen.
De [vrije kasstroom volgens Morningstar](https://www.morningstar.com/investing-terms/free-cash-flow)
(operationele kasstroom − bruto investeringen) blijft zichtbaar als tussenstand.

**Bruto investeringen zijn volledig, een ondergrens of open.** Tel de vaststaande aankopen zonder dubbeltelling.
Kan een andere post nog een aankoop van bedrijfsmiddelen bevatten, dan geldt **minstens**, met die post en haar bedrag.
Een aantoonbare verkoopontvangst en het algemene overige saldo tellen niet mee en maken de aankopen niet onzeker.
Zonder herkenbare materiële aankoop, of als publicaties elkaar tegenspreken, blijven de investeringen open.

Bij een ondergrens geldt **hoogstens** voor de vrije kasstroom en voor kas na leases en rente. Die laatste blijft open
als er nog extra ontvangen rente of dividend mogelijk is. Een verschil of groei met zo'n jaar blijft open.
Een bovengrens kan alleen bewijzen dat er minder kas dan winst is, nooit een overschot. Bij de herinvestering geldt
**minstens** voor het verschil, alleen als de afschrijvingen op dezelfde soorten activa bekend of naar boven begrensd zijn.
Jaren met alleen een grens blijven buiten de gemiddelden.

Leases, rente en dividend tellen alleen mee voor zover ze nog buiten de operationele kasstroom staan.
Onder US GAAP zitten betaalde en ontvangen rente, dividend en operationele leases er al in
(ASC 230-10-45-16); alleen de aflossing van financiële leases kan nog ontbreken. Onder IFRS volgt de
plaats uit het standaardbegrip (IAS 7.31–33). Toont een uitgesplitste investeringskasstroom geen
ontvangen rente of dividend, dan staat die er niet buiten de operationele kasstroom.

<a id="geen-financiele-leases"></a>**Geen financiële leases onder US GAAP.** Meldt geen verslag over het boekjaar de
aflossing, dan is zij alleen nul als de leasekosten in het verslag van de kasopgave volledig sluiten op operationele,
kortlopende en variabele leasekosten en onderverhuur, en geen enkel verslag over dat jaar een standaardbegrip voor
financiële leases van de huurder gebruikt. Elk verslag met een cijfer binnen het boekjaar telt, ook met alleen een
balansstand en ook een kwartaalbericht. Al het opgeslagen bewijs telt, waarvoor het ook is opgehaald. Een uitgesplitst
cijfer telt ook, een verwachting voor na de indiening niet. Ontbreekt een op te halen
bijlage of is zij niet te lezen, dan is er geen nul. Een gat wist nooit het bewijs dat
wel leesbaar is. De nul is “afgeleid uit toelichting” en niet geschat. Een niet-materieel bedrag is niet uitgesloten. Anders blijft de aflossing open met de reden.

**Leaserente telt één keer.** Gebruik de gerapporteerde aflossing als die beschikbaar is.
Bevat de leasebetaling rente die al is afgetrokken, dan telt alleen de resterende aflossing
extra mee. Trek daarvoor de betaalde leaserente van de leasebetaling af.

Voor [stap 09j](../../../.ai/features/.archive/09j-leasebetalingen-uit-toelichting/spec.md)
staat Erwin bij Europese IFRS-verslaggeving tekst uit een XBRL-tekstblok toe voor de
leasebetaling en de rentelast op leases, per post alleen als een passend XBRL-bedrag ontbreekt.
De rentelast uit dezelfde publicatie en periode mag alleen bij bewezen overlap de ontbrekende
betaalde leaserente benaderen. Toon beide bronposten. Bij gebruik van tekst staat “afgeleid uit
toelichting” bij het bedrag en bij elke uitkomst die erop rust. Benadert de rentelast de betaalde
leaserente, dan zijn de aflossing en elke uitkomst die erop rust ook “geschat”. Meldt een
publicatie de betaalde leaserente afzonderlijk, dan benadert de rentelast haar niet meer. Dan, of als de overlap
of de indeling onder financiering onduidelijk is, blijft de aflossing open met de reden.

Ontbreekt een betaling, dan is het getal de som van de bekende posten, met het voorbehoud
"vóór" die betaling. Ontvangsten die de indeling niet kan toewijzen (alleen verankerd onder overige
investeringskasstromen, of het positieve deel van dat algemene saldo) tellen niet mee. Ze bepalen
alleen of een conclusie standhoudt: **minder kas dan winst** als de kas ook met die ontvangsten onder
de groepswinst blijft, **meer kas dan winst** als de bekende posten al hoger uitkomen en geen betaling
ontbreekt. Anders blijft de conclusie open, net als wanneer onbekend is of ontvangen rente en dividend
al in de operationele kasstroom zitten. Desinvesteringen en financiële beleggingen tellen niet mee.

Toon aandelenbeloning (11) apart. Een beloning in aandelen drukt de winst zonder
dezelfde kasuitgave. Trek die kosten niet nogmaals van de kasstroom af.
Geef aan welk verschil al vóór investeringen bestaat en laat een onverklaard
deel herkenbaar. Een lage vrije kasstroom kan het gevolg zijn van groei.
De reeks op zichzelf bewijst geen slechte winstkwaliteit of duurzame uitkeerbaarheid.

Tel per vergelijking groepswinst en kasstroom op over **dezelfde vergelijkbare boekjaren**
binnen de gekozen periode, in dezelfde valuta en op dezelfde grondslag.
Zijn er minstens twee jaren met volledige bedragen, dan tellen alleen die mee en staan jaren met een grens apart.
Anders tellen jaren met een bovengrens mee en geldt **hoogstens** voor de som en het percentage.
Vermeld de meegetelde jaren en verklaar de hiaten. Bij minder dan twee passende
jaren volstaan de jaarbedragen. Een ontbrekende toelichting op aandelenbeloning
verandert de jaarselectie niet.

## Reikwijdte

De lijst is een overzicht. Per berekening volstaan de benodigde gegevens. Gebruik voor
resultaat en omzet hetzelfde boekjaar. Een gemiddelde vraagt aansluitende begin- en eindstanden.
Vergelijk dezelfde groep, valuta en grondslag. Een herzien vergelijkingscijfer kan afwijken
van het eerder gepubliceerde bedrag. Houd verslagperiode, publicatiedatum en ophaaltijd apart.

Voor een waardering maakt de analyse aannames over onder meer belasting en beschikbare kas.
Die aannames veranderen de gerapporteerde bedragen niet. Zonder voldoende onderbouwing van
de benodigde kasstromen en rendementseis blijft het prijsoordeel open.

Of jaarcijfers met de nieuwste koers en aandelenstand ook voor de prijs volstaan, blijft een open keuze.
Vlak voor een nieuw jaarverslag kunnen schuld en winst ruim een jaar oud zijn. De peildatum en belangrijke
veranderingen sindsdien bepalen dan hoeveel de cijfers nog zeggen.
