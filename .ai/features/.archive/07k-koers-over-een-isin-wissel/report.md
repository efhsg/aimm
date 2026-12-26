# Bouwverslag 07k · Koers over een ISIN-wissel

## Resultaat

Bij Shell Amsterdam loopt de koerslijn door over 31 januari 2022, terug tot 20 juli 2005. **10 jaar** begint op 27 december 2016 bij
26,04 EUR (+75,9%), **5 jaar** op 24 december 2021 bij 19,438 EUR (+135,6%). "Kortere reeks" is weg. Bij Atos blijft de lijn afgekapt, met de reden.

**Nodig na het vrijgeven:** FIRDS moet de regels van Shell met naam leveren (zie Grenzen). Daarnaast eenmaal: kies bij Shell **Opnieuw ophalen** op Verdienkracht. De opgeslagen levering mist de 20-F over 2020. Tot dan
toont de kaart de oude, korte lijn met de bestaande regel. Openen van Prijs haalt nooit jaarstukken op.

## Hoe de beslissing valt

[wissel.py](../../../../backend/aimm/normalisatie/wissel.py) beslist eenmaal per wissel; elke kaart volgt het begin dat daaruit komt.

1. **Eerdere ISIN's.** FIRDS geeft op XAMS voor `GB00B03MLX29` en `GB00B03MM408` allebei 20 juli 2005 als eerste en 28 januari 2022 als laatste
   handelsdag. Een noteringsbericht is dus niet nodig. De bestaande opvraag volstaat.
2. **Verslagen.** Het laatste verslag dat vóór de wisseldag bekend was, tegenover het eerste met een later boekjaareinde of een goedkeuring na de wissel.
   De goedkeuringsdag komt uit de tekst van het jaarverslag ("approved and authorised for issue … on March 9, 2022"). Noemt een verslag er meer, dan telt de vroegste.
3. **Winst per aandeel.** De grens voor afronding en kleine herziening is die van de [historie](../../../../backend/aimm/normalisatie/historie.py). Alleen winst voor
   alle gewone aandelen samen telt.
4. **Eén op één.** Een verslag moet het als uitgevoerde omruil melden, in een hele zin van een vaste vorm: "On <dag>, each A share and each B share was converted into one
   ordinary share", of de naamwoordvorm van Shell. Wat daarbuiten in de zin staat, zoals een plan, een keuze of een uitkering, past niet. Elke soort in de zin moet
   bij precies één vervallen ISIN horen, en andersom. Dat blijkt alleen als de FIRDS-namen van de samen vervallen ISIN's verder gelijk zijn en juist in die letter verschillen
   ("ROYAL DUTCH SHELLA", "ROYAL DUTCH SHELLB"). Een zin zonder letter ("each existing share") kan één vervallen ISIN dekken. Een splitsing bij EODHD binnen 31 dagen van de wissel kapt de lijn af.

De 20-F komt mee in de bestaande zoekopdracht bij de SEC: het laatste XBRL-jaarverslag over een boekjaar vóór het eerste ESEF-verslag. Het telt pas als het
over elk gedeeld jaar dezelfde winst als bedrag meldt als ESEF. Het staat apart (`voor_esef`) en levert geen jaarcijfers. Mist een latere levering het door een storing,
dan geldt dat uit een eerdere levering; opruimen bewaart die.

## Herstel van R1-F1, R1-F2 en R1-F3

De gedeelde aanname was: wat onvolledig of onbruikbaar is, mag vóór de beoordeling wegvallen. Zo telde twijfel als "niets aan de hand". Zij besliste op drie plekken.

| Bevinding | Waar de twijfel wegviel | Nu |
|---|---|---|
| R1-F1 | De FIRDS-lezer gaf regels zonder begindag niet door; de wissel sloeg een oude soort zonder einddag over | De lezer geeft elke regel door. Mist een ISIN rond de wissel een dag, dan kapt de wissel af en noemt de kaart die ISIN. Voor het begin van de notering zelf verandert niets |
| R1-F2 | Een los "was" gold als voltooid en het aantal soorten als bewijs | Alleen de vaste zinsvormen tellen, en elke soort moet bij een ISIN horen (zie R2-F1) |
| R1-F3 | Alleen bedragparen zonder nul of tegenspraak telden | Eerst worden alle gedeelde boekjaren bekeken. Een tegenstrijdige opgave kapt af; nul naast een bedrag is een andere winst. Twee keer nul zegt niets |

Uitkomst met Shells opgeslagen levering, koersen en FIRDS-antwoord, met de namen op XAMS toegevoegd zoals FIRDS ze eerder op 26 december 2026 gaf:

| Proef | Lijn begint | Reden |
|---|---|---|
| Ongewijzigd | 20 juli 2005 | loopt door |
| B zonder begindag, A vanaf 2 januari 2018 | 31 januari 2022 | FIRDS mist handelsdagen van `GB00B03MM408` |
| B zonder einddag | 31 januari 2022 | idem |
| A ontbreekt op XAMS | 31 januari 2022 | FIRDS noemt op XAMS geen regel voor `GB00B03MLX29` |
| "the plan to convert … was cancelled" | 31 januari 2022 | niet bevestigd |
| "… at the option of the holder" | 31 januari 2022 | niet bevestigd |
| 2020 tegenstrijdig, 2019 gelijk (alle versies of één) | 31 januari 2022 | tegenstrijdige bedragen over 2020 |
| 2020 nul tegenover −2,78 USD, 2019 gelijk | 31 januari 2022 | andere winst |

**Behouden.** Op de opgeslagen gegevens geeft Shell dezelfde getallen als in de tabel hieronder; winst en koers / winst beginnen op 15 maart 2022. Atos, ASML, Ahold Delhaize en
TotalEnergies zijn in elk veld gelijk aan de opgeslagen uitkomst. In de 43 ESEF-verslagen in de cache heeft alleen Shell een passende zin, in elk van zijn 10 publicaties.

## Herstel van R2-F1 en R2-F2

De aanname was: een letter in een FIRDS-naam wijst een soort aan. FIRDS-namen hebben geen vaste vorm; voor `GB00B03MM408` bestaan er minstens vier, waarvan één zonder soort. Zij besliste
in de naamlezer (losse of laatste letter) en daardoor in de wissel. De kaart nam aan dat zonder koppeling ook de verklaring ontbrak.

- **R2-F1.** Het zoeken naar een letter in één naam is vervallen. Alleen het verschil tussen de namen van samen vervallen ISIN's telt. Overwogen is "een losse letter gaat voor op een
  slotletter". Dat is meer regels en laat "EXAMPLE SA" als bewijs voor A staan. Prijs van de keuze: vervalt op een beurs maar één soort en noemt de zin een letter, dan blijft de lijn altijd afgekapt.
- **R2-F2.** De kaart noemt de gevonden verklaring en wat bij FIRDS ontbreekt: de naam, de regel van een andere soort, of een naam die de soort aanwijst. Herkomst toont het citaat en de
  gebruikte namen per ISIN. De link naar FIRDS vraagt ook `gnr_full_name` op.

Proef met Shells opgeslagen levering; alleen de namen of regels op XAMS en, waar vermeld, de zin zijn vervangen.

| FIRDS op XAMS | Lijn begint | Uitleg op de kaart |
|---|---|---|
| Zoals opgeslagen, zonder namen (scherm) | 31 januari 2022 | FIRDS geeft bij beide ISIN's geen naam |
| SHELLA en SHELLB (scherm) | 20 juli 2005; 10 jaar +75,9%, 5 jaar +135,6% | loopt door; winst vanaf 15 maart 2022 |
| Regel van A ontbreekt | 31 januari 2022 | sinds R3-F1: FIRDS noemt op XAMS geen regel voor `GB00B03MLX29` |
| Tweemaal "Royal Dutch Shell PLC" (scherm) | 31 januari 2022 | de naam maakt de soort niet duidelijk |
| Alleen "EXAMPLE CLASS B SA" of "EXAMPLE SA", zin over A | 31 januari 2022 | de naam maakt de soort niet duidelijk |
| "EXAMPLE CLASS A SA" en "EXAMPLE CLASS B SA" | 20 juli 2005 | loopt door |

3 jaar (+53,6%) en 1 jaar (+47,7%) zijn in elke rij gelijk.

**Normale opvraag, 26 december 2026 om 23:55.** De app vroeg FIRDS opnieuw en weigerde het antwoord, omdat het de notering zelf niet meer noemde; het vorige bestand bleef staan. Aangetoond is
dus de afkapping met uitleg. De doorlopende lijn is alleen aangetoond met de namen die FIRDS eerder die dag gaf, niet met een vers antwoord.

## Herstel van R3-F1

De aanname was: wat FIRDS nu niet noemt, bestaat niet. In de nacht van 26 op 27 december 2026 was de index van FIRDS maar deels gevuld. Zij besliste op drie plekken.

| Plek | Gevolg | Nu |
|---|---|---|
| Bewaren (`controleer`) | Een deels gevuld antwoord dat de notering zelf noemt, overschreef een volledig bestand. Bij Atos is dat om 00:05 gebeurd: 21 in plaats van 140 regels | Mist een regel van deze beurs die het vorige bestand wel had, dan blijft het vorige bestand staan en meldt de app welke ISIN ontbreekt |
| Wissel vinden (`koersreeks.wissel`) | Zonder oude regel op de beurs was er geen wissel, dus ook geen vergelijking van de verslagen | Een ISIN van dezelfde soort die rond de begindag op andere handelsplaatsen eindigt, geldt als ontbrekende regel. Dat kapt altijd af en levert nooit een handelsdag |
| Uitleg (`_weeg`, kaart) | Ontbrekende handelsdagen gingen vóór de verslagfeiten | De verslagen worden altijd gewogen. Hun feiten leggen de grens uit; doorlopen vraagt daarnaast volledige beursregels |

Uitkomst op de opgeslagen gegevens, op het scherm bekeken:

| Invoer | Lijn begint | Kaart |
|---|---|---|
| Atos zoals nu opgeslagen, zonder oude regel op XPAR | 24 april 2025 | de tekst uit de spec, met 311,72 en 0,031 EUR; Herkomst: `FR0000051732` geen regel op deze beurs |
| Shell zonder beide oude regels op XAMS | 31 januari 2022 | de omruilverklaring; FIRDS noemt op deze beurs geen regel voor A en B, die rond die dag wel op andere handelsplaatsen eindigden |
| Shell met volledige gegevens en namen | 20 juli 2005 | loopt door: 10 jaar +75,9%, 5 jaar +135,6%, Alles +80,3%; winst vanaf 15 maart 2022 |

Ontbreekt een regel, dan vraagt de bronlink alle betrokken ISIN's op alle handelsplaatsen op; anders alleen op deze beurs. Ahold Delhaize, ASML en TotalEnergies krijgen geen wissel en houden hun begindag.
Shells volledige bestand weigert nu een antwoord zonder A of zonder A en B; een volledig antwoord wordt aanvaard. In de app bleef de doorlopende lijn staan toen FIRDS om 00:18 weer onvolledig antwoordde.
Eenmaal toonde het scherm na het wisselen van proefbestand nog de vorige stand. Dat kwam in zes herhalingen, waarvan drie in dezelfde volgorde, niet terug; de oorzaak is niet gevonden.

Atos' volledige bestand van 26 december is in de testomgeving overschreven en komt pas terug als FIRDS weer volledig is. Voor de uitkomst maakt dat niet uit.

## Wat bij Shell verandert

Vergeleken met de opgeslagen uitkomst van `main`, bij dezelfde koersen.

| Onderdeel | Was | Is |
|---|---|---|
| 10 jaar: begin, zonder dividend, met dividend | 31 januari 2022, +102,9%, +129,3% | 27 december 2016, +75,9%, +123,6% |
| 5 jaar: begin, zonder dividend, met dividend | 31 januari 2022, +102,9%, +129,3% | 24 december 2021, +135,6%, +166,3% |
| Alles: begin, zonder dividend, met dividend | 31 januari 2022, +102,9%, +129,3% | 20 juli 2005 (25,40 EUR), +80,3%, +187,1% |
| Grijze strook | 4 jaareinden, 5,0 tot 14,6 | 5 jaareinden, 5,0 tot 14,6 |
| Is deze prijs hoog: 2021, winst van het jaar zelf | open, notering begon later | 8,5 (19,31 EUR × 1,1325 ÷ 2,57 USD) |
| Is deze prijs hoog: 2021, winst van het jaar ervoor | open, notering begon later | niet zinvol, verlies over 2020 |
| Is deze prijs hoog: middelste waarde | 11,9 | 11,5 |

**3 jaar** en **1 jaar** zijn volledig gelijk, met winst, koers / winst en veranderingen. Bij 5 en 10 jaar blijven winst en koers / winst open met de
reden over 15 maart 2022. Andere uitkomsten op Prijs veranderen niet.

## Bewijs

- **Shell** is na het herstel op het scherm bekeken bij 10 jaar, 5 jaar, 3 jaar en Alles, met doorlopende lijn, met een ontbrekende begindag van B en zonder namen. Eerder is het in de testomgeving opgehaald via **Opnieuw ophalen** en daarna op het scherm bekeken bij 10 jaar, 5 jaar, 3 jaar en Alles.
- **Ahold Delhaize en TotalEnergies** zijn vergeleken met de uitkomst van `main`: gelijk. **ASML** staat niet berekend op `main`; de lijn begint op 26 november 2012 met de bestaande regel.
- **ASML 2012**, eenmalig met beide 20-F's (`0001193125-12-058548`, `0001193125-13-053249`): AIMM vindt in beide 3,42 EUR over 2011 en kapt af. Zonder melding
  is de reden "niet bevestigd"; met een splitsing van 100 naar 77 is dat die splitsing. De ISIN-regels en die splitsing zijn hier ingevoerd, niet opgehaald.
- **Atos** is in de testomgeving toegevoegd en op het scherm bekeken. De lijn begint op 24 april 2025 en de tekst is die uit de spec, met 0,031 en 311,72 EUR over 2024.
  Het verslag over 2024 was op 10 april 2025 gepubliceerd, dus vóór de wissel. Het ESEF-register was traag: de eerste ophaalpoging mislukte, de tweede duurde minuten.
- **De zin over de omruil** is gezocht in alle 43 ESEF-verslagen in de gedeelde cache: alleen Shell heeft er een. De bestaande herkenning van een vervanging las
  de maand "May" als "kan" en sloeg zulke zinnen over. Dat is hersteld en verandert in die 43 verslagen niets.
- **Regressietest** `test_de_koers_loopt_alleen_door_over_een_bewezen_omruil_van_een_op_een` dekt twintig gevallen waarin de lijn wel of niet mag doorlopen.
- De backendsuite en de architectuurcontrole zijn groen; de 16 tests die een database vragen, sloeg deze run buiten de container over.

## Grenzen

- **Van welke ISIN de koersen zijn.** EODHD noemt dat niet. De koers van vóór 31 januari 2022 kan van A of B zijn.
- **Londen.** FIRDS kent Londen alleen tot en met 2020 en bevestigt de wisseldag daar niet. Bij Shell Londen verandert dus niets.
- **FIRDS moet de namen leveren.** Een eerder opgehaald bestand mist ze. AIMM vraagt het bij het openen van Prijs opnieuw als het ouder is dan een uur. In de avond van
  26 december 2026 werd de index van FIRDS opnieuw gevuld en ontbraken alle regels van Shell op XAMS. In de testomgeving staat Shell daarom afgekapt tot FIRDS weer volledig antwoordt.
  Een eerste antwoord zonder een oude regel is niet met een eerder te vergelijken. Dan kapt AIMM af met uitleg. Ontbreekt een oude ISIN op alle handelsplaatsen, dan kan de kaart haar niet noemen.
- **FIRDS schrapt zelf een regel.** Haalt FIRDS een oude regel van deze beurs blijvend weg, dan blijft het vorige bestand gelden en keert de melding bij elke nieuwe opvraag terug.
- **Wat naast de zin staat.** Een uitkering die alleen in een andere zin staat, ziet de herkenning niet. Dan moeten de splitsingshistorie of de winst per aandeel haar tonen.
- **Een andere gewone soort die doorloopt.** FIRDS laat de einddag weg zolang de handel loopt. Dat is niet te onderscheiden van een vergeten einddag, dus ook dan kapt AIMM af.
- **Taal en vorm.** De zinnen over de omruil en de goedkeuring worden alleen in het Engels herkend, en de omruil alleen in de vaste vormen. In een ander verslag blijft de lijn afgekapt, met de reden dat de bevestiging ontbreekt
  of met de bestaande regel als ook de goedkeuringsdag nodig was.
- **Banken en verzekeraars.** De 20-F van vóór ESEF wordt alleen bij gewone ondernemingen gezocht. Een wissel tussen twee ESEF-verslagen werkt voor elk model.
- **Tijd.** De tekst van elk ESEF-verslag wordt nu gelezen in plaats van alleen het nieuwste: ongeveer 2 seconden per pakket bij het normaliseren.
