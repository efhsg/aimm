# Een vaste vorm tussen Normalisatie en Analyse

**Status:** concept · [roadmap](../../../docs/roadmap.md#architectuur-bekende-afwijkingen)

## Resultaat

**Verandert er niets aan mijn cijfers, en kan een latere stap er niet meer ongemerkt een veld bij of af halen?**

Normalisatie levert per onderneming één reeks met jaarcijfers. Nu beschrijft niets welke delen die reeks heeft en
voor wie. Daardoor weet Normalisatie welke velden Prijs leest, neemt Analyse elk nieuw veld ongevraagd over in haar
uitkomst en gebruiken modules elkaars private namen.

Straks noemt elke lezer zelf wat hij van de reeks nodig heeft. Analyse neemt in haar uitkomst alleen over wat zij
bij naam noemt. Een naam met een voorloopstreep blijft binnen haar eigen module.

Voor mij blijft alles gelijk: Mijn aandelen, Verdienkracht, Prijs, het cijferpakket en eerdere gesprekken.

Dit berust op de [bronproef](bronproef.md), met de toets aan de vier criteria.

## Wat ik zie

- **Elk scherm en elk cijferpakket is gelijk aan de startversie**, voor alle twaalf aandelen.
- **Mijn aandelen toont dezelfde koers, koers / winst en stand** als de aandeelpagina, zoals nu.
- **Eerdere gesprekken blijven geldig.** Het kenmerk van een uitkomst verandert niet.

## Afspraken

- **Elke lezer noemt zijn eigen deel van de kern.** Normalisatie noemt wat haar eigen vragen lezen: of een reeks
  verouderd is, of zij jaarcijfers heeft, welke levering geldt en welke bronnen nodig zijn. Analyse noemt wat de
  herkomst van Prijs leest, zoals zij dat voor de prijsgegevens al doet. De applicatie voegt beide samen en geeft de
  kern aan Opslag. Normalisatie kent geen veld alleen omdat Analyse het leest.
- **Analyse neemt over wat zij bij naam noemt.** Een veld dat Normalisatie toevoegt, komt pas in een uitkomst als
  Analyse het noemt. Dezelfde elf velden als nu komen mee; de uitkomst blijft gelijk.
- **Een oudere opgeslagen reeks mag een genoemd veld missen.** Het veld is dan afwezig, zoals nu. De berekening
  breekt er niet op af.
- **Een private naam blijft binnen haar module.** Wat een andere module nodig heeft, krijgt een publieke naam bij
  haar eigenaar. De bouwer kiest per naam: publiek maken, of de gebruiker de publieke ingang laten gebruiken die er
  al is. `_replace` van een namedtuple is geen private naam.
- **Geen bedrag, status, reden of tekst wijzigt.** Vindt de bouwer er toch een, dan wijzigt hij niets, meldt hij het
  met aandeel, periode en bedrag, en beslist Erwin.
- **De architectuurcontrole is beschermd.** De bouwer wijzigt `scripts/architectuur/` niet. De monitor voegt na de
  oplevering de regel toe die een private naam over een modulegrens meldt.
- Er komt geen regel per onderneming of per bron, en geen nieuwe test tenzij een ernstig risico anders onopgemerkt
  blijft. De bestaande regel in `test_prijs` over de kern blijft dat risico bewaken.

## Bronproef

De volledige [bronproef](bronproef.md) van 29 december 2026 leest de code en de opgeslagen reeksen op `730b973`.

| Vraag | Uitkomst |
|---|---|
| Hoeveel velden heeft een reeks? | 18 op het hoogste niveau. Elf komen ongewijzigd in de uitkomst van Verdienkracht, zeven sluit Analyse bij naam uit. |
| Waar weet Normalisatie wat Analyse leest? | In `_KERN`: vijf delen van `per_aandeel` staan er omdat de herkomst van Prijs en de prijsbronnen ze lezen. |
| Wat gebeurt er bij een vergeten veld? | De kern geeft een andere herkomst dan de hele reeks. Mijn aandelen toont dan geen koers / winst, zonder reden. |
| Hoeveel private namen kruisen een modulegrens? | 26 importregels en 8 lezingen via de modulenaam, alle binnen Normalisatie (31) of binnen Analyse (3). |
| Wat blijft buiten de stap? | De 41 publieke namen van Normalisatie en de private namen in tests. |

## Acceptatietest eigenaar

Vergelijk de startversie (`main` bij de start van de bouw) en de nieuwe versie op dezelfde database en dezelfde
leveringen uit de gedeelde broncache, zonder verversing.

1. Kopieer het cijferpakket van **Verdienkracht** en **Prijs** van alle twaalf aandelen over 5 en 10 jaar. De tekst
   voor kopiëren, de tekst voor de specialist en de cijferlijst zijn per cijfer gelijk aan de startversie.
2. Open **Mijn aandelen**. Koers, koers / winst en stand zijn voor alle twaalf aandelen gelijk aan de startversie en
   aan de aandeelpagina.
3. Het kenmerk van de opgeslagen uitkomst van Verdienkracht en van Prijs is voor Ahold Delhaize (`AD.AS`), Bank of
   America (`BAC.US`) en Shell (`SHELL.AS`) gelijk aan dat van de startversie. Een gesprek dat op de startversie is
   begonnen, opent op de nieuwe versie zonder melding over gewijzigde cijfers.
4. Een onbekend veld: geef de opgeslagen reeks van Ahold Delhaize in een proefdatabase een extra veld op het hoogste
   niveau en bereken opnieuw. Op de startversie staat het veld in de uitkomst van Verdienkracht. Op de nieuwe versie
   niet, en de uitkomst is verder gelijk.
5. Een veld minder: haal op de nieuwe versie in een proefkopie van de code één overgenomen veld uit de lijst van
   Analyse, bijvoorbeeld `grondslag`. De uitkomst mist dan precies dat veld. Zo blijkt dat de lijst beslist.
6. De kern: de bestaande toets in `test_prijs` slaagt. Haal in een proefkopie het deel van Analyse uit de
   samengevoegde kern; dan faalt die toets. Haal een veld van Normalisatie zelf eruit; dan geeft
   `gegevensbasis` of `verouderd` op de kern een ander antwoord dan op de hele reeks.
7. Een oudere reeks: verwijder in een proefdatabase bij Shell één deel van `per_aandeel` dat Analyse nu noemt. Prijs
   wordt berekend zonder af te breken, met dezelfde open cijfers en redenen als de startversie in die toestand geeft.
8. Geen module in `backend/aimm` gebruikt een naam met een voorloopstreep uit een andere module. Het bouwverslag
   noemt het zoekpatroon, de telling vóór (26 importregels, 8 lezingen) en na (0), en per naam wat ermee is gedaan.
9. `sh scripts/check.sh` en `sh scripts/architectuur.sh` slagen ongewijzigd.

## Buiten deze stap

- **De 41 publieke namen van Normalisatie.** Een andere indeling verandert geen uitkomst; zie de bronproef.
- **Private namen in tests.**
- **De regel in de architectuurcontrole.** Die voegt de monitor na de oplevering toe, buiten de bouwlus.
- **Het bankmodel achter de strategie-interface en beslisregels in de applicatie.** Dat is de laatste stap van het
  architectuurprogramma.
- **De overige lekken van Opslag**: `Jaarcijfers.indelingen`, `Gesprekken.voeg_toe` en `Vermelding.item`.
