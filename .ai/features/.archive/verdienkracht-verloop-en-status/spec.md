# Verdienkracht — verloop in de tegels, status één keer

**Status:** accepted

## Resultaat

**Zie ik in één scherm hoe de verdienkracht verloopt, en hoe zeker elk cijfer is?**

Verdienkracht geeft bovenaan vier kerncijfers. Nu zijn dat vier blokken tekst met een
getal. Bij Shell staat "afgeleid uit toelichting · geschat" twaalf keer op de pagina, en
de tegel van de kas noemt hetzelfde bedrag twee keer. Na deze stap geldt het volgende.

1. **Elke tegel toont zijn verloop.** Onder het getal staat een minigrafiek over de
   gekozen periode, met het vergelijkingspunt erin. Bij Shell zie ik zonder te lezen dat
   2022 de uitschieter was en dat 2025 tussen de gewone jaren ligt.
2. **Elke tegel heeft één statusregel.** Daarin staat alleen wat het getal, de vergelijking
   of het oordeel begrenst, en elk feit één keer. Marge en rendement melden nu ook dat het
   bedrijfsresultaat is afgeleid.
3. **`≈` staat voor geschat.** Het teken staat vóór elk geschat getal en vóór elke
   uitkomst die erop rust. Elke kaart met `≈` legt één keer uit wat het daar betekent.
4. **De kaart van winst naar kas is lichter.** Bij een antwoord is de titel een vraag. Het kerncijfer
   staat bovenaan en het oordeel per jaar staat onder het jaartal.
5. **Labels in een lijngrafiek raken elkaar niet.**

Er verandert geen getal, geen oordeel en geen reden. De bouwer beslist welke bewerking de
software nodig heeft.

## Uitgangspunt

Deze stap raakt alleen de rapportage in `frontend/app`. Alles wat het beeld nodig heeft,
staat al in de opgeslagen analyse-uitkomst.

| Nodig voor | Staat in de analyse als |
|---|---|
| Verloop van marge en rendement | de waarde per jaar |
| Vergelijkingspunt en uitschieter | het gemiddelde met zijn jaren, en de jaren met sterke invloed |
| Kas en groepswinst per jaar | beide bedragen per jaar |
| Oordeel per jaar en over de periode | meer, minder, gelijk of open, met de reden |
| `≈` | de markering "geschat" per post, saldo, verhouding en verandering |
| "Afgeleid" | de status van het bedrijfsresultaat per jaar en de overige markeringen |
| Voorbehoud bij het rendement | de tekst die nu onder **Let op** in de kaart staat |

Vraagt een onderdeel toch een nieuwe uitkomst van de analyse, dan valt dat onderdeel
buiten deze stap. De bouwer meldt het en bouwt de rest.

## Weergave

Volg het [ontwerp van deze stap](design.md) en de
[schets voor Shell](../../../../docs/ontwerp/verdienkracht-verloop-en-status/shell-5jaar.html).
De vaste keuzes staan in het ontwerp. De bouwer werkt het
[ontwerp van AIMM](../../../../docs/ontwerp/design.md) bij zoals het ontwerp van deze stap beschrijft.

### Tegels

| Regel | Inhoud |
|---|---|
| Naam en periode | Zoals nu. |
| Getal | Zoals nu, met `≈` ervoor als het geschat is. |
| Minigrafiek | De jaren van de gekozen periode. Het nieuwste jaar heeft een vlak in `--page`. Er staan geen waarden bij de punten; het `aria-label` noemt alle jaren en waarden. |
| Vergelijking | Eén zin. Het gemiddelde staat als getal bij zijn streeplijn; de zin noemt het verschil en de jaren: "0,8 procentpunt onder het gemiddelde over 2021–2025". |
| Status | Eén regel met een gestreepte streep links. |
| Verwijzing | Zoals nu. |

| Tegel | Minigrafiek |
|---|---|
| Operationele marge | Lijn met een dicht punt in het nieuwste jaar. Het gemiddelde is een streeplijn met "gem. 11,1%". Een jaar dat de analyse als uitschieter meldt, draagt zijn jaartal. |
| Rendement op aangewend kapitaal | Hetzelfde. |
| Kas na leases en rente / groepswinst | Per jaar een punt voor de kas en een streep voor de groepswinst, verbonden door een lijntje. Bij een open conclusie is het punt open. Onder het beeld staat "punt is kas, streep is winst". |
| Kas na leases en rente | Verbind opeenvolgende jaren alleen bij dezelfde valuta, activiteitenbasis en ontbrekende betalingen. Een geschat jaar krijgt een open punt en de lijn naar dat punt is gestippeld. |

**De statusregel** bevat alleen wat het getal, de vergelijking of het oordeel begrenst.
Vermeld hoe het getal is vastgesteld, ontbrekende of uitgesloten jaren, beperkt
vergelijkbare jaarovergangen, betalingen die nog niet zijn afgetrokken, een eventuele
grens en een open conclusie met haar reden.
Bij de marge blijven de jaren en de reden van een omzetvoorbehoud zichtbaar.
Elk feit staat er één keer. Bij het rendement staat "voorbehoud, zie de kaart" zodra de
kaart een voorbehoud heeft. De twee bedragen achter een verhouding en niet in te delen
ontvangsten bij een conclusie die standhoudt, staan in de kaart en niet in de tegel.

### Kaart van winst naar kas

| Onderdeel | Inhoud |
|---|---|
| Titel | "Wordt de winst ook kas?" als minstens één getoond jaar "meer kas", "minder kas" of "gelijk" laat zien. Anders blijft "Van winst naar kas" staan. De verwijzing `#kas` blijft werken. |
| Kerncijfer | Opgebouwd als een tegel: naam en periode, het getal groot, het oordeel, de twee bedragen. |
| Waterval | Elke naam op één regel. De status staat niet meer onder de naam; een geschat bedrag draagt `≈`. |
| Kas en groepswinst per jaar | Onder elk jaartal staat het oordeel: "meer kas", "minder kas", "gelijk" of "open". De regels per groep jaren eronder vervallen. |
| Jaren opgeteld | De balk blijft. De legenda is één regel met naam en aandeel per deel. |
| Uitleg van `≈` | Eén regel onder de beelden: welke post is geschat, waaruit, en dat dit ook geldt voor wat erop rust. |
| Open conclusie | Eén regel per reden, met de jaren waarvoor zij geldt en het bedrag. |
| Definitie | Achter **Bekijk bedragen**, als eerste alinea. |

Lege vakken, grenzen en "vóór leasebetalingen" blijven werken zoals nu.

### `≈` en de lijngrafieken

- `≈` staat vóór elk geschat getal in tegels, kerncijfers, staven en legenda's. In een
  lijn zegt de stippellijn of het open punt hetzelfde; daar staat geen `≈` bij elk punt.
- Het kerncijfer van de herinvestering toont `≈` in plaats van "· geschat".
- **Bekijk bedragen** en elk `aria-label` houden het woord "geschat".
- In de grafieken van rendement en herinvestering gelden de regels voor labels uit het
  [ontwerp](design.md#vaste-keuzes).

## Wanneer het beeld onvolledig is

Ontbrekend is geen nul. Wat vaststaat, blijft staan.

| Situatie | Wat ik zie | Voorbeeld in de broncache |
|---|---|---|
| Een jaar ontbreekt | De lijn stopt en begint opnieuw. De statusregel noemt het jaar. | Sligro: rendement 2023 |
| Minder dan twee jaren met een waarde | Geen minigrafiek. De andere regels blijven. | Sligro: kas / groepswinst |
| Het getal ontbreekt | "Ontbreekt" met de reden, één keer. | Sligro: kas na leases en rente 2024 |
| Een jaar telt niet mee of heeft alleen een grens | Het jaar heeft geen punt. De statusregel noemt het. | Netflix 2021, ASML 2021–2023 |
| Het bedrag is vóór een betaling | De statusregel noemt de betaling één keer, met de betrokken jaren als het om een deel van het verloop gaat. | Shell bij tien jaar, Netflix, ASML |
| Conclusie open | Open punt, en de reden één keer in de statusregel. | ASML, Shell 2025 |
| Geen gemiddelde | Geen streeplijn. De vergelijking noemt de reden van de analyse. | Niet gezien |
| Niets geschat in een tegel of kaart | Daar staat geen `≈` en geen uitleg ervan. | Ahold Delhaize bij vijf jaar, de tegels en de kaart van winst naar kas |

Bij tien jaar blijft elke minigrafiek leesbaar. Op een telefoon staan de tegels onder
elkaar en verdwijnt geen regel.

## Bronproef

Zo stonden de tegels op 22 december 2026 op het scherm van de ontwikkelomgeving, bij vijf
jaar en uit de gedeelde broncache. Bedragen in miljoenen.

| Aandeel | Marge | Rendement | Kas / groepswinst | Kas na leases en rente |
|---|---|---|---|---|
| Shell · USD | 10,3% · 0,8 onder 11,1% · piek 2022 | 9,5% · 1,8 onder 11,3% · piek 2022 | 105,0% · meer kas · geschat | 16.507 · −11.252 (−41%) · geschat · conclusie open |
| Ahold Delhaize · EUR | 3,8% · gelijk aan 3,8% | 10,6% · 0,5 boven 10,1% | 92,9% · minder kas | 2.378 · +208 (+10%) · meer kas |
| Sligro · EUR | 1,5% · 0,2 boven 1,3% · 2020 ontbreekt | 5,2% · 0,7 boven 4,4% · 2020 en 2023 ontbreken | Ontbreekt | Ontbreekt |
| Netflix · USD | 29,5% · 6,4 boven 23,1% | 30,5% · 9,3 boven 21,2% | 84,2% over 2022–2025 · minder kas · vóór aflossing van financiële leases | 9.461 · +2.539 (+37%), alleen de bekende posten |
| Disney · USD | 14,7% · 4,5 boven 10,2% | 9,0% · 3,3 boven 5,7% | 102,1% over 2023–2026 · meer kas | 10.540 · +509 (+5%) · minder kas |
| ASML · EUR | 36,9% · 1,1 boven 35,8% | 37,9% · 1,8 boven 36,1% | 112,2% over 2024–2025 · conclusie open | 11.437 · +2.047 (+22%), alleen de bekende posten · conclusie open |

Shell per jaar, 2021–2025:

| Reeks | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|
| Marge | 8,5% | 16,6% | 9,7% | 10,5% | 10,3% |
| Rendement | 7,3% | 20,0% | 9,7% | 9,9% | 9,5% |
| Kas na leases en rente | 17.723 | 38.487 | 23.141 | 27.759 | 16.507 |
| Oordeel kas tegenover winst | open | minder | meer | meer | open |

De groepswinst van Shell per jaar staat in **Bekijk bedragen**; in 2025 is zij 18.119.
Bank of America heeft geen tegels en verandert niet.

## Acceptatietest eigenaar

Open **Verdienkracht** bij vijf jaar.

1. **Shell, tegels.** Elke tegel heeft een minigrafiek. Bij marge en rendement steekt 2022
   boven de streeplijn uit en draagt het zijn jaartal. De tegels van de kas tonen
   **≈ 105,0%** en **≈ 16.507**. In de derde tegel zijn de punten van 2021 en 2025 open.
   De vierde tegel toont **≈ −11.252 (≈ −41%)** en noemt de 2.625 miljoen USD één keer.
2. **Shell, status.** Bij de marge staat "afgeleid volgens AIMM". Bij het rendement staat
   ook "voorbehoud, zie de kaart". Bij de getallen vervalt het losse
   statuswoord "geschat" buiten **Bekijk bedragen**. Het blijft in de uitleg van `≈`
   en in de naam en reeksaanduiding van de vervangingsbehoefte.
3. **Shell, kaart.** De titel is "Wordt de winst ook kas?". Onder de jaren staat open,
   minder kas, meer kas, meer kas, open. In de waterval staat elke naam op één regel.
4. **Shell, rendement.** Bij 2023 staat één label "9,7%" en geen label ligt over een punt
   of lijn. In de herinvestering staat "19.000" los van de as.
5. **Ahold Delhaize.** In de tegels en de kaart van winst naar kas staat geen `≈` of
   "afgeleid". De derde tegel toont 92,9% en "Minder kas dan winst". De 598 miljoen EUR
   staat alleen in de kaart. Bij herinvestering staat **≈ +338** miljoen EUR per jaar
   over 2021–2025 met "afgeleid uit tabel".
6. **Sligro.** De lijn van het rendement is bij 2023 onderbroken. De derde en vierde
   tegel tonen "Ontbreekt" zonder minigrafiek, en de reden staat er één keer.
7. **Netflix en ASML.** "Vóór aflossing van financiële leases" en "Conclusie open: de
   leasebetalingen en betaalde rente ontbreken" staan elk één keer in hun tegel.
8. **Shell, tien jaar.** De vierde tegel vermeldt "vóór leasebetalingen (2019–2020)".
   De lijn tussen 2019 en 2020 is doorgetrokken. Tussen 2020 en 2021 is ze onderbroken.
   Vanaf 2021 zie ik open punten en een stippellijn. Bekijk Shell ook op een telefoon en in donker.

Vergelijk bij Shell en Ahold Delhaize elk getal in de tegels met de tabel hierboven.
Controleer dat het tabblad **Prijs** en Bank of America gelijk blijven.

## Buiten deze stap

- **Een andere vergelijking dan het gemiddelde.** Bij Shell ligt 2025 zonder de piek van
  2022 boven het gemiddelde. Een middelste waarde vraagt een nieuwe uitkomst van de analyse.
- **Een tegel voor de herinvestering** en **dezelfde jaarkolommen in alle kaarten.**
- **Een kortere tekst van het voorbehoud bij het rendement.** De analyse levert één tekst;
  de tegel verwijst ernaar.
- **Het tabblad Prijs, banken en verzekeraars.** Hun weergave verandert niet.
- **Elke berekening.** Zie [Uitgangspunt](#uitgangspunt).
