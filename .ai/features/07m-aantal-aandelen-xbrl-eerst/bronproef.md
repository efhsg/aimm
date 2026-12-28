# Bronproef 07m: het aantal uitstaande aandelen in XBRL en bij EODHD

Proef op 29 december 2026 op de gedeelde broncache `/opt/dev/aim/aimm-cache`, alleen gelezen. Er is niets
opgehaald. De proef hoort bij de [spec](spec.md).

## Aanleiding

De spec van [stap 07](../.archive/07-huidige-prijs/spec.md) schreef voor: bij SEC het voorblad en
"gebruik anders EODHD". Haar bronproef onderzocht niet of een ESEF-verslag het aantal in XBRL meldt. De
koppeltabel voor IFRS kent daardoor geen begrip voor het aantal uitstaande aandelen, alleen het
verwaterde gewogen gemiddelde.

## Opzet

- **Register:** 20 ondernemingen, waarvan 8 Europese met ESEF-verslagen en 12 Amerikaanse.
- **Vaste lijst `proef-09k`:** 8 Europese ondernemingen die niet in het register staan. Zij verbreden
  de proef en bepalen niet wat de belegger ziet. Tryg staat erin zonder verslag en telt niet mee.
- Per onderneming het laatste jaarverslag in de levering, als xBRL-JSON. Geteld is elk feit met de
  eenheid `xbrli:shares`, met begrip, periode, precisie en uitsplitsing. Een tweede telling op de
  naam van het begrip, ongeacht de eenheid, vond niets extra.
- Het EODHD-bestand uit dezelfde levering. AIMM gebruikt nu `SharesStats.SharesOutstanding` als
  aantal en `Financials.Balance_Sheet.{yearly,quarterly}.commonStockSharesOutstanding` als
  jaarcijfer en kwartaalcijfer ter controle.

Een stand in xBRL-JSON staat op `2026-01-01T00:00:00`. Dat is het einde van 31 december 2025.

## Europese ondernemingen in het register

| Onderneming | Laatste verslag | Aantal als XBRL-feit op het verslageinde | EODHD-aantal (opgehaald) | EODHD-jaarcijfer | EODHD-kwartaalcijfer |
|---|---|---|---|---|---|
| ASML | 2025 | `ifrs-full:NumberOfSharesOutstanding` 385.400.000, afgerond op 0,1 miljoen, geen uitsplitsing | 385.417.742 (20 dec) | 388.900.000 | 383.500.000 per 30 sep 2026 |
| TotalEnergies | 2025 | `ifrs-full:NumberOfSharesIssued` 2.206.585.543 bij `IssuedCapitalMember` en −63.702.529 bij `TreasurySharesMember` op `ComponentsOfEquityAxis`. Geen `NumberOfSharesOutstanding` | 2.180.379.851 (27 dec) | 2.214.000.000 | 2.257.650.000 per 30 sep 2026 |
| LVMH | 2024 | `ifrs-full:NumberOfSharesIssued` 500.341.700, geen uitsplitsing. Geen aantal ingekochte aandelen | 490.630.174 (22 dec) | 499.681.000 | 494.957.592 per 30 jun 2026 |
| Ahold Delhaize | 2025 | geen | 873.011.999 (25 dec) | 905.000.000 | 881.000.000 per 30 sep 2026 |
| Shell | 2025 | geen, in de Britse en de Nederlandse indiening | 5.600.424.448 (27 dec) | 5.948.600.000 | 5.651.300.000 per 30 sep 2026 |
| Iberdrola | 2025 | geen | 6.638.144.188 (22 dec) | 6.681.195.000 | 6.490.351.000 per 30 sep 2026 |
| Air Liquide | 2024 | geen | 633.367.813 (22 dec) | 576.457.564 | 636.605.000 per 30 jun 2026 |
| Sligro | 2024 | geen | 44.016.815 (28 dec) | 44.148.815 | 44.016.815 per 30 jun 2026 |

Alle ophaaldagen liggen in december 2026. Bij ASML, TotalEnergies en LVMH staat hetzelfde begrip in
elk verslag van de levering, vanaf 2021 of 2022. De andere vijf melden het in geen enkel jaar.

ASML meldt daarnaast `WeightedAverageShares` 388.500.000 en `AdjustedWeightedAverageShares` 388.900.000
over 2025. LVMH meldt 499.412.515 en 499.681.046 over 2024.

## Europese ondernemingen uit de vaste lijst

| Onderneming | Aantal als XBRL-feit op het verslageinde 2025 | EODHD-aantal (20 dec) | EODHD-jaarcijfer |
|---|---|---|---|
| Nordea | `ifrs-full:NumberOfSharesOutstanding` 3.434.000.000, afgerond op 1 miljoen; `SharesInEntityHeldByEntityOrByItsSubsidiariesOrAssociates` 14.000.000 | 3.393.753.656 | 3.463.309.000 |
| Heineken | alleen `WeightedAverageShares` 556.774.934 en `AdjustedWeightedAverageShares` 557.024.742 | 557.875.997 | 557.024.742 |
| Sampo | geen standaardbegrip; alleen eigen begrippen over ingetrokken aandelen | 2.616.847.806 | 2.700.000.000 |
| Airbus, ING, ABN AMRO, Santander, NN Group | geen | | |

## Wat de verslagen zelf zeggen

- **ASML** meldt het aantal in het mutatieoverzicht van het eigen vermogen, kolom "Number" onder
  "Share capital", regel "Balance at December 31, 2025": 385,4 miljoen. De mutaties in dezelfde
  kolom zijn uitgifte (+0,4 miljoen) en inkoop (−8,3 miljoen). Het is dus de stand na inkoop.
  In de verslagen over 2021 tot en met 2024 staat hetzelfde feit bij het onderdeel
  `IssuedCapitalMember` op `ComponentsOfEquityAxis`, zonder ander onderdeel onder dat begrip. Het
  verslag over 2025 meldt het zonder onderdeel. De stand per 31 december 2024 is in beide vormen
  393,3 miljoen.
- **Nordea** meldt onder hetzelfde begrip "Totalt antal registrerade aktier": 3.434 miljoen, en noemt
  in dezelfde zin 14,0 miljoen eigen aandelen, 0,4% van het totaal. Het begrip
  `NumberOfSharesOutstanding` garandeert dus niet dat eigen aandelen eraf zijn.
- **TotalEnergies** meldt in het mutatieoverzicht van het eigen vermogen twee kolommen "Nombre": onder
  "Actions émises" 2.206.585.543 en onder "Actions autodétenues" (63.702.529), op regel
  "Au 31 décembre 2025". Beide staan onder `ifrs-full:NumberOfSharesIssued`, bij de standaardonderdelen
  `IssuedCapitalMember` en `TreasurySharesMember`. Het saldo is 2.142.883.014. De Franse en de Britse
  indiening melden dezelfde aantallen.
- **LVMH** meldt in hetzelfde soort overzicht alleen het aantal uitgegeven aandelen.
- **Geen enkel Europees verslag** in de cache splitst een aantal uit naar soort aandelen.

## Vergelijking met EODHD

| Onderneming | XBRL op het verslageinde | EODHD-aantal | Verschil | Oorzaak |
|---|---|---|---|---|
| ASML | 385.400.000 per 31 dec 2025 | 385.417.742 | +0,005% | Dezelfde stand, bij EODHD niet afgerond en zonder datum |
| Nordea | 3.434.000.000 per 31 dec 2025 | 3.393.753.656 | −1,2% | Niet vast te stellen: eigen aandelen (0,4%) en inkoop na het verslageinde kunnen beide meespelen |
| TotalEnergies | 2.142.883.014 per 31 dec 2025, afgeleid | 2.180.379.851 | +1,7% | Niet vast te stellen uit de cache |
| LVMH | 500.341.700 uitgegeven per 31 dec 2024 | 490.630.174 | −1,9% | Twee jaar verschil en eigen aandelen |

Een stand uit XBRL vergelijkt alleen eerlijk met een cijfer van dezelfde tijd:

| Onderneming | Stand per 31 dec 2025 | Tegen het EODHD-jaarcijfer 2025 | Tegen het kwartaalcijfer per 30 sep 2026 |
|---|---|---|---|
| ASML | 385.400.000 | −0,9% | +0,5% |
| TotalEnergies | 2.142.883.014 | −3,2% | −5,1% |

Bij TotalEnergies ligt het latere kwartaalcijfer net buiten de marge van 5% die AIMM nu voor een aantal
van EODHD hanteert. Dat kwartaalcijfer, 2.257.650.000, is hoger dan het aantal uitgegeven aandelen op het
verslageinde.

Hoe snel een stand veroudert, blijkt uit de verslagen zelf. Van eind 2024 naar eind 2025 daalde het
aantal bij ASML met 2,0% (393,3 naar 385,4 miljoen), bij Nordea met 2,0% en bij TotalEnergies met 4,7%
(2.248.149.843 naar 2.142.883.014, afgeleid).

## Wat EODHD levert

| Veld | Wat het is | Begrip | Peildatum | Eenheid |
|---|---|---|---|---|
| `SharesStats.SharesOutstanding` | Eén getal bij de notering | Alleen de veldnaam | Geen. `General.UpdatedAt` is de dag van het bestand: bij ASML 20 december 2026 bij een stand van 31 december 2025 | Aantal aandelen |
| `Financials.Balance_Sheet.yearly` en `quarterly`, veld `commonStockSharesOutstanding` | Een gewogen gemiddelde over de periode, vaak verwaterd | Komt overeen met `WeightedAverageShares` of `AdjustedWeightedAverageShares`, niet met een stand | `date` is het einde van de periode | Aantal aandelen |
| `outstandingShares.annual` en `quarterly` | Dezelfde reeks, afgerond op 0,1 miljoen | Geen | `dateFormatted` is een etiket: het jaar 2026 staat op 31 december 2026 in een bestand van 20 december | Aantal aandelen |

Dat het jaar- en kwartaalcijfer een gemiddelde is, blijkt uit gelijke waarden:

- ASML 388.900.000 en Heineken 557.024.742 zijn exact `AdjustedWeightedAverageShares`. LVMH 499.681.000
  is hetzelfde, afgerond op duizend.
- ING 2.984.434.000, Nordea 3.463.309.000 en Sampo 2.700.000.000 zijn winst voor aandeelhouders gedeeld
  door de gewone winst per aandeel.
- Bank of America 7.312.500.000, Disney 1.759.000.000, Genuine Parts 138.331.000 en Micron 1.146.000.000
  zijn `us-gaap:WeightedAverageNumberOfDilutedSharesOutstanding`. UnitedHealth 902.000.000 is het
  gewone gemiddelde.

Als stand is dit cijfer ongeschikt. Bij Bank of America ligt het 6,0% boven het aantal op het
voorblad, 6.900.209.006.

## Amerikaanse ondernemingen

| Onderneming | SEC-voorblad, laatste totaal | EODHD-aantal | Verschil |
|---|---|---|---|
| Bank of America | 6.900.209.006 per 29 okt 2026 | 6.900.209.006 | 0 |
| Disney | 1.708.029.668 per 11 nov 2026 | 1.708.029.668 | 0 |
| Genuine Parts | 137.864.682 per 16 okt 2026 | 137.864.682 | 0 |
| Micron | 1.130.655.076 per 10 dec 2026 | 1.130.655.076 | 0 |
| Netflix | 4.106.325.903 per 30 sep 2026 | 4.106.325.903 | 0 |
| Philip Morris | 1.558.655.629 per 16 okt 2026 | 1.558.655.629 | 0 |
| UnitedHealth | 896.022.611 per 30 okt 2026 | 896.022.611 | 0 |
| Walmart | 7.918.469.898 per 25 nov 2026 | 7.918.469.898 | 0 |
| NextEra | 2.085.341.456 per 31 mrt 2026 | 2.097.306.049 | +0,6% |
| Alphabet, Nike, Ford | per soort aandelen | één soort: 5.888.000.000, 1.203.921.077 en 3.922.365.390 | |

Bij 8 van de 9 ondernemingen met één totaal neemt EODHD het aantal van het voorblad over, zonder de
peildatum. Bij NextEra is het laatste voorblad in de levering van maart 2026.

## Conclusies

1. Het aantal uitstaande aandelen als rechtstreeks XBRL-feit is in Europa de uitzondering: 1 van de 8
   ondernemingen in het register, 2 van de 16 met de vaste lijst erbij. Bij 1 andere, TotalEnergies, is
   het eenduidig af te leiden uit twee standaardfeiten.
2. Waar het aantal er is, heeft het een standaardbegrip, een peildatum op het verslageinde en de
   eenheid aandelen, zonder uitsplitsing naar soort.
3. EODHD blijft voor de meeste Europese ondernemingen de bron. Het levert eenheid en bron, geen
   begrip en geen peildatum.
4. Het gedateerde cijfer van EODHD is een gemiddelde. Het controleert de orde van grootte en kan geen
   stand met peildatum vervangen.
5. Een stand uit een jaarverslag is tot ruim een jaar oud. In de proef verschuift het aantal in een
   jaar met 2% tot 5%.

## Narekenen

Vanuit elke map, met alleen de standaardbibliotheek van Python:

```python
import collections, glob, json
CACHE = "/opt/dev/aim/aimm-cache"
leveringen = [json.load(open(f)) for f in sorted(glob.glob(f"{CACHE}/register/*.json"))]
leveringen += json.load(open(f"{CACHE}/selecties/proef-09k.json"))["leveringen"]
lees = lambda b: json.load(open(f"{CACHE}/bronnen/{b['sha256'][:2]}/{b['sha256']}"))
for levering in leveringen:
    verslagen = [b for b in levering["bestanden"] if "/ESEF/" in b["bron"] and b["bron"].endswith(".json")]
    if not verslagen:
        continue
    laatste = max(b["bron"].split("/")[2] for b in verslagen)
    eodhd = lees(next(b for b in levering["bestanden"] if b["bron"] == "EODHD"))
    print(levering["code"], laatste, "EODHD:", eodhd["SharesStats"]["SharesOutstanding"])
    gemeld = collections.defaultdict(list)
    for b in verslagen:
        if b["bron"].split("/")[2] == laatste:
            for feit in lees(b)["facts"].values():
                d = feit["dimensions"]
                if d.get("unit") == "xbrli:shares":
                    as_ = {k: v for k, v in d.items() if k not in ("concept", "entity", "period", "unit")}
                    gemeld[d["concept"]].append((d["period"], feit["value"], feit.get("decimals"), as_))
    for begrip, feiten in sorted(gemeld.items()):
        print("  ", begrip, sorted(set(map(str, feiten)))[-2:])
```

Het register verandert bij verversen. De uitkomsten hierboven gelden voor de leveringen van 20 tot en
met 28 december 2026.
