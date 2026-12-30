# Een vaste vorm tussen Normalisatie en Analyse

**Status:** niet gebouwd (besluit Erwin, 30 december 2026: zo laten) · [roadmap](../../../../docs/roadmap.md#architectuur-bekende-afwijkingen)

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
- **Eerdere gesprekken blijven geldig.** De hash van elke volledige uitkomst (`versie`) blijft gelijk.

## Afspraken

- **Elke lezer noemt zijn eigen deel van de kern.** Normalisatie noemt wat haar eigen vragen lezen: of een reeks
  verouderd is, of zij jaarcijfers heeft, welke levering geldt, welke bronnen nodig zijn en hoe `prijsreeks`
  bewijs uit andere leveringen meeweegt. Analyse noemt wat de herkomst van Prijs leest, zoals zij dat voor de
  prijsgegevens al doet. Beide mogen dezelfde velden noemen. De applicatie voegt beide delen samen en geeft de
  kern aan Opslag. Normalisatie kent geen veld alleen omdat Analyse het leest.
- **Analyse neemt over wat zij bij naam noemt.** Verdienkracht behoudt elk veld op het hoogste niveau dat
  Normalisatie nu kan leveren en dat Analyse nu overneemt, ook `waarschuwing` en `grondslag_reden` als ze er zijn.
  Een nieuw veld komt pas in een uitkomst als Analyse het noemt.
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
| Welke velden neemt Verdienkracht over? | Van de 18 verschillende velden op het hoogste niveau bij de twaalf neemt Analyse er elf over en sluit ze er zeven uit. Ook `onbereikbaar` (bij vijf) komt mee. |
| Wat ontbreekt in die steekproef? | Bij ontbrekende SEC-bijlagen kan `gedeeld.py` een `waarschuwing` over een mogelijke herziening geven. Bij een open grondslag levert `grondslag.py` de `grondslag_reden`. Analyse laat beide door en Verdienkracht toont ze. |
| Waar overlappen de lezers? | Normalisatie gebruikt alle vijf delen van `per_aandeel` in `_KERN` voor de prijsbronnen en `prijsreeks`, inclusief bewijs uit andere leveringen. De herkomst van Prijs leest daaruit `tussentijds`, `zonder_winst` en `voor_esef.verslagen`. |
| Wat gebeurt er bij een vergeten veld? | De kern geeft een andere herkomst dan de hele reeks. Mijn aandelen toont dan geen koers / winst, zonder reden. |
| Is de inventaris van private namen volledig? | De telling en tabel in de bronproef missen onder meer imports van `_JAARVERSLAG` en meerregelige imports uit `resultatenrekening.py`. |
| Valt een verkeerde hernoeming altijd op? | Nee. Anders dan de bronproef stelt, kan een gemiste verwijzing in `voor_esef.py` als `AttributeError` worden opgevangen. In `verslagnieuws.py` kan de import van `JAARVERSLAG` uit `sec_kandidaat` de hernoemde `_JAARVERSLAG` uit `per_aandeel` overschrijven. Dan kan een nieuwe 10-K bij verversing ongemerkt blijven. Verdienkracht neemt `verversing` niet over. |
| Wat blijft buiten de stap? | De 41 publieke namen van Normalisatie en de private namen in tests. |

## Acceptatietest eigenaar

Laat de startversie (`main` bij de start van de bouw) en de nieuwe versie dezelfde vaste selectie leveringen
voor alle twaalf aandelen uit de gedeelde broncache opnieuw normaliseren, zonder verversing. Elke volledige
reeks is gelijk aan die van de startversie, inclusief `verversing`. Voor de reeksen en Verdienkracht volstaat
‘alles gelijk’ van `sh scripts/vergelijk.sh <startcommit> <lijst> <sha256>` alleen voor de leveringen die
de uitvoer vermeldt. Kies voor ontbrekende aandelen vooraf via Opslag de registerleveringen en vergelijk
die apart op dezelfde manier. Vermeld in het bouwverslag per aandeel welke levering is
vergeleken. Een verwijzing naar de betreffende vergelijkingsuitvoer volstaat.

Gebruik voor stap 1 tot en met 3 voor alle twaalf aandelen de uitkomsten van Verdienkracht en Prijs die elke
versie opnieuw berekent uit haar eigen zojuist genormaliseerde reeksen en dezelfde opgeslagen prijsgegevens.

1. Kopieer het cijferpakket van **Verdienkracht** en **Prijs** van alle twaalf aandelen over 5 en 10 jaar. De tekst
   voor kopiëren, de tekst voor de specialist en de cijferlijst zijn per cijfer gelijk aan de startversie.
2. Open **Mijn aandelen**. Koers, koers / winst en stand zijn voor alle twaalf aandelen gelijk aan de startversie en
   aan de aandeelpagina.
3. Vergelijk voor alle twaalf aandelen per analyse de hash van de volledige uitkomst (`dialoog.versie`).
   Elke hash is gelijk aan die van de startversie. Een gesprek dat op de startversie is begonnen, opent op de
   nieuwe versie zonder melding over gewijzigde cijfers.
4. Geef de opgeslagen reeks van Ahold Delhaize in een proefdatabase op het hoogste niveau een `waarschuwing`,
   een `grondslag_reden` en een onbekend veld. Bereken Verdienkracht in beide versies opnieuw. Beide behouden
   de twee voorbehouden ongewijzigd. Alleen de startversie neemt het onbekende veld over. Verder is de uitkomst gelijk.
5. Een veld minder: haal op de nieuwe versie in een proefkopie van de code één overgenomen veld uit de lijst van
   Analyse, bijvoorbeeld `grondslag`. De uitkomst mist dan precies dat veld. Zo blijkt dat de lijst beslist.
6. De bestaande toets in `test_prijs` geeft met de samengevoegde kern dezelfde herkomst als met de hele reeks.
   Laat in een proefkopie een extra veld buiten die kern, bijvoorbeeld een ingevuld `per_aandeel.aantal`, meetellen
   in `_herkomst`. De toets faalt en slaagt weer zodra Analyse dat veld noemt, zonder wijziging in Normalisatie.
   Laat bij een actuele reeks `publicatiekeuze` weg uit de samengevoegde kern. Dan noemt `verouderd` alleen de kern verouderd.
7. Een oudere reeks: verwijder in een proefdatabase bij Shell één deel van `per_aandeel` dat Analyse nu noemt. Prijs
   wordt berekend zonder af te breken, met dezelfde open cijfers en redenen als de startversie in die toestand geeft.
8. Geen module in `backend/aimm` gebruikt een private naam uit een andere module. Het bouwverslag vermeldt
   de telwijze, de telling na afloop (nul) en per naam wat ermee is gedaan. Tel volledige importopdrachten,
   ook over meer regels, en lezingen via de modulenaam of haar alias. Een publieke naam met een private
   lokale alias telt niet mee.
9. `sh scripts/check.sh` en `sh scripts/architectuur.sh` slagen ongewijzigd.

## Buiten deze stap

- **De 41 publieke namen van Normalisatie.** Een andere indeling verandert geen uitkomst; zie de bronproef.
- **Private namen in tests.**
- **De regel in de architectuurcontrole.** Die voegt de monitor na de oplevering toe, buiten de bouwlus.
- **Het bankmodel achter de strategie-interface en beslisregels in de applicatie.** Dat is de laatste stap van het
  architectuurprogramma.
- **De overige lekken van Opslag**: `Jaarcijfers.indelingen`, `Gesprekken.voeg_toe` en `Vermelding.item`.
