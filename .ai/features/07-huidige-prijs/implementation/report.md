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
| Wat wordt opgehaald en wanneer | `open_prijs` in `app.py` |
| Bronbestanden, genormaliseerde gegevens en uitkomst, elk apart bewaard en leesbaar | `Prijzen` in `opslag.py`; `lees_prijs` geeft het scherm de bewaarde uitkomst |
| Scherm en gedeelde waarschuwing over het jaarverslag | `prijs.tsx`, `verslagmelding.tsx` |

De nieuwe versie van de normalisatie (91) laat AIMM opgeslagen leveringen opnieuw verwerken, zonder jaarstukken op te halen.

## Bewijs

**Vaste slotkoersen van 21 december 2026**, met de echte leveringen uit de broncache:

| Aandeel | Koers / winst | Beurswaarde, miljoen |
|---|---:|---|
| Ahold Delhaize | 14,3 | open: één soort niet bewezen; 31.167 EUR met bewijs |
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

- ESEF: het tekstblok over het aandelenkapitaal moet voor het verslageinde uitdrukkelijk zeggen dat er één soort is.
  "100% gewone aandelen" volstaat niet: gewone aandelen kunnen klassen met verschillende rechten en koersen hebben.
- SEC: het voorblad moet één totaal zonder uitsplitsing geven en de verslagen moeten nul preferente **aandelen** melden
  op een peildatum vanaf het verslageinde. Een preferent kapitaal van nul dollar volstaat niet.
- TotalEnergies: ja. "There is only one category of shares." staat onder **Herkomst**.
- Netflix: ja. **Herkomst** toont "Uitstaande preferente aandelen", 0 aandelen per 31 december 2025.
- Ahold Delhaize: nee. Het tekstblok zegt alleen dat de gewone aandelen 100% van het kapitaal vormen.
- Shell en Sligro: nee. Het tekstblok is gelezen, maar noemt niet uitdrukkelijk één soort.

**Aangepaste invoer**

- Ahold met achtereenvolgens een zin over aandelen A en B, een klassentabel en een jaarvergelijking met aandelen met en
  zonder stemrecht: de beurswaarde blijft open en koers / winst blijft 14,3, net als bij de ongewijzigde publicatie.
- Netflix met alleen het aantal preferente aandelen van eind 2024 en nul dollar eind 2025: de beurswaarde blijft open met
  de reden. Koers / winst blijft 24,9. De ongewijzigde publicatie geeft 258.986 miljoen USD.
- Volkswagen, nagebootst door in de Ahold-publicatie de winst per aandeel over twee soorten te verdelen (13,29 en 13,35)
  met gelijke aantallen: elke soort krijgt haar eigen winst en de beurswaarde blijft open. Zonder koppeling aan de soort
  blijft koers / winst open. Het ESEF-register gaf voor Volkswagen geen publicatie, dus de echte is niet verwerkt.
- Shell Amsterdam met bewijs: 250.070 miljoen EUR, controledatum 30 september 2026. Zonder bewijs: open. Beide keren 15,9.
- Verlies, nagebootst en bij Ford echt: het verlies staat er en koers / winst is niet zinvol.
- Netflix met een koers van 1.000 USD van 14 november 2025, van vóór de splitsing: koers / winst en beurswaarde blijven
  open met de reden. De koers met datum en de winst van 2,53 USD blijven staan.
- `backend/tests/test_prijs.py` bewaakt splitsingen vóór en na de controledatum, een koers die ouder is dan de winst of
  het aantal, een onzekere publicatiedatum, een splitsingshistorie die te vroeg stopt, pence, een mislukte
  koersopvraag, beide jaren uit één indiening en verklaringen of aantallen over een eerder jaar, andere klassen en nul dollar.

**Live in de browser** op 22 december 2026, op 1280 en 375 pixels:

- De CFI-code kwam uit het veld `gnr_cfi_code` in FIRDS bij het ISIN van de gekozen notering. Alle vier de aandelen
  gaven een gewoon aandeel, Shell New York een certificaat.
- Sligro toont op Prijs dezelfde waarschuwing over 2025 als Verdienkracht. ING en NN tonen de melding.
- Voor acht aandelen geeft de leesroute na het bijwerken precies de bewaarde uitkomst. Met geblokkeerd bijwerken toont
  het scherm bij Netflix de bewaarde uitkomst, met de melding.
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
- **Versmald bewijs.** De regel laat ook ware beurswaarden open: Ahold Delhaize (31.167 miljoen EUR), Airbus en Air
  Liquide melden alleen gewone aandelen, zonder één klasse te noemen. Van de tien reguliere Europese ondernemingen in de
  broncache houdt alleen TotalEnergies haar beurswaarde. De ruimere lezing vroeg steeds meer regels voor tegenbewijs en
  bleef onvolledig.
- **Tot het verslageinde.** Het bewijs van één soort geldt voor het einde van het verslag, bij Netflix eind 2025.
  Een uitgifte van een nieuwe soort daarna blijft onzichtbaar tot een volgend verslag die meldt.
- **Aantal bij EODHD.** Beide aantallen komen van dezelfde bron. Een latere inkoop of intrekking, zoals bij Sligro, blijft
  onzichtbaar. De tegel meldt dat.
