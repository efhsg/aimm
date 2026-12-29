# Eén vorm voor een cijfer · verslag

## Resultaat

De kaart **Herinvestering** leest elk cijfer met zijn naam, status, grens en voorbehoud uit de analyse-uitkomst. Kaart, grafiek, cijferpakket,
gesprek en openingsvraag gebruiken hetzelfde cijfer. Voor de belegger blijft alles gelijk, op één verbetering na: in de grafiek van ASML en
Sligro stond bij de bruto kasinvesteringen "gerapporteerd". Daar staat nu "afgeleid uit meerdere posten", zoals bij de bedragen zelf.

## Hoe het werkt

- [cijfer.py](../../../backend/aimm/analyse/cijfer.py) beschrijft de vorm en al haar velden. `reeks` bevat wat voor elk punt van een reeks geldt.
- [herinvestering.py](../../../backend/aimm/analyse/herinvestering.py) vult per jaar drie cijfers en per periode de reeksen en drie gemiddelden.
  De status komt nog steeds uit `vaststelling.py`; de aparte regels voor deze kaart zijn daar vervallen.
- [herinvestering.tsx](../../../frontend/app/verdienkracht/herinvestering.tsx) kiest alleen opmaak, volgorde en afronding. `herinvesteringscijfers`
  geeft de cijfers aan pakket en gesprek, zonder de weergave terug te lezen. De weergave zegt alleen nog waar een cijfer staat.
- De andere 15 kaarten lopen via de bestaande weg.
- De analyseversie gaat van 44 naar 45. Uitkomsten worden bij gebruik opnieuw berekend.

Een status in een herkomstblok gaat over de bronposten en is niet de status van het cijfer. Dat blok is gedeeld met de andere kaarten en is daarom
niet gewijzigd. Bij een open bedrag staat de reden bij het cijfer en in dat blok; beide komen uit dezelfde toekenning.

## Bewijs

Vergeleken zijn de startversie en deze versie, beide opnieuw berekend uit dezelfde kopie van de opgeslagen gegevens, voor alle 12 aandelen daarin
en over 5 en 10 jaar.

| Vergelijking | Uitkomst |
|---|---|
| Alle cijfers: tekst, toelichting en schattingsmerk | 17.165 gelijk, waarvan 441 van Herinvestering |
| Volledige tekst van het cijferpakket | gelijk voor elk aandeel en elke periode |
| Alle kaarten op 760 px, Herinvestering ook op 1040, 600 en 335 px | gelijk, behalve de reeksstatus bij ASML en Sligro |
| Openingsvragen | gelijk. Alleen bij Bank of America verschilt de tekst voor Herinvestering, een kaart die daar niet bestaat |
| Rest van de analyse-uitkomst | gelijk, op het versienummer na en één afgeleide reden bij Sligro die nergens meer wordt gelezen |

| Aandeel, boekjaar | Investeringen | Vervangingsbehoefte | Verschil |
|---|---|---|---|
| Ahold Delhaize 2025, EUR | 2.564 · gerapporteerd | 2.186 · afgeleid uit tabel · geschat | 378 · afgeleid uit tabel · geschat |
| Disney 2026, USD | 8.698 · gerapporteerd | hoogstens 4.419 · geschat | minstens 4.279 · geschat |
| Sligro 2024, EUR | minstens 52 · afgeleid uit meerdere posten | open, met reden | open, met reden |

Bedragen in miljoenen, zoals in het cijferpakket. Op de kaart staat "gerapporteerd" in de grafiek en bij de herkomst, niet in de lijst met bedragen.
Dat was op de startversie ook zo. Bank of America heeft geen kaart Herinvestering.

**Proef in twee richtingen** bij Ahold Delhaize, Shell, Disney en Sligro, over 5 en 10 jaar. Per richting zijn 171 cijfers getoetst: 147 jaarcijfers
en 24 gemiddelden. Van die gemiddelden hebben er 12 een bedrag (Ahold Delhaize en Shell) en zijn er 12 open met reden.

- **Weg.** Zonder naam, status, merk, grens, formule en voorbehoud in de uitkomst toont geen lezer ze nog. Van "≈", "≤", "≥", "minstens",
  "hoogstens", "geschat" en "voorbehoud" blijft nul over. Wel blijven de gegevens van de bronposten staan, zoals "zoals gerapporteerd" bij een XBRL-feit.
- **Erbij.** Elk kenmerk kreeg een eigen herkenbaar woord. Op kaart (760 en 335 px), in pakket, cijferlijst en openingsvraag staat geen kenmerk
  minder vaak dan op de startversie, ook niet bij een reeks als geheel.

**In de browser** (1280 en 375 px) past de kaart van Ahold Delhaize en ASML zonder overloop of afgesneden tekst. In een nagespeeld gesprek met een
nagebootste modeldienst werden tien bedragen van Herinvestering bevestigd en op de kaart bij de juiste waarde aangewezen.

**Eerdere gesprekken.** Alle 19 vastgelegde gespreksbases in de kopie geven: "Deze versie van AIMM kan de vastgelegde vorm niet lezen. Stap over op
de cijfers van nu of begin een nieuw gesprek." Geen bedrag verschijnt als ontbrekend.

De backendtests, de typecontrole en de architectuurcontrole slagen. De opslagcontrole verwerkt 37 van 37 leveringen zonder fout.
Eén bestaande test is omgezet naar de nieuwe vorm. Zij bewaakt dat de
vervangingsbehoefte een schatting blijft als het verschil open is. Twee andere tests kregen de periode in hun invoer. Er is geen test bijgekomen.

## De vorm bij andere cijfers

Gevuld met `cijfer(…)` uit de opgeslagen uitkomsten. De kaarten zelf zijn niet gewijzigd.

| Veld | Omzetgroei Ahold Delhaize | Winstomslag Shell | Koers / winst Bank of America |
|---|---|---|---|
| `begrip` | Groei netto-omzet | Verandering winst per aandeel | Koers / winst |
| `periode` | van 2021 (2021-01-04 t/m 2022-01-02) tot 2025 (2024-12-30 t/m 2025-12-28) | van 2020 tot 2025 | 2025, eind 2025-12-31 |
| `peildatum` | – | – | 2026-12-28 |
| `waarde` en `eenheid` | 22,157… % | geen | 12,396… keer |
| `woorden` | – | van verlies naar winst | – |
| `status` | berekend | berekend | berekend |
| `herkomst.invoer` | netto-omzet 2021 en 2025 | winst per aandeel 2020 (−2,78 USD) en 2025 (3,00 USD) | koers 47,23 USD en winst per aandeel 2025 3,81 USD |

| Shell op koersdag 2021-12-28 | Slotkoers | Koers / winst |
|---|---|---|
| `periode` | – | 2020 |
| `waarde` of `woorden` | 19,484 EUR per aandeel | niet zinvol |
| `reden` | – | Over 2020 is er verlies per aandeel. Koers / winst is dan niet zinvol. |

Door deze voorbeelden kent de vorm een begin- en eindperiode, een peildatum naast het boekjaar, een uitkomst in woorden en `per` naast de eenheid.
`invoer` verwijst naar de cijfers met een pad en zo nodig een jaar; de bedragen hierboven staan op die plaats in de uitkomst.

## Wat open blijft

- **Eerdere gesprekken worden onleesbaar.** Dat geldt voor de vastgelegde cijfers van alle gesprekken van vóór deze versie, ook zonder Herinvestering.
  De versiegrens geldt voor de hele uitkomst. De spec staat dit toe.
- **Eén telverschil met de bronproef.** Die telt per periode drie cijfers meer (7.455 en 9.716, tegenover 7.452 en 9.713). Zij is gemeten op een oudere
  `main`. De oorzaak is niet uitgezocht; start en resultaat zijn hier op dezelfde gegevens vergeleken.
- **Verschillende statussen in één reeks** komen bij deze 12 aandelen niet voor. De reeks zegt dan "deels …"; dat is niet met echte gegevens beproefd.
- Sligro en Disney staan niet in de standaardlijst van de testomgeving. Hun kaarten zijn vergeleken als weergegeven HTML, niet in de browser.
