# Herleidbare bronmeldingen en bescherming van de jaarverslagtermijn

## Symptoom

Bij weigering van toegang tot alle 23 bestanden van Shell-registerlevering
`7012c9d6e20c` noemt AIMM op 66bcd1c slechts drie bestanden. GLEIF, EODHD
en het ESEF-register verdwijnen achter ‘20 andere’. Keer de bestandsvolgorde
om en juist die drie verschijnen. De belegger kan zo niet bepalen welke
bronnen herstel vragen. Zie [loop 153](../.archive/bronmeldingen-bij-herstel/report.md).

De [opschoning in loop 158](../.archive/essentiele-proeven-en-nettowinst/report.md)
liet twee gaten in het bewijs. Een melding zonder levering of bestandskenmerk
en een onherkenbare bevestiging kunnen ongemerkt passeren. Bij gedateerde
jaarverslagen verwachten de overgebleven proeven uitsluitend april. Daardoor
kan een fout die altijd december als jaareinde neemt de waarschuwing drie
maanden vertragen zonder dat de test faalt.

## Oorzaak

De samenvatting kapt per herstelplek en oorzaak de bestandslijst af. De
meldingsproeven bewaken onvoldoende welk bestand bij welke plek hoort.
Een boekjaar buiten de kalenderjaarcyclus is ten onrechte als dubbel geschrapt.

## Gewenst gedrag

- Houd de melding leesbaar en elke getroffen bron met haar bestandskenmerk,
  oorzaak en levering terugvindbaar, ongeacht volgorde of aantal. Onderscheid
  een bevestiging met haar eigen verzoek van de hoofdlevering, ook als zij
  een bestand delen. Vermijd herhaling van dezelfde fout op dezelfde plek.
  Behoud wat de melding zegt over de actualiteit van de cijfers.
- Bewaak deze betekenis met de kleinste aanpassing aan bestaande proeven.
  Laat formulering en volgorde vrij. Herstel ook de essentiële boekjaarvariant.
  Laat financiële regels, bronopvraag en jaarverslagberekening ongemoeid.

## Acceptatie

1. Simuleer buiten de gedeelde cache de toegangsweigering voor bovengenoemde
   levering in beide volgordes. Toon dat dezelfde 23 bestanden met de juiste
   herstelgegevens terug te vinden zijn. Eén fout uit zowel lezen als controle
   telt per plek eenmaal. Controleer ook een gedeeld bestand bij een bevestiging.
2. Toon met tijdelijke tegenproeven dat de aangepaste bestaande meldingsproeven
   falen als de melding de bestandslijst weer na drie bestanden per herstelplek
   en oorzaak afkapt, een bestand aan de verkeerde herstelplek koppelt, bij
   beschadiging de levering of het bestandskenmerk weglaat of de bevestiging
   onherkenbaar maakt. Zinsbouw en volgorde blijven vrij.
3. Bij einde boekjaar 3 oktober 2026, opgehaald en beoordeeld op 22 december
   2026, blijft de stand actueel voor boekjaar 2027 met uiterlijk januari 2028.
   Behoud ook het geval over de jaargrens. Een tijdelijke berekening die
   elk boekjaar in december laat eindigen moet op de herstelde proef falen.
   Gebruik het al verzamelde bewijs van deze versie bij acceptatie.

## Reparatie

**Oorzaak.** `bronmeldingen` in [de applicatie](../../../backend/aimm/app.py) bouwde één doorlopende zin per
herstelplek en oorzaak en hield die kort door na drie bestanden af te kappen. Dat berustte op de aanname dat alleen
een bevestiging volledig hoeft te zijn.

**Herstel.**

- De applicatie noemt per herstelplek en oorzaak elk bestand op een eigen regel, onder een kop als
  `Levering 5: Geen toegang (Permission denied).` De grens van drie en haar telling zijn weg. Wat de melding zegt
  over de getoonde cijfers staat nu vóór de lijst, zodat een lange lijst dat niet verbergt.
- [Het scherm](../../../frontend/app/verslagmelding.tsx) toont die regels onder elkaar. Verdienkracht, Prijs en het
  cijferpakket gebruiken hetzelfde onderdeel.
- [De meldingsproef](../../../backend/tests/test_gegevensbasis.py) toetst per bestand bij welke plek het staat, met vier
  geweigerde bestanden bij de hoofdlevering, een gedeeld GLEIF-bestand en een beschadigd bestand.
- [De jaarverslagproef](../../../backend/tests/test_verwachting.py) heeft het boekjaar tot 3 oktober 2026 terug.
  Het geval over de jaargrens bleef. De berekening is niet gewijzigd.

**Bewijs.** De gedeelde cache bleef alleen-lezen. De toegang werd geweigerd met echt gesloten bestanden in een eigen map.

| Proef | Uitkomst |
|---|---|
| Shell `7012c9d6e20c`, beide volgordes, fout uit lezen en controle samen | Dezelfde 23 bronnen met kenmerk, elk eenmaal onder de levering met de oorzaak |
| Dezelfde levering met nagebootste bevestiging (verzoek van ABN.AS) die het GLEIF-bestand deelt | 23 bij de levering, 2 bij de bevestiging met haar verzoek; GLEIF op beide plekken |
| Alle 37 leveringen uit `loop-65` en het register, elk bestand afwezig, beide volgordes | Geen bron kwijt; de grootste heeft 66 bestanden |
| Browser, klaargezette Shell-levering uit `loop-65` met 23 bronnen geweigerd | 23 regels op Verdienkracht en in het cijferpakket; geen zijwaarts schuiven bij 1280 en 390 pixels |
| Dezelfde levering na een nagebootste mislukte opvraag | Opvraagfout met tijdstip, daarna de huidige stand met alle bronnen |

Tijdelijke tegenproeven op de aangepaste proeven:

| Verandering | Uitkomst |
|---|---|
| Afkappen na drie bestanden | Faalt |
| Alles, één hoofdbestand of één bevestigingsbestand bij de verkeerde plek | Faalt, alle drie |
| Beschadigd bestand zonder levering, of zonder kenmerk | Faalt, beide |
| Bevestiging zonder dat woord, of als gewone levering | Faalt, beide |
| Fout uit lezen en controle dubbel geteld | Faalt |
| Oude zin zonder grens, een zin per bestand, andere volgorde, plek achter de bestanden | Slaagt, alle vier |
| Elk boekjaar eindigt in december | Faalt alleen op het teruggezette geval |

De 283 backendproeven met database, de typecontrole, `architectuur.sh` en `opslagcontrole.sh` (35 van 35) slagen.

**Routes.** Openen met en zonder mislukte opvraag en de startmelding in het log gebruiken dezelfde functie. De startmelding
en het tabblad Prijs zijn niet apart bekeken.

**Grenzen.**

- Openen controleert aanwezigheid en toegang, niet de inhoud. Van meer beschadigde bestanden noemt de melding dus
  alleen het eerste dat bij het lezen opvalt. Alles lezen bij elk openen is hier niet toegevoegd.
- Stopt het opruimen op een onvolledige levering, dan noemt het beheerlog alleen het eerste bestand. Dat is geen melding aan de belegger.
- Op een telefoon is een lijst van 23 bestanden lang, door de volledige bestandsnamen uit het register.

### Aanvulling: bestand bij de verkeerde levering

**Oorzaak.** De meldingsproef onthield alleen of een bestand bij de bevestiging stond. Een kop zonder levering 2 sloeg
zij over, zodat een bestand onder ‘Levering 1’ nog bij levering 2 telde. Ook een kop zonder levering kon zo meeliften
op de vorige, en het verzoek van de bevestiging werd alleen ergens in de tekst gezocht.

**Herstel.** [De proef](../../../backend/tests/test_gegevensbasis.py) leest nu per bestand het genoemde leveringsnummer en,
bij een bevestiging, dat woord met haar ISIN en code. De losse controle op het verzoek is daarmee vervallen.
Een beschadigd bestand staat ook eenmaal alleen in de melding, zodat geen andere kop een ontbrekende levering verhult.
De melding zelf was juist en is niet gewijzigd. Er kwam geen testfunctie bij.

**Bewijs.** Tijdelijke fouten in de melding, met de vorige en de aangepaste proef:

| Verandering | Vorige proef | Aangepaste proef |
|---|---|---|
| `verslag-e` onder levering 1 | Slaagt | Faalt |
| Beschadigd `rapport.zip` onder levering 1, na de andere hoofdbestanden | Slaagt | Faalt |
| Beschadigd `rapport.zip` zonder levering, na de andere hoofdbestanden | Slaagt | Faalt |
| EODHD onder een bevestiging met een ander verzoek | Slaagt | Faalt |
| EODHD van de bevestiging onder levering 1, of onder een bevestiging van levering 1 | Faalt | Faalt |

De eerdere foute varianten van de melding falen ook op de aangepaste proef. De vier andere juiste formuleringen en
volgordes slagen, net als het rapport na de andere hoofdbestanden met de juiste levering. Alle 283 backendproeven met
database slagen.

**Grens.** De proef herkent een plek aan het woord ‘levering’ met een nummer. Een kop zonder nummer leest zij als
vervolg van de vorige plek, zodat een zin als ‘Dat geldt daar ook voor’ mag blijven.
