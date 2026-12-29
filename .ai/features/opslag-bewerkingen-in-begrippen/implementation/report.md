# Bouwverslag: Opslag biedt bewerkingen in begrippen

## Resultaat

De schermen tonen bij dezelfde gegevens hetzelfde als op de startversie (`a2416b8`). De applicatie kent voor de ophaalstand,
de kernen en de lijst met bewaarde berekeningen geen tabel of kolom van Opslag meer.

| Plek | Nu |
|---|---|
| Stand van het ophalen | `Ophaalacties` in Opslag: beginnen, klik toevoegen, afronden, onderbreken, lezen en vergeten. De applicatie geeft de meldingen mee en krijgt een `Ophaalstand` terug. |
| Bewaarde berekeningen | `analyse.samenvatting` bepaalt bij het tonen waaraan de belegger een berekening herkent. Opslag geeft grondslag, invoer en uitkomst als geheel door. Bestaande rijen wijzigen niet. |
| Kernen | `vul_kernen` vraagt de kern per soort gegeven: `reeks`, `uitkomst`, `gegevens`, `prijs` en `bron`. Welke tabel daarbij hoort, weet alleen Opslag. |
| Gezondheidscontrole | `bereikbaar` in Opslag |

**Het vullen bij de start blijft.** Een kern volgens een eerdere bepaling is bij gelijke versie niet te herkennen aan de rij zelf.
Zonder vullen zou Mijn aandelen haar gewoon gebruiken.

## Wat zichtbaar anders is bij een onleesbare berekening

- Alleen het gegeven dat niet te lezen is, blijft open. De regel noemt het, bijvoorbeeld "niet te lezen: soort", onder Waardering en bij het
  besluit. De oorzaak staat in het log. Zonder naam en soort heet de rij "berekening 3".
- Geopend toont zo'n berekening "soort onbekend". Bewaren kan pas na een keuze.
- Is de berekening zelf niet te openen, dan blijven de lijst en de besluiten leesbaar. Is de modelzone daardoor onbekend, dan staat dat er.
- Is de indicator voor kwaliteit niet te bepalen, dan noemt het log nu de eigenlijke oorzaak (`kwaliteitsfout` in de kern). Dit pad is
  niet apart beproefd.

## Bewijs

Eigen testomgeving, 29 december 2026, met Ahold Delhaize (`AD.AS`) en Bank of America (`BAC.US`) uit `loop-65`. Beide versies draaiden op
dezelfde database en koersen. Vergeleken zijn de volledige antwoorden van Mijn aandelen, Verdienkracht, Prijs, Waardering en Beslissing.

| Proef | Uitkomst |
|---|---|
| Zelfde gegevens | gelijk |
| Ontbrekende kern, en kern volgens een eerdere bepaling, in `leveringen` en `uitkomsten`, na herstart | gelijk aan de startversie |
| Hetzelfde met onleesbare bronbestanden | gelijk aan de startversie |
| Ophalen bezig (nagezet) en mislukt (nagezet) | gelijk |
| Herstart met een lopende ophaalactie | alleen het tijdstip in de melding verschilt; "Ophalen onderbroken" |
| BAC echt opnieuw ophalen | bezig, na 27 s klaar, zelfde jaarcijfers; dezelfde klik start niets opnieuw |
| Storing bij het ophalen (nagebootst) en onderbreking van een echte actie | melding met tijdstip, alle boekjaren blijven staan |
| BAC verwijderen en opnieuw toevoegen | geen stand meer, geen oude stand |
| Berekening met naam en horizon en een zonder naam, op de startversie bewaard; de eerste aan een besluit gekoppeld | lijst, besluit, invoer en uitkomst gelijk |
| Berekening zonder `soort`, en een met kapotte grondslag zonder `start` | op beide plekken gemeld, op 390 px breed, zonder paginafout |
| Architectuurcontrole in een kopie met beide uitzonderingen leeg | geen schendingen; buiten `opslag.py` geen `execute` in `backend/aimm` |
| Backendtests van ophalen, overgang, opruimen, prijs, waardering, besluit en verdienkracht | 230 geslaagd |

Voor een onleesbaar bronbestand verwees de database in de proef naar een bestand dat niet bestaat; de gedeelde broncache bleef ongemoeid.
Er is geen test toegevoegd.

## Grenzen en open punten

- **Cijferpakket.** Niet apart gekopieerd en vergeleken. Zijn invoer (Verdienkracht en Prijs) is voor beide aandelen gelijk en de code die
  het pakket maakt, is niet gewijzigd.
- **Voor de monitor.** De twee uitzonderingen in `regels.toml` en het voorbeeld `schoon/backend/aimm/app.py` staan er nog, zoals afgesproken.
  Ook de regels hierover in `docs/roadmap.md` zijn niet bijgewerkt.
- **`scripts/proef_overgang.py`** staat nog als proef in de README en leest en schrijft `opvragen` rechtstreeks. De tabel is
  gelijk gebleven. Het script is hier niet gedraaid.
