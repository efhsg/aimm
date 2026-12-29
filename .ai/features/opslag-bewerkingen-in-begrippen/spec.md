# Opslag biedt bewerkingen in begrippen

**Status:** concept · [roadmap](../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
herstelt drie afwijkingen van "alleen Opslag leest, controleert en schrijft" uit de [architectuur](../../../CLAUDE.md#architectuur)

## Resultaat

**Blijft wat ik zie gelijk als Opslag haar tabellen anders indeelt, of als een analyse een veld anders noemt?**

Nu niet zeker. Op drie plekken is de tabelindeling van Opslag de afspraak tussen modules:

| Plek | Wat er lekt |
|---|---|
| `opvragen` in [app.py](../../../backend/aimm/app.py), 13 regels | de applicatie beheert zelf een tabel met eigen SQL: of een ophaalactie loopt, wanneer zij begon en waarom zij mislukte |
| `Waarderingen.lijst` in [opslag.py](../../../backend/aimm/opslag.py) | Opslag leest met een pad in SQL velden uit de invoer en de uitkomst van een bewaarde berekening: naam, soort, koers, koersdatum, valuta en horizon |
| `vul_kernen` in Opslag met `_KERNEN` in de applicatie | de applicatie noemt per tabel van Opslag wie de kern van een rij maakt |

Straks kent de applicatie geen tabel of kolom van Opslag, en kent Opslag geen veld uit een uitkomst. Opslag bewaart
wat de eigenaar haar geeft en geeft het terug: de stand van een ophaalactie, en bij een bewaarde berekening de
samenvatting waaraan ik haar herken. Voor mij verandert er niets.

De architectuurcontrole kent voor de eerste twee plekken nu een uitzondering
([regels.toml](../../../scripts/architectuur/regels.toml): `eigen_tabellen` en `bekende_velden`). Zonder die
uitzonderingen is de controle de maat voor deze stap. Zij draait daarna bij elke controle mee.

Dit berust op de [bronproef](bronproef.md), met de toets aan de vier criteria.

## Wat ik zie

- **Mijn aandelen en een aandeelpagina tonen dezelfde stand van het ophalen:** bezig sinds wanneer, klaar, of
  mislukt met dezelfde melding. Na een herstart staat een onderbroken ophaalactie er als onderbroken, zoals nu.
- **De lijst met bewaarde berekeningen onder Waardering toont dezelfde regels:** naam, soort, koers met datum en
  valuta, horizon en bewaardatum.
- **Geen bedrag, status of tekst wijzigt** op enig scherm of in het cijferpakket.

## Afspraken

- **Opslag beheert elke tabel.** De applicatie vraagt Opslag om de stand van een ophaalactie te beginnen, aan te
  vullen, af te sluiten, te lezen en te vergeten. Welke melding bij een mislukte of onderbroken ophaalactie hoort,
  blijft de applicatie beslissen; Opslag bewaart de tekst.
- **De eigenaar geeft mee waarop Opslag later zoekt of wat zij in een lijst toont.** Bij een bewaarde berekening
  levert de eigenaar van de berekening de samenvatting bij het bewaren. Opslag leest geen veld uit invoer, uitkomst of
  grondslag.
- **De applicatie noemt geen tabel of kolom van Opslag.** Is bij de start nog een kern te maken voor een eerder
  bewaarde rij, dan vraagt Opslag die per soort gegeven aan de eigenaar, zonder dat de applicatie de tabel kent.
  Blijkt dat vullen overbodig, dan vervalt het.
- **Niets gaat stil verloren.** Mislukt het maken van een samenvatting of kern voor een bestaande rij, dan blijft de
  rij staan, toont de lijst haar met wat wel bekend is en staat de oorzaak in het log. Een mislukte ophaalactie laat
  de opgeslagen gegevens ongemoeid, zoals nu.
- **Opgeslagen gegevens zijn vervangbaar**, maar een bewaarde berekening is invoer van de belegger: zij blijft
  leesbaar en houdt haar plaats in de lijst.
- **De architectuurcontrole is de proef.** Met `eigen_tabellen` en `bekende_velden` leeg meldt
  `sh scripts/architectuur.sh` geen schending. De bouwer toetst dat op een kopie van `regels.toml` en wijzigt het
  bestand zelf niet: het is beschermd. De monitor haalt de twee uitzonderingen na de oplevering weg.
- Er komt geen nieuwe test tenzij een ernstig risico anders onopgemerkt blijft. De bestaande gedragstest van het
  ophalen blijft slagen. De bouwer beslist welke bewerking nodig is.

## Bronproef

De volledige [bronproef](bronproef.md) van 29 december 2026 leest de code op `80d9ce8` en de live app.

| Vraag | Uitkomst |
|---|---|
| Waar staat SQL buiten Opslag? | Alleen in `app.py`, alleen op de tabel `opvragen`: 13 regels. |
| Waar leest Opslag velden uit een uitkomst? | Alleen in `Waarderingen.lijst`: zes velden uit invoer, uitkomst en grondslag. |
| Waar noemt de applicatie tabellen van Opslag? | In `_KERNEN`: vijf tabelnamen met elk de functie die de kern maakt. |
| Bewaakt de controle dit al? | Ja, met twee benoemde uitzonderingen. Het derde punt ziet zij niet, want daar staat geen SQL in de applicatie. |

## Acceptatietest eigenaar

Te bewijzen met de leveringen in de gedeelde broncache. De startversie is `main` bij de start van de bouw.

1. Open **Mijn aandelen**. Elk aandeel toont dezelfde stand, koers en uitkomsten als op de startversie.
2. Kies bij één aandeel **Opnieuw ophalen**. Tijdens het ophalen staat het als bezig met het beginmoment; daarna
   als klaar, met dezelfde cijfers als op de startversie.
3. Het geval dat het eerst misgaat, een ophaalactie die mislukt of wordt onderbroken: het aandeel toont dezelfde
   melding als op de startversie en zijn eerdere cijfers staan er nog. Na een herstart tijdens het ophalen staat er
   "Ophalen onderbroken", zoals nu.
4. Bewaar onder **Waardering** een berekening en open de lijst. De regel toont naam, soort, koers met datum en
   valuta, horizon en bewaardatum zoals op de startversie. Een berekening die vóór deze versie is bewaard, staat
   er nog en opent met dezelfde invoer en uitkomst.
5. Verwijder een aandeel en voeg het opnieuw toe. Er staat geen stand van een eerdere ophaalactie meer.
6. `sh scripts/architectuur.sh` meldt geen schending op een kopie van `regels.toml` waarin `eigen_tabellen` en
   `bekende_velden` leeg zijn. In `backend/aimm` staat buiten `opslag.py` geen SQL en geen tabelnaam van Opslag.
7. Het cijferpakket van Ahold Delhaize (`AD.AS`) en Bank of America (`BAC.US`) over 5 jaar is gelijk aan dat van
   de startversie.

## Buiten deze stap

- **De indeling van het cacheregister** lekt via `Vermelding.item` naar de applicatie en twee scripts. Dat is een
  eigen stap: het raakt de gedeelde broncache en haar herstelroutes.
- **De bronnaam `EODHD` en de onderbrekingsregel van een beurt** in Opslag. Volgt met de vaste vorm tussen
  Normalisatie en Analyse, waar de bron bij het gegeven komt te staan.
- **`scripts/proef_overgang.py`** schrijft rechtstreeks in tabellen. Het is proefgereedschap; de bouwer meldt of het
  nog wordt gebruikt.
