# Opslag biedt bewerkingen in begrippen

**Status:** accepted · [roadmap](../../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
herstelt drie afwijkingen van "alleen Opslag leest, controleert en schrijft" uit de [architectuur](../../../../CLAUDE.md#architectuur)

## Resultaat

**Blijft wat ik zie gelijk als Opslag haar tabellen anders indeelt, of als een analyse een veld anders noemt?**

Op drie plekken hangt wat ik zie nu af van tabelnamen of velden van een andere module.

| Plek | Wat er lekt |
|---|---|
| `opvragen` in [app.py](../../../../backend/aimm/app.py) | de applicatie beheert zelf een tabel met eigen SQL: of een ophaalactie loopt, wanneer zij begon en waarom zij mislukte |
| `Waarderingen.lijst` in [opslag.py](../../../../backend/aimm/opslag.py) | Opslag leest met een pad in SQL velden uit de invoer en de uitkomst van een bewaarde berekening: naam, soort, koers, koersdatum, valuta en horizon |
| `vul_kernen` in Opslag met `_KERNEN` in de applicatie | de applicatie noemt per tabel van Opslag wie de kern van een rij maakt |

Straks hoeft de applicatie voor de stand van een ophaalactie en de kernen geen tabel of kolom te kennen.
Voor de lijst met bewaarde berekeningen bepaalt de eigenaar van de berekening
de samenvatting. Zo kan ik ook mijn eerdere berekeningen blijven herkennen en openen.

De architectuurcontrole bewaakt de SQL op de eerste twee plekken zodra de uitzonderingen
`eigen_tabellen` en `bekende_velden` uit [regels.toml](../../../../scripts/architectuur/regels.toml) weg zijn.
De afspraak over kernen vraagt een aparte blik op de code.

Dit berust op de [bronproef](bronproef.md), met de toets aan de vier criteria.

## Wat ik zie

- **Mijn aandelen en de aandeelpagina** tonen of het ophalen bezig, klaar of mislukt is, met bij mislukking
  dezelfde melding. Alleen de aandeelpagina toont ook hoe lang het ophalen al bezig is.
  Na een herstart staat een onderbroken ophaalactie er als onderbroken, zoals nu.
- **Onder Waardering en bij een gekoppeld besluit** herken ik een bewaarde berekening aan dezelfde gegevens
  als nu. De naam staat voorop, zonder naam zie ik de soort.
- **Bedragen, statussen en teksten** op de schermen en in het cijferpakket blijven gelijk bij dezelfde gegevens.
  Kan een rij niet volledig worden weergegeven, dan gaat zichtbaarheid van wat ontbreekt voor.

## Afspraken

- **Opslag beheert de stand van het ophalen.** De applicatie vraagt Opslag om de stand van een ophaalactie te beginnen, aan te
  vullen, af te sluiten, te lezen en te vergeten. Welke melding bij een mislukte of onderbroken ophaalactie hoort,
  blijft de applicatie beslissen. Opslag bewaart de tekst. De gezondheidscontrole toetst de bereikbaarheid
  van de database voortaan via Opslag.
- **De eigenaar van de berekening** bepaalt de samenvatting, ook voor eerdere berekeningen. Opslag leest daarvoor
  geen veld uit invoer, uitkomst of grondslag. De bouwer kiest of dat bij het bewaren of bij het tonen gebeurt; de
  eenvoudigste weg die een bestaande rij ongewijzigd laat, heeft de voorkeur.
- **Mijn aandelen blijft juist na herstel of een gewijzigde bepaling van de kern.** Ook bij gelijke versie
  en een onleesbaar bronbestand volstaan de bewaarde reeks en uitkomst om hun kernen te bepalen.
  Alleen als dit zonder vullen bij de start gewaarborgd is, kan dat vullen vervallen. Anders vraagt Opslag
  de kern per soort gegeven aan de eigenaar, zonder dat de applicatie de tabel of kolommen kent.
- **Niets gaat stil verloren.** Mislukt het maken van een samenvatting of kern voor een bestaande rij, dan blijft de
  rij staan en staat de oorzaak in het log. Het scherm meldt wat ontbreekt en toont wat wel bekend is,
  zonder een onbekende soort in te vullen. Een mislukte ophaalactie laat
  de opgeslagen gegevens ongemoeid, zoals nu.
- **Opgeslagen gegevens zijn vervangbaar**, maar een bewaarde berekening is invoer van de belegger: zij blijft
  leesbaar en houdt haar plaats in de lijst.
- **De monitor** verwijdert na oplevering de twee uitzonderingen uit de beschermde norm en past tegelijk
  het voorbeeld `scripts/architectuur/voorbeelden/schoon/backend/aimm/app.py` aan, dat nu zelf SQL uitvoert.
- Er komt geen nieuwe test tenzij een ernstig risico anders onopgemerkt blijft. De bestaande gedragstest van het
  ophalen blijft slagen. De bouwer beslist welke bewerking nodig is.

## Bronproef

De volledige [bronproef](bronproef.md) van 29 december 2026 leest de code op `80d9ce8` en de live app.

| Vraag | Uitkomst |
|---|---|
| Waar staat SQL buiten Opslag? | In `app.py` staan twaalf SQL-opdrachten voor `opvragen` en `SELECT 1` in `gezond`. |
| Waar leest Opslag in SQL velden uit een uitkomst? | Alleen in `Waarderingen.lijst`: zes velden uit invoer, uitkomst en grondslag. |
| Hoe kiest de applicatie wie de kern maakt? | In `_KERNEN`: vijf tabelnamen met elk de functie die de kern maakt. |
| Bewaakt de controle dit al? | De twee uitzonderingen laten de huidige SQL toe. De controle ziet de tabelnamen in `_KERNEN` niet. |

## Acceptatietest eigenaar

De startversie is `main` bij de start van de bouw. Vergelijk in de testomgeving. Gebruik dezelfde opgeslagen gegevens,
inclusief koersen, zonder verversing behalve bij de ophaalproeven. De leveringen komen uit de gedeelde
broncache. Gebruik voor stap 1 een lokale kopie van het bronbestand.

1. Open **Mijn aandelen**. Elk aandeel toont dezelfde stand, koers en uitkomsten als op de startversie.
   Herhaal na een herstart op een testkopie met intacte reeksen en uitkomsten, ongewijzigde versies en een
   onleesbaar bronbestand. Beproef in `leveringen` en `uitkomsten` zowel een ontbrekende kern als een kern
   volgens een eerdere bepaling. De regel blijft gelijk aan die op de startversie met dezelfde testgegevens.
2. Kies bij één aandeel **Opnieuw ophalen**. **Mijn aandelen** meldt dat het ophalen bezig is en de
   aandeelpagina toont de verstreken tijd. Daarna is het ophalen op beide schermen klaar.
   Bij dezelfde levering zijn de cijfers gelijk aan die van de startversie. Een verschil moet herleidbaar
   zijn tot de nieuwe levering.
3. Het geval dat het eerst misgaat, een ophaalactie die mislukt of wordt onderbroken: het aandeel toont dezelfde
   melding als op de startversie en zijn eerdere cijfers staan er nog. Na een herstart tijdens het ophalen staat er
   "Ophalen onderbroken", zoals nu.
4. Bewaar op de startversie een eigen verwachting met naam en horizon en koppel haar aan een besluit.
   Start de nieuwe versie op dezelfde database. Vergelijk de regel onder **Waardering** en bij het besluit
   met de startversie. Naam, soort, koers met datum en valuta, horizon en bewaardatum blijven behouden.
   De berekening opent met dezelfde invoer en uitkomst. Controleer ook de lijstregel van een nieuw bewaarde
   berekening. Kan een samenvatting niet worden gemaakt, dan is dat op beide plekken zichtbaar en staat
   er bij onbekende soort geen verzonnen aanduiding zoals ‘rekenproef’.
5. Verwijder een aandeel met een bekende ophaalstand. Controleer bij Opslag dat voor het verwijderde
   aandeel geen stand meer bestaat. Ook na opnieuw toevoegen verschijnt geen oude stand.
6. Maak een volledige projectkopie en maak alleen daarin `eigen_tabellen` en `bekende_velden` leeg in
   `scripts/architectuur/regels.toml`. Draai in de hoofdmap van die kopie `sh scripts/architectuur.sh`.
   De controle meldt geen schending. In `backend/aimm` staat buiten `opslag.py` geen SQL. Controleer bij
   de drie genoemde bewerkingen ook dat de applicatie nergens naar een tabel of kolom van Opslag verwijst.
   Een begrip als ‘aandelen’ telt alleen als het een tabel aanduidt.
7. Het cijferpakket van Ahold Delhaize (`AD.AS`) en Bank of America (`BAC.US`) over 5 jaar is gelijk aan dat van
   de startversie.

## Buiten deze stap

- **De overige afwijkingen op de roadmap** blijven open. `Jaarcijfers.indelingen` leest in Python
  `indeling.bevestigd` uit de uitkomst van Normalisatie. `Gesprekken.voeg_toe` gebruikt de meegegeven
  veldnamen uit de dialoog als kolomnamen.
- **De indeling van het cacheregister** lekt via `Vermelding.item` naar de applicatie en twee scripts. Dat is een
  eigen stap: het raakt de gedeelde broncache en haar herstelroutes.
- **De bronnaam `EODHD` en de onderbrekingsregel van een beurt** in Opslag. Volgt met de vaste vorm tussen
  Normalisatie en Analyse, waar de bron bij het gegeven komt te staan.
- **`scripts/proef_overgang.py`** schrijft rechtstreeks in tabellen. Het is proefgereedschap; de bouwer meldt of het
  nog wordt gebruikt.
