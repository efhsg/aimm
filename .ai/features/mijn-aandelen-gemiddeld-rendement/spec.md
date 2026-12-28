# Mijn aandelen: gemiddeld rendement en beheer per aandeel

**Status:** draft · op de [roadmap](../../../docs/roadmap.md) · vervolg op
[Mijn aandelen als overzicht](../.archive/mijn-aandelen-overzicht/spec.md)

## Resultaat

**Verdient dit bedrijf over meer jaren goed op zijn kapitaal?** In Mijn aandelen staat per
aandeel het gemiddelde rendement over de laatste vijf boekjaren, met die boekjaren eronder.
Het rendement van één jaar zegt te weinig. Micron staat nu bovenaan met 82,9% over 2026.
Over 2022–2026 is het gemiddelde 21,5%.

**Hoe wijzig of verwijder ik een aandeel?** Bij elk aandeel staat rechts de knop ⋮, altijd
zichtbaar. Verwijderen kost drie klikken: ⋮, Verwijderen, bevestigen. De knop **Beheren** en de
aparte beheerstand vervallen.

```
Information Technology                    Gem. rendement
Micron Technology Inc                          21,5%   ⋮
MU · 760,19 USD                            2022–2026
```

Het gemiddelde is hetzelfde getal als op de tegel van Verdienkracht bij 5 jaar. Er komt geen
nieuwe bron bij. Volg het [ontwerp](../../../docs/ontwerp/design.md) en werk daarin de paragraaf
Mijn aandelen bij.

## Schermontwerp

De voorbeelden staan op het [canvas](https://claude.ai/artifact/QyetMmqTnmB3TsM6xo13ZV#artboard-RendementGemiddeld)
en in de repository. De cijfers en koersen zijn die van AIMM op 28 december 2026.

- [Overzicht](../../../docs/ontwerp/mijn-aandelen-gemiddeld-rendement/overzicht.html): het gemiddelde
  met de boekjaren, en ⋮ bij elk aandeel. Op 1280 × 800 eindigt het laatste blok op 544 px.
- [Details open](../../../docs/ontwerp/mijn-aandelen-gemiddeld-rendement/details-open.html): het
  venster achter ⋮ bij Netflix.

Het voorbeeld [beheren](../../../docs/ontwerp/mijn-aandelen-overzicht/beheren.html) van de vorige
stap vervalt.

## Afspraken

- **Eén regel voor het gemiddelde.** Het gemiddelde rust op alle bekende jaarrendementen in de
  laatste vijf boekjaren, het nieuwste meegeteld. Dat is de regel van de tegel op Verdienkracht
  bij 5 jaar. Zij geldt voor elk model met de eigen rendementsmaat, ook voor banken en
  verzekeraars. Bij een gewone onderneming is het getal in de lijst gelijk aan dat op de tegel.
- **Boekjaren eronder.** Onder het getal staan de boekjaren waarop het rust, zoals “2021–2025”.
  Een gat blijft zichtbaar: “2021–2022 en 2024”. Een open jaar telt niet mee en wordt niet
  vervangen door een schatting.
- **Eén of geen bekend jaar.** Met één bekend jaar staat dat rendement er, met “alleen 2025”
  eronder. Zonder bekend jaar staat er een streep met de korte reden van nu.
- **Nieuwste boekjaar open.** Staat het rendement van het nieuwste boekjaar niet vast, dan
  blijft het gemiddelde van de bekende jaren staan. Een derde regel zegt dan in woorden welk
  boekjaar niet vaststaat.
- **Voorbehoud.** “met voorbehoud” staat naast de boekjaren als een voorbehoud geldt voor
  minstens één jaar van het gemiddelde of voor de hele analyse. De reden staat in de details.
- **Woorden.** Boven elk blok staat rechts “Gem. rendement”. De voetregel noemt elke maat die in
  de lijst voorkomt, zoals nu, en zegt dat het een gemiddelde over de genoemde boekjaren is.
- **Details.** Het venster achter ⋮ noemt het gemiddelde met zijn boekjaren en het rendement van
  het laatste boekjaar. De rest blijft zoals nu: ISIN, beurs, valuta, industrie, de toelichting
  voluit, notering wijzigen en verwijderen.
- **Beheer per aandeel.** De knop ⋮ staat rechts in het vlak van elk aandeel, in het gewone
  overzicht, minstens 44 px hoog en met de naam van het aandeel voor schermlezers. De rest van
  het vlak opent Verdienkracht, zoals nu. Het rendement blijft altijd zichtbaar. De rendementen
  staan binnen een kolom recht onder elkaar en onder “Gem. rendement”.
- **Wat vervalt.** De knop Beheren, de beheerstand, “Klaar met beheren” en de zin over Beheren
  in de voetregel. Een verwijzing naar de reden luidt “zie details”.
- **Wat blijft.** Blokken per sector, signalen op de derde regel, de beslissing met haar eigen
  link, Herkomst per aandeel, de standen per veld en de bediening met toetsenbord en aanraking.
  Escape sluit het venster en geeft de focus terug aan ⋮. Openen leest alleen opgeslagen
  uitkomsten.
- **Smal scherm.** Op 390 px staan de blokken in één kolom en schuift niets opzij. Passen de
  boekjaren en het voorbehoud niet naast de koers, dan staan zij op een eigen regel.

## Bronproef

Opgeslagen analyses, gelezen op 28 december 2026. Bij elf ondernemingen staat het gemiddelde al
in de uitkomst van Verdienkracht bij 5 jaar.

| Notering | Laatste boekjaar | Gemiddelde | Boekjaren |
|---|---:|---:|---|
| MU.US | 82,9% | 21,5% | 2022–2026 |
| NFLX.US | 30,5% | 21,2% | 2021–2025 |
| GPC.US | 8,8% | 14,7% | 2021–2025, met voorbehoud |
| TTE.PA | 10,8% | 15,3% | 2021–2025, met voorbehoud |
| NKE.US | 14,6% | 18,9% | 2022–2026, met voorbehoud |
| SLIGR.AS | 5,2% | 4,4% | 2021–2022 en 2024 |
| ASML.AS | 37,9% | 36,1% | 2021–2025 |
| GOOGL.US | 30,2% | 28,8% | 2021–2025 |
| SHELL.AS | 9,5% | 11,3% | 2021–2025, met voorbehoud |
| AD.AS | 10,6% | 10,1% | 2021–2025 |
| DIS.US | 9,0% | 5,7% | 2022–2026, met voorbehoud |

Bij Sligro ontbreekt het jaarverslag over 2020 en is het gemiddeld aangewend kapitaal van 2023
niet vast te stellen. Het gemiddelde rust daar op drie jaren.

Bank of America heeft geen opgeslagen gemiddelde. De jaarrendementen op eigen vermogen vóór
belasting zijn 12,51% over 2021, 11,40% over 2022 en 12,62% over 2025. 2023 en 2024 staan open
door een onzekere balans. Met dezelfde regel volgt (12,51 + 11,40 + 12,62) / 3 = 12,2% over
“2021–2022 en 2025”. Deze som is nagerekend voor deze spec en nog geen uitkomst van AIMM.

Alibaba heeft geen jaarcijfers. De vijf voorbehouden zijn die van het scherm van nu; bij Nike
en Genuine Parts luidt de tekst “Het bedrijfsresultaat is afgeleid volgens AIMM.”

De voetregel luidt: “Gemiddeld rendement op aangewend kapitaal (ROCE) over de genoemde
boekjaren. Bij Bank of America Corp: rendement op eigen vermogen vóór belasting. Slotkoersen van
22 tot en met 24 december 2026.”

## Acceptatietest eigenaar

1. Open Mijn aandelen op 1280 × 800 bij 100% zoom, met de lijst van 13 zonder beslissingen.
   Ik zie alle dertien aandelen volledig, elk met de knop ⋮. De knop Beheren is weg.
2. Vergelijk zes aandelen met het scherm. Bij nieuwere data geldt de nieuwe stand.
   Netflix: “21,2%” en “2021–2025”. Micron: “21,5%” en “2022–2026”.
   Genuine Parts: “14,7%” en “2021–2025 · met voorbehoud”.
   Sligro: “4,4%”, “2021–2022 en 2024” en “2025 ontbreekt in de jaarcijfers.”
   Bank of America: “12,2%” en “2021–2022 en 2025”.
   Alibaba: een streep, “geen jaarcijfers” en “Ophalen mislukt, zie details.”
3. Open Verdienkracht van Netflix bij 5 jaar. De tegel Rendement op aangewend kapitaal noemt
   hetzelfde gemiddelde van 21,2% over 2021–2025. Herhaal dit voor Micron met 21,5%.
4. Kies op een proeflijst ⋮ bij een aandeel, dan Verwijderen en bevestig. Het aandeel is weg na
   drie klikken. Annuleer bij een tweede aandeel: het blijft staan en de focus staat op ⋮.
   Wijzig bij een derde de notering.
5. Open ⋮ bij Netflix. Ik lees ISIN, beurs, valuta en industrie, het gemiddelde van 21,2% over
   2021–2025 en het rendement van 30,5% over 2025. Open ⋮ bij Alibaba: ik lees waarom de
   identificatie mislukte en waarom de sector ontbreekt.
6. Klik op de koers van Netflix: Verdienkracht opent. Loop met Tab door de lijst: na elk aandeel
   volgt zijn ⋮. Enter op het aandeel opent het, Enter op ⋮ opent het venster, Escape sluit het.
7. Herhaal stap 1, 4 en 5 op 390 px breed. De blokken staan in één kolom en niets schuift opzij.
