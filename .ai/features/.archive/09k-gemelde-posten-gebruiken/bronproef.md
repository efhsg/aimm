# Bronproef 09k · Omzet en investeringen

**Uitkomst van 22 december 2026.** De vergelijking met EODHD wijst op één verschil boven
2% in de onderstaande reeks. Bij Iberdrola is de herziene omzet juist voor de vergelijking
van de voortgezette activiteiten. Geen aanleiding om die omzet te wijzigen.

## Iberdrola 2024 in miljoenen EUR

| Bron | Omzet | Wat zit erin? |
|---|---:|---|
| [Jaarrekening 2024](https://www.iberdrola.com/documents/20125/42388/IB_Annual_Financial_Information.pdf/e8f52a0c-5216-4efc-a1e6-f5d00b7d3fe1?download=true&t=1741685760646&version=10.0#page=17), ESEF ES 2024, `f-143` | 44.739 | Inclusief Mexico. EODHD geeft ditzelfde bedrag. |
| [Toelichting 18 in 2025](https://www.iberdrola.com/documents/20125/5613162/gsm26-annual-accounts-consolidated-2025-acc.pdf#page=112) | −1.751 | De omzet van Mexico over 2024 valt nu onder beëindigde activiteiten. |
| [Groepswinststaat 2025](https://www.iberdrola.com/documents/20125/5613162/gsm26-annual-accounts-consolidated-2025-acc.pdf#page=16), ESEF ES 2025, `f-144` | 42.988 | Vergelijkend cijfer voor 2024, exclusief Mexico. |

Beide omzetposten heten `ifrs-full:Revenue`. Het bedrijfsresultaat over 2024 in de herziene
staat is 7.639 (`f-168`). De marge is 7.639 / 42.988 = **17,8%**. Met de oorspronkelijke
omzet zou die 17,1% lijken. Zelfs de richting van de omzetgroei verandert. Tegenover 42.988
stijgt de omzet van 2025 naar 44.076 met **2,5%**. Tegenover 44.739 zou zij 1,5% dalen.
De omloop van 2024 blijft open zolang het beginkapitaal niet bevestigd is.

## Herhaalbare vergelijking

Gebruik via Opslag de selectie `proef-09k-28` met SHA-256
`351c7aae69b45a8a60ff268f7a59cb360312e42767a2a4045d5b31c6debfb78c`. Deze bevat de twintig
leveringen van `loop-65` en acht aanvullingen. Begin bij versie `7c8e885`.
Neem per reguliere onderneming de laatste vijf boekjaren. De tien banken en verzekeraars
vallen buiten deze stap. Voor NextEra ontbreekt de XBRL-groepsstaat in deze levering.
Gebruik de omzet uit Analyse en vergelijk per boekjaar en verslagvaluta met
`Financials.Income_Statement.yearly.totalRevenue` van dezelfde levering.

Van de 85 bedragen in de tabel komen er 74 uit AIMM. Voor elf open bedragen heb ik de groepspost rechtstreeks uit XBRL gelezen. Dat zijn **kandidaten**
voor de bouw. De cijfers in miljoenen staan van oud naar nieuw. Eén bedrag betekent dat beide
bronnen overeenkomen. Bij verschil staat de omzet uit het jaarverslag vóór die van EODHD.

| Notering | Valuta | Boekjaren | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---:|---:|---:|---:|---:|
| SHEL.LSE | USD | 2021–2025 | 261.504 | 381.314 | 316.620 | 284.312 | 266.886 |
| AD.AS | EUR | 2021–2025 | 75.601 / 75.600 | 86.984 | 88.734 | 89.356 / 89.357 | 92.352 |
| HEIA.AS | EUR | 2021–2025 | 21.941 / 22.137 | 28.719 | 30.362 | 29.821 | 28.753 |
| TTE.PA | USD | 2021–2025 | 184.634 | 263.310 | 218.945 | 195.610 | 182.344 |
| ASML.AS | EUR | 2021–2025 | 18.611 | 21.173,4 | 27.558,5 | 28.262,9 | 32.667,3 |
| AIR.PA | EUR | 2021–2025 | 52.149 | 58.763 | 65.446 | 69.230 | 73.420 |
| AAPL.US | USD | 2022–2026 | 394.328 | 383.285 | 391.035 | 416.161 | 478.834 |
| GOOGL.US | USD | 2021–2025 | 257.637 | 282.836 | 307.394 | 350.018 | 402.836 |
| NKE.US | USD | 2022–2026 | 46.710 | 51.217 | 51.362 | 46.309 | 46.398 |
| GPC.US | USD | 2021–2025 | 18.870,51 | 22.095,973 | 23.090,61 | 23.486,569 | 24.300,141 |
| DIS.US | USD | 2022–2026 | 82.722 | 88.898 | 91.361 | 94.425 | 102.344 |
| WMT.US | USD | 2022–2026 | 572.754 | 611.289 | 648.125 | 680.985 | 713.163 |
| PM.US | USD | 2021–2025 | 31.405 | 31.762 | 35.174 | 37.878 | 40.648 |
| UNH.US | USD | 2021–2025 | 287.597 | 324.162 | 371.622 | 400.278 | 447.567 |
| F.US | USD | 2021–2025 | 136.341 | 158.057 | 176.191 | 184.992 | 187.267 |
| IBE.MC | EUR | 2021–2025 | 39.114 | 53.949 | 49.335 | 42.988 / 44.739 | 44.076 |
| MC.PA | EUR | 2020–2024 | 44.651 | 64.215 | 79.184 | 86.153 | 84.683 |

- **ASML 2025.** De [IFRS-winststaat](https://ourbrand.asml.com/m/6ea363f69344ebd4/original/asml-2025-annual-report-based-on-ifrs.pdf#page=270) toont 32.667,3 contractomzet en 12.054 bedrijfsresultaat (ESEF `f-9` en `f-30`).
- **Walmart 2022–2026.** Neem `us-gaap:Revenues`. De [winststaat](https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/R3.htm) toont voor 2026 dat 706.413 + 6.750 = 713.163. De 6.750 nogmaals optellen zou dubbeltellen.
- **Philip Morris 2021–2025.** De contractomzet exclusief belasting sluit elk jaar aan op kostprijs plus brutowinst. In 2025 is dat 13.366 + 27.282 = 40.648. De [voetnoot bij de winststaat](https://www.sec.gov/Archives/edgar/data/1413329/000162828026021174/pmi_2025xannualreport.pdf#page=75) bevestigt dat de 53.211 accijns al buiten de omzet valt.
- **Heineken 2021.** De groepsstaat trekt 4.642 accijns af van 26.583. Gebruik de gemelde 21.941. Het verschil met EODHD is 0,89%. Bij Ahold gaat het tweemaal om één miljoen. De bronkeuze staat vast.

Van de 85 bedragen liggen er 84 binnen 2% van EODHD. De oude proef bewaarde de 85 vergelijkingsregels niet. Daardoor valt de identiteit van alle
oude regels niet te bewijzen. Deze reconstructie vervangt die telling als bewijs. De 2% hielp
de afwijking terug te vinden en is geen grens voor acceptatie of voor het gebruik van een bedrag.

## Bruto aankopen in miljoenen

EODHD geeft bij `Cash_Flow.yearly.capitalExpenditures` soms alleen materiële aankopen.
De kasstroomstaat bepaalt wat meetelt. Een gelijk bedrag bewijst niet dat alle aankopen bekend zijn.

| Onderneming | XBRL in de kasstroomstaat | EODHD | Betekenis |
|---|---|---:|---|
| ASML 2025, EUR | 1.573,6 materieel + 1.136,8 immaterieel (`f-545`, `f-548`) | 1.573,6 | 2.710,4 bruto. Alleen materiële aankopen aftrekken overschat de vrije kasstroom. |
| Heineken 2025, EUR | 2.133 + 269 (`f-151`, `f-155`) | 2.402 | Beide soorten aankopen tellen mee. |
| Iberdrola 2025, EUR | 7.607 + 711 (`f-633`, `f-627`) | 7.607 | De [kasstroomstaat](https://www.iberdrola.com/documents/20125/5613162/gsm26-annual-accounts-consolidated-2025-acc.pdf#page=20) noemt ook 9 voor vastgoedbeleggingen. De 8.318 betreft de eerste twee posten. |
| Alphabet 2025, USD | 91.447 materieel plus een gemengde betaling van 1.592 (`f-384`, `f-399`) | 91.447 | De [onafhankelijke vergelijking](../../../../docs/onderzoek/xbrl-aansluiting.md#bronproef-alphabet) bevestigt de kas na materiële aankopen. Het immateriële deel blijft onzeker. |
| Airbus 2025, EUR | 3.964 (`reg-ix-219`) | 3.964 | [Een andere betaling](../../../../docs/onderzoek/groei-en-herinvestering.md) kan aankopen bevatten. Gebruik een ondergrens. |

De materiële aankopen bij Walmart (26.642 in 2026), Philip Morris (1.569 in 2025) en
UnitedHealth (3.622 in 2025) komen overeen met EODHD, in miljoenen USD. Controleer bij
onzekere andere posten of alleen een ondergrens vaststaat. Een verkoopopbrengst verlaagt
de bruto aankopen niet. Bij Genuine Parts blijft dat 469,838 miljoen USD in 2025 ondanks
een ontvangst van 0,9. Bij Ford en LVMH verscheen in de eerste proef ten onrechte nul.
Ontbreekt een herkenbare aankoop, laat het bedrag open.
