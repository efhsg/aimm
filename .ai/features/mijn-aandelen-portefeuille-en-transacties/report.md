# Verslag Mijn aandelen: portefeuille en transacties

## Resultaat

De belegger boekt per aandeel zijn transacties en ziet hoeveel stukken hij heeft, bij welke broker en in welke perioden. Het positiefilter werkt samen met lijst, sector en zoekterm in alle drie weergaven.
Een verkocht aandeel blijft met zijn boekingen vindbaar via **Eerder in portefeuille**. Wat niet vaststaat, heet “Positie onbekend”, met de reden.

## Keuzes

- **Analyse beslist** ([bezit.py](../../../backend/aimm/analyse/bezit.py)): standen, perioden, tekorten en of een voorgeschiedenis aansluit. Het voorbeeld vóór opslaan is dezelfde berekening als het opslaan zelf.
  Zij rekent met breuken, zodat ook een derde stuk volledig te verkopen is.
- **Eén regel voor een beginpositie.** Zij bevat per rekening alle stukmutaties tot en met het einde van haar dag. Dividend, belasting en kosten houden hun echte datum, ook vóór die dag, en wijzigen nooit de stukken of een periode.
- **Een overboeking heeft twee kanten.** Een ontvangst telt alleen als de leverende rekening haar aantoonbaar draagt. Zit de levering al in een beginpositie, dan moeten de eerdere boekingen van die rekening precies op die beginpositie uitkomen.
- **Opslag bewaart de invoer met de uitkomst van Analyse** ([opslag.py](../../../backend/aimm/opslag.py), `Bezit`), bij het nummer van het aandeel. Lezen rekent niet. Analyse bepaalt de uitkomst alleen opnieuw als de boekingen of haar rekenregel zijn gewijzigd. Elke wijziging noemt de versie die de belegger zag. Een verouderde versie wordt geweigerd.
- **Rapportage filtert en toont.** [overzicht.ts](../../../frontend/app/overzicht.ts) past het positiefilter toe op dezelfde plek als de andere filters.
- [design.md](../../../docs/ontwerp/design.md#mijn-aandelen) is bijgewerkt.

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
| R1-F1 | Wat in een beginpositie zit, hoeft niet te kloppen. Besliste bij invoer, correctie en lezen van een overboeking | `_toets_leveringen` in Analyse beoordeelt de bronkant één keer. Bij een tekort in de lus vervalt ook de zekerheid van de ontvanger. Vanaf een rekening met een onleesbare stand is overboeken geweigerd | ING begin 10 op 10 januari. Koop 10 en overboeking 14: geweigerd, 4 tekort. Koop 10 en overboeking 4: geweigerd, 6 van 10. Koop 14 en overboeking 4: 4 en 10. Correctie naar 18: geweigerd, 4 tekort. Na elke weigering bleven beide standen gelijk |
| R1-F2 | Zonder betrokken rekening is er geen onzekerheid. Besliste in de historie en bij een half leesbare overboeking | Een fout zonder herkenbare rekening houdt elk totaal open. Een overboeking met één leesbare kant maakt alle rekeningen onzeker | Enige boeking zonder soort, met en zonder rekening: status en totaal in de historie onbekend |
| R1-F3 | Rekenen bij lezen kan geen kwaad. Gold voor beide leesroutes | Uitkomst en registratie worden samen vastgelegd | Met een uitgeschakelde rekenkern geven beide leesroutes dezelfde 25 stuks |
| R1-F4 | Het formulier mag vooraf meebeslissen. Besliste bij rekeningen, bedragen, gelijkblijvende stand, dagvolgorde en brokertotaal | Het formulier vraagt alleen om lege of onleesbare velden. Analyse levert de geldigheid, `ongewijzigd`, `sluit` en de stand per broker, ook als die onbekend is | Zelfde rekening, negatief aantal en dividend 0 worden door Analyse geweigerd |
| R1-F5 | Het voorbeeld mag korter zijn dan de historie | Beide gebruiken hetzelfde onderdeel voor perioden en dezelfde tekst voor een onzekere stand | Proef 5: perioden vóór en na opslaan gelijk. Op 375 px noemt het voorbeeld 8 tot 10 januari als onzeker |
| R1-F6 | Elke wijziging verhoogt het versienummer | Het venster vergelijkt de herlezen volgkeuze en lijststatus met wat is gevraagd | Volgen aan en uit en Stoppen, elk met verloren antwoord: wel bewaard geeft geen foutmelding, niet bewaard geeft “Niet opgeslagen.” |

Behouden: 4 stukken die al in de beginpositie van DEGIRO zitten geven 6 bij ING. Netflix geeft 6 en 4, en 11 en 14.

Deze proeven liepen op 31 december 2026 op de herstelde versie, via de routes van de applicatie en voor R1-F5 en R1-F6 ook in de browser. De acceptatieproeven hierboven zijn van vóór dit herstel; alleen de uitkomsten in dit onderdeel zijn opnieuw getoond.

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
- Bij een boeking zonder leesbare soort zijn alle rekeningen van dat aandeel onbekend, omdat het een splitsing kan zijn.
- Boekingen na een noteringswissel zijn niet in de browser beproefd. Andere browsers dan Chromium ook niet.
- Tijdens de proef is het databasewachtwoord van de wegwerp-testomgeving in het logboek gekomen. Het staat niet in Git. API-sleutels zijn niet getoond.
