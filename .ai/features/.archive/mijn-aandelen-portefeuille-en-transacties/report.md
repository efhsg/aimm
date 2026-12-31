# Verslag Mijn aandelen: portefeuille en transacties

## Resultaat

De belegger boekt per aandeel zijn transacties en ziet hoeveel stukken hij heeft, bij welke broker en in welke perioden. Het positiefilter werkt samen met lijst, sector en zoekterm in alle drie weergaven.
Een verkocht aandeel blijft met zijn boekingen vindbaar via **Eerder in portefeuille**. Wat niet vaststaat, heet “Positie onbekend”, met de reden.

## Keuzes

- **Analyse beslist** ([bezit.py](../../../../backend/aimm/analyse/bezit.py)): standen, perioden, tekorten en of een voorgeschiedenis aansluit. Het voorbeeld vóór opslaan is dezelfde berekening als het opslaan zelf.
  Zij rekent met breuken, zodat ook een derde stuk volledig te verkopen is.
- **Eén regel voor een beginpositie.** Zij bevat per rekening alle stukmutaties tot en met het einde van haar dag. Dividend, belasting en kosten houden hun echte datum, ook vóór die dag, en wijzigen nooit de stukken of een periode.
- **Een overboeking heeft twee kanten.** Wat een rekening levert, moet zij op die dag hebben, ook als een of beide kanten al in een beginpositie zitten. Een ontvangst telt pas mee als de levering bewezen is. Zit die al in een beginpositie, dan moeten de eerdere boekingen van die rekening daar precies op uitkomen.
- **Opslag bewaart de invoer met de uitkomst van Analyse** ([opslag.py](../../../../backend/aimm/opslag.py), `Bezit`), bij het nummer van het aandeel. Lezen rekent niet. Analyse bepaalt de uitkomst alleen opnieuw als de boekingen of haar rekenregel zijn gewijzigd. Elke wijziging noemt de versie die de belegger zag. Een verouderde versie wordt geweigerd.
- **Rapportage filtert en toont.** [overzicht.ts](../../../../frontend/app/overzicht.ts) past het positiefilter toe op dezelfde plek als de andere filters.
- [design.md](../../../../docs/ontwerp/design.md#mijn-aandelen) is bijgewerkt.

## Bewijs

Op 31 december 2026 in de eigen testomgeving, in Chromium, met SHELL.AS, NFLX.US, GOOGL.US en DIS.US. De aandelen zijn via de zoekroute toegevoegd, zonder opgehaalde jaarcijfers. De boekingen zijn proefinvoer.

| Proef | Uitkomst |
|---|---|
| Acceptatie 1–3, Shell | 100 van 150 bij DEGIRO, 50 bij ING. 101 verkopen: “1 stuk tekort”, Opslaan uit en na heropenen nog 100 en 50. Na volledige verkoop zichtbaar op Kooplijst en via Eerder. Na heraankoop stand 10, twee perioden, en dividend 4,00, belasting 0,60 en kosten 1,00 elk één keer |
| Acceptatie 4, Netflix | 15 bij ING en 10 bij DEGIRO wordt na overboeking 11 en 14, samen 25, in één periode. Op 375 px tonen Kooplijst, DEGIRO en *Entertainment* alleen Netflix, “14 van 25 st.”, zonder zijwaarts schuiven |
| Acceptatie 5, Shell | Na de verkoop bij ING op 8 januari is het totaal onbekend, omdat DEGIRO pas vanaf 10 januari bekend is. Daarna staat het op 100. Of het bezit van 8 tot 10 januari onderbroken was, blijft open |
| Voorgeschiedenis | 60 van 100: vervangen kan niet. 100 van 100: vervangen kan, na bevestiging |
| Onbekende boekingssoort in de database | Positie onbekend. Niet en Eerder in portefeuille tonen het aandeel niet en noemen het wel. De boeking is te wijzigen |
| Antwoord valt weg bij opslaan | Wel bewaard: het venster toont de boeking één keer en zegt dat er iets is gewijzigd. Niet bewaard: “Niet opgeslagen.”, met behoud van de invoer |
| Posities niet te lezen | Alle aandelen blijven staan, met een melding en “Posities niet geladen” |
| Verwijderen en stoppen | Met boekingen weigert de server verwijderen. Stoppen met volgen haalt een verkocht aandeel uit Standaard. Opnieuw toevoegen brengt het terug met zijn boekingen |
| Breedte | Van 1280 tot 320 px loopt geen van de drie weergaven buiten het scherm |

`test_bezit.py` en `test_aandelen.py` slagen, de webbouw slaagt en de architectuurcontrole meldt geen schendingen. De volledige testreeks is in deze stap niet gedraaid. De acceptatieproeven zijn na het laatste
herstel opnieuw gedraaid.

`test_bezit.py` bevat drie tests, voor fouten die stil een verkeerd aantal geven: elk stuk telt één keer, een overboeking vanuit een beginpositie vraagt een aansluitende voorgeschiedenis, en een onbekende stand sluit geen bezitsperiode.

## Herstel na review 1

| Bevinding | Aanname die niet klopte, en waar zij besliste | Herstel | Bewijs |
|---|---|---|---|
| R1-F1 | Wat in een beginpositie zit, hoeft niet te kloppen. Besliste bij invoer, correctie en lezen van een overboeking | Analyse toetst de bronkant bij elke ontvangst die meetelt. Dat was te smal; zie het herstel na review 2 | ING begin 10 op 10 januari. Koop 10 en overboeking 14: geweigerd, 4 tekort. Koop 10 en overboeking 4: geweigerd, 6 van 10. Koop 14 en overboeking 4: 4 en 10. Correctie naar 18: geweigerd, 4 tekort. Na elke weigering bleven beide standen gelijk |
| R1-F2 | Zonder betrokken rekening is er geen onzekerheid. Besliste in de historie en bij een half leesbare overboeking | Een fout zonder herkenbare rekening houdt elk totaal open. Een overboeking met één leesbare kant maakt alle rekeningen onzeker | Enige boeking zonder soort, met en zonder rekening: status en totaal in de historie onbekend |
| R1-F3 | Rekenen bij lezen kan geen kwaad. Gold voor beide leesroutes | Uitkomst en registratie worden samen vastgelegd | Met een uitgeschakelde rekenkern geven beide leesroutes dezelfde 25 stuks |
| R1-F4 | Het formulier mag vooraf meebeslissen. Besliste bij rekeningen, bedragen, gelijkblijvende stand, dagvolgorde en brokertotaal | Het formulier vraagt alleen om lege of onleesbare velden. Analyse levert de geldigheid, `ongewijzigd`, `sluit` en de stand per broker, ook als die onbekend is | Zelfde rekening, negatief aantal en dividend 0 worden door Analyse geweigerd |
| R1-F5 | Het voorbeeld mag korter zijn dan de historie | Beide gebruiken hetzelfde onderdeel voor perioden en dezelfde tekst voor een onzekere stand | Proef 5: perioden vóór en na opslaan gelijk. Op 375 px noemt het voorbeeld 8 tot 10 januari als onzeker |
| R1-F6 | Elke wijziging verhoogt het versienummer | Het venster vergelijkt de herlezen volgkeuze en lijststatus met wat is gevraagd | Volgen aan en uit en Stoppen, elk met verloren antwoord: wel bewaard geeft geen foutmelding, niet bewaard geeft “Niet opgeslagen.” |

Behouden: 4 stukken die al in de beginpositie van DEGIRO zitten geven 6 bij ING. Netflix geeft 6 en 4, en 11 en 14.

Deze proeven liepen op 31 december 2026 op de herstelde versie, via de routes van de applicatie en voor R1-F5 en R1-F6 ook in de browser. De acceptatieproeven hierboven zijn van vóór dit herstel; alleen de uitkomsten in dit onderdeel zijn opnieuw getoond.

## Herstel na review 2

**Aanname die niet klopte:** of een kant meetelt, bepaalt of zij wordt gecontroleerd. Zij besliste op vier plaatsen in [bezit.py](../../../../backend/aimm/analyse/bezit.py): bij de broncontrole, bij het overslaan van een onleesbare leverancier, bij het tekort in de lus en bij de aparte weigering van overboekingen.

**Eén regel in de plaats daarvan.** `_loop` houdt per rekening bij wat er volgens de boekingen staat en welk deel bewezen is, met dezelfde regel voor de voorgeschiedenis en voor de stand vanaf de beginpositie.

- Gaat er meer af dan er staat, dan is dat een tekort en vervalt de wijziging, met datum, rekening en aantal.
- Gaat er meer af dan bewezen is, dan is de levering onbewezen. Alleen die ontvangst telt niet als zeker, en wat daar weer van afhangt evenmin.
- De controle eindigt als er in een ronde geen onbewezen levering meer bij komt. Elke overboeking kan maar één keer onbewezen worden.

| Proef | Uitkomst |
|---|---|
| R2-F1: koop 14, overboeking 4, beginposities 10 bij ING en 4 bij DEGIRO | Correctie naar 18 geweigerd: ING komt op 8 januari 2026 4 stuks tekort. Beide leesroutes tonen daarna nog 10 en 4. Ook invoer van 18 en verlaging van de koop naar 3 worden geweigerd |
| R2-F2: dezelfde reeks zonder beginpositie bij DEGIRO, koop onleesbaar | DEGIRO onbekend, ING houdt 10 uit zijn eigen beginpositie. Verkoop van 4 bij DEGIRO geweigerd, verkoop van 10 bij ING mogelijk. Herstel naar 14 kan, naar 13 niet |
| Onafhankelijke ontvangsten | DEGIRO houdt 6 uit een eigen aankoop en 5 uit een andere rekening als zeker: samen 11. Alleen de 4 uit de onleesbare bron vervallen |
| Keten van drie rekeningen | De onzekerheid gaat mee naar de derde rekening |
| Schade na de overboeking | De ontvangst van 4 blijft zeker |
| Eerdere gevallen | Koop 10 met overboeking 14: 4 tekort. Koop 10 met overboeking 4: 6 van 10, geweigerd. Koop 14 met overboeking 4: 10 en 4. Alleen DEGIRO in een beginpositie: 6 en 4. Netflix: 6 en 4, en 11 en 14 |
| Vergelijking met de vorige versie, willekeurige leesbare reeksen | 26.766 aanvaarde wijzigingen geven exact dezelfde uitkomst. In 449 gevallen weigert alleen de nieuwe versie, steeds om een tekort. Nergens vervalt een weigering |
| R2-F3: 500 boekingen | De query geeft 500 rijen en de uitkomst van 240 kB één keer. Bij een andere boeking vervalt de uitkomst nog steeds |

De route-proeven liepen op 31 december 2026 via de applicatie, de overige rechtstreeks op Analyse. Het scherm is in deze ronde niet gewijzigd en niet opnieuw bekeken.

**Wat onzeker blijft:** van een onleesbare boeking vertrouwt AIMM de datum en soort die nog wel te lezen zijn. Ontbreekt een van beide, of is het een beginpositie, dan staat de rekening op elk moment open.

## Herstel na review 3

| Bevinding | Aanname die niet klopte, en waar zij besliste | Herstel |
|---|---|---|
| R3-F1 | Een overboeking hoeft pas bewezen te zijn als een kant meetelt. Besliste bij het opslaan en bij de vraag of een beginpositie de ontvangst kan bevatten | `wijzig_bezit` legt elke overboeking die de belegger opslaat langs het bewijs dat `_bepaal` al levert. `_past_niet` telt elke bewezen ontvangst mee |
| R3-F2 | Een fout raakt altijd een bekende rekening. Besliste per soort boeking of het totaal openstaat | Eén voorwaarde na elke doorloop: is er een fout en staat geen rekening open, dan staat het totaal open. De losse bepaling bij fouten zonder rekening is vervallen |
| R3-F3 | Een ingevulde ontvangende rekening betekent een ontvangst. Besliste in `_boek` | `_erbij` bepaalt de richting per soort, op alle plaatsen in de doorloop |

Uitgangspunt bij R3-F1: koop 14 op 5 januari, overboeking 4 op 8 januari, beginposities 10 bij ING en 4 bij DEGIRO op 10 januari. Bij elke weigering bleven de boekingen ongewijzigd.

| Proef op Analyse, 31 december 2026 | Uitkomst |
|---|---|
| Overboeking naar 5, 3 of 18 | Geweigerd: 9 van 10, 11 van 10 en 4 stuks tekort |
| Koop onleesbaar, overboeking naar 5 of 18 | Geweigerd: niet te bewijzen. De beginposities 10 en 4 blijven zeker. Herstel van de koop naar 14 kan |
| Koop naar 15, daarna overboeking naar 5 | De koop kan: de beginposities blijven gelden. De overboeking is geweigerd, want 5 past niet in de 4 van DEGIRO |
| Enige boeking zonder rekening, voor zes soorten | Status en totaal in de historie onbekend |
| Koop 14, verkoop 4 met een achtergebleven ontvangende rekening | 10, ook als dat de eigen rekening is |
| Geldige overboekingen | Alleen DEGIRO in een beginpositie: 6 en 4. Alleen ING: 10 en 4. Netflix: 6 en 4, en 11 en 14 |
| Vergelijking met de vorige versie, willekeurige leesbare reeksen | 22.545 aanvaarde wijzigingen geven dezelfde uitkomst. Eén keer weigert alleen de nieuwe versie, bij een overboeking zonder aansluiting |

**Wat bij een onvolledige voorgeschiedenis onbewezen blijft:** een overboeking die al in de historie staat, blijft staan als een latere wijziging van een andere boeking haar aansluiting verbreekt. De beginposities gelden dan nog. Het venster toont waar de voorgeschiedenis op uitkomt. De overboeking zelf is pas weer te wijzigen als de reeks aansluit.

## Herstel na review 4

**R4-F1. Aanname die niet klopte:** wie een onleesbare boeking herstelt, hoeft niets te bewijzen. Zij besliste op één plaats, in `wijzig_bezit`. Die ruimte is bedoeld om niet op een ándere onleesbare boeking vast te lopen, maar gold ook voor de overboeking die de belegger zelf invulde.
**Herstel:** de uitzondering geldt alleen nog voor fouten bij andere boekingen.

Proef op Analyse, 31 december 2026: koop 14 bij ING en overboeking van 4 naar DEGIRO, van beide ontbreekt het aantal. Getoetst met een beginpositie bij beide rekeningen, alleen bij ING, alleen bij DEGIRO en bij geen van beide. De uitkomst is telkens gelijk:

| Stap | Uitkomst |
|---|---|
| Overboeking herstellen naar 18 of 4 terwijl de koop onleesbaar is | Geweigerd: of ING die stukken had, staat niet vast |
| Eerst de koop herstellen naar 14 | Kan |
| Daarna de overboeking naar 18 | Geweigerd: 4 stuks tekort |
| Daarna de overboeking naar 4 | Kan: 10 en 4 |

`test_bezit.py` bewaakt deze volgorde met een beginpositie bij beide rekeningen.

## Hersteld tijdens de bouw

- Een overboeking naar dezelfde rekening maakte van 1 stuk 2. Analyse weigert haar nu, ook bij een correctie en bij een nieuw ingevoerde gelijknamige rekening.
- Op 375 px schoof de pagina zijwaarts door een ongeldige rasterregel in de CSS.
- Een onbekende boekingssoort liet het transactievenster vastlopen, juist waar de reden staat. Analyse geeft zo'n soort nu als ontbrekend door en de belegger kan haar kiezen.
- Op 375 px brak de naam van de broker af.

## Afwijkingen van het voorbeeld

- In het vlak staat de positie op een eigen regel. Zo blijven de drie bestaande kolommen.
- De lijst gaat onder 1120 px over op de telefoonweergave; dat was 1000 px. De extra kolom past daaronder niet.

## Grenzen en resterende risico's

- Verdwijnt een boeking uit de database, dan merkt AIMM dat alleen als de stand daardoor tekortkomt.
- Een rekening is niet te hernoemen.
- Een overboeking van vóór de beginpositie van de leverende rekening kan pas na het aanvullen van haar eerdere boekingen. Wie die niet kent, legt bij de ontvangende rekening een beginpositie vast.
- Heeft een rekening al een beginpositie en gingen er daarvóór meer overboekingen vanaf, dan sluit de reeks na de eerste nog niet aan en wordt die geweigerd. Haal dan de beginpositie weg vóór je de eerdere boekingen invoert, voer de volledige historie in en leg zo nodig de beginpositie opnieuw vast.
- Zijn meer overboekingen van vóór een beginpositie onleesbaar, dan is geen ervan los te herstellen. De beginposities blijven dan gelden. Weghalen en de historie opnieuw invoeren kan wel.
- Een onleesbare verkoop van vóór een beginpositie is ook te herstellen zolang de aankoop onleesbaar is, zelfs naar een te hoog aantal. De beginpositie verandert daardoor niet. Bij herstel van de aankoop meldt AIMM het tekort, en de verkoop is dan nog te verbeteren.
- Een verkoop of overboeking in de voorgeschiedenis kan pas na de aankoop waaruit zij komt, ook als er een beginpositie is. Zonder beginpositie gold dat al.
- Bij een boeking zonder leesbare soort zijn alle rekeningen van dat aandeel onbekend, omdat het een splitsing kan zijn.
- Boekingen na een noteringswissel zijn niet in de browser beproefd. Andere browsers dan Chromium ook niet.
- Tijdens de proef is het databasewachtwoord van de wegwerp-testomgeving in het logboek gekomen. Het staat niet in Git. API-sleutels zijn niet getoond.
