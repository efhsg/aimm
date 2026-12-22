# Bouwverslag 09m · Nieuw jaarverslag

## Uitkomst

Bij elk aandeel met jaarcijfers staat op **Verdienkracht** of ze actueel zijn, of er waarschijnlijk een nieuw
jaarverslag is, of welk boekjaar ontbreekt. Bedragen, ophaaldata en leveringen blijven gelijk.

## Hoe het werkt

- **Regel.** Alleen `backend/aimm/analyse/verwachting.py` beslist. De afsluitmaand komt uit dezelfde functie als in de
  kop van het aandeel. De regel geldt gelijk voor elk model en voor ESEF en SEC.
- **Vandaag.** De applicatie bepaalt de stand bij elk openen en voegt haar toe aan het antwoord. Ze wordt niet
  opgeslagen.
- **Eén tijdzone.** De datumregel en elke getoonde ophaaldatum gebruiken Nederlandse tijd, ook in een browser in een
  andere tijdzone. Zo verklaart de getoonde datum altijd de stand.
- **Na een mislukte opvraag** opent het scherm de opgeslagen cijfers opnieuw. Zo klopt de stand ook als de pagina
  sinds een eerdere dag openstond.
- **Niet in de vergelijking.** Staat daar een verslag over het genoemde boekjaar, dan verwijst elke stand met een link
  naar die reden.

## Bewijs

Schermproef in de testomgeving met leveringen uit de broncache. Voor 1 mei 2027 draaide dezelfde API met een andere
datum en zonder toegang tot externe adressen.

| Proef | Uitkomst |
|---|---|
| ASML, 22 december 2026 | Jaarverslag over 2026 verwacht uiterlijk eind april 2027 |
| Disney, 22 december 2026 | 2027, eind januari 2028 |
| Sligro, 22 december 2026 | 2025 ontbreekt; de op 22 december 2026 opgehaalde cijfers lopen tot en met 2024 |
| ING (bank), 22 december 2026 | Actueel, 2026, eind april 2027 |
| ASML, op 1 mei 2027 ververst; bron onbereikbaar | Tijdens ophalen geen stand. Daarna de foutmelding met Waarschijnlijk nieuw voor 2026, ook na heropenen |
| Sligro, 1 mei 2027 | Waarschijnlijk nieuw voor 2026 |
| Sligro met een nagebootst uitgesloten verslag over 2025 | De link opent de reden onder **Niet in de vergelijking** |
| Londense browser, ASML met nagebootste ophaaltijd 30 april 2027 23.30 uur Londense tijd, op 2 mei 2027 | Opgehaald op 1 mei 2027 om 00:30; 2026 ontbreekt in de op 1 mei 2027 opgehaalde cijfers. Dezelfde datum tijdens ophalen en na een mislukte verversing |
| Londense browser, 22 december 2026 | ASML, Disney en Sligro tonen dezelfde stand als hierboven |
| Tabellen met leveringen, bestanden, keuze en uitkomsten, voor en na de proef | Gelijk |
| Alle 25 ondernemingen in register en `loop-65` | 24 met een stand; Tryg heeft geen jaarcijfers en krijgt niets |
| `check.sh`, `architectuur.sh`, `opslagcontrole.sh` | 81 tests geslaagd, geen schendingen, 27 van 27 groen |

Er is één test bij, `test_verwachting.py`, alleen voor de datumregel.

## Grenzen

- In de broncache noemt nu geen enkele stand een boekjaar met een uitgesloten verslag. Die verwijzing is daarom
  alleen met een nagebootst geval getoond.
- Het scherm noemt bij de ophaaltijd niet dat het Nederlandse tijd is.
- Blijft een pagina zonder handeling openstaan, dan verandert de stand pas bij opnieuw openen of ophalen.
