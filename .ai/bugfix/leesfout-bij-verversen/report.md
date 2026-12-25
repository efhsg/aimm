# Verversen verzwijgt een beschadigd bestand uit een eerdere levering

## Symptoom

Verversen hergebruikt verslagen uit eerdere leveringen als de bron ze ongewijzigd noemt. Is zo'n
bewaard bestand beschadigd of niet toegankelijk, dan meldt AIMM dat niet. Het bestand wordt
opnieuw opgevraagd. Levert de bron op dat moment niet, dan krijgt de belegger de verkeerde
oorzaak: "Wel gepubliceerd, maar niet op te halen bij het ESEF-register".

Dit wijkt af van de [Architectuur](../../../CLAUDE.md#architectuur): "Bij een leesfout of
onzekere koppeling stopt ze de opvraag en meldt ze de oorzaak."

**Reikwijdte.** Er is geen verkeerd bedrag aangetoond. De gekozen levering wordt vóór elke
opvraag volledig gecontroleerd. Het risico geldt dus alleen voor een bestand dat uitsluitend in
een andere levering staat, bijvoorbeeld na een onvolledige verversing zoals op
[24 december](../.archive/verversen-haalt-ongewijzigde-verslagen/report.md). Bij de negen
ondernemingen met een actuele levering is er nu geen zo'n bestand.

## Reproductie

Op `6e0e71c`, met de broncache alleen-lezen en de leesfout in het geheugen. De proef riep
`_bewaard` en `esef.levering` rechtstreeks aan voor Ahold Delhaize (AD.AS), dus zonder de
voorafgaande controle van de gekozen levering. De bron leverde geen verslagen.

| Rapportpakket over 2021 | Uit de cache | Uitkomst |
|---|---|---|
| Intact | 10 van 10 | Niets opgevraagd |
| Beschadigd | 9 van 10 | Opnieuw opgevraagd; alleen gemeld als onbereikbaar rapportpakket |
| Geen toegang | 9 van 10 | Gelijk aan beschadigd |

## Oorzaak

[`Broncache.lees`](../../../backend/aimm/opslag.py#L378) maakt van elke leesfout `None`.
[`_bewaard`](../../../backend/aimm/bronlevering.py#L107) leest dat als "ontbreekt". Daardoor valt
het onderscheid weg tussen een bestand dat zeker ontbreekt en een bestand dat niet te lezen is.
Opslag kent dat onderscheid al: `Bronfout.ontbreekt`.

Het gedrag was gevraagd. Het rapport
[verversen-haalt-ongewijzigde-verslagen](../.archive/verversen-haalt-ongewijzigde-verslagen/report.md)
noemt onder Gewenst gedrag 3 ook "een bewaard bestand dat niet te lezen is". Dat onderdeel is
strijdig met de architectuur. Dit rapport vervangt het. De rest van dat herstel blijft gelden.

## Gewenst gedrag

- **Bevestigd ontbreken:** het bestand wordt opgehaald, zoals nu.
- **Beschadigd of niet toegankelijk:** het verversen stopt en noemt bron, bestand en oorzaak. De
  getoonde cijfers blijven staan.
- **Nog een intact exemplaar**, in de gedeelde of lokale cache: dat geldt, zoals nu.
- Opslag beslist welke van de drie geldt. De applicatie geeft de fout door.
- Let op de tussentijdse berichten: [`lever`](../../../backend/aimm/bronlevering.py#L189) vangt
  daar elke `ValueError` op, en een `Bronfout` is er een. Een leesfout mag daar niet veranderen in
  "geen tussentijds bericht gevonden". Een fout van de SEC zelf houdt de jaarcijfers nog steeds
  niet tegen.

**Gevolg.** Een beschadigd oud bestand houdt verversen tegen tot het is hersteld. Bij een
beschadigd bestand gebeurt dat nu ook al als de bron dezelfde inhoud levert: Opslag weigert die
naast het beschadigde bestand te bewaren.

## Acceptatie

1. Doorloop `lever` voor Ahold Delhaize met een gekozen levering zonder het rapportpakket over
   2021 en een andere levering waarin het staat. Boots de fout na in het geheugen of in de eigen
   testomgeving.
   - Beschadigd en geen toegang: geen verzoek om een verslag. De melding noemt het pakket en de
     oorzaak. Cijfers en keuze blijven gelijk.
   - Bevestigd ontbreken: precies dat pakket wordt opgevraagd.
2. Herhaal de leesfout bij een bewaard tussentijds bericht van de SEC. Het verversen stopt met de
   oorzaak.
3. Zonder fout blijft het hergebruik gelijk: 10 van 10 bestanden bij Ahold Delhaize en 20 van 20
   bij Shell, zonder verzoek om een verslag.
4. Vervang in [`test_esef.py`](../../../backend/tests/test_esef.py#L185) de variant `onleesbaar`,
   die het oude gedrag vastlegt. De kleinste test onderscheidt ontbreken van beschadigd.
