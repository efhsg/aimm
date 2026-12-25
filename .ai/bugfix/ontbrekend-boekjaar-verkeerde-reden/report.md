# Ontbrekend boekjaar krijgt bij rendement en omloop een verkeerde reden

## Symptoom

Sligro (SLIGR.AS), Verdienkracht over tien jaar. AIMM heeft geen jaarverslag met cijfers over
2020. Dezelfde kaart en het cijferpakket geven voor dat jaar drie verschillende redenen:

| Maat, 2020 | Reden in het cijferpakket |
|---|---|
| Operationele marge | Geen jaarverslag met cijfers over 2020. |
| Rendement op aangewend kapitaal | Bedrijfsresultaat niet vast te stellen |
| Netto-omzet per 100 aangewend kapitaal | Netto-omzet niet vast te stellen |

De belegger en de specialist in de dialoog kunnen hieruit opmaken dat er een jaarverslag is
waarin omzet of resultaat onduidelijk staat. In werkelijkheid ontbreekt het hele jaar. De
bedragen zijn juist en er staat nergens een nul.

Vastgesteld op `6e0e71c` in de opgeslagen uitkomst en in het cijferpakket dat AIMM daaruit
maakt. Het scherm zelf is niet geopend. Van de negen ondernemingen met een actuele uitkomst
heeft alleen Sligro zo'n jaar.

## Oorzaak

[`analyseer`](../../../backend/aimm/analyse/__init__.py#L50) vult een ontbrekend jaar aan met
de reden "Boekjaar ontbreekt". [`_bereken`](../../../backend/aimm/analyse/rendement.py#L74)
gebruikt die reden alleen voor de marge. Voor rendement en omloop maakt zij uit het ontbrekende
bedrag zelf een verwijzing naar open invoer.

Die verwijzing is bedoeld voor een jaar mét jaarverslag.
[`open_invoer`](../../../backend/aimm/analyse/ontbrekend.py#L45) zegt dat ook: "een ontbrekend
boekjaar heeft een eigen reden".

## Gewenst gedrag

- Ontbreekt het hele boekjaar, dan noemen marge, rendement en omloop alle drie die oorzaak. Is
  een verslag uitgesloten, dan blijft de uitgebreidere reden daarvan behouden.
- Heeft een jaar wel een jaarverslag maar geen eenduidige omzet of resultaat, dan blijft de
  huidige verwijzing staan.
- Analyse beslist. Rapportage en Duiding tonen de uitkomst zonder eigen regel.
- Controleer dezelfde route voor banken en verzekeraars, die `_bereken` delen.

Opgeslagen uitkomsten worden opnieuw berekend zonder nieuwe bronvraag.

## Acceptatie

1. Open Sligro over tien jaar en kopieer het cijferpakket. Bij 2020 noemen marge, rendement en
   omloop het ontbrekende jaarverslag. Bij 2019 en 2023 blijft de reden over de niet bevestigde
   beginbalans staan.
2. `sh scripts/vergelijk.sh <startcommit>`: de jaarcijfers zijn gelijk. In de analyse verschillen
   alleen de analyseversie en redenen van jaren zonder jaarverslag.

Een nieuwe automatische test is niet nodig: de uitkomst is zichtbaar en wijzigt geen bedrag.
