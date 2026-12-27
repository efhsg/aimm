# Verslag Mijn aandelen per sector

## Resultaat

Mijn aandelen toont de aandelen per GICS-sector, met de industrie per aandeel, het aantal per sector en onderaan de bron met de ophaaldatum.
De sector staat vast zodra de onderneming is bevestigd, ook als daarna een rekenmodel of de jaarstukken ontbreken.
Zonder sector staat er waarom: nog niet opgevraagd, bezig, mislukt met de vastgelegde fout, of wat het bestand mist.

## Keuzes

- **Normalisatie** beslist (`indeling`, `kies_indeling`): de namen letterlijk uit `GicSector` en `GicIndustry`, uit het nieuwste EODHD-bestand dat
  de onderneming bevestigt. Bij een geïsoleerde sleutel volstaat precies hetzelfde ISIN. De modelkeuze gebruikt deze functies niet.
- **Opslag** bewaart de uitkomst in de kolom `indeling` van `leveringen`. Bestaande leveringen worden bij de eerste lijst eenmalig beoordeeld, zonder
  bronvraag (0,5 seconde voor 12 aandelen, daarna 0,01).
- **Applicatie.** `lever` legt de getoetste identificatie vast vóór de jaarstukken. Zij wijzigt geen registratie, overgang of gekozen levering.
  Slaagt de opvraag, dan wordt dezelfde levering volledig. Een aandeel zonder registratie vindt haar op zijn ISIN.
- **Opruimen** bewaart de levering die een sector draagt. Bij een aandeel zonder registratie blijft ook de levering die het met zijn onderneming verbindt.
- Een mislukte opvraag is alleen de reden als er sinds haar begin geen bevestigd bestand binnenkwam. Anders zegt dat bestand meer over de sector.

## Bewijs

Eigen testomgeving, met de leveringen uit de gedeelde broncache.

| Proef | Uitkomst |
|---|---|
| De 13 aandelen uit Mijn aandelen | 12 onder de sector en industrie uit de spec; Communication Services 3, Energy 2 |
| Shell en Micron | Gelijk aan `GicSector` en `GicIndustry` in hun nieuwste bestand; 27 en 23 december 2026 |
| Shell van Amsterdam naar Londen | Direct onder Energy, zonder opvraag |
| Micron verwijderen | Information Technology gaat van 2 naar 1 |
| Alibaba, live bij EODHD | “Het ISIN ontbreekt en EODHD bevestigt de notering niet.” Dezelfde reden als op Verdienkracht |
| Netflix live ververst | In 14 seconden; één volledige levering, dezelfde tien boekjaren, ophaaldatum in de lijst bijgewerkt |
| `vergelijk.sh d234c65`, 20 ondernemingen | Rekenmodel, jaarcijfers en analyses gelijk: 140 van 140 onderdelen |
| Schermbreedte 1280, 820 en 390 px | Geen overloop; sector, industrie en knoppen leesbaar |

`backend/tests/test_indeling.py` bewaakt met nagebootste bronnen wat ongemerkt mis kan gaan: Industrials met groep Banks, mislukte jaarstukken, alleen
een ISIN, twee noteringen van één onderneming en opruimen. De proef vond dat opruimen de koppeling van een niet-geregistreerd aandeel wegnam; dat is hersteld.

## Grenzen

- Alibaba krijgt nu geen sector: EODHD noemt geen ISIN en bevestigt BABA.US niet als hoofdnotering. De spec laat dit open.
- Haalt de beheeropdracht een nieuwer bestand op, dan telt dat pas als Verdienkracht die levering opneemt. Op 27 december 2026 kent de
  database van `main` voor alle 12 aandelen hetzelfde nieuwste bestand als het register.
- Elke mislukte opvraag laat een kleine identificatie achter. De eerstvolgende geslaagde verversing van die onderneming ruimt haar op.
