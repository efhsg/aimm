# Eén eigenaar voor de nettowinstproef en alleen essentiële regressietests

## Symptoom

Bij de controle van de [kasstroomstrategieën](../.archive/kasstroomstrategieen/report.md)
is één regel verdeeld gebleven. Daarnaast leggen automatische tests details vast
die geen afzonderlijk risico voor de belegger afdekken. Op f16ddd6:

- [De US-GAAP-strategie](../../../backend/aimm/normalisatie/ondernemingen/kas/strategieen/us_gaap.py)
  controleert de aansluiting van nettowinst ook als rechtstreeks gemelde
  groepswinst voorgaat. De review telde bij GPC.US 36 van 69 controles
  met direct beschikbare groepswinst. De gedeelde
  [kasstroomverwerking](../../../backend/aimm/normalisatie/ondernemingen/kasstroom.py)
  kent zelf het nulvereiste voor minderheidsbelang, tegenbewijs en de uitleg.
- [test_gegevensbasis.py](../../../backend/tests/test_gegevensbasis.py) legt
  zinsbouw, leestekens en volgorde in meldingen vast. Een andere juiste
  formulering kan de bouw blokkeren. Bij
  [test_prijs.py](../../../backend/tests/test_prijs.py) leveren vier varianten
  van de noteringsgeschiedenis maal drie winstvergelijkingen twaalf proeven
  op. Onderzoek welke combinaties werkelijk apart bewijs leveren.

## Gewenst gedrag

1. De hele specifieke beslissing over vervanging door nettowinst hoort bij
   de US-GAAP-strategie. Pas haar alleen toe als de vervanger aan de orde is.
   Deel de gewone opgaveselectie waar ze dezelfde betekenis heeft. Behoud
   voorrang van rechtstreeks bewijs, het effect van latere deelopgaven,
   beide aansluitingen, de eis aan minderheidsbelang en alle bestaande
   bedragen, grenzen, redenen en herkomst. Geen nieuwe financiële regels.
2. Pas [Automatische tests](../../../CLAUDE.md#automatische-tests) gericht toe
   op de bestaande suite. Bekijk de suite per risico en verwijder overbodige
   proeven, dubbele varianten en eisen aan toevallige formuleringen waar dat
   aantoonbaar kan. De voorbeelden zijn vertrekpunten. Een essentiële test
   onderscheidt een wezenlijk verkeerde uitkomst van een goede, bijvoorbeeld
   dubbeltelling na een splitsing, het kwijtraken van broncontext of een
   onterecht aanvaarde nettowinst. Behoud die bescherming, ook voor toegang,
   opslag en gegevensverlies. Een gelijk eindbedrag alleen bewijst geen
   overlap. Laat twijfelgevallen staan. Geen streefgetal, nieuwe testlaag,
   wijzigingen aan de testrunner of aan beschermde controles.

## Acceptatie

- Laat op de opgeslagen GPC.US-invoer zien dat de overbodige nettowinstcontrole
  vervalt waar direct bewijs voorgaat. Toon behoud van de uitkomsten met
  de bestaande vergelijking en de gerichte nettowinstproef in
  [test_verdienkracht.py](../../../backend/tests/test_verdienkracht.py).
- Benoem kort welke tests of varianten verdwijnen, welk risico het behouden
  bewijs afdekt en wat bewust blijft. Laat bij de opgeschoonde meldingsproef
  zien dat verlies van de bevestiging of van een van twee publicaties nog
  wordt opgemerkt. Een wijziging van uitsluitend zinsbouw mag geen fout geven.
  Gebruik een tijdelijke tegenproef waar nuttig. Geen permanent extra script.
- Rapporteer aantallen vóór en na en de al beschikbare controle-uitkomsten
  van de aangeboden versie. Een aparte herhaling bij acceptatie is alleen
  zinvol voor een concreet onbeantwoord risico.
