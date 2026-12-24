# Verslag bouw 11 — Komt de groei bij mij als aandeelhouder aan?

## Resultaat

Op **Verdienkracht** staat bij een reguliere onderneming, direct onder de groei van omzet tot winst, de kaart
"Komt de groei bij mij als aandeelhouder aan?" met de keten, mijn deel per aandeel per boekjaar en de inkoop als deel
van de winst. Eén conclusie, één regel **Let op**, één herkomstregel, **Bekijk bedragen** en **Herkomst**. Het
cijferpakket bevat dezelfde uitkomsten als tekst. De kaart over de groei van omzet tot winst verwijst naar deze kaart.

| Beslissing | Plek |
|---|---|
| Winst voor aandeelhouders, teller, gemeld aantal, XBRL-marges en het bewijs uit het verloop van het eigen vermogen, uit de publicatie van de winst per aandeel | `backend/aimm/normalisatie/ondernemingen/aandeelhouders.py` |
| Winst voor gewone aandeelhouders volgens 07g, nu gedeeld | `winst` in `backend/aimm/normalisatie/boekwaarde/opbouw.py` |
| Kolommen en mutaties die bij dat bewijs meetellen | groep `vermogensverloop` in `backend/aimm/normalisatie/tabellen/` |
| Methode, grondslag, sluitcontrole, inkoopmaat, conclusie en voorbehoud | `backend/aimm/analyse/kapitaalallocatie.py` |
| Weergave | `frontend/app/verdienkracht/kapitaalallocatie.tsx` |

`PUBLICATIEKEUZE` is 120 en `ANALYSEVERSIE` 29, zodat opgeslagen uitkomsten opnieuw worden berekend.

## Aannames die niet klopten

Eerdere versies lieten op deze plekken een kenmerk van een deel voor het geheel gelden, of lieten een rekenkundig sluitende
uitkomst ontbrekend bronbewijs opvangen.

| Aanname | Waar zij besliste | Nu |
|---|---|---|
| Een eenheid heeft altijd een voorvoegsel | SEC-lezer: aantal aandelen en de noemer van de winst per aandeel, ook bij kwartaalcijfers | Eén functie leest elke QName met zijn XML-namespace; zonder voorvoegsel geldt de standaardnamespace |
| Zonder opgegeven nauwkeurigheid mag de aansluiting ruimte lenen van de nullen in het bedrag | `_sluit` | De aansluiting gebruikt alleen opgegeven marges. De ruimere schatting telt nog alleen voor een onzekerheidsgrens |
| Sluit elk jaar, dan is de verandering verklaard | `_conclusie` bij grof afgeronde aantallen | `_rest` laat de verklaring open als meer dan een tiende van de verandering onverklaard blijft |
| Een ontbrekende mutatie is nul | `_verloop` | De jaarwinst staat als mutatie in de reserves en elke kolom heeft een gemelde mutatie over het hele jaar |
| Een passende som bewijst dat winst en winst per aandeel bij elkaar horen | `_sluit` bij gemelde aantallen | `_grondslag` beslist in begin- en eindjaar vóór elke som. Ook tegenstrijdige bedragen en het begrip voor de hele groep tellen als resultaat uit beëindigde activiteiten |
| Eén afronding geldt voor het hele jaar | teller, moederwinst, gemeld aantal, winst per aandeel | Elk bronbedrag houdt zijn eigen XBRL-marge. De marges van alle termen tellen op, ook van een aftrek |
| De valuta van de winst geldt ook voor de inkoop | jaarbedrag, som, maat, grafiek, tabel, tekst en **Bekijk bedragen** | De inkoop heeft een eigen valuta per jaar. Een som of percentage vraagt één valuta; anders staat de code bij elk bedrag met de reden |
| Een afrondingsinterval past ook bij een bovengrens | analyse en **Herkomst** | Bij "hoogstens" bestaat geen ondergrens meer |
| Zonder teller blijft de moederwinst altijd onzeker | `_teller` | `_verloop` levert het bewijs als alles sluit, anders blijft het voorbehoud |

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
- Proeven op de grens van een conclusie: 14 miljoen winst met 1.000 → 900 miljoen aandelen, 0,01 → 0,02 per aandeel en
  een resultaat uit beëindigde activiteiten laat de verklaring open. 20 − 10 en 20 − 12 miljoen bij 2,00 per aandeel is
  onbeslist. Inkoop in EUR en USD geeft geen som en geen percentage.
- Nike 2026: 1.481 miljoen aandelen met `decimals="-5"` en eenheid `shares` zonder voorvoegsel geeft ±50.000. In alle
  begin- en eindjaren met een gemeld aantal komen de marges nu uit het verslag. Van elke verklaarde verandering per
  aandeel blijft hooguit 0,6% onverklaard.
- 10 miljoen aandelen, 21 miljoen gelijkblijvende winst en 2,00 → 2,10 per aandeel laat de verklaring open, ook als het
  verslag voor het aantal ±500.000 opgeeft.
- Twee gelijke balansuitsplitsingen van 100 miljoen gewoon kapitaal en 50 miljoen reserves met 25 miljoen jaarwinst,
  zonder gemeld verloop, geven geen bewezen teller.
- Het verloop van het eigen vermogen bewijst de teller bij Apple (2021–2026) en Netflix (2018 en 2020). Bij Netflix 2022
  meldt één kolom geen verloop; dat jaar houdt daarom het onzekere tellerbewijs. Het aantal is daar gemeld, dus de kaart verandert niet. Alphabet
  houdt `≈`: haar verloop bevat een eigen post voor ingehouden belasting op aandelen. De tabel hierboven verandert niet.
- TotalEnergies 2024 toont hoogstens 2.355,5 miljoen, met de zin dat afronding die bovengrens tot 2.357,3 kan verhogen en
  dat het werkelijke aantal lager kan zijn.
- Het cijferpakket noemt de reden per open jaar: bij Netflix de inkoop van 2016–2018, bij Ford de winst voor
  aandeelhouders over 2016–2022 en 2025.
- Backendtests, `tsc`, `scripts/architectuur.sh` (A1–A5) en `scripts/opslagcontrole.sh` (35 van 35) slagen.
- Schermproef in de eigen testomgeving: vijf en tien jaar, 1280 en 390 pixels, **Herkomst** en cijferpakket. Sligro,
  Netflix, Micron, Philip Morris en Ford staan niet in de standaardlijst; hun echte analyse-uitkomst is daarvoor in de
  browser ingevoegd.
- `backend/tests/test_kapitaalallocatie.py` bewaakt dat een bovengrens, een marge zonder richting, bedragen die niet bij
  elkaar horen, gemengde valuta en een verloop dat ontbreekt of niet sluit geen conclusie geven, en dat de lezer
  eenheden zonder voorvoegsel met hun nauwkeurigheid behoudt.

## Afwijking en resterende risico's

- **Bewijs uit het verloop is bewust streng.** Een eigen kolom of mutatie, algemeen agio of een som die niet precies sluit
  laat het voorbehoud staan. In de Europese verslagen in de cache staat het kapitaal onder `IssuedCapitalMember`, dat de
  soort niet noemt; daar slaagt het bewijs dus niet. Dat deel is alleen met een nagebouwd verslag beproefd.
- **Aandelenbeloningen die meedelen in de winst** hebben geen kolom in het eigen vermogen. Meldt een verslag daarvoor geen
  XBRL-bedrag, dan kan de bewezen teller iets te hoog zijn. Bij gemelde aantallen maakt de sluitcontrole een verschil
  buiten de afronding zichtbaar.
- **Aanwijzing voor andere instrumenten.** Een overige uitkering telt alleen als zij het eigen vermogen van de moeder
  verandert. Zo blijft Air Liquide (gratis aandelen, een verschuiving binnen het vermogen) buiten beeld. De
  hybride leningen van Iberdrola zijn in de XBRL niet als zodanig verankerd en geven geen "hoogstens".
- **Afronding zonder opgave.** Oudere dossiers en bedragen met de opgave "exact" hebben geen bruikbare marge. Voor een
  onzekerheidsgrens telt dan de eenheid uit de nullen, hooguit een miljoen; de aansluiting krijgt geen ruimte. Zo'n jaar
  kan daardoor openblijven terwijl het verslag wel klopt. In de broncache komt dat bij geen begin- of eindjaar voor.
- **Open door bestaande bronkeuzes.** Iberdrola en Air Liquide door een onzekere aandelenbasis, NextEra door de open omzet.
- Een resultaat uit beëindigde activiteiten in begin- of eindjaar en een wisselende valuta bepaalden in de broncache
  nergens de uitkomst en zijn alleen met nagebouwde invoer beproefd. Een negatieve winstsom is niet beproefd.

## Architectuur

Er is geen conflict met de architectuur. Zou de gedeelde bepaling van 07g voor banken en ondernemingen uiteenlopen, dan
is de eenvoudigste remedie een eigen tabel met begrippen per model en niet een tweede bepaling.
