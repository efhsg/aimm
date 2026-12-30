# "Uitkomsten ongewijzigd" terwijl een kaart andere bedragen toont

**Status:** klaar voor de bugfixlus · [roadmap](../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
gevonden op 30 december 2026 bij de architectuuraudit op `9b27ec2`

## Symptoom

Na **Opnieuw ophalen** zegt Verdienkracht "Bijgewerkt: … uitkomsten gewijzigd" met een lijst, of "Opnieuw opgehaald:
uitkomsten ongewijzigd". Die tweede zin kan onjuist zijn.

Nagespeeld met de schermcode van `9b27ec2` en de opgeslagen uitkomsten van twaalf aandelen, over 10 jaar. In een
kopie zijn de bedragen van één onderdeel van de analyse gewijzigd:

| Aandeel | Gewijzigd onderdeel | Kaart die anders is | Melding |
|---|---|---|---|
| TotalEnergies, Nike | Weerbaarheid | Weerbaarheid | "uitkomsten ongewijzigd" |
| Alle elf ondernemingen | Kasstroom per jaar | Winst en kas | "uitkomsten ongewijzigd" |
| Alle elf ondernemingen | Brug van winst naar kas | Brug van winst naar kas | "uitkomsten ongewijzigd" |
| Alle elf ondernemingen | Kerncijfers | Kerncijfers, Jaarcijfers en marge | "uitkomsten ongewijzigd" |

Ook de vangnetzin "De onderliggende gegevens zijn wel gewijzigd" ontbreekt in deze gevallen. In gewoon gebruik wijzigen bij de
onderste drie meestal ook de jaarcijfers, en dan staat die zin er wel. Weerbaarheid staat los van de
jaarcijfers in de uitkomst: wijzigen alleen de verplichtingen of de rente daar, dan leest de belegger niets.

Een echte verversing met dit gevolg is niet gezien.

## Oorzaak

Het scherm houdt een eigen lijst bij van wat als uitkomst telt
([index.tsx](../../../frontend/app/verdienkracht/index.tsx), `uitkomsten` en `vergelijk`). Wat niet op die lijst staat, telt niet als
wijziging. Elke kaart die er later bij kwam, moest daar apart worden ingevuld, en dat is niet steeds gebeurd. Het vangnet vergelijkt alleen
`jaren`, terwijl meer onderdelen van de analyse daarbuiten staan.

De zin "ongewijzigd" volgt dus uit een onvolledige lijst. Zij hoort te volgen uit de vergelijking van alles wat de belegger ziet.

## Gewenst gedrag

- **Zegt AIMM dat de uitkomsten ongewijzigd zijn, dan toont geen enkele kaart van Verdienkracht iets anders dan vóór het ophalen.**
  Dat geldt voor bedragen, statussen, redenen en voorbehouden, in de gekozen periode van 5 of 10 jaar.
- **Een nieuw onderdeel van de analyse telt vanzelf mee,** zonder dat iemand een lijst bijwerkt.
- **Is er iets gewijzigd wat niet in de lijst met verschillen staat, dan leest de belegger dat er meer is gewijzigd** en op welke
  kaart. De kop zegt dan niet "ongewijzigd". Een uitgebreidere lijst met verschillen is niet nodig.
- **Alleen een andere ophaaldatum of een ander versienummer is geen wijziging.** Is alleen de herkomst of een ander onderliggend gegeven gewijzigd en blijven
  de kaarten gelijk, dan blijft de melding zoals nu: ongewijzigd, met de zin over de onderliggende gegevens.
- De bestaande lijst met verschillen, met haar aantallen en volgorde, blijft gelijk.
- Buiten dit herstel: de melding over een nieuw jaarverslag en het tabblad Prijs.

## Acceptatie

Gebruik opgeslagen uitkomsten van echte aandelen en wijzig alleen een kopie. Vergelijk steeds de melding met de getoonde kaarten van vóór en na.

1. **Niets gewijzigd.** Dezelfde uitkomst met alleen een nieuwe ophaaldatum: "Opnieuw opgehaald: uitkomsten ongewijzigd", zonder
   verdere zin.
2. **Alleen Weerbaarheid.** Wijzig bij TotalEnergies alleen de totale verplichtingen van het laatste boekjaar in Weerbaarheid. De startversie zegt
   "uitkomsten ongewijzigd". De nieuwe versie zegt dat er iets is gewijzigd en noemt Weerbaarheid.
3. **Elk onderdeel.** Wijzig bij Shell om de beurt elk onderdeel van de analyse dat een kaart van Verdienkracht voedt. Verandert een
   kaart, dan staat er nooit "ongewijzigd". Neem ook een geval waarin alleen een reden of voorbehoud wijzigt en een waarin een bedrag openvalt.
4. **Andere opbouw.** Herhaal stap 1 en één wijziging voor Bank of America.
5. **Alleen buiten de periode.** Wijzig bij Shell een bedrag van een boekjaar dat alleen bij 10 jaar in beeld is. Bij 5 jaar staat er
   "ongewijzigd", bij 10 jaar niet.
6. **Bestaande lijst.** Wijzig de marge van één jaar. Aantal, volgorde en tekst van de lijst zijn gelijk aan de startversie.
7. De melding past op 375 px breed zonder horizontaal schuiven.
