# Verslag bouw 11 — Komt de groei bij mij als aandeelhouder aan?

## Resultaat

Op **Verdienkracht** staat bij een reguliere onderneming, direct onder de groei van omzet tot winst, de kaart
"Komt de groei bij mij als aandeelhouder aan?" met de keten, mijn deel per aandeel per boekjaar en de inkoop als deel
van de winst. Eén conclusie, één regel **Let op**, één herkomstregel, **Bekijk bedragen** en **Herkomst**. Het
cijferpakket bevat dezelfde uitkomsten als tekst. De kaart over de groei van omzet tot winst verwijst naar deze kaart.

| Beslissing | Plek |
|---|---|
| Winst voor aandeelhouders, teller, gemeld aantal en aanwijzing voor andere instrumenten, uit de publicatie van de winst per aandeel | `backend/aimm/normalisatie/ondernemingen/aandeelhouders.py` |
| Winst voor gewone aandeelhouders volgens 07g, nu gedeeld | `winst` in `backend/aimm/normalisatie/boekwaarde/opbouw.py` |
| Methode, marges, sluitcontrole, inkoopmaat, conclusie en voorbehoud | `backend/aimm/analyse/kapitaalallocatie.py` |
| Weergave | `frontend/app/verdienkracht/kapitaalallocatie.tsx` |

`PUBLICATIEKEUZE` is 118 en `ANALYSEVERSIE` 27, zodat opgeslagen uitkomsten opnieuw worden berekend.

## Bewijs

Herhaalbaar met de gedeelde broncache: Ahold Delhaize en TotalEnergies uit de lijst `loop-65`, Sligro uit het register.

| Onderneming | Winst | Mijn deel | Per aandeel | Aantal in miljoenen |
|---|---:|---:|---:|---|
| Ahold Delhaize 2021 → 2025 | +0,8% | ≈ +14,3% | +15,2% | ≈ 1.035,0 → ≈ 905,6 |
| Shell 2021 → 2025 | −11,3% | ≈ +31,5% | +16,7% | ≈ 7.821,4 → ≈ 5.945,7 |
| Alphabet 2021 → 2025 | +73,8% | ≈ +10,8% | +92,7% | ≈ 13.553,1 → 12.226,6 |
| Netflix 2021 → 2025 | +114,6% | +4,8% | +125,1% | 4.553,7 → 4.343,9 |
| Disney 2022 → 2026 | +214,8% | +3,9% | +227,3% | 1.827 → 1.759 |
| ASML 2021 → 2025 | +66,5% | +5,5% | +75,7% | 410,4 → 388,9 |
| Micron 2022 → 2026 | +878,1% | −1,8% | +859,1% | 1.122 → 1.143 |
| Philip Morris 2021 → 2025 | +24,6% | +0,1% | +24,5% | 1.559 → 1.558 |
| Sligro 2021 → 2024 | ≈ +20,0% | tussen −6,4% en +6,8% | ≈ +20,0% | ≈ 44,4 → ≈ 44,4 |
| TotalEnergies 2021 → 2025 | −18,1% | open | −2,4% | 2024: hoogstens 2.355,5 |

- De jaarbedragen, de inkoop en de periodesommen van deze ondernemingen zijn gelijk aan de bronproef in de spec.
- In alle 37 leveringen zijn de bestaande genormaliseerde velden gelijk aan die van vóór de wijziging.
- Backendtests, `tsc`, `scripts/architectuur.sh` (A1–A5) en `scripts/opslagcontrole.sh` (35 van 35) slagen.
- Schermproef in de eigen testomgeving: vijf en tien jaar, 1280 en 390 pixels, **Herkomst** en cijferpakket. Sligro,
  Netflix, Micron, Philip Morris en Ford staan niet in de standaardlijst; hun echte analyse-uitkomst is daarvoor in de
  browser ingevoegd.
- Eén nieuwe regressietest, `backend/tests/test_kapitaalallocatie.py`: een bovengrens, een marge zonder richting of
  tellers die niet bij elkaar horen, mogen geen conclusie geven.

## Afwijking en resterende risico's

- **Niet gebouwd: bewijs uit het verloop van het eigen vermogen.** De spec laat de moederwinst ook gelden als dat verloop
  alleen gewoon kapitaal toont. Philip Morris laat zien dat dit niet waterdicht is: aandelenbeloningen nemen 26 miljoen
  USD van de winst, zonder eigen kolom. Zulke jaren houden daarom `≈` en het voorbehoud. In de cache zou alleen Alphabet
  anders uitkomen; `≈` is daar wat de bronproef en acceptatiestap 8 verwachten. Dit is een keuze voor Erwin als `≈`
  in de praktijk te vaak verschijnt.
- **Aanwijzing voor andere instrumenten.** Een overige uitkering telt alleen als zij het eigen vermogen van de moeder
  verandert. Zo blijft Air Liquide (gratis aandelen, een verschuiving binnen het vermogen) buiten beeld. De
  hybride leningen van Iberdrola zijn in de XBRL niet als zodanig verankerd en geven geen "hoogstens".
- **SEC-afronding.** Companyfacts geeft geen nauwkeurigheid. De eenheid volgt, zoals bij de groei, uit de nullen van de
  bedragen en is hooguit een miljoen.
- **Open door bestaande bronkeuzes.** Iberdrola en Air Liquide door een onzekere aandelenbasis, NextEra door de open omzet.
- Een resultaat uit beëindigde activiteiten in begin- of eindjaar en een negatieve winstsom zijn niet met een
  afzonderlijke bronproef beproefd.

## Architectuur

Er is geen conflict met de architectuur. Zou de gedeelde bepaling van 07g voor banken en ondernemingen uiteenlopen, dan
is de eenvoudigste remedie een eigen tabel met begrippen per model en niet een tweede bepaling.
