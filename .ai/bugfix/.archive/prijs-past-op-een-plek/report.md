# Meer dan één plek beslist of een prijs nog bij de gegevens past

## Symptoom

Afwijking van de [Architectuur](../../../../CLAUDE.md#architectuur), vastgesteld in de architectuuraudit
van 29 december 2026 op `main` (`7034c71`) en daarna nagelezen in de code. Er is geen fout bedrag
gevonden en niets afwijkends op het scherm gezien.

De afspraak: "Eén eigenaar per beslissing. Wijzig een regel alleen bij de module die erover beslist."

De beslissing is: **rust deze opgeslagen uitkomst van Prijs nog op de jaarcijfers en de prijsgegevens
van nu?** Analyse is de eigenaar. Zij bewaart bij elke uitkomst waarop die rust en vergelijkt dat in
`prijs_verouderd` ([analyse/prijs.py](../../../../backend/aimm/analyse/prijs.py), `verouderd` en `_herkomst`).

Zes andere plekken nemen dezelfde beslissing opnieuw, elk op een deel van die herkomst:

| Plek | Wat zij zelf vergelijkt |
|---|---|
| `lees_gespreksbasis` in [app.py](../../../../backend/aimm/app.py) | `prijs["basis"]["jaarcijfers"]` met het ophaalmoment van Verdienkracht |
| de waarderingsroute in `app.py` | dezelfde vergelijking, opnieuw uitgeschreven |
| `_bijgewerkte_prijskern` in `app.py` | het ophaalmoment van de koers in de uitkomst met dat van het koersbestand |
| `_werk_prijs_bij` in `app.py` | dezelfde vergelijking van de koers |
| `passend` in [prijs.tsx](../../../../frontend/app/prijs.tsx) | `basis.jaarcijfers` met het ophaalmoment van de jaarcijfers |
| [cijferpakket.tsx](../../../../frontend/app/cijferpakket.tsx) | gebruikt `passend` voor het pakket van de dialoog |

Daarnaast herhaalt `_bijgewerkte_prijskern` de voorwaarden waaronder `werk_bij` iets te doen heeft:
verouderde reeksen, een andere gegevensbasis en verouderde uitkomsten.

De klasse stond al op de [roadmap](../../../../docs/roadmap.md) met drie plekken. Op 29 december kwamen er
twee bij, met het herstel van de trage lijst.

## Oorzaak

Elke route had het antwoord nodig op het moment dat zij een prijs toonde of oversloeg. Analyse biedt
één vraag: is de hele uitkomst verouderd? Twee vragen daaromheen biedt zij niet, dus elke route schreef
ze zelf uit:

- past deze prijs bij déze uitkomst van Verdienkracht?
- rust deze prijs op het koersbestand dat nu is opgeslagen?

De snelle route voor de lijst rekent op de kern en mocht de volledige route niet aanroepen. Zij nam
daarom ook de voorwaarden van `werk_bij` over.

## Gevolg

Wijzigt de herkomst van een prijs, dan kunnen de lijst, Prijs, de waardering en het gesprek elk een
andere prijs als geldig zien. De belegger leest dan op twee schermen een andere koers / winst voor
hetzelfde aandeel, zonder melding. Dat deed zich niet voor.

## Gewenst gedrag

Geen bedrag, melding of schermbeeld wijzigt. De bouwer kiest de bewerking.

1. **Alleen Analyse beslist of een prijs past.** Buiten Analyse vergelijkt geen code nog velden van
   `basis` of het ophaalmoment van een prijsuitkomst. De applicatie en Rapportage stellen de vraag
   aan Analyse of krijgen het antwoord met de uitkomst mee.
2. **Eén plek kent de voorwaarden van `werk_bij`.** De snelle route voor de lijst vraagt of er werk
   is, in plaats van de voorwaarden te herhalen.
3. **De lijst blijft snel.** Het antwoord blijft te geven op de kern, zonder de volledige uitkomsten
   en bestanden te lezen. De maat staat in
   [standen-lezen-traag](../standen-lezen-traag/report.md).
4. **Zoek verwante gevallen.** De zes plekken zijn voorbeelden. Meld elke andere plek buiten Analyse
   die velden van `basis` leest, en herstel haar of noem waarom zij blijft.

De klasse is weg als buiten `backend/aimm/analyse` geen vergelijking met `basis` of met
`koers.opgehaald_op` van een prijsuitkomst meer voorkomt, ook niet in `frontend/app`.

## Acceptatie

Te bewijzen met de twaalf aandelen in de app en de leveringen in de gedeelde broncache.

1. Open **Mijn aandelen**, daarna **Prijs** en de waardering van Ahold Delhaize (`AD.AS`). Koers,
   koersdatum en koers / winst zijn op alle drie gelijk, en gelijk aan de startversie.
2. Kopieer op **Prijs** het cijferpakket. Het noemt dezelfde koers en koers / winst als het scherm.
3. Het lastigste geval: een prijs die niet meer bij de jaarcijfers past. Ververs de jaarcijfers van
   Netflix (`NFLX.US`) en open daarna de lijst, Prijs en de waardering zonder te wachten. Geen scherm
   toont een koers / winst op de oude jaarcijfers; alle drie tonen dezelfde stand.
4. Een aandeel zonder bruikbare jaarcijfers, Sligro (`SLIGR.AS`): de lijst en Prijs tonen dezelfde
   koers als op de startversie, met dezelfde reden waarom koers / winst ontbreekt.
5. Een bank, Bank of America (`BAC.US`): koers / boekwaarde is op de lijst en op Prijs gelijk aan de
   startversie.
6. `GET /api/v1/aandelen/standen` antwoordt voor de twaalf aandelen niet trager dan op de startversie,
   twee keer achter elkaar gemeten.

## Reparatie

**Besluit.** Analyse beantwoordt nu ook de twee vragen die elke route zelf uitschreef: `prijs_past` (hoort deze prijs bij deze uitkomst van
Verdienkracht?) en `prijs_op_koersbestand` (rust zij op dit koersbestand?). Wie het wil weten, vraagt het daar of krijgt het antwoord mee.

**Herstel**

- **Applicatie.** De gespreksbasis, de waardering, `_bijgewerkte_prijskern` en `_werk_prijs_bij` stellen de vraag aan Analyse.
- **Voorwaarden van `werk_bij`.** `_openstaand` in `app.py` zegt als enige wat er te doen is. `werk_bij` voert dat uit; de snelle route vraagt via
  `_is_bij` op de kernen of er werk is. `werk_bij` leest de reeksen daardoor ook niet meer dubbel.
- **Scherm.** Het scherm geeft bij `GET` en `POST /prijs` mee welke jaarcijfers het toont (`jaarcijfers`); de server antwoordt met `past`. Het
  scherm controleert alleen nog of dat antwoord bij zijn laatste vraag hoort. `basis` staat niet meer in de types van Rapportage.
- **Gesprekken.** De server voegt het antwoord toe bij het lezen van vastgelegde cijfers (`prijs_past`) en bewaart het niet. Zo geldt
  het ook voor eerdere gesprekken en blijft hun kenmerk gelijk.

**Routes die de regel raken.** Mijn aandelen (`GET /standen`, `POST /koers` en het aanvullen daarna), Prijs (lezen en bijwerken), de waardering, de
vergelijking van twee aandelen, het cijferpakket en de dialoog (vastleggen, pakket, eerdere beurten). `werk_bij` loopt ook bij de start, na het
ophalen en bij klaarzetten.

**Verwante gevallen.** Buiten Analyse vergelijkt geen code meer met `basis` of `koers.opgehaald_op` van een prijs. Wat blijft:

- Het scherm toont ophaalmomenten en de lijst zoekt het oudste ("bijgewerkt …"). Dat is weergave.
- `normalisatie._KERN` weet welke velden de herkomst van Prijs leest. Dat staat apart op de roadmap.
- `_opgeslagen_opvraag`, `opruimen.py` en `herstelproef.py` vragen Normalisatie of Analyse rechtstreeks of iets verouderd is. Dat is geen eigen regel.

**Bewijs**, in de eigen testomgeving met de twaalf aandelen: jaarcijfers uit de broncache, koersen van EODHD

| Proef | Uitkomst |
|---|---|
| Oude en nieuwe code op dezelfde database, 15 toestanden bij AD, NFLX, SLIGR en BAC en een zestiende bij BAC: stand, Prijs, gespreksbasis, waardering, `POST /koers`, bronvragen en herberekening | alle 61 gelijk |
| `standen`, `prijs` en `waardering` via HTTP, twaalf aandelen, vóór en na | gelijk, op `past` na en bij GPC het ophaalmoment van de rente (zie Grenzen) |
| Cijferpakket van de oude en de nieuwe webversie, 5 en 10 jaar, met een passende en een niet passende prijs | 48 van 48 gelijk |
| AD in de browser: lijst, Prijs en cijferpakket | koers 36,49 EUR van 28 december 2026, koers / winst 14,6; de grondslag van de waardering heeft dezelfde koers |
| Netflix verversen en meteen Prijs openen | bij de nieuwe jaarcijfers geeft de server geen oude prijs (`past` onwaar); na het bijwerken Prijs en waardering op de nieuwe, 25,5 |
| Netflix met nieuwere jaarcijfers en nog geen nieuwe prijs, op de server | lijst en Prijs zonder koers / winst, waardering met de reden dat er nog geen prijs is |
| Sligro zonder jaarcijfers | koers 9,42 EUR; koers / winst open met "Er zijn nog geen jaarcijfers met winst per aandeel." |
| BAC in de lijst, op Prijs en in het pakket | koers / winst 12,4; antwoord van Prijs, met koers / boekwaarde, gelijk aan de startversie |
| Nieuw gesprek bij AD en Sligro | cijfers vastgelegd, `prijs_past` waar |
| `GET /standen`, mediaan van twaalf keer | 68 ms vóór; 59, 78 en 65 ms na: binnen de ruis |
| `check.sh`, `architectuur.sh`, `opslagcontrole.sh` | groen: 497 tests, geen schendingen, 37 van 37 leveringen |

De toestanden: gaaf, een dag later, oude analyseversie, ontbrekende of afwijkende uitkomst van Verdienkracht, prijs op andere jaarcijfers, nieuwere
levering (wel en niet gekozen), geen jaarcijfers (met en zonder herberekening), nieuwer of geen koersbestand, geen prijsgegevens, geen prijs en
een verouderde reeks met onleesbare bron. De zestiende is een verouderde reeks met leesbare bron. Er is geen test toegevoegd.

**Grenzen**

- Staat Prijs al open terwijl nieuwe jaarcijfers binnenkomen, dan blijft de oude koers / winst staan tot het eerste antwoord van de server. In de proef
  was dat minder dan een halve seconde. De startversie doet hetzelfde; omdat geen schermbeeld mocht wijzigen, is dit zo gelaten.
- Haalde het scherm een prijs op die al op nieuwere jaarcijfers rust, dan telt zij pas na de volgende vraag aan de server. Het cijferpakket en de
  vergelijking wachten daar al op. Mislukt die vraag, dan blijft de prijs daar weg en noemt het scherm de fout.
- Het verschil bij GPC ontstond bij het vullen: aandelen haalden tegelijk dezelfde rente op en de uitkomst volgde na de herstart het laatst bewaarde bestand.
- Sligro kreeg in de testomgeving wel jaarcijfers uit de cache. Voor de schermproef is alleen daar zijn koppeling met de onderneming verwijderd.

### Herstel van R1-F1: een passende prijs verdween uit het cijferpakket

**Wat er misging.** Bij Netflix haalde het scherm een prijs op die al op de jaarcijfers van 29 december rustte, terwijl het nog die van
27 december toonde. Kwamen de nieuwe jaarcijfers daarna binnen en mislukte de volgende prijsvraag, dan toonde Prijs 25,5 en liet het
cijferpakket koers en koers / winst weg. De startversie behield ze op beide plekken. Dit stond hierboven ten onrechte als aanvaarde grens.

**Oorzaak.** De server antwoordde of de prijs paste bij de jaarcijfers waarmee het scherm vroeg. Dat antwoord gold alleen voor die vraag en
verviel zodra het scherm andere jaarcijfers kreeg. De dialoog en de vergelijking lezen hetzelfde `passend` en hadden dezelfde zwakte.

**Herstel.** Dit vervangt `past` en de parameter `jaarcijfers` hierboven. Analyse bepaalt het kenmerk van jaarcijfers (`jaarcijferkenmerk`) en bij welk
kenmerk een prijs past (`prijs_past_bij`); `prijs_past` gebruikt dezelfde twee. De server geeft `kenmerk` mee met Verdienkracht en `past_bij` met
Prijs. Het scherm zoekt de twee bij elkaar en kent hun betekenis niet. De volgorde van binnenkomst maakt daardoor niet meer uit.
Wijzigt de regel, dan wijzigt alleen Analyse.

**Bewijs**

| Proef | Uitkomst |
|---|---|
| Netflix in de browser: prijs op nieuwe jaarcijfers, daarna de jaarcijfers, daarna een mislukte prijsvraag | vóór: Prijs 25,5, pakket zonder koers; na: beide 25,5 en koers 64,60 USD |
| Tegenproef: zelfde volgorde, prijs op de vorige jaarcijfers | pakket laat koers en koers / winst weg, vóór en na |
| `past_bij` en `kenmerk` naast de regel van de startversie, twaalf aandelen, ook Sligro zonder jaarcijfers | twaalf van twaalf gelijk |
| Cijferpakket en nieuw gesprek bij AD, BAC en Sligro; vergelijking van AD en Netflix | koers aanwezig, `prijs_past` waar; koers / winst 14,6 en 25,5 |
| Lezen van de standen, startversie en herstel om en om, drie rondes van twaalf | mediaan 74, 38 en 34 ms tegen 49, 38 en 37 ms |
| `check.sh`, `architectuur.sh`, `opslagcontrole.sh` | groen: 497 tests, geen schendingen, 37 van 37 leveringen |

In de eerste twee proeven zijn alleen de volgorde, de ophaalmomenten en de mislukte vraag nagebootst; de bedragen komen van de server. Er is geen test
toegevoegd.

**Grens.** Via HTTP duurde `GET /standen` nu rond 400 ms, op een machine met een belasting van 20. Daarom is de tijd om en om met de startversie gemeten.

### Herstel van R2-F1: Prijs toonde een koers / winst op vorige jaarcijfers

**Wat er misging.** Kreeg het scherm nieuwe jaarcijfers van Netflix en mislukte daarna de prijsvraag, dan bleef op Prijs de koers / winst op de vorige
jaarcijfers staan. Het cijferpakket liet haar terecht weg. De startversie deed dit ook. Hierboven staat het ten onrechte als aanvaarde grens.

**Gedeelde aanname.** R1-F1 en R2-F1 hebben één oorzaak: Prijs las het bewaarde antwoord en het pakket las `passend`. Zolang dat twee waarden zijn,
kan één ervan achterlopen als een vraag mislukt. Het bewaarde antwoord wissen loste dat niet op: na verversen in een ander venster verschilden zij nog.

**Herstel**, alleen in Rapportage

- `usePrijs` geeft het bewaarde antwoord niet meer af. Prijs, het cijferpakket, de vergelijking, de gespreksbasis en de waardering lezen `passend`.
- Zonder passende prijs toont Prijs alleen de slotkoers met datum en bron, wat er ontbreekt en een eventuele foutmelding.
- De grondslag van de waardering vervalt dan ook. Wat de belegger zelf invulde of bewaarde, blijft staan.
- Past een net gelezen prijs niet, dan loopt het scherm achter, bijvoorbeeld na verversen in een ander venster. Het leest de opgeslagen
  jaarcijfers dan opnieuw, zonder bronvraag en niet tijdens een ophaalbeurt.

**Bewijs**, Netflix in de browser met de ophaalmomenten van 27 en 29 december; alleen volgorde, momenten en mislukking zijn nagebootst

| Proef | Prijs | Pakket | Waardering |
|---|---|---|---|
| Prijs op vorige jaarcijfers, daarna mislukt de vraag | geen 25,5, wel koers 64,60 USD en "Prijs laden mislukt." | geen 25,5 | weg |
| Daarna **Opnieuw proberen** | 25,5 | niet apart gelezen | terug |
| Prijs op vorige jaarcijfers, vraag lukt | eerst alleen de koers, dan 25,5 | 25,5 | terug |
| Prijs op nieuwe jaarcijfers, daarna mislukt de vraag (R1-F1) | 25,5 met "Prijs bijwerken mislukt." | 25,5 | staat er |
| Ander venster ververste | 25,5 na opnieuw lezen | 25,5 | staat er |
| Jaarcijfers blijven achterlopen, 375 px breed | alleen de koers; past in de breedte; geen herhaald lezen | niet apart gelezen | niet apart gelezen |

Ook gecontroleerd: AD (14,6), BAC (12,4) en Sligro (reden) zijn op Prijs en in het pakket gelijk, een nieuw gesprek legt de prijs vast en de vergelijking
van AD en Netflix toont 14,6 en 25,5. `check.sh` (497 tests en types) en `architectuur.sh` zijn groen. De server is in deze stap niet gewijzigd; daarvoor
geldt het eerdere bewijs. Er is geen test toegevoegd.

**Wijziging op het scherm.** De startversie toonde in deze toestand de oude uitkomsten. Nu staat daar alleen de koers met een korte uitleg. Dat volgt uit
acceptatiepunt 3 en gaat voor op "geen schermbeeld wijzigt". Dit vervangt beide eerdere grenzen over een prijs op oude jaarcijfers.

### Herstel van R3-F1: de rekenproef zei niet op welke jaarcijfers zij rust

**Wat er misging.** Je ververst op Verdienkracht, opent het cijferpakket en gaat terug naar Prijs. Mislukt dan het lezen van de waardering, dan bleef de
rekenproef op de eerdere jaarcijfers staan. Prijs en het pakket gebruikten de nieuwe. Er stond alleen "Dat lukte niet. Geen verbinding met AIMM."

**Startversie.** `6200977` toont in dezelfde volgorde hetzelfde: de rekenproef, de prijsgrenzen en de positie bleven staan met die ene zin, zonder ophaalmoment
en zonder knop. Dat gold ook voor een gewijzigde en een bewaarde berekening. De fout is dus geen gevolg van deze wijziging. De tabel bij R2-F1 noemde
de waardering in deze toestand "weg"; dat is gemeten terwijl Prijs al open stond.

**Oorzaak.** Het scherm bewaarde de grondslag zonder te weten bij welke jaarcijfers zij hoort. Het herstel van R2-F1 wiste haar bij een overgang, maar zag
geen overgang die op een ander tabblad gebeurde.

**Herstel.** Dit vervangt het vervallen van de grondslag uit R2-F1.

- **Server.** `GET /waardering` en het heropenen van een berekening geven het `kenmerk` van de jaarcijfers mee. Analyse bepaalt het
  (`jaarcijferkenmerk`, `grondslagkenmerk`).
- **Scherm.** Het legt dat kenmerk naast dat van de getoonde jaarcijfers, op elk moment en niet bij een overgang. Verschillen zij en is de nieuwe grondslag
  niet gelezen, dan staat er: "Deze berekening rust op eerdere jaarcijfers", met hun ophaalmoment, de koersdatum en **Opnieuw proberen**.
- De kaarten met de prijsgrenzen en de positie noemen hetzelfde ophaalmoment. De berekening en alles wat de belegger invulde of bewaarde, blijft staan.
- Een uitkomst op een andere grondslag blijft niet meer in beeld terwijl de nieuwe wordt berekend.

**Wat elk deel toont als de volgende opvraag mislukt**, na verversen van Netflix, waargenomen in de browser

| Deel | Wat mislukt | Wat er staat |
|---|---|---|
| Verdienkracht | jaarcijfers lezen | de vorige jaarcijfers met "Geen verbinding. We proberen het opnieuw." |
| Prijs | jaarcijfers lezen | slotkoers en uitleg dat koers / winst ontbreekt; geen melding over de verbinding, die staat op Verdienkracht |
| Prijs | prijs lezen | slotkoers, dezelfde uitleg en "Prijs laden mislukt."; geen 25,5 |
| Waardering, prijsgrenzen en positie | jaarcijfers of prijs lezen | niet in beeld tot er een passende prijs is |
| Waardering | grondslag lezen | de berekening met "Deze berekening rust op eerdere jaarcijfers", ophaalmoment en knop |
| Prijsgrenzen en positie | grondslag lezen | de berekening met "rust op eerdere jaarcijfers, opgehaald op …" in de standregel |
| Waardering | rekenen op de nieuwe grondslag | "Geen verbinding met AIMM." zonder uitkomst; de standregel blijft "Rekent…" zeggen |
| Cijferpakket | jaarcijfers lezen | de vorige jaarcijfers met hun ophaalmoment, zonder koers / winst |
| Cijferpakket | prijs lezen | de nieuwe jaarcijfers met hun ophaalmoment, zonder koers / winst |
| Gespreksbasis | vastleggen | "Laden mislukt." met knop en "Cijfers laden…"; er zijn geen cijfers vastgelegd |
| Gespreksbasis | jaarcijfers of prijs lezen | de server weigert: "Versturen kan nog niet." met **Scherm bijwerken** |
| Vergelijking | prijs lezen | "Prijs laden mislukt." in die kolom; de prijsmaten ontbreken |
| Beslissing | besluiten lezen | het besluit met "Met de jaarcijfers t/m 2025, opgehaald op 29 december 2026 om 04:08" en "Je besluiten laden mislukt." met knop |
| Mijn aandelen | standen lezen bij terugkeer | "Koersen, rendementen en beslissingen zijn niet geladen." met knop; geen oude cijfers |

Alleen bij de waardering, de prijsgrenzen en de positie stonden cijfers op eerdere jaarcijfers zonder dat het scherm dat zei. De andere delen zijn niet gewijzigd.
Bij de gespreksbasis weigert de server in deze proef altijd, omdat het nieuwere moment daar niet echt is opgeslagen.

**Bewijs.** Dezelfde browserproef op de startversie en op het herstel. De echte stand van 29 december was bij Netflix de eerdere; een nagebootst moment op
30 december de nieuwere. Ook het verversen en de mislukte opvraag zijn nagebootst; de bedragen komen van de server.

| Berekening | Startversie | Na herstel | Na **Opnieuw proberen** |
|---|---|---|---|
| Netflix, onaangeroerd | blijft staan zonder vermelding | in alle drie de kaarten "opgehaald op 29 december 2026 om 04:08" | melding weg |
| Netflix, naam gewijzigd | idem | idem; de naam staat er nog | melding weg; de naam staat er nog |
| Ahold Delhaize, bewaard | idem | "opgehaald op 20 december 2026 om 21:51"; de naam staat er nog | melding weg; de bewaarde berekening staat er nog |

Op 375 px past de melding in de breedte. `check.sh` (497 tests en types), `architectuur.sh` (geen schendingen) en `opslagcontrole.sh` (37 van 37 leveringen)
zijn groen. Er is geen test toegevoegd. In de eigen testdatabase staan nu proefberekeningen bij Ahold Delhaize en een proefbesluit bij Netflix.

### Herstel van R4-F1: een storing bij de koersbron bleef onvermeld

**Wat er misging.** Paste de prijs niet bij de jaarcijfers op het scherm en lukte het ophalen van de koers niet, dan toonde Prijs de bewaarde slotkoers zonder te
zeggen dat het bijwerken was mislukt. Dit is een gevolg van het herstel van R2-F1: in de code van de startversie staat die melding ook bij een prijs die niet past.

**Oorzaak.** Bij R2-F1 ging alles wat niet bij de jaarcijfers past in één keer uit beeld. Daar zaten ook meldingen bij die niet op een passende prijs rusten. Het ging
om drie: de storing per prijsbron, de melding over het ophalen of vernieuwen van de jaarcijfers en de waarschuwing dat een jaarverslag ontbreekt.

**Herstel**, alleen in Rapportage

- `usePrijs` geeft de storingen per bron (`fouten`) los van `passend` af. Prijs, het cijferpakket, de gespreksbasis en het bewijs bij een gesprek lezen die ene waarde.
- Prijs toont de drie meldingen ook zonder passende prijs. Bij een storing van de koers staat erbij van wanneer de getoonde slotkoers is.
- Zonder passende prijs noemt een andere bron, zoals de rente, alleen de reden. De uitkomsten waarop zij werkt, staan er dan niet.

**Bewijs** in de browser. De koers en de bedragen komen van de server; de storing, het achterlopen en de mislukte prijsvraag zijn nagebootst

| Geval | Prijs | Pakket | Gespreksbasis krijgt |
|---|---|---|---|
| Netflix, prijs past niet, EODHD mislukt | 64,60 USD, geen 25,5, "EODHD ophalen mislukt. … Je ziet nog de slotkoers van 28 december 2026, opgehaald op 29 december 2026." | "EODHD ophalen mislukt.", geen koers | de storing |
| Bank of America, prijs past niet, EODHD en rente mislukt | 47,23 USD, geen 12,4, beide storingen | beide storingen | beide storingen |
| Netflix, prijs past, EODHD mislukt | 25,5 met de storing | koers met de storing | de storing |
| Netflix, EODHD mislukt, daarna verversen en een mislukte prijsvraag | "Prijs laden mislukt." en de storing; geen 25,5 | beide meldingen | beide meldingen |
| Netflix, prijs past niet, vernieuwen van de jaarcijfers mislukt | "Jaarcijfers vernieuwen mislukt." met het ophaalmoment van de jaarcijfers | niet apart bekeken | de fout |
| Netflix, prijs past niet, geen storing | alleen de slotkoers en de uitleg | geen melding | geen fout |

Alle gevallen passen op 375 px in de breedte. `check.sh` (497 tests en types) en `architectuur.sh` zijn groen. De server is in deze stap niet gewijzigd. Er is geen
test toegevoegd.

**Routes.** De vergelijking leest alleen wat is opgeslagen, vraagt geen bron en krijgt dus geen storing. Mijn aandelen heeft een eigen melding per koers die niet van `passend`
afhangt. De waarschuwing over een ontbrekend jaarverslag is niet apart nagespeeld.

**Grens.** Leest het scherm een andere opgeslagen prijs, dan vervalt de storing tot Prijs weer bijwerkt. Buiten het tabblad Prijs kan het pakket haar dan missen. De
startversie doet dat ook.

<!-- promptmanager-loop-run-trace run=889 -->
### Runspoor AIMM #294

Dit runspoor vat het opgeslagen bewijs van AIMM #294 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #294
- Keten: `Bugfix`
- Branch: `delivery/run-889-prijs-past-op-een-plek` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `6767daec08d5`, spec `aeae5a7479d0`

#### Release

- Automatisch geaccepteerd op 2026-12-29 12:49:04 na een positieve acceptatieproef (item #15277).
- Releasecommit: `369dfb2dfe6d`
- Mergecommit: `71256bc472ab`
- Gedeployde commit: `71256bc472ab`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `6767daec08d5`, spec `aeae5a7479d0`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `6767daec08d5`, spec `aeae5a7479d0`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `6767daec08d5`, spec `aeae5a7479d0`
- Eerdere controlerondes: 4

#### Hoofdbranch

- Hoofdbranch `e94f1da8908b` samengevoegd vóór de review: merge `ed0f05f7e29d`
- Controles op het samengevoegde resultaat (item #15210): uitkomst green

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `8f261bdc8905`, spec `aeae5a7479d0`, bevindingen: 2
  - hoog: Met de twee opgeslagen Netflix-leveringen van 27 en 29 december en een nagebootste mislukte GET nadat de nieuwe jaarcijfers binnenkomen, toont Prijs nog de correcte koers / winst van 25,5 terwijl het kopieerbare pakket die weglaat doordat 'antwoord.stand' achterblijft, waar de startversie dezelfde …
  - middel: '\_openstaand' bepaalt bij elke nog te normaliseren levering al de gegevensbasis en een eventuele wissel, hoewel beide aanroepers die uitkomsten dan negeren en na normalisatie opnieuw bepalen, waardoor bij meerdere leveringen vermijdbaar werk overblijft zonder effect op het beleggersoordeel.
  - Tegelijk met de controles (item #15210): controles green in 271 s, review in 78 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `c7115306f335`, spec `aeae5a7479d0`, bevindingen: 1
  - hoog: Bij een nagebootste verbindingsfout nadat Netflix nieuwe jaarcijfers heeft ontvangen, sluit 'passend' de oude prijs terecht uit het cijferpakket uit, maar toont Prijs via 'antwoord' blijvend de koers / winst op de vorige jaarcijfers, waardoor de belegger ondanks de foutmelding een achterhaald winst…
  - Tegelijk met de controles (item #15217): controles green in 245 s, review in 43 s
- Reviewronde 3: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `8b740a6c9a3a`, spec `aeae5a7479d0`, bevindingen: 1
  - hoog: Bij een browserproef met de twee Netflix-ophaalmomenten, verversen op Verdienkracht, het cijferpakket openen en teruggaan naar Prijs bleef na een mislukte waarderingsopvraag de ongewijzigde rekenproef op 27 december staan terwijl Prijs en het pakket al 29 december gebruikten, doordat de vorige gron…
  - Tegelijk met de controles (item #15230): controles green in 133 s, review in 115 s
- Reviewronde 4: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `be0192c37c87`, spec `aeae5a7479d0`, bevindingen: 1
  - hoog: In een browserproef met de opgeslagen Netflix-koers van 64,60 USD, achterlopende jaarcijfers en een nagebootste EODHD-storing verdween de bronfout doordat 'Mislukt' alleen bij een passende prijs wordt getoond, waardoor de belegger de bewaarde slotkoers zonder waarschuwing over de mislukte actualise…
  - Tegelijk met de controles (item #15239): controles green in 260 s, review in 130 s
- Reviewronde 5: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `6767daec08d5`, spec `aeae5a7479d0`, bevindingen: 1
  - middel: Bij de browserproef met de opgeslagen Netflix-koers en blijvend achterlopende jaarcijfers veroorzaakten GET en POST van dezelfde prijs elk een nieuwe lezing van Verdienkracht, waardoor één keer openen drie aanvragen voor de volledige jaarcijfers opleverde zonder verschil voor het beleggersoordeel.
  - Tegelijk met de controles (item #15272): controles green in 442 s, review in 157 s

#### Acceptatieproeven

- Versie `369dfb2dfe6d`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
