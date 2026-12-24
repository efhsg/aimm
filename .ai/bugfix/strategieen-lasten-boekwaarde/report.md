# Scheid de bronkeuzes voor afschrijvingen en boekwaarde

## Symptoom

Bij vergelijkbare afschrijvingen en boekwaarde voor gewone aandeelhouders staan de keuzes voor ESEF en SEC tussen de gedeelde berekeningen. Wie een presentatiewijze wijzigt, moet ook de regels van de andere doorgronden. Een verkeerd bedrag is hiermee niet aangetoond. Het risico is dat een bronwijziging ongemerkt doorwerkt in Verdienkracht of Prijs bij een andere grondslag.

## Oorzaak

In `normalisatie/ondernemingen/afschrijvingen.py` staan zowel de keuze van de route als de specifieke bewijslast voor beide routes. In `normalisatie/boekwaarde.py` staan selectie en uitleg van bronfeiten naast het gedeelde aansluiten van de rekenstaat. Voor de kasopgave zijn zulke verschillen al geïsoleerd.

## Gewenst gedrag

Geef per onderwerp de afwijkende beslissingen over bronbewijs en presentatie een eigen, vervangbare strategie achter een kleine gemeenschappelijke interface. Laat de bestaande publieke aanroepen intact. Gebruik het voorbeeld van de kasopgave waar dat past. Eenvoudige functies volstaan. Laat gedeelde economische beslissingen en berekeningen op één plek. Vermijd extra lagen, een algemeen raamwerk en kunstmatige symmetrie tussen ongelijke bronnen.

Behoud de keuze op grond van de verslaggeving, de voorrang van passende standaardbedragen in XBRL en de bestaande begrenzing van toegestane toelichtingen. Geen nieuwe financiële regels, bronnen, tabelvormen of uitzonderingen per onderneming. Geen wijziging van opgeslagen gegevens of extra herberekening voor deze herschikking.

## Acceptatie

- Laat aan beide onderwerpen zien waar een afwijkende presentatiewijze kan veranderen zonder de andere strategie of de gedeelde berekening aan te passen. Controleer de bestaande architectuurgrenzen.
- Vergelijk op dezelfde opgeslagen selectie en het register voor en na. Normalisatie, Verdienkracht en Prijs behouden bedragen, grenzen, redenen en herkomst, ook bij ontbrekend of tegenstrijdig bewijs. Betrek beide grondslagen en de verschillende financiële modellen. Gebruik de bestaande proeven voor de relevante risico’s, inclusief de aansluiting op bronprecisie. Geen tests op bestandsindeling.

## Reparatie

**Oorzaak.** Beide modules mengden bronkeuzes met gedeelde beslissingen. Een strategie kon daardoor niet los van de andere wijzigen.

**Herstel.** Beide modules zijn nu een pakket met dezelfde publieke aanroepen. De code is verplaatst, zonder nieuwe regel of tabelregel. `PUBLICATIEKEUZE` blijft 112, dus er volgt geen herberekening.

| Onderwerp | Keuze en publieke aanroep | Per bron | Gedeeld |
|---|---|---|---|
| Afschrijvingen (`ondernemingen/afschrijvingen/`) | `vergelijkbaar` kiest op de grondslag van de publicaties | `strategieen/ifrs.py`, `strategieen/us_gaap.py`, elk met `(opgave)` | `bewijs.py`: `Opgave`, `Open`, toets op de aankoop, bekende totalen |
| Boekwaarde (`normalisatie/boekwaarde/`) | `esef`, `sec`, `dossiers`, `esef_verzameling`, `begrens` | `strategieen/esef.py`, `strategieen/sec.py` | `opbouw.py`: aansluiten van de rekenstaat, aftrek, winst, grens en uitkomst |

- Tabellen en toegestane toelichtingen bij afschrijvingen horen alleen bij de IFRS-strategie. Het eenmalig lezen van tekstblokken blijft bij `vergelijkbaar`.
- De boekwaardestrategieën houden elk hun eigen invoer, omdat de bronnen verschillen. Gemeenschappelijk zijn het `Verslag` dat zij aan `opbouw` geven en de vorm van de uitkomst.
- `test_boekwaarde.py` verwijst naar de nieuwe plaatsen; invoer en verwachtingen zijn gelijk. De README-link is aangepast.

**Routes.** `vergelijkbaar` heeft één aanroeper: het ondernemingenmodel. Banken en verzekeraars roepen `esef`, `sec`, `dossiers` en `esef_verzameling` aan; `normalisatie/__init__.py` roept `begrens` aan. Al deze aanroepen zijn ongewijzigd.

**Bewijs, vergeleken met `35f5a8b`.**

- `scripts/vergelijk.sh` op `loop-65`: alles gelijk, 20 ondernemingen, 140 van 140 onderdelen, geen bronverzoeken.
- Alle 35 verschillende leveringen uit `loop-65` en het register samen: dezelfde hash voor normalisatie en analyse, inclusief Verdienkracht en Prijs, zonder fouten. Dit betreft 24 ondernemingen, 6 banken en 5 verzekeraars, onder IFRS en US GAAP. Bij de afschrijvingen zijn directe bedragen (US GAAP), bedragen met een tabelterm (IFRS) en elf redenen voor een open bedrag geraakt.
- Ontbrekend of tegenstrijdig eigen vermogen komt in deze leveringen niet voor. Bij de 11 banken en verzekeraars is dat in het geheugen nagebootst, net als tegenstrijdige ESEF-winst en ontbrekende SEC-bijlagen: vijf varianten, in beide versies dezelfde uitkomst en reden.
- Strategie vervangen, op 16 leveringen: elk van de vier vervangingen veranderde alleen uitkomsten van haar eigen onderwerp en bron. De andere strategie en de gedeelde code bleven onaangeroerd.
- `scripts/check.sh`: 285 tests geslaagd, waaronder die voor bronprecisie, en de typecontrole. `scripts/architectuur.sh`: geen schendingen; A2 toetst ook dat de strategieën elkaar niet importeren.

**Grenzen.** De vergelijking bewijst gelijk gedrag, niet dat elk bedrag juist is. Tegenstrijdige afschrijvingen komen in de leveringen niet als reden voor; daarvoor dekken alleen de bestaande proeven in `test_afschrijvingen.py` het gedrag.
