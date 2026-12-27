# Verslag Mijn aandelen per sector

## Resultaat

Mijn aandelen toont de aandelen per GICS-sector, met de industrie per aandeel, het aantal per sector en onderaan de bron met de ophaaldatum.
De sector staat vast zodra de onderneming is bevestigd, ook als daarna een rekenmodel of de jaarstukken ontbreken.
Zonder sector staat er waarom: nog niet opgevraagd, bezig, mislukt met de vastgelegde fout, of wat het bestand mist.

## Keuzes

- **Normalisatie** beslist (`indeling`, `kies_indeling`): de namen letterlijk uit `GicSector` en `GicIndustry`, uit het nieuwste EODHD-bestand dat
  de onderneming bevestigt. Voor het aandeel zelf volstaat precies hetzelfde ISIN in dat bestand. De modelkeuze gebruikt deze functies niet.
- **Opslag** bewaart de uitkomst in de kolom `indeling` van `leveringen`. Bestaande leveringen worden bij de eerste lijst eenmalig beoordeeld, zonder
  bronvraag. Daarna duurt de lijst 0,04 seconde, inclusief het lezen van het register en het bewijs.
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

## Herstel na review

**Aanname: de financiële opvraag bepaalt welk sectorbewijs beschikbaar is.** Zij besliste op drie plekken:

| Plek | Gevolg | Nu |
|---|---|---|
| `indelingen` las alleen wat een opvraag in de database zette (R1-F1) | Een levering van de beheeropdracht telde niet | `neem_register_op` legt het bewijs van elke levering uit het register vast, zonder jaarcijfers, registratie of keuze te wijzigen |
| Na de eerste beoordeling telde het bestand als blijvend aanwezig (R1-F2) | Een sector zonder controleerbare herkomst | Bij elke lijst leest Opslag het bewijs. Een onleesbare levering telt niet |
| `lever` bewaarde pas iets na de registers en de koppelingstoets (R1-F3, R2-F1) | Zonder LEI geen sector, ook bij een exact ISIN | `bewaar_isin` legt het EODHD-bestand meteen vast als het zelf precies dit ISIN noemt |

**Aanname: het bewijs voor het ISIN hoort bij de identificatie van de onderneming (R2-F1).** Het eerste herstel ving alleen een fout tijdens het ophalen op.
De aanname besliste ook bij een koppeling die daarna werd geweigerd, bij het lezen van een ontbrekend registerbestand en bij de keuze per aandeel.
Normalisatie geeft nu twee losse oordelen: `isin` volgt alleen uit het EODHD-bestand en geldt voor dit aandeel, `bevestigd` volgt uit alle registers en geldt
voor elke notering van de onderneming. De uitzondering voor een registerstoring is vervallen. Slaagt de koppeling, dan groeit hetzelfde bewijs uit tot de
identificatie van de onderneming.

Is het nieuwste EODHD-bestand onleesbaar, dan telt het nieuwste leesbare, met de melding “Mogelijk niet de nieuwste indeling”. Is er geen, dan staat het
aandeel onder “Sector nog onbekend” met de leesfout. Is het register onleesbaar, dan blijven bekende sectoren staan met dezelfde melding.
Een storing versoepelt niets voor de jaarcijfers: de opvraag mislukt, er volgt geen registratie en een andere notering krijgt de sector niet.

| Proef met echte bestanden | Uitkomst |
|---|---|
| Walmart, alleen in het register, externe opvraag geblokkeerd | Consumer Staples, 22 december 2026. Geen registratie en geen volledige levering in de database |
| Ahold zonder EODHD-bestand `fa93fcb46a2c` | Sector nog onbekend: “Het bestand ontbreekt in de broncache.” Andere aandelen ongewijzigd; na herstel weer Consumer Staples |
| Ahold bij een storing van GLEIF, eerste opvraag | Consumer Staples; Verdienkracht toont “GLEIF kon geen gegevens leveren.” Geen registratie |
| Ahold zonder zijn GLEIF-bestand in de broncache | Blijft Consumer Staples, 25 december 2026 |
| Ahold ververst met lege antwoorden van GLEIF en FIRDS | Consumer Staples met de nieuwe ophaaldatum. Verdienkracht meldt dat de bron de onderneming niet bevestigt; registratie, gekozen levering en cijfers gelijk |
| Hetzelfde bestand met een ander ISIN | Sector nog onbekend, met de afwijking als reden |

De vergelijking van 20 ondernemingen is na dit herstel herhaald: 140 van 140 onderdelen gelijk.

## Grenzen

- Alibaba krijgt nu geen sector: EODHD noemt geen ISIN en bevestigt BABA.US niet als hoofdnotering. De spec laat dit open.
- Een vaste proeflijst telt niet mee voor de sector, alleen de database en het register.
- Elke mislukte opvraag laat een kleine identificatie achter. De eerstvolgende geslaagde verversing van die onderneming ruimt haar op. Wat alleen
  onder het ISIN staat, omdat de onderneming niet werd bevestigd, blijft staan.
- De regel “Mogelijk niet de nieuwste indeling” is via de server getoetst, niet in de browser bekeken.
