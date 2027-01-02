# Bronbedragen voluit tonen in de transactiedetails

## Symptoom

[AIMM #390 R1-F1](../.archive/kostenverschil-precies-weergeven/report.md)
opnieuw beproefd op `d56304af`. Met `regel` en `importeer` uit
`backend/tests/test_bronimport.py` geeft een fictieve DEGIRO-koop van 5
aandelen Shell op 6 januari 2026 tegen 31 EUR met kostenveld
`-0,00000001` de kosten door als `1E-8`. De schermfunctie `geldTekst` geeft
daarvoor ‘1E8,00 EUR’. De waarschuwing bij het aandeel toont het bedrag wel goed.

## Oorzaak

[Rapportage](../../../frontend/app/bezit.tsx) behandelt een bedrag al vóór
de opmaak als een getal met vaste komma. [naarVeld](../../../frontend/app/waardering/model.ts)
ziet het minteken in de exponent aan voor een voorteken. Ook een decimaal
bedrag met exponent komt daardoor verkeerd in de details.

## Gewenst gedrag

In de transactiedetails van DEGIRO en ING lees ik elk geldbedrag in de
gewone Nederlandse geldnotatie met de juiste waarde, het juiste teken,
minstens twee decimalen en de oorspronkelijke valuta. Behoud alle
betekenisvolle decimalen, ook als het bedrag in exponentnotatie binnenkomt.
Dit geldt ook bij eerder ingelezen gegevens. Laat brongegevens, koppelingen
en importbeslissingen ongemoeid.

## Acceptatie

1. Bij de Shell-koop zie ik in de details 0,00000001 EUR kosten, ook bij
   herimport. Het bedrag sluit aan op de kostenmelding.
2. Controleer dezelfde weergave met `-1.23E-8`, `1E+3` en `1234.5` in EUR.
   Ik lees respectievelijk −0,0000000123 EUR, 1.000,00 EUR en 1.234,50 EUR.

## Reparatie

**Foute aanname:** een bedrag komt altijd als getal met vaste komma op het scherm aan. De lezers van DEGIRO en ING bewaren een
bedrag als tekst van Python, en die schrijft 0,00000001 als `1E-8`.

**Herstel in Rapportage:**

- [naarVeld](../../../frontend/app/waardering/model.ts) schrijft een exponent eerst uit en zet dan pas komma, punten en teken.
- `geldTekst` in [bezit.tsx](../../../frontend/app/bezit.tsx) en `getal` in [csvimport.tsx](../../../frontend/app/csvimport.tsx)
  knipten zelf in de ruwe tekst. Zij werken nu op de uitkomst van `naarVeld`, zodat één plek de schrijfwijze leest.

**Bereik:** alle bedragen die via `geldTekst` lopen, voor beide brokers: kosten, koers, geldbedragen uit de export, afrekening,
de vergelijking met een eigen boeking, de regellijst en de transacties bij het aandeel. Aantallen uit de bron volgen dezelfde
regel. Eerder ingelezen regels worden bij het tonen goed gelezen; er is niets omgezet. Backend, bewaarde bronregels,
koppelingen en importbeslissingen zijn niet gewijzigd.

### Bewijs

Invoer: de Shell-koop uit het symptoom via `importeer` en `regel`, daarna dezelfde export opnieuw met de bewaarde bronregel.
Voor ING een koop met 0,00000001 EUR kosten via `lees_overzicht` en `importvoorstel`. Alle drie geven de kosten als `1E-8`
door. De schermfuncties zijn uit de broncode geladen en in Node uitgevoerd.

| Invoer in EUR | `geldTekst` |
|---|---|
| `1E-8` | 0,00000001 EUR (vóór herstel 1E8,00 EUR) |
| `-1.23E-8` | −0,0000000123 EUR |
| `1E+3` | 1.000,00 EUR |
| `1234.5` | 1.234,50 EUR |
| `1.20E-10` | 0,00000000012 EUR |
| `0E-8` | 0,00 EUR |

Bij geboekte kosten van 0,50 EUR noemt de kostenmelding als bronbedrag ook 0,00000001 EUR. Voor 200.000 willekeurige getallen
zonder exponent geven `naarVeld`, `geldTekst` en `getal` hetzelfde als vóór het herstel. De typecontrole van de frontend meldt
geen fouten. De backendtests en een browserproef zijn in deze stap niet gedraaid. Er is geen blijvende test toegevoegd: de
frontend heeft geen testreeks.
