# Stap 07e — Uitkering in de prijs: verslag

## Resultaat

**Prijs** toont bij reguliere ondernemingen de tegel Uitkeringsrendement en de kaart "Draagt de kas de uitkering?". De koersgrafiek noemt ook de
verandering met dividend, ook bij banken en verzekeraars. **Bekijk bedragen** geeft per bedrag de **Herkomst**.

| Beslissing | Plaats |
|---|---|
| Welk bedrag dividend of inkoop is, met grens, reden of bewezen nul | `backend/aimm/normalisatie/ondernemingen/uitkering.py` |
| Welke standaardbegrippen dat zijn en welke posten een uitkering uitsluiten | groep `ondernemingen.uitkering` in beide koppeltabellen |
| Dividend per aandeel op de aandelenbasis van de koerslijn | `_dividend` in `backend/aimm/normalisatie/prijs.py`; bron `div` in `backend/aimm/ophalen/eodhd.py` |
| Rendement, deel van de kas, verschil per jaar en over de periode, met grenzen | `backend/aimm/analyse/uitkering.py` |
| Beurswaarde op de rekendag, gedeeld met het kasrendement; verandering met dividend | `backend/aimm/analyse/prijs.py` |
| Tegel, kaart en bedragen | `frontend/app/uitkering.tsx`; de koersregel in `koersgrafiek.tsx` |

README, [ontwerp](../../../../docs/ontwerp/design.md) en roadmap zijn bijgewerkt.

## Bewijs

**Schermproef** in de testomgeving op 23 december 2026, met slotkoersen van 22 december 2026, op 1240 en 390 px breed, in miljoenen:

| Aandeel | Rendement | Dividend · inkoop | Van de kas | Koers zonder · met dividend |
|---|---:|---|---:|---|
| Shell · Amsterdam | ≈ 8,2% | 3,1% · 5,1% | ≈ 135% | +47,3% · +51,6% |
| Ahold Delhaize | open, reden uit 07 | 1.070 · 1.008 EUR | 87% | +3,7% · +7,2% |
| Sligro (2024) | open | hoogstens 13 EUR · open | open | −5,7% · −1,6% |
| Netflix | minstens 3,5% | open · 3,5% | minstens 96% | −32,2% · geen dividend |

- **Shell wijkt af van de ≈ 8,4% in de spec door de rekendag.** De spec rekent met 21 december. Inmiddels is ook de wisselkoers van 22 december bekend.
  Beurswaarde: 255.880 miljoen EUR × 1,07025 USD. De streeplijnen staan daardoor op ≈ 6,0% en ≈ 9,0%. De proef is niet op de koersen van 21 december herhaald.
- **Kaart Shell**: ≈ +8.581 · ≈ +12.645 · ≈ +131 · ≈ +5.193 · ≈ −5.844; ≈ 83% over 2021–2025, 102.911 van ≈ 123.617.
- **Kaart Ahold**: +133 in 2024 en +300 in 2025. De eerdere jaren, in de spec niet nagegaan, geven −416, −191 en +130. Over 2021–2025 is het 100%: 9.984 van 9.940.
- **Kaart Netflix**: 2022 is bewezen nul, 2025 is hoogstens +334, minstens 86% over 2022–2025. 2021 staat apart met kas hoogstens −132 en 600 inkoop.

**Bestaande uitkomsten gelijk.** Bij 32 ondernemingen zijn alle bestaande uitkomsten van Verdienkracht en Prijs gelijk aan die van de startversie `e8b6d22`,
op dezelfde bronbestanden. Alleen de versiekenmerken verschillen.

**Dividendreeks.** Bij 46 noteringen klopt het bedrag van EODHD met het oorspronkelijke bedrag en de splitsingen. Op de dag van een splitsing zelf
(4 dividenden) is de basis van het oorspronkelijke bedrag dubbelzinnig; AIMM aanvaardt dan beide lezingen.

**Controles.** Backendtests: 239 geslaagd, 4 overgeslagen: de databasetests, want de proef draaide zonder testdatabase. Typecontrole, architectuurcontrole en opslagcontrole (34 leveringen) zijn groen.
Nieuw is `backend/tests/test_uitkering.py`, voor twee fouten die anders stil blijven: een ontbrekende post die nul wordt en een grens die de verkeerde kant op wijst.

## Keuzes

- **`≈` bij het rendement.** De spec geeft Shell `≈ 8,4%`, maar zegt ook dat een geschatte kas alleen de vergelijking met de kas raakt. `≈` staat daarom
  bij het totaal als het aantal aandelen geen peildatum heeft, met die reden in de statusregel. Bij Netflix is de peildatum bekend en ontbreekt `≈`.
- **Amerikaans dividend is hoogstens.** `PaymentsOfDividends` kan ook dividend aan minderheidsaandeelhouders of preferente aandelen bevatten.
  Apple krijgt zo hoogstens 15.721 miljoen USD dividend en hoogstens 75% van de kas over 2026.
- **Dividend aan minderheidsaandeelhouders als eigen post.** Telt die in de financieringskasstroom los mee naast het totaal, zoals bij Iberdrola, dan bevat het totaal hem niet.
- **Gemelde nul.** Een overige post van nul kan geen uitkering bevatten; zo is Netflix 2022 bewezen nul.
- **Kas met alleen een bovengrens.** Het aandeel heet dan "minstens … als die positief is", want de grens bewijst geen positieve kas (Ford, Iberdrola).
- **Grenzen die elkaar tegenwerken.** Bij Alphabet 2025 hebben kas en dividend elk alleen een bovengrens. De verhouding is open; het verschil is hoogstens
  de kas min de inkoop die vaststaat.

## Resterende risico's

- Bij Airbus, Heineken, LVMH en Sligro blijft de inkoop open: zij kan volgens het verslag in een gecombineerde of andere financieringspost zitten.
- Het dividend per aandeel komt alleen van EODHD. De spec bevestigde één bedrag onafhankelijk.
- Een mislukte dividendopvraag is niet in de browser nagespeeld.
