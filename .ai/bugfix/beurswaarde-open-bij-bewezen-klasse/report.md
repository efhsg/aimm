# Beurswaarde blijft open terwijl het aantal aandelen na te rekenen is

## Symptoom

Ahold Delhaize (AD.AS), tabblad Prijs. AIMM toont geen beurswaarde, kasrendement en
uitkeringsrendement, met als reden: "Niet bewezen dat er één soort aandelen uitstaat." Ook de
tabel van [Vereiste groei](../../features/13-vereiste-groei/spec.md) blijft daardoor leeg. Bij onder
meer ASML, Disney en Micron gebeurt hetzelfde.

De belegger mist zo de prijs van het hele bedrijf, terwijl koers, aantal en kas bekend zijn. Er
staat nergens een verkeerd bedrag.

## Oorzaak

AIMM stelt een strengere vraag dan de beurswaarde nodig heeft. Zij eist bewijs dat er één soort
aandelen uitstaat. In Europa telt daarvoor alleen een van enkele Engelse zinnen
([`enige_soort`](../../../backend/aimm/normalisatie/lezers/toelichting.py),
[`_klassen`](../../../backend/aimm/normalisatie/lezers/jaarverslag.py)), in de VS een gemeld aantal
van nul preferente aandelen. Een andere taal of formulering laat de beurswaarde open.

Dat was een bewuste keuze in [07 · Huidige prijs](../../features/.archive/07-huidige-prijs/implementation/report.md):
"100% gewone aandelen" sluit klassen A en B niet uit. Dat bezwaar klopt. Meer zinnen herkennen lost
het niet duurzaam op, want de formulering verschilt per bedrijf, taal en jaar.

Voor de beurswaarde telt een andere vraag: **is het aantal gewone aandelen compleet?** Dat is na te
rekenen met cijfers die AIMM al heeft.

## Gewenst gedrag

Staat het klassebewijs open, dan telt het aantal toch als beide controles slagen, elk binnen de
bestaande marge van 5% in [`prijs.py`](../../../backend/aimm/analyse/prijs.py):

1. **Over het boekjaar.** Winst voor aandeelhouders gedeeld door de verwaterde winst per aandeel,
   tegenover het gemiddelde van de kwartaalaantallen van EODHD in dat boekjaar.
2. **Nu.** Het aantal waarmee AIMM de beurswaarde berekent, tegenover het laatste kwartaalaantal van
   EODHD. Voor Europa bestaat deze controle al. Voor de VS is zij nieuw.

Verder geldt:

- **Bewezen** blijft voldoende en **meer** blijft tegenhouden, zoals nu.
- Bij verlies, een te grove afronding, een ontbrekend cijfer of een te groot verschil blijft de
  beurswaarde open. De reden noemt de controle die niet slaagt. Een onbereikbaar jaarverslag houdt
  haar ook open.
- **Herkomst** toont beide verschillen in procenten. De beurswaarde heet daar "van de gewone aandelen".
- De controle verandert het klassebewijs zelf niet. De boekwaarde gebruikt dat om vast te stellen dat
  het kapitaal van gewone aandeelhouders is, en dat volgt niet uit een aantal. De tekstregels blijven
  daarvoor bestaan en krijgen geen uitbreiding.
- Normalisatie levert de kwartaalaantallen, Analyse rekent en beslist. AIMM leidt het aantal uit de
  winst al af in [`kapitaalallocatie.py`](../../../backend/aimm/analyse/kapitaalallocatie.py). Gebruik
  één berekening. Geen nieuwe bron en geen uitzondering per onderneming.

## Bronproef

Nagerekend op 25 december 2026, alleen-lezen: de 19 ondernemingen buiten banken en verzekeraars in de
selectie `proef-09k`, en Sligro, Netflix en Micron uit de database van `main`.

| Onderneming | Over het boekjaar | Nu | Klassebewijs nu | Beurswaarde straks |
|---|---:|---:|---|---|
| Ahold Delhaize | −0,1% | −0,9% | open | te tonen |
| Heineken | +0,4% | +1,7% | open | te tonen |
| ASML | 0,0% | +0,5% | open | te tonen |
| Airbus | −0,2% | −0,2% | open | te tonen |
| LVMH | 0,0% | −0,9% | open | te tonen |
| Air Liquide | 0,0% | −0,5% | open | te tonen |
| Apple | 0,0% | −0,7% | open | te tonen |
| Disney | +0,5% | −2,9% | open | te tonen |
| Philip Morris | −0,1% | −0,3% | open | te tonen |
| NextEra | −0,2% | −0,6% | open | te tonen |
| Micron | −0,1% | −1,3% | open | te tonen |
| Iberdrola | **−14,1%** | +2,3% | open | open |
| Sligro | **+5,9%** | 0,0% | open | open |
| Alphabet | 0,0% | **−52,4%** (EODHD-aantal) | meer | open |
| Nike | 0,0% | **−42,5%** | meer | open |
| Ford | +0,8% | **−8,6%** | meer | open |

Shell, TotalEnergies, Genuine Parts, Walmart, UnitedHealth en Netflix zijn al bewezen en slagen voor
beide controles: hooguit 2,7% en 3,4% verschil. Van de 22 ondernemingen tonen er dan 17 een
beurswaarde, nu 6. De drie met meer soorten vallen ook zonder het SEC-voorblad op.

Dit is de uitkomst van de twee controles. Andere bestaande controles, zoals op splitsingen, kunnen een
beurswaarde alsnog open laten. De oorzaak van het verschil bij Iberdrola en Sligro is niet onderzocht.

## Acceptatie

1. Open Ahold, tabblad Prijs. Bij 36,52 EUR (24 december 2026) en 873.011.999 aandelen is de
   beurswaarde circa 31.882 miljoen EUR. Kas na leases en rente over 2025 (2.378 miljoen) geeft circa
   7,5%, de uitkering over 2025 (2.078 miljoen) circa 6,5%. **Herkomst** toont −0,1% en −0,9%. Bij een
   nieuwere koers geldt dezelfde berekening.
2. Herhaal de tabel hierboven met de gebouwde code en dezelfde leveringen. Een andere uitkomst wordt
   verklaard. Alphabet, Nike en Ford houden geen beurswaarde.
3. De zes al bewezen ondernemingen houden dezelfde beurswaarde.
4. Boekwaarde en koers / boekwaarde krijgen geen ander bewijs over de soort van het kapitaal. Koers /
   boekwaarde mag alleen veranderen doordat de beurswaarde nu bekend is.
5. `sh scripts/vergelijk.sh <startcommit>`: de verdienkracht en de bestaande jaarcijfers blijven gelijk.

De kleinste test bewaakt dat een onvolledig aantal, zoals bij Alphabet, geen beurswaarde oplevert.

## Grenzen

- **De fout is begrensd, niet nul.** Een extra soort gewone aandelen onder de marge kan onopgemerkt
  blijven. De getoonde verschillen maken dat zichtbaar.
- **Preferente aandelen** die niet in de gewone winst delen, ziet deze controle niet. Zij horen niet
  bij de beurswaarde van de gewone aandelen, maar kunnen wel een deel van de kas opeisen. Een
  onderneming met beursgenoteerde preferente aandelen, zoals Volkswagen, is niet getest.
- **Herkomst van de kwartaalaantallen.** Niet nagegaan is waar EODHD ze op baseert. Zij kunnen uit
  dezelfde verslagen komen. De controle toetst dus samenhang en is geen onafhankelijke tweede bron.
- **Banken en verzekeraars** vallen buiten dit herstel. Hun winst voor aandeelhouders ontbreekt in
  de gebruikte jaarreeks.
- **Na het verslageinde.** Een nieuwe soort aandelen blijft onzichtbaar tot het aantal of een
  volgend verslag haar laat zien. Ahold heeft een optie op preferente aandelen uitstaan bij Stichting
  Continuïteit Ahold Delhaize.
