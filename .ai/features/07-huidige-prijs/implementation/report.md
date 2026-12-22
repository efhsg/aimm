# Verslag — huidige prijs

## Resultaat

Het tabblad **Prijs** toont koers / winst, winst per aandeel en beurswaarde, met daaronder **Bekijk bedragen**: de
berekening in volgorde en per bedrag de herkomst. Koers / winst en beurswaarde gaan los van elkaar open. Wat
vaststaat, blijft zichtbaar.

| Beslissing | Waar |
|---|---|
| Winst per aandeel, aantal aandelen en bewijs van één soort | `normalisatie/ondernemingen/per_aandeel.py`, begrippen in de koppeltabellen |
| Koers, wisselkoers, splitsingen en verhandelde eenheid | `normalisatie/prijs.py` |
| Wanneer een uitkomst telt, marge van 5% voor het aantal bij EODHD | `analyse/prijs.py` |
| Wat wordt opgehaald en wanneer | `open_prijs` in `app.py`; bewaard door `Prijzen` in `opslag.py` |
| Scherm en gedeelde waarschuwing over het jaarverslag | `prijs.tsx`, `verslagmelding.tsx` |

De nieuwe versie van de normalisatie (86) laat AIMM opgeslagen leveringen opnieuw verwerken, zonder jaarstukken op te halen.

## Bewijs

**Vaste slotkoersen van 21 december 2026**, met de echte leveringen uit de broncache:

| Aandeel | Koers / winst | Beurswaarde, miljoen |
|---|---:|---|
| Ahold Delhaize | 14,3 | 31.167 EUR |
| Shell · Amsterdam | 15,9, ook met de Londense levering | open: één soort niet bewezen |
| Shell · Londen | 15,8 | open: één soort niet bewezen |
| Shell · New York, Londense jaarstukken | open: certificaat | open: certificaat |
| Sligro | 16,9 | open: één soort niet bewezen |
| Netflix | 24,9 (2024: 1,98) | 258.986 USD |
| TotalEnergies | 14,4 | 169.961 EUR |
| Apple | 38,1 | open: preferente aandelen niet gemeld |
| Nike en Alphabet | 15,4 en 26,8 | open: meer soorten |
| Genuine Parts | 248,6 (2024: 6,47) | 16.109 USD |

**Welke bron bewijst dat er één soort uitstaat?** Dezelfde regels gelden voor elke onderneming.

- Ahold Delhaize: ja. Het tekstblok over het aandelenkapitaal zegt het in een volledige zin, die onder **Herkomst** staat.
- Netflix: ja. Het SEC-voorblad geeft één totaal zonder uitsplitsing en de verslagen melden nul preferente aandelen.
- Shell en Sligro: nee. Het tekstblok is gelezen, maar zegt niet uitdrukkelijk dat alleen gewone aandelen uitstaan.

**Aangepaste invoer**

- Volkswagen, nagebootst door in de Ahold-publicatie de winst per aandeel over twee soorten te verdelen (13,29 en 13,35)
  met gelijke aantallen: elke soort krijgt haar eigen winst en de beurswaarde blijft open. Zonder koppeling aan de soort
  blijft koers / winst open. Het ESEF-register gaf voor Volkswagen geen publicatie, dus de echte is niet verwerkt.
- Shell Amsterdam met bewijs: 250.070 miljoen EUR, controledatum 30 september 2026. Zonder bewijs: open. Beide keren 15,9.
- Verlies, nagebootst en bij Ford echt: het verlies staat er en koers / winst is niet zinvol.
- `backend/tests/test_prijs.py` bewaakt splitsingen vóór en na de controledatum, een onzekere publicatiedatum, een
  splitsingshistorie die te vroeg stopt, pence en een mislukte koersopvraag.

**Live in de browser** op 22 december 2026, op 1280 en 375 pixels:

- De CFI-code kwam uit het veld `gnr_cfi_code` in FIRDS bij het ISIN van de gekozen notering. Alle vier de aandelen
  gaven een gewoon aandeel, Shell New York een certificaat.
- Sligro toont op Prijs dezelfde waarschuwing over 2025 als Verdienkracht. ING en NN tonen de melding.
- Shell, 10 jaar: de volledige tekst van Verdienkracht is vóór en na een bezoek aan Prijs gelijk, met periode en ophaaltijd.

**Verdienkracht gelijk.** Bij alle 20 leveringen van de standaardlijst verschilt de analyse met `383cced` alleen in het
versienummer. De jaarcijfers krijgen er alleen `per_aandeel` bij.

Herhalen: `sh scripts/klaarzetten.sh AD.AS SHEL.LSE NKE.US INGA.AS NN.AS`, voeg Sligro en Netflix toe via **Zoeken** en
wijzig Shell naar Amsterdam. Vergelijken: `sh scripts/vergelijk.sh 383cced`. Dat eindigt met status 1 door de twee
verschillen hierboven.

## Wat overblijft

- **Shell Amsterdam 's avonds.** Op 22 december rond 19.00 uur had EODHD de slotkoers al, maar de EUR/USD-koers van die
  dag nog niet. Koers / winst bleef daardoor open, zoals de spec voorschrijft. Elk openen vraagt de wisselkoers opnieuw op.
- **Eén ophaalbeurt per dag.** Wie Prijs 's ochtends opent, ziet die dag de vorige slotkoers, met haar datum.
- **Shell New York.** Het ophalen van jaarcijfers mislukt: EODHD geeft geen ISIN voor deze notering. Prijs meldt dat. De
  winst per aandeel ontbreekt dan ook; met de Londense jaarstukken staat zij er wel.
- **Bewijs van één soort is streng.** Een andere formulering dan de herkende zinnen laat de beurswaarde open. Het
  tekstblok levert alleen dit bewijs, nooit een bedrag.
- **Aantal bij EODHD.** Beide aantallen komen van dezelfde bron. Een latere inkoop of intrekking, zoals bij Sligro, blijft
  onzichtbaar. De tegel meldt dat.
