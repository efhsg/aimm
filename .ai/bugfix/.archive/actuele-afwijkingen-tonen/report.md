# Actuele afwijkingen direct tonen bij Portefeuille bijwerken

## Symptoom

Bij [AIMM #383, R2-F1](../../../features/.archive/portefeuille-bijwerken/report.md)
verdween een nieuwe afwijking achter de eerdere waarschuwingen. Gereproduceerd op
`512627ba` in een aparte database met fictieve DEGIRO-gegevens. Importeer op
5 januari 2026 tien aandelen Barrick tegen 31 USD. Wijzig daarna onder Transacties
de koopprijs naar 310 USD. Bij **Portefeuille bijwerken** met dezelfde bestanden
blijven er tien stukken, nul nieuwe boekingen en één waarschuwing. Het aandeel is
ingeklapt. Ook als een nieuw dividend het aandeel zichtbaar maakt, moet ik de
waarschuwing zelf openklappen. Na herstel naar 31 USD verdwijnt zij terecht.

## Oorzaak

[Analyse](../../../../backend/aimm/analyse/bronimport.py) vergelijkt de bestaande
boeking met de bron in `_al_verwerkt` en ziet het verschil. Voor de zichtbaarheid
kijkt `_Regel.nieuws` alleen of de import de bronregel of koppeling verandert.
Een bekende bronregel met dezelfde koppeling bewijst niet dat de waarschuwing
al bestond. Daardoor krijgt [het scherm](../../../../frontend/app/csvimport.tsx)
de waarschuwing als eerdere waarschuwing en kan ook het hele aandeel dicht blijven.

## Gewenst gedrag

Bij **Portefeuille bijwerken** ziet de belegger in het voorstel direct het
aandeel en de waarschuwing voor elke actuele afwijking die AIMM bij de controle
van eerdere boekingen vaststelt. Dit geldt ook zonder nieuwe boeking of verandering
van de stand en wanneer een andere wijziging het aandeel al zichtbaar maakt.
Analyse beslist dit voor beide brokers op grond van het verschil zelf, onafhankelijk
van bedrijf, boekingssoort en veld. Een bestaand verschil mag zichtbaar blijven
zolang het bestaat. Na herstel vervalt de waarschuwing. Behoud het compacte
overzicht voor ongewijzigde aandelen zonder actuele afwijking en de bestaande
boekingen en importkeuzes. Het tonen van een waarschuwing boekt niets.

## Acceptatie

1. Herhaal de proef met 31 → 310 USD. Zowel met alleen de eerdere bestanden als
   met daarnaast een nieuw dividend zie ik de waarschuwing zonder iets uit te
   klappen. De koop blijft op 310 USD. Herstel de prijs naar 31 USD. Met alleen
   de eerdere bestanden verdwijnt de waarschuwing en blijft het aandeel ingeklapt.
2. Verwijder bij ING een eerder geïmporteerde dividendboeking en bied de eerdere
   exports opnieuw aan. Ik zie direct dat de boeking ontbreekt. De herimport
   brengt het dividend niet vanzelf terug.

## Reparatie

**Foute aanname:** is de bronregel bekend, dan is haar waarschuwing dat ook. `_Regel.nieuws` in
[bronimport.py](../../../../backend/aimm/analyse/bronimport.py) keek alleen naar wat de import met de regel doet.

**Herstel:** ook een waarschuwing die deze controle zelf bij de regel vaststelt, telt als iets om nu te zien.
Dat ene antwoord bepaalt al of het aandeel openstaat en of de waarschuwing buiten de inklapper staat. Het geldt dus
voor DEGIRO en ING, met en zonder andere wijziging, en voor elk verschil in datum, aantal, bedrag of valuta en elke
verwijderde boeking, ook bij de kosten van een transactie. Het scherm volgt dit zonder nieuwe logica.
`_al_verwerkt` noemt een verschil nu ook als de belegger in hetzelfde voorstel een verwijderde post opnieuw opneemt.
Eerst verdween de waarschuwing over de prijs door die keuze.

Dit vervangt de keuze uit [het eerdere verslag](../../../features/.archive/portefeuille-bijwerken/report.md) om een
eigen wijziging bij een volgende import "eerder" te noemen. Een bewust gewijzigde of verwijderde boeking houdt het
aandeel daardoor bij elke herimport open, zolang het verschil bestaat.

### Bewijs

Browserproef op 390 px via de echte schermen, API en database van de eigen testomgeving, met fictieve exports.
De wijzigingen aan boekingen gingen via de API van Transacties, niet via het formulier.

| Geval | Uitkomst |
|---|---|
| DEGIRO, 10 Barrick tegen 31 USD, herimport | Aandeel ingeklapt, geen waarschuwing |
| Koop naar 310 USD, zelfde bestanden | Aandeel en waarschuwing direct zichtbaar, niets nieuws, koop blijft 310 |
| Idem met een nieuw dividend | Dividend en waarschuwing direct zichtbaar, koop blijft 310 |
| Terug naar 31 USD | Waarschuwing weg, aandeel ingeklapt |
| ING, herimport zonder verschil | Aandeel ingeklapt |
| ING, dividend verwijderd | Direct zichtbaar dat de boeking is verwijderd; zij komt niet terug |

Een losse proef op Analyse gaf hetzelfde bij een gewijzigde datum, valuta en aantal, en bij een gewijzigde prijs met
verwijderde kosten. De bestaande test over een gelijke stand legde de foute aanname vast. Hij eist nu dat de
afwijking zichtbaar blijft en na herstel vervalt. `test_bronimport.py`, `test_bijwerken.py`, `test_bezit.py` en
`test_isinwissel.py` slagen, net als de architectuurcontrole. De volledige testreeks is niet gedraaid.

### Open

- De melding dat kosten in de bron niet te lezen waren, blijft bij een herimport ingeklapt. Zij is geen verschil met
  een boeking.
- Wat AIMM als verschil herkent, is niet uitgebreid. Een boeking die alleen naar een andere rekening is verplaatst,
  geeft geen waarschuwing. Hetzelfde geldt voor eigen invoer die elke gekoppelde bronregel apart nog dekt, maar
  samen niet meer. Dit volgt uit de code en is niet nagespeeld.
- Alleen aangeboden bronregels worden vergeleken. Een export zonder de gewijzigde boeking toont haar afwijking niet.

<!-- promptmanager-loop-run-trace run=979 -->
### Runspoor AIMM #384

Dit runspoor vat het opgeslagen bewijs van AIMM #384 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #384
- Keten: `Bugfix`
- Branch: `delivery/run-979-actuele-afwijkingen-tonen` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `39e52df415a0`, spec `23178ab49a60`

#### Release

- Automatisch geaccepteerd op 2027-01-02 14:07:28 na een positieve acceptatieproef (item #17149).
- Releasecommit: `c5122db165a7`
- Mergecommit: `113a6aacb07e`
- Gedeployde commit: `113a6aacb07e`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `39e52df415a0`, spec `23178ab49a60`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `39e52df415a0`, spec `23178ab49a60`
- Opdracht `sh scripts/opslagcontrole.sh --bij-wijziging`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `39e52df415a0`, spec `23178ab49a60`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `39e52df415a0`, spec `23178ab49a60`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #17144): controles green in 218 s, review in 37 s

#### Acceptatieproeven

- Versie `c5122db165a7`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
