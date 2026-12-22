# Prijs bij uitval van FIRDS en een onvolledige ESEF-verversing

## Symptoom

Op 22 december 2026 op de gedeployde versie van 07a (500be15) gaf
[Ahold Amsterdam](http://aimm-dev.localhost:8504/?prijs=31) twee meldingen
over HTTP 502 bij ESMA FIRDS. De slotkoers van 35,97 EUR was beschikbaar.
Zonder CFI-code bleven koers / winst en beurswaarde open. Bij Alles begon
de opgeslagen reeks op 13 mei 1998 met een onbevestigde begindatum.
De [bronproef van 07a](../../../features/.archive/07a-koersverloop/spec.md#bronproef)
bevestigt de huidige ISIN op XAMS pas vanaf 18 juli 2016.

Bij [Shell Amsterdam](http://aimm-dev.localhost:8504/?verdienkracht=32)
meldde Verdienkracht dat het noodzakelijke verslag voor 31 december 2025
ontbrak. Prijs herhaalde dezelfde verversingsfout. De actieve levering van
20 december om 03.20 uur bevat wel de jaarcijfers over 2025. De opgeslagen
prijsanalyse gaf 15,9 keer de winst en 255.983 miljoen EUR beurswaarde.

## Oorzaak

**Ahold.** De ESMA-gateway gaf zowel vanuit de API als vanaf de host HTTP
502, ook voor een kleine opvraag op ISIN en XAMS. In deze omgeving waren
voor AD.AS alleen koersen en splitsingen opgeslagen. In
[Ophalen](../../../../backend/aimm/ophalen/esef.py) begint de handelsopvraag
met dezelfde effectopvraag als de CFI-code. Eén storing verschijnt daardoor
tweemaal. Zonder bevestiging kan de koerslijn voorgangers meenemen.
De terugval met voorbehoud volgt 07a, maar dit voorbeeld toont het risico.

**Shell.** De nieuwe levering bevatte 16 van de eerdere 23 bestanden.
Het Nederlandse verslag over 2025 was aanwezig. De Britse JSON ontbrak,
evenals zes andere bestanden verspreid over 2021, 2024 en 2025.
[Ophalen](../../../../backend/aimm/ophalen/esef.py) slaat een mislukte
download over zonder de fout door te geven. [Normalisatie](../../../../backend/aimm/normalisatie/xbrl.py)
mist daardoor een afzonderlijk geregistreerde publicatie. Bij een herproef
was het Britse bestand onbereikbaar. De oorspronkelijke transportfout is onbekend.

In een geïsoleerde proef via Opslag gaven beide Shell-registers dezelfde
JSON-paden, pakketpaden en pakket-hashes. De nieuwe levering alleen gaf de
gemelde fout. Met de zeven eerdere bestanden in het geheugen gaf dezelfde
normalisatie weer 3,00 USD verwaterde winst per aandeel over 2025.
Een pakket-hash bewijst op zichzelf geen identieke afgeleide JSON.

Ontbreekt alleen het rapportpakket, dan kan Normalisatie de directe
JSON-feiten nog lezen. De [keuze van de gegevensbasis](../../../../backend/aimm/normalisatie/__init__.py)
kan daardoor ongemerkt op de nieuwere levering vallen, terwijl het bewijs
voor één aandelenklasse en daarmee Shells beurswaarde kan wegvallen.

## Gewenst gedrag

Laat per storing één begrijpelijke melding zien met de getroffen uitkomsten,
de datum van behouden gegevens en een mogelijkheid om opnieuw te proberen.
Laat zien dat bij Shell het vernieuwen mislukte en dat 2025 wel beschikbaar is.
Onderscheid een onbereikbare publicatie van een ontbrekend boekjaar.

Behoud bij FIRDS-uitval de bevestigde gegevens voor dezelfde notering.
Laat de laatste koers en de bruikbare grafiek staan. Volg voor de
koersverandering [07a](../../../features/.archive/07a-koersverloop/spec.md).
Is het begin onbevestigd en ontbreekt een aanwijzing voor een wisseling,
vermeld dan direct bij het percentage dat het de getoonde reeks betreft
en dat oudere koersen bij een voorganger kunnen horen.

Volg bij ESEF de [verversingsregels van 03b](../../../features/.archive/03b-europese-banken-esef/spec.md).
Een mislukte download blokkeert de verversing alleen als daardoor een
bestand ontbreekt dat nodig is voor de getoonde reeks of de onderbouwing
van een uitkomst. Dat geldt ook als de jaarcijfers zelf nog leesbaar zijn.
Meld dan wat ontbreekt. Houd de vorige geldige levering in haar geheel
actief met haar eigen herkomst en ophaaltijden en vermeld dat nieuwe
verslagen op een geslaagde verversing wachten. Is er geen vorige geldige
levering, toon dan de betrouwbare cijfers en laat alleen de uitkomsten
open waarvoor de onderbouwing ontbreekt.

## Acceptatie

De bouwer toont in de Loop met vastgelegde invoer beide storingen en
het herstel na een geslaagde verversing.

1. **Ahold Amsterdam.** Bij FIRDS-uitval zonder eerdere bevestiging blijft
   de slotkoers 35,97 EUR. Bij Alles begint de lijn op 13 mei 1998 en staat
   het voorbehoud direct bij het percentage. Zonder CFI-code blijven
   koers / winst en beurswaarde open. Met eerder bevestigde gegevens
   beginnen lijn en verandering ook tijdens de storing niet vóór 18 juli
   2016. Die grens geldt ook na herstel.
2. **Shell Amsterdam.** Herhaal de verversing met 16 van de 23 bestanden.
   Laat daarna alleen het Nederlandse rapportpakket over 2025 weg.
   Dat pakket bewijst volgens [07a](../../../features/.archive/07a-koersverloop/spec.md#bronproef)
   dat er één aandelenklasse uitstaat. In beide gevallen melden
   Verdienkracht en Prijs de mislukte verversing en blijft de levering
   van 20 december om 03.20 uur actief.
   Controleer bij Verdienkracht de verwaterde winst per aandeel over 2025
   van 3,00 USD met dezelfde herkomst en bij Prijs de beurswaarde van
   255.983 miljoen EUR. Ontbreekt alleen dat pakket bij de eerste opvraag,
   dan blijven de zelfstandig verifieerbare JSON-cijfers zichtbaar en
   blijft de beurswaarde open met de reden. De verversing slaagt wel als hetzelfde
   pakket via een andere indiening binnenkomt of als alleen een verslag
   buiten de reeks onbereikbaar is.

Erwin controleert in het scherm per storing één melding, de getroffen
uitkomsten, waar van toepassing de datum van de behouden gegevens en de
mogelijkheid om opnieuw te proberen. Na succesvol verversen verdwijnt
de melding, bij Shell op beide tabbladen.

## Reparatie

### Oorzaak

- **ESEF.** De levering bewaart het register, maar niemand vergeleek het met de ontvangen
  bestanden. Een ontbrekend feitenbestand liet de hele reeks vervallen onder de naam
  "verslag ontbreekt". Een ontbrekend rapportpakket bleef onopgemerkt, waardoor de
  nieuwere, slechter onderbouwde levering won.
- **FIRDS.** Elke bron had een eigen melding, ook als dezelfde dienst faalde. Een leeg of
  gedeeltelijk antwoord na de storing kon bovendien de bevestigde begindatum vervangen.

### Herstel

- **Ophalen** zoekt per pakket één feitenbestand en één rapportpakket, zo nodig via een
  andere indiening van hetzelfde pakket.
- **Normalisatie** leidt uit register en levering af welke nodige bestanden ontbreken
  (`onbereikbaar`). Verslagen van vóór de tien getoonde boekjaren tellen niet, en bij een
  verzekeraar telt het rapportpakket niet. De keuze van de gegevensbasis geeft voorrang aan
  de levering waaraan het minste ontbreekt. Zonder vorige levering blijven de leesbare
  cijfers staan. Het bewijs voor één aandelenklasse blijft open zolang een indiening van
  dat verslag ontbreekt. Is een nieuwer jaarverslag onbereikbaar, dan blijft ook de winst
  per aandeel open.
- **Prijsbronnen.** Een FIRDS-antwoord dat minder bevestigt dan het bewaarde bestand,
  vervangt dat bestand niet.
- **Scherm.** Per dienst één melding met de gevolgen, de datum van behouden gegevens en een
  knop. Verdienkracht en Prijs delen de melding over de jaarcijfers. Het voorbehoud over de
  begindatum staat direct bij het percentage.

`PUBLICATIEKEUZE` is 96. Opgeslagen reeksen worden bij het openen opnieuw genormaliseerd.

### Bewijs

Proef in de browser op de echte app van deze werkmap, op 22 december 2026. FIRDS, GLEIF,
de fundamentele EODHD-gegevens en het ESEF-register waren nagebootst. De ESEF-bestanden
kwamen uit de twee Shell-leveringen in de broncache, met 23 en 16 bestanden. Koersen,
wisselkoersen en splitsingen kwamen rechtstreeks van EODHD.

| Geval | Uitkomst |
|---|---|
| Ahold, HTTP 502 zonder bevestiging | Eén melding. 35,97 EUR, lijn vanaf 13 mei 1998 (+45,5%) met voorbehoud bij het percentage. Koers / winst en beurswaarde open |
| Ahold, HTTP 502 met bevestiging | Eén melding met de datum van de behouden gegevens. Lijn vanaf 18 juli 2016 (+68,5%) |
| Ahold, leeg antwoord en daarna herstel | De grens blijft 18 juli 2016. Na herstel is de melding weg |
| Shell, verversing met 16 van 23 bestanden | Melding op beide tabbladen. Levering van 20 december 03.20 uur actief, 3,00 USD, 15,9 en 255.983 miljoen EUR |
| Shell, verversing zonder het Nederlandse pakket over 2025 | Dezelfde uitkomsten, de melding noemt alleen dat pakket |
| Shell, volledige verversing via de knop op Prijs | Melding weg op beide tabbladen, nieuwe ophaaltijd |
| Shell, eerste opvraag zonder dat pakket | 3,00 USD en 15,9 zichtbaar, beurswaarde open met de reden |

- De automatische tests (157), typecontrole, architectuurcontrole en opslagcontrole (33 van 33) slagen.
- Nieuwe tests dekken het pakket via een andere indiening, een verslag buiten de reeks, de
  keuze van de gegevensbasis en een leeg FIRDS-antwoord. De eerste twee gebruiken een
  bedacht register, omdat geen opgeslagen levering die gevallen bevat.
- Alle 20 leveringen uit `loop-65` geven dezelfde jaarcijfers en analyse als `aa2dff5`,
  afgezien van het nieuwe veld en het versienummer.
- Na de browserproef is in de melding bij een gedeeltelijke eerste opvraag nog één zin
  aangepast. Die is alleen op types gecontroleerd.

### Grenzen

- Het Britse pakket over 2025 bevat dezelfde verklaring over één klasse als het Nederlandse.
  Zonder het Nederlandse pakket blijft de beurswaarde open omdat elke indiening van het
  verslag meetelt, niet omdat elk bewijs ontbreekt.
- Bij een eerste opvraag zonder dat pakket toont Verdienkracht de vrije kasstroom vóór
  leases en betaalde rente (25.872 in plaats van 16.507 miljoen USD over 2025). Die
  aanduiding volgt de bestaande regels.
- Blijft een nodig bestand blijvend onbereikbaar, dan wachten ook nieuwe verslagen.
- De levering bewaart niet waarom een download mislukte, alleen welk bestand ontbreekt.
- Beurswaarde van Ahold blijft ook met CFI-code open: één aandelenklasse is niet bewezen.
- SEC-bijlagen die niet binnenkomen, vallen buiten dit herstel.

### Vervolg: verouderde fout bij openen (R1-F1)

**Oorzaak.** De reden waarom een nieuwe levering niet was gekozen, stond als vaste tekst in
`opvragen.fout` en ging voor op de herberekende reeksen. Een oude fout bleef zo staan, ook
nadat een ander aandeel van dezelfde onderneming was ververst.

**Herstel.** `melding` in [app.py](../../../../backend/aimm/app.py) bepaalt bij elk openen wat er
nu mis is. Een vastgelegde fout geldt alleen zolang er na het begin van die opvraag geen
levering is opgehaald. Daarna volgt de reden uit de opgeslagen reeksen. `opvragen.fout`
bewaart alleen nog fouten van de opvraag zelf. Bestaande rijen vragen geen overgang.

**Tweede fout, gevonden bij de proef.** Waren alle ESEF-verslagen onbereikbaar, dan gaf het
eerdere herstel "Interne fout", door een overschaduwde naam in Normalisatie. De melding noemt
nu de verslagen. De vorige levering bleef in dat geval wel staan.

**Bewijs.**

- De startversie `aa2dff5` ververste Shell in een eigen testdatabase met de 16 bestanden en
  legde de gemelde tekst over 31 december 2025 vast. De nieuwe versie opende datzelfde aandeel
  in de browser. De oude tekst stond nog in de database, maar beide tabbladen noemden de
  onbereikbare bestanden en de cijfers tot en met 2025 van 20 december 03.20 uur.
- Na een verversing met alle bestanden gaf de route voor openen geen melding meer.
- `proef_overgang.sh onbruikbaar` toont de reden nu bij beide aandelen van de onderneming.
- De tests (161), typecontrole, architectuurcontrole en opslagcontrole (33 van 33) slagen.
  Nieuwe tests dekken de verouderde fout en het geval zonder enig bereikbaar verslag, voor
  elk van de drie modellen.

<!-- promptmanager-loop-run-trace run=710 -->
### Runspoor AIMM #115

Dit runspoor vat het opgeslagen bewijs van AIMM #115 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #115
- Keten: `Bugfix`
- Branch: `delivery/run-710-prijs-bij-bronuitval` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `528953f4812f`, spec `cbfa7829d45b`

#### Release

- Releasecommit: `218a42bb8c67`
- Mergecommit: `088742381041`
- Gedeployde commit: `088742381041`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `528953f4812f`, spec `cbfa7829d45b`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `528953f4812f`, spec `cbfa7829d45b`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `528953f4812f`, spec `cbfa7829d45b`
- Eerdere controlerondes: 1

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `cb7a4ef31b57`, spec `cbfa7829d45b`, bevindingen: 3
  - hoog: Bij het openen van de bestaande Shell-situatie blijft de eerder opgeslagen fout uit opvragen.fout voorgaan op de opnieuw genormaliseerde gegevens, waardoor beide tabbladen tot een volgende verversing ten onrechte kunnen blijven melden dat het noodzakelijke verslag over 2025 ontbreekt terwijl de jaa…
  - middel: De gezamenlijke oorzaak van de dubbele FIRDS-opvraag blijft bestaan doordat handel en eenheid onafhankelijk dezelfde ISIN-aanvraag uitvoeren, waardoor bij de gereproduceerde HTTP 502 elke poging twee identieke netwerkverzoeken doet en bij wisselende bereikbaarheid verschillende antwoorden voor deze…
  - middel: Een leeg FIRDS-antwoord zonder eerdere bevestiging wordt als geslaagde daglevering opgeslagen, waardoor de belegger geen storingsmelding of directe herkansing krijgt en een volgende prijsopvraag die dag ook na herstel geen nieuwe CFI-code of handelsgegevens probeert op te halen.
  - Tegelijk met de controles (item #12316): controles green in 63 s, review in 126 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `528953f4812f`, spec `cbfa7829d45b`, bevindingen: 2
  - middel: Een FIRDS-antwoord met een CFI-code voor een ander ISIN vervangt de bevestigde gegevens doordat de controle het verwachte ISIN weglaat, waarna de normalisatie de code alsnog afwijst en koers / winst en beurswaarde onnodig open blijven zonder storingsmelding of directe herkansing.
  - laag: Als bij de eerste opvraag geen enkel ESEF-verslag bereikbaar is, toont Verdienkracht dezelfde publicatiefout zowel in de ophaalmelding als bij de jaarcijfers, terwijl één melding met de getroffen uitkomsten volstaat.
  - Tegelijk met de controles (item #12323): controles green in 58 s, review in 68 s

#### Acceptatieproeven

- Versie `218a42bb8c67`: AFKEUREN

#### Eigenaarsbesluiten

- 2026-12-22 22:23:30: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
