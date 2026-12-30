# Verslag D8 — De vernieuwde dialoog

## Resultaat

Het schrijfvlak staat bovenaan, met hooguit drie vervolgvragen van de specialist eronder. Een klik op een bevestigd cijfer toont de waarde, status,
berekening en jaarreeks direct onder de zin of tabel. Eén balk toont dienst, model, denktijd, week en context. De nieuwste ronde staat bovenaan.

## Keuzes

- **Vervolgvragen in een blok.** [dialoog.md](../../../../duiding/dialoog.md) vraagt om een blok `vervolg` onder het antwoord. Duiding haalt het eruit, ook terwijl de tekst nog binnenkomt,
  en Opslag bewaart de vragen los van het antwoord. Kopie en citaat bevatten ze daardoor niet.
- **Verbruik in één vorm.** [verbruik.py](../../../../backend/aimm/duiding/verbruik.py) bewaart per limiet de duur, het percentage, het herstartmoment en het meetmoment.
  Een limiet zonder bekende duur telt niet mee. Claudes context komt uit `get_context_usage`; mislukt die meting, dan is zij onbekend en blijft het antwoord staan.
- **De jaarreeks leest de vastgelegde kaart.** [jaarreeks.tsx](../../../../frontend/app/dialoog/jaarreeks.tsx) neemt dezelfde naam op dezelfde kaart en rekent niets uit.
  Een voorbehoud dat alleen voor bepaalde jaren geldt, stond tot nu toe als zin op de kaart. Analyse legt het nu per cijfer en jaar vast; de kaart geeft het mee.
- **Een smalle reeks loopt door op een volgende rij** met dezelfde schaal, zodat elk bedrag heel blijft en een verlies altijd onder de nullijn staat.
- **Een tabel met veel kolommen** wordt in het paneel en op de telefoon een lijst per begrip. De eerste kop, zoals de eenheid, en elke kop met een verwijzing blijven erboven staan.
- **De reden bij een niet te controleren getal** staat nu altijd in het antwoord zelf. Voorheen stond zij in het paneel naast de analyse.
- **Esc** sluit één ding tegelijk: eerst waar de focus staat, daarna het venster.

## Herstel na de eerste review

Per bevinding de aanname die niet klopte, waar zij besliste en wat haar vervangt.

| Bevinding | Aanname | Waar zij besliste |
|---|---|---|
| R1-F1 | Rapportage mag afleiden bij welke cijfers een voorbehoud hoort | `rapport.tsx`, `klant.tsx`, `rendement.tsx`, `groei.tsx`, `winstbrug.tsx`, `kapitaalallocatie.tsx`, `winstkwaliteit.tsx`, `bronverantwoording.tsx`, `cijferkenmerk.ts` |
| R1-F2 | Een kop is platte tekst en de eerste kop is overbodig | `benoemCellen` in `antwoord.tsx` en de smalle tabel in `dialoog.module.css` |
| R1-F3 | Alle eerdere rondes hebben dezelfde periode | `Overstap` in `index.tsx` |
| R1-F4 | Een korte vraag past altijd in de ingekorte kop | `isRijk` in `beurt.tsx` |
| R1-F5 | Er is hooguit één vervolgblok en het is goed afgesloten | `splits` en `_vervolgblok` in `programma.py` |
| R1-F6 | Een meting heeft altijd de verwachte vorm | `_meet_context` en `_meld_limiet` in `claude.py`, het verbruik in `codex.py`, `verbruik.py` |
| Afspraak 3 | Een liggende staaf volstaat als het smal wordt | `Jaarreeks` in `jaarreeks.tsx` |

**Voorbehoud per jaar (R1-F1).** [jaargrenzen.py](../../../../backend/aimm/analyse/jaargrenzen.py) legt per cijfer en jaar de reden vast. Een andere lengte of een boekjaar dat niet aansluit,
volgt uit de begin- en einddatum van het bedrag zelf en geldt voor elk bedrag over dat boekjaar, niet voor marges, balansstanden of getallen per 100.
De grenzen die alleen een onderneming kent, staan in [ondernemingsgrenzen.py](../../../../backend/aimm/analyse/ondernemingsgrenzen.py). Rapportage koppelt het cijfer en toont de tekst.

- Het voorbehoud staat nu bij het afwijkende jaar zelf. Eerder stond het bij beide jaren van een vergelijking.
- De analyseversie is verhoogd (nu 49, zie [het tweede herstel](#herstel-na-de-tweede-review)). Een gesprek op een oudere uitkomst volgt de bestaande weg: *De cijfers van dit gesprek zijn niet te lezen*, met *Overstappen*. Het toont dus geen reeks zonder voorbehoud.

**Overig.** Alle vervolgblokken gaan uit het antwoord; een blok zonder afsluiting eindigt vóór elk volgend blok. Een meting met een andere vorm geeft *onbekend*, ook bij Codex en bij de weeklimiet.
De rondegrens noemt aan beide kanten precies de rondes met hun periode. Een nieuwe poging toont ook een lange vraag weer voluit.

## Herstel na de tweede review

| Bevinding | Aanname | Waar zij besliste |
|---|---|---|
| R2-F1 | Een grens hoort bij de schermperiode en bij een plaats in de jaarrij | `met_jaargrenzen` knipte de jaren af op 5 of 10. Kaarten zonder zo'n plaats kregen niets: Herinvestering, Koers en jaarwinst, de posten van de kasbrug, rente bij Weerbaarheid, inkoop, en op Prijs dividend, inkoop en de winst per boekjaar |
| R2-F2 | De specialist schrijft de blokopening letterlijk na | `_zichtbaar`, `_blok` en `_vervolgblok` in `programma.py`, voor alle drie de blokken |
| R2-F3 | Een verlopen percentage verdwijnt met de volgende geslaagde opvraag | `modelkeuze.tsx` bewaart de laatste meting; alleen de server toetste het herstartmoment |

**De grens hoort bij het bedrag (R2-F1).** [jaargrenzen.py](../../../../backend/aimm/analyse/jaargrenzen.py) zet elk bedrag met zijn eigen begin- en einddatum af tegen alle boekjaren van de onderneming.
Hetzelfde jaar krijgt zo overal dezelfde zin: *2020 telt 53 weken, een gangbaar boekjaar 52*. De zin noemt alleen het eigen jaar, omdat de andere lange jaren per reeks verschillen (Micron: tot 2009 terug).
Per periode blijft alleen wat van het beginjaar afhangt: *niet te vergelijken met 2021* bij Groei en welke jaren meetellen in de som van de kas.

- Herinvestering, Koers en jaarwinst en de bedragen op Prijs dragen de zin in het bestaande veld `voorbehoud`. Weerbaarheid, de kasbrug en inkoop bij Aandelen lezen haar met `jaargrens`.
- Een gerapporteerd naast een afgeleid bedrijfsresultaat volgt dezelfde regel als de lengte: de grens staat bij de jaren die van de gangbare vaststelling afwijken, niet meer bij alle jaren.
- Een breuk tussen twee jaren blijft bij beide staan en noemt ze, ook als het scherm alleen het tweede toont.
- De analyseversie is 49. Een gesprek op versie 48 of ouder houdt zijn vastgelegde cijfers en volgt de bestaande melding met *Overstappen*.

**Blokopening (R2-F2).** Eén functie in [programma.py](../../../../backend/aimm/duiding/programma.py) herkent de opening, tijdens het binnenkomen en daarna, voor alle drie de blokken: drie backticks, eventueel spaties op dezelfde regel,
en de naam in kleine letters of hoofdletters. Daar eindigt zij. Andere opmaak, zoals tildes of een kop *Vervolg*, blijft gewone antwoordtekst.

**Verlopen limiet (R2-F3).** [statusbalk.tsx](../../../../frontend/app/dialoog/statusbalk.tsx) laat een percentage zelf vervallen op het herstartmoment, toen nog met een eigen kopie van de regel van de server.
Een andere limiet die nog geldt, blijft staan. Sinds de derde review beslist Duiding dat; zie hieronder.

## Herstel na de derde review

| Bevinding | Aanname | Waar zij besliste |
|---|---|---|
| R3-F1 | Een voorbehoud dat het gesprek kan lezen, ziet de belegger ook | `cijfer(…)` zet de zin in `data-voorbehoud`; geen kaart hoefde haar ook te tonen. Dat gold voor elke kaart met jaarbedragen: Groei, Winstbrug, Aandelen, Marge, Klant, Rendement, Kas, Kasbrug, Weerbaarheid, de tegel Kas per winst en op Prijs de prijshistorie, de uitkering, de vereiste groei en de bedragen. Herinvestering en Koers en jaarwinst gaven haar alleen aan hun cijferlijst |
| R3-F2 | Het scherm mag de geldigheidsregel van Duiding herhalen als de opvraag mislukt | `verval` en `useGeldend` in `statusbalk.tsx`, naast `geldend` in `verbruik.py` |

**Het voorbehoud staat op de kaart (R3-F1).** Elke zin uit `data-voorbehoud` staat nu ook als gewone tekst bij de grafiek: één keer per zin, met de jaren ervoor. Analyse en de analyseversie zijn niet gewijzigd.

- `Grenzen` in [bronverantwoording.tsx](../../../../frontend/app/verdienkracht/bronverantwoording.tsx) vervangt `Breuken` en houdt haar vorm. De kaarten geven haar dezelfde plaatsen in de jaarrij als hun bedragen.
- De regel staat buiten het element van het cijfer en telt dus niet mee in de uitgelezen waarde. Op de tegel Kas per winst, die zelf het cijfer is, slaat het lezen haar over.
- Groei en Winstbrug zeiden hetzelfde over weken en vaststelling in eigen woorden. Die zinnen zijn vervangen, zodat het er niet dubbel staat. De regel bij Marge over de *groei* van de omzet blijft: die gaat over twee jaren.
- Bij Kas is het samengevoegde voorbehoud per jaar opgesplitst in zinnen die ook op de kaart staan. Het bedrag aan ontvangsten per jaar is toelichting bij het cijfer.
- Een rekenwijze, zoals *aantal in 2020 / aantal in 2025 − 1*, heette in het gesprek ten onrechte *Voorbehoud*. Zij staat nu apart in `data-uitleg`.
- Het cijferpakket leest dezelfde kaarten en bevat de zinnen dus ook. Een al vastgelegde basis wijzigt niet.

**Eén eigenaar van de geldigheid (R3-F2).** `geldend` in [verbruik.py](../../../../backend/aimm/duiding/verbruik.py) geeft vooraf welke limieten nu gelden en wat er na elk vervalmoment geldt, met dat moment als `vanaf`.
[statusbalk.tsx](../../../../frontend/app/dialoog/statusbalk.tsx) kiest alleen nog op de klok. Alleen een vervaltijdstip per limiet zou de volgorde en de terugval naar *onbekend* bij het scherm laten.

## Herstel na de vierde review

| Bevinding | Aanname | Waar zij besliste |
|---|---|---|
| R4-F1 | Rapportage mag het voorbehoud over de gekozen periode vervangen door dat over de langste, zodat de zin overal gelijk luidt | `rendementsvoorbehoud` in [index.tsx](../../../../frontend/app/verdienkracht/index.tsx), en daarmee de regel *Let op* op de kaart Rendement, de vergelijking van aandelen en de status op de kaart in het gesprek. De tegel Rendement gebruikt alleen óf er een voorbehoud is |

Het derde herstel voegde die keuze toe om bijna gelijke zinnen op de kaart te vermijden. Zij is weg: de functie geeft weer het voorbehoud dat Analyse bij de gekozen periode levert, zoals op `main`.
De jaarbedragen houden hun eigen jaargrenzen uit Analyse. Noemen de zin over de periode en die bij een jaarbedrag verschillende jaren, dan zijn beide waar en staan beide op de kaart.

## Herstel van de overlap in de tegel

| Aanname | Waar zij besliste |
|---|---|
| Een tegel heeft hooguit één regel met de vorm van een status | De gedeelde `Tegel` in [kerncijfers.tsx](../../../../frontend/app/verdienkracht/kerncijfers.tsx). Het derde herstel gaf ook het voorbehoud de klasse `tegelstatus`. In de brede tegel wijst die klasse één rastervak aan, dus vielen beide teksten over elkaar. Een smalle tegel stapelt haar regels en had de fout niet |

De tegel heeft nu één vak met de statusregel en het voorbehoud onder elkaar. Het voorbehoud houdt zijn eigen markering en blijft zo buiten de uitgelezen waarde. Alleen de tegel *Kas na leases en rente / groepswinst* (*Kas per winst*) geeft nu een voorbehoud mee. Elke andere tegel die dat later doet, krijgt dezelfde indeling.

## Bewijs

Op 29 december 2026 in de testomgeving, met de testdienst en de leveringen van Ahold Delhaize en Shell uit de gedeelde broncache. Codex en Claude Code zijn de echte programma's; het model is nagebootst.

| Proef uit de spec | Uitkomst |
|---|---|
| 1 Drie rondes openen | Schrijfvlak één regel. Ronde 3 open, 1 en 2 tonen vraag en eerste zin |
| 2 Meekijken tijdens binnenkomen | Geen deel van het blok in het antwoord. Daarna drie vragen; de kopie bevat ze niet |
| 3 Halve zin en een vraag van de Tegenstem | De zin blijft, de vraag volgt, de rol is Tegenstem, niets verstuurd |
| 4 Afwijkende blokken | Onbekende rol: vraag blijft, rol vervalt. Zonder reden: vraag zonder reden. Vijf vragen: drie. Onleesbaar: geen. Het antwoord bleef heel |
| 5 Groepswinst van 2025 | 2.246, 2.546, 1.874, 1.764 en 2.264, gelijk aan de kaart. Bij 10 jaar staat het voorbehoud over 53 weken in *Vergroot* vóór de eerste klik en bij de geopende reeks |
| 5 Open jaar en verlies | Rendement van Ahold Delhaize: 2020 open, met reden. Shell: 2020 −21.534, en 20.630, 42.874, 19.636, 16.521 en 18.119 zoals in de spec |
| 6 Koersverandering | +4,44% met status en berekening, zonder reeks |
| 7 Verbruik | Codex Week 6% en Context 27%. Claude 53%, niet 74%. Na het herstartmoment: onbekend |
| 8 Bestaande werking | Vijf niet te controleren getallen met reden, tegenvraag, mislukte beurt, dienstwissel met citaat, vervallen cijfer, verdwenen sessie en gekozen kaarten met verslagtekst. Na een overstap in ronde 2 van 3 staat de grens er ook met alles dicht. *Zonder links*: geen aantal, wel de uitleg |
| 9 Alleen toetsenbord | Nieuw gesprek, schrijven, rol zoeken, doorvragen, versturen en een cijfer openen en sluiten |
| 390 px, laag scherm en donker | Geen zijwaarts schuiven op 390 px; elk bedrag in tabel en reeks is heel |

De browserproef vond drie fouten die nu hersteld zijn: Esc deed niets zolang de cursor in de tekst stond, een nieuw gesprek kreeg geen focus, en bij een open jaar stond “reden hierboven” in plaats van de reden.

`scripts/check.sh` (499 tests en de types) en `scripts/architectuur.sh` slaagden. Er is geen automatische test bijgekomen. Na `check.sh` wijzigde alleen de tekst van een keuzelijst die nog laadt;
de types zijn daarna opnieuw gecontroleerd.

### Na het herstel, 30 december 2026

| Proef | Uitkomst |
|---|---|
| Alle 12 ondernemingen in de app, oude en nieuwe berekening naast elkaar | Bedragen, statussen en redenen gelijk. Eén zin schrijft opeenvolgende jaren nu als bereik (*2021–2026*) |
| Ahold Delhaize, 10 jaar | 53 weken staat bij 2020 op elk bedrag over het boekjaar en niet bij marge, rendement, balansstanden, aantal aandelen of per 100. In *Vergroot* zichtbaar vóór de eerste klik |
| Boekjaren die niet aansluiten, nagebootst | Beide jaren krijgen de reden van de kaart: het einde, het volgende begin en 90 dagen ertussen |
| Tabel met *Bedragen in miljoenen USD* en een onjuiste link in een kop, 390 px | Eenheid blijft staan. Het teken staat bij de kop en bij het bedrag; een klik geeft de reden |
| Shell, 2019–2025, 390 px | 2020 −21.534 onder de nullijn, alle bedragen heel, niets schuift zijwaarts |
| Wissel 5–10–5 | *Vanaf ronde 3: 5 jaar · Ronde 2: 10 jaar* en *Ronde 2: 10 jaar · Ronde 1: 5 jaar* |
| Vraag van 84 tekens, 390 px | Staat in de geopende ronde voluit |
| Twee blokken; open blok vóór een tegenvraag | Vragen uit beide blokken, niets in het antwoord. De tegenvraag blijft een tegenvraag |
| Afwijkende contextmeting: tekst, lijst, ontbrekend, geen getal | Context onbekend, beurt *klaar*. Getoetst op de code die Claude bedient, met nagebootste antwoorden |
| Gesprek op versie 46 | Melding en *Overstappen*; geen reeks |

499 backendtests, de typecontrole en `scripts/architectuur.sh` slaagden. Er is geen automatische test bijgekomen.

### Na het tweede herstel, 30 december 2026

| Proef | Uitkomst |
|---|---|
| Elk jaarbedrag op alle kaarten bij 5 en 10 jaar, 12 ondernemingen; van Ahold Delhaize en Shell ook Prijs | 4.476 verschillende bedragen, waarvan 1.044 op meer plaatsen. Geen gelijk bedrag met een andere waarschuwing en geen waarschuwing over een ander jaar |
| Ahold Delhaize, 2.659 miljoen EUR bij 10 jaar | Dezelfde zin over 53 weken op Winst en kas en op Herinvestering |
| Ahold Delhaize bij 5 jaar | Weerbaarheid toont 2020 mét de zin bij resultaat, rente en hun verhouding. De kaarten vanaf 2021 tonen haar nergens |
| Ahold Delhaize 2020, bedragen zonder de zin | Alleen standen (kas, verplichtingen, kapitaal, aantal aandelen), verhoudingen binnen één jaar en betaalde dividenden per aandeel op een dag |
| Shell, geen afwijkend boekjaar | 61 cijfers over 2020, geen waarschuwing |
| Oude en nieuwe berekening, 12 ondernemingen | Buiten de grenzen zelf wijzigt alleen het voorbehoud bij Herinvestering |
| `vervolg` met spatie, tab, hoofdletter en in kapitalen, per teken binnengekomen | Niets zichtbaar, de vraag gelezen. Ook met een `Tegenvraag` of `herkomst` ernaast |
| Codeblok, `vervolg` in een zin, kop *Vervolg* en tildes | Tekst blijft gelijk |
| Gesprek op versie 48 openen | Melding en *Overstappen*; geen reeks. De vastgelegde cijfers blijven dezelfde |
| Open balk, opvraag mislukt rond het herstartmoment | Vóór het moment 71% en 64%. Een seconde erna is Claudes week *onbekend* en toont Codex zijn 5 uur, die nog geldt |

499 backendtests, de typecontrole en `scripts/architectuur.sh` slaagden. Eén bestaande test kreeg een extra argument; er is geen test bijgekomen.

### Na het derde herstel, 30 december 2026

Proef in de browser: per kaart elke zin uit `data-voorbehoud` naast de zichtbare tekst van die kaart, met *Bekijk bedragen* dicht. Micron is daarvoor alleen-lezen uit de live app naar de testdatabase gekopieerd.

| Onderneming | Vóór het herstel | Na het herstel |
|---|---|---|
| Ahold Delhaize, 10 en 5 jaar en Prijs | Op 11 kaarten ontbraken zinnen | Geen zin ontbreekt |
| Micron, 10 en 5 jaar en Prijs | Op 14 kaarten ontbraken zinnen | Geen zin ontbreekt |
| Shell, 10 en 5 jaar en Prijs | Op 4 kaarten ontbraken zinnen, geen over weken | Geen zin ontbreekt en geen waarschuwing over weken |

| Bedrag over 2020, Ahold Delhaize | 10 jaar | 5 jaar |
|---|---|---|
| Rente 495 op Weerbaarheid | *2020 · Beperkt vergelijkbaar: 2020 telt 53 weken, een gangbaar boekjaar 52.* | Dezelfde zin; de kaart toont ook dan 2020 |
| Investeringen 2.659 op Herinvestering | Dezelfde zin | 2020 staat niet op de kaart, de zin ook niet |

| Balk met mislukte opvraag | Vóór het moment | Erna |
|---|---|---|
| Herstartmoment gemeld | Codex week 71%, Claude week 64% | Codex 5 uur 12%, Claude week onbekend |
| Geen herstartmoment gemeld | Dezelfde percentages | Dezelfde uitkomst, op de eigen duur van de limiet |

`geldend` zelf is los getoetst zonder meting, met en zonder herstartmoment en met een al verlopen limiet.

Dezelfde vastgelegde cijfers zijn uitgelezen met het scherm van vóór en na dit herstel, voor de drie ondernemingen bij 5 en 10 jaar: 3.984 cijfers met dezelfde naam, hetzelfde jaar en dezelfde waarde. In geen waarde staat een waarschuwing over weken.
Een eerste versie zette op de tegel Kas per winst de zin wel in de waarde; dat is hersteld en opnieuw gemeten.

499 backendtests, de typecontrole en `scripts/architectuur.sh` slaagden. Op 390 px schuift Weerbaarheid niet zijwaarts. Er is geen test bijgekomen.

### Na het vierde herstel, 30 december 2026

Shell in de browser, met de vastgelegde jaarcijfers en met een nagebootste, bevestigde beginbalans over 2020. Voor die nabootsing zijn de balansbedragen van eind 2020 ook als beginstand gebruikt. Zij is alleen in de proef gebruikt en niet opgeslagen.

| Plaats | Vastgelegde cijfers | Beginbalans 2020 bevestigd |
|---|---|---|
| *Let op* op Rendement, 10 jaar | 2021–2025 | 2020–2025 |
| *Let op* op Rendement, 5 jaar | 2021–2025 | 2021–2025 |
| Jaarbedragen op Rendement, 10 en 5 jaar | 2021–2025 | 2020–2025 |
| Vergelijking met Ahold Delhaize, vijf jaar | 2021–2025 | 2021–2025 |

Elke zin uit `data-voorbehoud` op de kaart Rendement staat ook zichtbaar op die kaart. De typecontrole slaagde. De eerdere proeven en de backendtests zijn niet herhaald: er is één functie in Rapportage gewijzigd.

### Na het herstel van de overlap, 30 december 2026

Shell in de browser, tegel *Kas na leases en rente / groepswinst*. Gemeten is of tekstregels in de tegel elkaar raken of buiten de tegel vallen.

| Breedte, bij 5 en 10 jaar | Vóór het herstel | Na het herstel |
|---|---|---|
| 1280 en 1600 px | Statusregel en voorbehoud over elkaar | Beide volledig leesbaar, onder elkaar |
| 390 px | Geen overlap | Geen overlap, de pagina schuift niet zijwaarts |

De andere vijf kerncijfers hadden en hebben geen overlap. Beide teksten zijn gelijk gebleven. De waarde is voor en na het herstel met de leesregel van de dialoog bepaald en in alle zes standen gelijk, zonder het voorbehoud. De webbouw met typecontrole slaagde. Er is geen test bijgekomen.

## Grenzen

- De browserproef las de vastgelegde cijfers en de balk. De blokopening is op de code getoetst, niet met een echt model.
- Geen van de 12 ondernemingen heeft boekjaren die niet aansluiten en geen is een verzekeraar. Die gevallen zijn nagebootst of alleen door de bestaande tests geraakt.
- Er is geen echte beurt verstuurd. Hoe goed de vragen van het echte model zijn met de uiteindelijke opdrachttekst, blijkt pas uit de acceptatietest.
- Claude Code geeft een venster dat al voorbij is niet door. Het verlopen percentage van Claude is daarom getoetst door het opgeslagen herstartmoment te verzetten.
- Het open jaar is getoetst met een tijdelijke tabel in de testdienst; die staat niet in de code.
- Aanraakbediening is alleen op schermbreedte getoetst, niet op een echte telefoon.

## Samenvoeging met `main`

`main` (`730b973`) is in deze branch samengevoegd. Het enige conflict stond in de imports van [onderbouwing.tsx](../../../../frontend/app/dialoog/onderbouwing.tsx):

- `main` verving de eigen foutopvang door het gedeelde `Vang` uit `melding.tsx`; `Component` is daardoor niet meer nodig.
- D8 toont de onderbouwing in het gesprek in plaats van op de kaart; `createPortal` is daardoor niet meer nodig.

Beide imports zijn weg en beide wijzigingen staan erin. `opslag.py` en de roadmap voegde Git zelf samen; de wijzigingen raken verschillende delen.
Na de samenvoeging slaagden de typecontrole van de frontend en `scripts/architectuur.sh`. De backendtests en de browserproef zijn in deze stap niet herhaald.

### Tweede samenvoeging, 30 december 2026

`main` (`dfee86f`) bracht Koers en jaarwinst op het cijfercontract. Twee conflicten:

- **Analyseversie.** Beide kanten gaven hun eigen wijziging versie 47. Een uitkomst van `main` mist de jaargrenzen, een van D8 de nieuwe vorm van Koers en jaarwinst.
  Versie en leesgrens zijn daarom 48. Met 47 zou een gesprek van de ene kant als leesbaar gelden terwijl een deel ontbreekt, zoals het voorbehoud over 53 weken.
- **Imports in `aandeel.tsx`.** `koersperiode` komt uit `koerscijfers.ts`, zoals op `main`. `Reden` en `Afwijzing` blijven weg, want D8 toont de reden in het antwoord zelf.

| Proef op het samengevoegde geheel, Ahold Delhaize, 10 jaar | Uitkomst |
|---|---|
| Klik op een koersverandering in een antwoord | +4,44% met status en berekening, zonder reeks, en aangewezen op de kaart |
| Klik op de groepswinst van 2025 | 2020–2025 met 1.397, 2.246, 2.546, 1.874, 1.764 en 2.264 en het voorbehoud dat 2020 53 weken telt; een klein beeld in de tabelrij |
| Eerder gesprek op versie 47 van D8 | Melding en *Overstappen*; geen reeks |
| 390 px na deze klikken | Niets schuift zijwaarts |

499 backendtests, de typecontrole en `scripts/architectuur.sh` slaagden. De overige proeven uit de spec zijn in deze stap niet herhaald.
