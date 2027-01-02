# Waarom is Alles bevestigen beschikbaar bij een herimport?

## Symptoom

Bij [Portefeuille bijwerken](../../features/.archive/portefeuille-bijwerken/spec.md)
staat bij beide brokers dat er bij de aandelen niets verandert. Toch kan ik
‘Alles bevestigen’ zonder te zien wat ik bewaar. Bij de browserproef met zes
exports voor 2026 sluiten de eindstanden aan. De alleen-lezen controle op
`fa92da84` bevestigt dat alleen op bestaande ING-geldregels de boekingsdag
en omschrijving ontbreken. De gegevens van de belegger blijven buiten de lus.

Reproductie met `ing` uit `backend/tests/test_bronimport.py` op dezelfde versie.
Gebruik `ing([("06", 1)], {"0:2": {"isin": A}}, geld=["06"])`
voor een koop Alphabet en de afrekening van 90 EUR op 6 januari 2026.
Laat in de bewaarde geldregel de velden `type_en_naam` en `boekingsdag` weg
zoals bij oudere imports. Bied dezelfde exports aan met de eerdere boekingen
en regels. Het voorstel zegt ‘Geen open vragen.’ en telt nul nieuwe boekingen,
maar `wijzigt` is waar. Na verwerking geeft herhaling terecht onwaar.

## Oorzaak

[Analyse](../../../backend/aimm/analyse/bronimport.py) kent het verschil met
de opgeslagen regels. De beslissing om op te slaan omvat ook die regels,
terwijl [het scherm](../../../frontend/app/bijwerken.tsx) vooral de gevolgen
voor aandelen en open vragen toont. De reden achter de knop ontbreekt.
Een ongewijzigde stand zegt niet wat er met de bron of de boekingen gebeurt.

## Gewenst gedrag

Als bevestigen alleen bestaande bronregels aanvult, zie ik vóór de knop,
zonder uitklappen, bij welke broker en rekening dat gebeurt, hoeveel regels
worden aangevuld en welke informatie erbij komt. Ik begrijp dat mijn boekingen
en aantallen gelijk blijven. Analyse baseert de uitleg voor beide brokers op
de werkelijke wijzigingen, onafhankelijk van bestand, jaartal of vaste aantallen.
Bij een gemengd voorstel blijft duidelijk welke wijziging bij welke rekening
hoort. Geef geen geruststelling over ongewijzigde boekingen als die wel
veranderen. Laat de bestaande importbeslissingen en bevestiging intact.

## Acceptatie

1. Herhaal de proef met de oudere ING-geldregel naast ongewijzigde DEGIRO-exports.
   Bij ‘Alles bevestigen’ zie ik dat ING één bestaande regel aanvult met de
   boekingsdag en omschrijving. Geen nieuwe boeking. Na bevestiging in de
   testomgeving en herhaling zijn de uitleg en de opslagknop weg.
2. Combineer dezelfde aanvulling met een nieuw dividend bij DEGIRO. Ik zie
   beide gevolgen, ook al blijven de aantallen aandelen gelijk.
