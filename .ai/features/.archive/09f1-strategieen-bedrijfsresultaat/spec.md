# Stap 09f1 — Eén interface voor de normalisatie van het bedrijfsresultaat

**Status:** accepted

## Resultaat

In **Verdienkracht** kan ik na de herstructurering dezelfde conclusies trekken
over marge en kapitaalrendement. In **Herkomst** kan ik elk bedrag controleren
met dezelfde bronposten, berekening en tegenproef. Waar een bedrag open bleef,
blijven de reden en de zelfstandig bruikbare cijfers staan.

De normalisatie van het bedrijfsresultaat bij reguliere ondernemingen krijgt
één interface voor de vijf bestaande routes. Alle financiële uitkomsten blijven gelijk.
Voer 09f1 uit vóór [09g](../../09g-bedrijfsresultaat/spec.md). De bronproef voor
Shell gaat uit van de rekenregels van vóór die wijziging.

Breid architectuurcontrole A2 uit zodat het ontbreken van de strategieën of
een afwijkende ingang automatisch wordt gemeld. Wijzig hiervoor in deze stap
uitsluitend de volgende twee beschermde bestanden.

- `scripts/architectuur/regels.toml` legt vast voor welke strategiemap de twee extra controles gelden.
- `scripts/architectuur/controle.py` voert beide controles uit binnen A2.

De bescherming blijft tijdens en na deze stap volledig van kracht.

## Eén beslissing per strategie

Pas het [Strategy Pattern](https://refactoring.guru/design-patterns/strategy)
toe volgens [CLAUDE.md](../../../../CLAUDE.md#architectuur). Elke strategie bepaalt
zelf of de presentatie past en levert haar beslissing met de gebruikte posten,
tekens en eventuele tegenproef. Zo hoeft de aanroeper de berekening niet meer
[te reconstrueren](../../../../backend/aimm/normalisatie/ondernemingen/bedrijfsresultaat.py#L701).
Behoud ook het bewijs waarop de keuze van de netto-omzet steunt.

Roep de zelfstandige strategieën via één interface aan in de
[bestaande volgorde](../../../../backend/aimm/normalisatie/ondernemingen/bedrijfsresultaat.py#L627).
Rechtstreeks gerapporteerd resultaat gaat voor, gevolgd door lasten met rente,
gescheiden lasten, IFRS-uitsplitsing en US-GAAP-uitsplitsing.

| Interne beslissing | Wat doet de aanroeper? |
|---|---|
| Niet van toepassing | Probeer de volgende strategie. Bewaar zo nodig informatie voor de slotreden. |
| Vastgesteld | Neem het gerapporteerde of afgeleide bedrag met onderbouwing over en stop. |
| Onzeker | Behoud de reden, laat het bedrag open en stop. |

Behoud de bestaande voorwaarden bij meerdere staten, segmenten en tegenstrijdige
feiten. Een tegenstrijdig gerapporteerd groepsresultaat blijft dus open, ook als
een latere afleiding zou sluiten. Past geen strategie, behoud dan de bestaande
specifieke reden. De opgeslagen statussen en velden blijven gelijk.

## Architectuurcontrole

Behoud de [bestaande importgrenzen](../../../../scripts/architectuur/controle.py#L139).
Voeg alleen voor het bedrijfsresultaat twee statische controles toe.

1. De map `backend/aimm/normalisatie/ondernemingen/strategieen/` bestaat en
   bevat minstens twee zelfstandige strategiemodules.
2. Elke strategiemodule biedt een ingang die met dezelfde argumenten kan
   worden aangeroepen. De bouwer kiest de argumenten.

Gebruik het [schone voorbeeld](../../../../scripts/architectuur/voorbeelden/schoon)
als positieve proef. Laat op afzonderlijke tijdelijke kopieën de strategiemap
weg en geef één strategie een extra verplicht argument. A2 meldt in beide
gevallen de betreffende schending en de controle eindigt met een exitstatus
ongelijk aan nul. De beschermde voorbeelden en de Loop-configuratie blijven
ongewijzigd.

Laat de **review** controleren dat de aanroeper alle vijf routes voor het
bedrijfsresultaat via dezelfde ingang gebruikt, de voorrang en stopvoorwaarden
respecteert en geen formules herhaalt. A2 hoeft de registratie of volgorde
van de strategieën niet te ontleden.

## Bronproef en behoud van uitkomsten

Vergelijk met `sh scripts/vergelijk.sh <startcommit>` beide versies op dezelfde
opgeslagen leveringen en ophaaltijden van de 20 ondernemingen. **Alles gelijk**
en exitstatus 0 vereisen dat beide versies alle leveringen succesvol verwerken
en alle uitkomsten over alle beschikbare jaren exact overeenkomen, inclusief
open velden, toelichtingen, bronverwijzingen en versienummers.

Pas [het vergelijkingshulpmiddel](../../../../scripts/vergelijk.py#L99) aan.
Een technische fout bij het lezen of verwerken van een levering maakt de
vergelijking ongeldig, ook als beide versies dezelfde fout geven. Meld
**verwerkingsfout** met onderneming, levering en getroffen versie. Een
ontbrekende levering blijft **ontbreekt**. In beide gevallen is de exitstatus
ongelijk aan nul. Een bewust opengelaten financieel bedrag met reden is wél
een geldige uitkomst en wordt gewoon vergeleken.

Toon met één gerichte proef dat dezelfde technische fout bij dezelfde levering
in beide versies nooit **gelijk** oplevert. Behoud de financiële testverwachtingen.

Wijs in het bouwverslag per route een onderneming en jaar uit de vergelijking
of een bestaande test aan die de route aantoonbaar raakt. Hergebruik de
bronproeven hieronder. Controleer bij beide uitsplitsingen ook wanneer een
afleiding moet uitblijven, bijvoorbeeld bij meerdere passende staten.
Voeg alleen de kleinste gerichte proef toe waar bewijs voor een route of
voor het stoppen bij **Onzeker** ontbreekt.

| Bronproef over 2025 | Wat blijft staan? |
|---|---|
| [Ahold Delhaize, ESEF](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/aholddelhaize-2025-12-28-en.json) | 3.542 miljoen EUR, rechtstreeks gerapporteerd in feit f-13. |
| [Genuine Parts, SEC](https://www.sec.gov/Archives/edgar/data/40987/000004098726000003/R5.htm) | Afgeleid in duizenden USD. Brutowinst 8.940.698 − bedrijfslasten 7.980.047 = 960.651. De tegenproef geeft 52.168 − (−908.483) = 960.651. |
| [Shell, ESEF](https://filings.xbrl.org/21380068P1DRHMJ8KU70/2025-12-31/ESEF/NL/0/21380068P1DRHMJ8KU70-2025-12-31.zip) | Bedrijfsresultaat, marge en rendement blijven open door de gemengde baten. Omzet 266.886 en kas na investeringen 23.916 miljoen USD blijven beschikbaar. |

## Acceptatietest eigenaar

1. Controleer in het bouwverslag het bewijs van dezelfde versie. A1–A5 zijn
   groen voor de productiecode en het schone voorbeeld. A2 meldt de ontbrekende
   map en de afwijkende ingang in de twee foutproeven.
   De review bevestigt één ingang voor de vijf routes en het verslag
   wijst per route het bewijs aan. De vergelijking met de vermelde startcommit
   van vóór 09g geeft voor alle 20 ondernemingen **gelijk** met exitstatus 0.
   De proef met twee identieke fouten geeft **verwerkingsfout** met een
   exitstatus ongelijk aan nul.
2. Open **Verdienkracht → Bekijk bedragen → Herkomst** voor de drie bronproeven.
   Controleer het gerapporteerde bedrag bij Ahold, de afleiding met tegenproef
   bij Genuine Parts en de reden bij Shell.
