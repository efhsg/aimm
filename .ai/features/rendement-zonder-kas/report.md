# Rendement zonder kas: bouwverslag

## Resultaat

De rendementskaart op **Verdienkracht** toont een extra lijn *Rendement zonder kas*. Staat vast dat het rendement daalde of steeg
terwijl het kapitaal groeide, dan staat die conclusie boven de grafiek. In elk ander geval staat er één regel onder.

- **Analyse beslist.** [zonderkas.py](../../../backend/aimm/analyse/zonderkas.py) berekent de lijn, de grenzen en de conclusie en levert de zinnen.
  Is de kas alleen als maximum bekend, dan rekent zij elke combinatie van uitersten door. De conclusie telt alleen als alle combinaties hetzelfde zeggen.
- **Eén kasbedrag.** De kas komt uit de weerbaarheidskaart. Die leest nu ook de kas van het jaar vóór de reeks, nodig als beginstand van het eerste jaar.
- **Rapportage toont.** [rendement.tsx](../../../frontend/app/verdienkracht/rendement.tsx) tekent de lijn en zet dezelfde uitkomst in de tabel,
  de schermlezertekst, het cijferpakket en de dialoog.
- **Analyseversie 61.** Eerder opgeslagen uitkomsten blijven leesbaar; zij tonen de lijn pas na een nieuwe analyse.

## Bewijs

Leveringen uit de gedeelde broncache, in Chromium op 1280 en 375 px, bij 5 en 10 jaar.

| Proef | Uitkomst |
|---|---|
| Alphabet | 55,9% → 40,9%, kapitaal +124%, resultaat +64%, met *Let op*. Bestaand rendement 28,2% en 30,2%. Bij 10 jaar dezelfde conclusie |
| Ahold Delhaize | Geen conclusie boven de grafiek; eronder: het hangt af van het gekozen jaar |
| Genuine Parts | Hoogstens 17,1% → hoogstens 9,2%, kapitaal +36% tot 60%, resultaat −17%. Lijn, tabel en tekst zeggen *hoogstens* |
| Iberdrola | Geen conclusie: 2024 is open, 2021–2022 en 2022–2023 zijn beperkt vergelijkbaar |
| Shell | Geen extra kapitaal: −6%, resultaat +24% |
| Apple, 375 px | Lijn tot 101,4%; alle waarden leesbaar, geen overlappende labels |
| Bekijk bedragen en Herkomst, Genuine Parts 2025 | Kas begin 479,991 en eind 477,179, gemiddeld kapitaal minstens 10.403,995 miljoen USD, rendement hoogstens 9,23%, tot de SEC-posten te volgen |
| Cijferpakket en *Wat stuur ik mee?*, Genuine Parts | Dezelfde lijn, grenzen, conclusie en *Let op* |
| Oude tegenover nieuwe analyse, 37 leveringen | Geen bestaande waarde gewijzigd; alleen versienummer en nieuwe velden |

De uitkomsten in de tabel van de spec zijn voor alle genoemde ondernemingen nagerekend en kloppen.

Geslaagd: `test_zonderkas.py`, `test_weerbaarheid.py` en `test_verdienkracht.py` (85 tests), `architectuur.sh` en `tsc --noEmit`.
Nieuw is één test, voor de risico's die in de grafiek niet opvallen: een ander gekozen jaar, kas als maximum en een breuk in de reeks.

Herhalen: `sh scripts/klaarzetten.sh GOOGL.US AD.AS GPC.US AAPL.US SHEL.LSE` en open **Verdienkracht**. Iberdrola staat in de lijst `proef-09k-28`.

## Afwijking van de spec

Genuine Parts bij 10 jaar: de spec noemt de lijn open in 2018–2020. Zij is open in 2017–2020. In 2017–2019 is het gemiddelde kapitaal
zelf niet vast te stellen en ontbreekt ook het bestaande rendement, net als vóór deze stap. Alleen in 2020 is de oorzaak dat de balans
de voortgezette activiteiten telt en de kas de hele groep.

## Grenzen

- De volledige testset, `check.sh` en `opslagcontrole.sh` zijn in deze stap niet gedraaid.
- Niet beproefd: een echte schermlezer, Firefox en Safari, en een antwoord van een echte specialist.
- Op 375 px bij 5 jaar valt het einde van het bijschrift bij de omloop buiten beeld. Die regel is in deze stap niet gewijzigd.
