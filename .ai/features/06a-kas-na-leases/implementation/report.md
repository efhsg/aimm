# Bouwverslag · 06a Kas na leases en rente als hoofdmaat

Startcommit `2033acd` (spec SHA-256 `52fcd2ba…`). Werkmap `delivery/run-674-06a-kas-na-leases`.
Dit verslag beschrijft alleen wat deze bouwstap deed en mat.

## Uitkomst

Gerekend op `loop-65` via `AIMM_REKENUITVOER=1 sh scripts/vergelijk.sh 2033acd` (20 leveringen, 0 bronverzoeken). Bedragen in miljoenen.

| Acceptatiepunt | Uitkomst van de bouw |
|---|---|
| 1 · Ahold 5 jaar | **92,9%** (9.940 tegenover 10.694), minder kas dan winst, 598 niet in te delen. 2025: **2.378**, +208 (+10%) ten opzichte van 2024, meer kas dan winst (groepswinst 2.264). Waterval 6.989 · −2.564 · 4.425 · −1.944 · −103 · 2.378. Som 9.940 · 12.158 · 8.826 · 333 = 31.257. |
| 2 · Ahold 10 jaar | **98,7%** (11.931 tegenover 12.091) over 2020–2025. Open: 700 aan ontvangsten is niet in te delen. |
| 3 · Shell | **126,6%** (2021–2025), **158,5%** (2019–2025), 2025 **21.768**, telkens vóór leasebetalingen. In de waterval staat bij Leases een leeg vak **Ontbreekt** zonder hoogte, geen nul. In de periodebalk staat "Leasebetalingen · ontbreekt, niet afgetrokken". Niet in te delen: 16.458 en 22.618, per jaar herleidbaar tot `shel:OtherInflowsOfCashClassifiedAsInvestingActivities`. Conclusie overal open. In 2020 alleen "vóór leasebetalingen". |
| 4 · Nike 5 jaar | **92,3%**, vóór aflossing van financiële leases, minder kas dan winst, 60 niet in te delen. In de waterval staat bij Rente en dividend het vak **In operationele kasstroom**, met de zin "betaalde rente, ontvangen rente en ontvangen dividend al in de operationele kasstroom". Eindstand **2.184**. |
| 5 · Herkomst Ahold 2025 | Ontvangen rente 130 → `ifrs-full:InterestReceivedClassifiedAsInvestingActivities`. Dividend 28 → `ifrs-full:DividendsReceivedClassifiedAsInvestingActivities`. Beide met tabelregel en iXBRL-link. |
| 6 · Bank, verzekeraar, breedte | Bij banken en verzekeraars verandert alleen `analyseversie` (16 → 17). Ahold en Shell zijn op 1280 en 375 pixels zonder overlap leesbaar (zie Reproductie). |

**Bestaande bedragen.** In `jaarcijfers` verandert van de bestaande velden alleen de betaalde rente van Shell. Die is in 2019–2025 nu bekend; voorheen gold "Leningrente niet afzonderlijk van de leasebetaling bevestigd". Verder komen alleen velden bij. De ASML-investeringen blijven open, ook nu `DividendsReceivedFromAssociatesClassifiedAsInvestingActivities` als ontvangst is ingedeeld.

**Afwijking van de bronproef.** Bij Nike is over tien jaar **267** niet in te delen, niet 262. Nike verplaatste 5 uit boekjaar 2019 in latere 10-K's van verkoop van bedrijfsmiddelen naar *Other investing activities*. AIMM volgt het nieuwste verslag (`0000320187-21-000028`). De bovengrens blijft 97,2% en de conclusie gelijk.

**TotalEnergies (open vraag uit de spec).** Er is geen ontvangen rente of dividend als standaardpost en de investeringskasstroom is uitgesplitst. Volgens IAS 7.31 staat er dus geen ontvangst buiten de operationele kasstroom. De periode blijft open, omdat leasebetalingen en betaalde rente ontbreken (112,1% en 127,3%).

## Wat er veranderde

- **Koppeltabel IFRS.** `rente_ontvangen` en `dividend_ontvangen` (in de investeringskasstroom) en hun operationele tegenhangers. `ontvangsten` (09f) verwijst naar de eerste twee, zodat elk begrip één keer staat.
- **Normalisatie (`kasposten.py`).** Per jaar vult de normalisatie ontvangen rente en dividend in: als bedrag, als nul als ze al in de operationele kasstroom zitten, als nul als de uitgesplitste investeringsstaat ze niet bevat, of open. Onder US GAAP zijn ze nul volgens ASC 230. `_investeringen` geeft nu ook de niet in te delen ontvangsten terug: eigen begrippen die alleen onder het algemene overige saldo zijn verankerd en het positieve algemene saldo. Alleen bladposten van de rekenrelaties tellen, zodat een subtotaal niets dubbel telt. Betaalde rente vereist de aparte leasepost alleen als de leasebetaling wordt afgetrokken. Verder legt de normalisatie `verwerkt` en, voor US GAAP, de naam "Aflossing van financiële leases" vast. `PUBLICATIEKEUZE` 72.
- **Analyse (`analyse/kasstroom.py`, `kerncijfers.py`).** `vrij` is de som van de bekende posten. `saldo_rente` is −betaalde rente + ontvangen rente + ontvangen dividend. Per jaar en per periode geeft `kasmaat` wat ontbreekt (`voor`), de niet in te delen ontvangsten, wat onzeker is en de conclusie (minder, meer, gelijk of open met reden). De periode volgt de vergelijkbare jaren van de vrije kasstroom. `kas_na_leases` vervangt `vrije_kasstroom`, `aanvullend` en `na_leases` vervallen. `ANALYSEVERSIE` 17.
- **Rapportage.** Tegels, waterval, jaarstaven, periodebalk en tabel tonen de maat met hetzelfde voorbehoud uit `kasmaat.ts`. Leases en rentesaldo hebben elk een eigen patroon. Een positief saldo staat als groene optelling. Een ontbrekende post is een leeg gestippeld vak. Op smalle schermen worden bedragen kleiner. Een vak zonder bedrag staat in de grootste vrije ruimte, buiten de winststreep.
- **Tests.** Bestaande verwachtingen zijn bijgewerkt. Nieuw is één test van het oordeel met de bronproefgetallen en een controle van de niet in te delen ontvangst bij Ahold.
- **Documentatie.** [Historische vrije kasstroom](../../../../docs/theorie/ondernemingen/doel-en-gegevens.md#historische-vrije-kasstroom) en de [roadmap](../../../../docs/roadmap.md) beschrijven de nieuwe maat.

`pytest` (62 geslaagd, 2 overgeslagen zonder database), de frontend-typecontrole en `sh scripts/architectuur.sh` (geen schendingen) zijn groen.

## Reproductie

- Cijfers: `AIMM_REKENUITVOER=1 sh scripts/vergelijk.sh 2033acd`. Exit 1 door de bedoelde verschillen.
- Scherm: de analyses van Ahold, Shell, Nike en ING uit die uitvoer, via `page.route` als antwoord op `POST …/verdienkracht` in de eigen acceptatieomgeving (e2e-image). Gecontroleerd op 1280 en 375 pixels, met een overloopcontrole per kaart (geen meldingen) en schermafbeeldingen. **Het ophalen zelf is daarmee niet bewezen.**

## Onzeker of open

- Een positief saldo van rente en dividend (optelling in waterval en periodebalk) komt in `loop-65` niet voor bij een onderneming met een volledige maat. De weergave is alleen ontworpen, niet met echte gegevens gezien.
- Nike bij 1280 pixels: de groepswinst ligt boven alle staven. De winststreep loopt daardoor vlak langs de bedragen 2.868 en −684. Dat gedrag bestond al.
- Ontvangsten die onder een negatief algemeen saldo zijn weggesaldeerd, vallen buiten de bovengrens. Dat volgt uit de regel van de spec (alleen het positieve deel).
