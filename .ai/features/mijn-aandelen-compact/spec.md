# Mijn aandelen compact

**Status:** accepted · [roadmap](../../../docs/roadmap.md)

## Resultaat

Binnen enkele seconden zie ik welke ondernemingen ik wil openen. De naam en ticker, industrie,
slotkoers, een maat voor kwaliteit en mijn eigen beslissing staan naast elkaar. Een waarschuwing
bij mijn koopreden valt eerder op dan beheer. Volg het [ontwerp](../../../docs/ontwerp/design.md)
en behoud de [sectorindeling en herkomst](../.archive/mijn-aandelen-per-sector/spec.md).

| Aandeel | Industrie | Koers | Kwaliteit | Beslissing | |
|---|---|---:|---|---|---|
| **Communication Services · 3 aandelen** | | | | | |
| Netflix Inc · NFLX | Entertainment | 65,59 USD · 24 dec 2026 | ROCE 30,5% · 2025 | — | ⋮ |

- Eén rustig werkblad. Duidelijk onderscheiden sectorkoppen met aantal. Naam als hoofdlink naar
  Verdienkracht, ticker ernaast, cijfers goed uitgelijnd. Richt op 48 px per gewone rij op desktop.
  Een tweede regel voor datum of uitleg mag. Behoud volledige namen, industrieën en betekenis.
- Koers opent Prijs. Toon de laatst opgeslagen slotkoers uit Prijs van deze notering met valuta
  en koersdatum, afgerond zoals daar. Geen suggestie van een livekoers.
- Kwaliteit opent Verdienkracht. Benoem zichtbaar dat dit één indicator is. Toon het rendement
  van het laatste opgeslagen boekjaar uit Verdienkracht met jaar, juiste grondslag en relevante
  voorbehouden. Leg afkortingen uit. Bij een gewone onderneming gaat het om rendement op aangewend
  kapitaal (ROCE), bij een bank om rendement op eigen vermogen vóór belasting. Volg ook bij andere
  modellen de eigen maat. Geen totaalscore, rangorde, gesprek of terugval naar een gunstiger jaar.
- Beslissing toont de eigen actieve keuze en toetsstand bij deze notering. Behoud doorklik,
  duur van overschrijding en signalen bij achterstand of mislukking. Ook zonder besluiten blijft
  de kolom zichtbaar. Maak duidelijk wat een streep betekent.
- Alleen opgeslagen uitkomsten lezen. Geen externe opvraag, herberekening van jaarcijfers of
  wijziging van besluiten bij openen. Behoud elk bruikbaar veld zelfstandig. Onderscheid ontbreken,
  laden en fouten, met reden vindbaar per aandeel. Na een noteringswissel nooit de oude koers of
  beslissing tonen. Behoud het ondernemingsbewijs dat geldig blijft.
- Eén knop ⋮ per aandeel met toegankelijke naam. Daar vind ik ISIN, beurs, valuta, notering wijzigen
  en verwijderen met bestaande bevestiging. Bedienbaar met toetsenbord en aanraking, ook in de
  laatste rij. Escape sluit en geeft de focus terug. Toevoegen blijft direct bereikbaar.
- Op telefoon mogen velden onder elkaar met herkenbare labels, zonder horizontaal scrollen.

## Bronproef

Op 27 december 2026 hebben 9 van 13 noteringen een opgeslagen koers, 12 een jaarrendement en
geen een actief besluit. EODHD levert de koers via Prijs. Verdienkracht gebruikt de bestaande
XBRL-analyse. Beslissingen komen uitsluitend van de belegger. Geen nieuwe bronnen of rekenregels.

| Notering | Slotkoers | Rendement |
|---|---|---|
| NFLX.US | 65,59 USD, 24 december 2026 | ROCE 30,5% in 2025 |
| SHELL.AS | 45,805 EUR vóór afronding, 24 december 2026 | ROCE 9,5% in 2025 |
| BAC.US | 46,53 USD, 22 december 2026 | eigen vermogen vóór belasting 12,6% in 2025 |
| ASML.AS | nog geen | ROCE 37,9% in 2025 |
| BABA.US | nog geen | geen jaarcijfers, identificatie mislukt |

## Acceptatietest eigenaar

1. Open Mijn aandelen bij 1351 × 832 en 100% zoom. Van de bovenstaande lijst van 13 zonder
   besluiten zie ik ten minste negen volledige aandelen zonder scrollen, voorheen vijf.
   Controleer sectorvolgorde, aantallen, industrie en Herkomst per aandeel.
2. Vergelijk de vijf voorbeelden met de opgeslagen uitkomsten van dezelfde versie en notering.
   Bij nieuwere data geldt de nieuwe stand. ASML houdt zijn rendement zonder koers. Alibaba
   houdt zijn foutreden. Openen haalt niets extern op.
3. Probeer in een geïsoleerde kopie een besluit buiten de grens en een wissel van notering bij
   gelijk ISIN. Controleer keuze, waarschuwing en doorklik vóór de wissel en de scheiding erna.
4. Probeer toevoegen, details, wijzigen, annuleren en verwijderen op een proeflijst. Bedien ook
   de laatste rij met toetsenbord en op 390 px breedte. Alle informatie blijft bereikbaar.
