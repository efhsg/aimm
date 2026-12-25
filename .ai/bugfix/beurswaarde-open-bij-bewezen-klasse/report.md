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
   tegenover het jaarcijfer van EODHD voor dat boekjaar. Winst en winst per aandeel moeten dezelfde
   activiteiten betreffen; `_grondslag` in `kapitaalallocatie.py` bewaakt dat al. Gebruik niet het
   gemiddelde van de kwartalen: dat bevat uitschieters, zie Sligro hieronder.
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
- Normalisatie levert het jaarcijfer en het laatste kwartaalaantal, Analyse rekent en beslist. AIMM leidt het aantal uit de
  winst al af in [`kapitaalallocatie.py`](../../../backend/aimm/analyse/kapitaalallocatie.py). Gebruik
  één berekening. Geen nieuwe bron en geen uitzondering per onderneming.

## Bronproef

Nagerekend op 25 december 2026, alleen-lezen: de 19 ondernemingen buiten banken en verzekeraars in de
selectie `proef-09k`, en Sligro, Netflix en Micron uit de database van `main`.

| Onderneming | Over het boekjaar | Nu | Klassebewijs nu | Beurswaarde straks |
|---|---:|---:|---|---|
| Ahold Delhaize | −0,1% | −0,9% | open | te tonen |
| Heineken | −0,1% | +1,7% | open | te tonen |
| ASML | 0,0% | +0,5% | open | te tonen |
| Airbus | 0,0% | −0,2% | open | te tonen |
| LVMH | 0,0% | −0,9% | open | te tonen |
| Air Liquide | −0,3% | −0,5% | open | te tonen |
| Apple | 0,0% | −0,7% | open | te tonen |
| Disney | 0,0% | −2,9% | open | te tonen |
| Philip Morris | 0,0% | −0,3% | open | te tonen |
| NextEra | 0,0% | −0,6% | open | te tonen |
| Micron | 0,0% | −1,3% | open | te tonen |
| Sligro | −0,6% | 0,0% | open | te tonen |
| Iberdrola | niet te vergelijken | +2,3% | open | open |
| Alphabet | 0,0% | **−52,4%** (EODHD-aantal) | meer | open |
| Nike | +0,2% | **−42,5%** | meer | open |
| Ford | +0,2% | **−8,6%** | meer | open |

Shell, TotalEnergies, Genuine Parts, Walmart, UnitedHealth en Netflix zijn al bewezen en slagen voor
beide controles: hooguit 2,5% en 3,4% verschil. Van de 22 ondernemingen tonen er dan 18 een
beurswaarde, nu 6. De drie met meer soorten vallen ook zonder het SEC-voorblad op.

Dit is de uitkomst van de twee controles. Andere bestaande controles, zoals op splitsingen, kunnen een
beurswaarde alsnog open laten.

**Iberdrola blijft terecht open.** Het verslag over 2025 meldt de winst per aandeel alleen los voor
voortgezette activiteiten (0,843 EUR) en beëindigde activiteiten. De winst voor aandeelhouders (6.285
miljoen) bevat beide. De bestaande `_grondslag` weigert die deling. Met de cijfers uit noot 53 klopt het
wel: 5.691 miljoen / 0,843 is 6.751 miljoen aandelen, 1,0% boven het jaarcijfer. Daarvoor moeten de
beëindigde activiteiten én de rente op eeuwigdurende leningen (230 miljoen) eraf. Die rente staat in
tekst. Dat is geen reden om het herstel uit te breiden.

**Sligro was een fout in de maat, niet in het aantal.** EODHD noemt voor 30 juni 2024 precies
50.000.000 aandelen en voor 30 juni 2025 precies 66.666.666, terwijl het verslag er circa 44 miljoen
noemt. Zulke ronde getallen passen bij een deling van kleine, afgeronde bedragen. Het jaarcijfer,
44.148.815, is gelijk aan het gewogen gemiddelde in noot 20. Is het laatste kwartaal zo'n uitschieter,
dan houdt de tweede controle de beurswaarde open. Dat is veilig.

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
- **Herkomst van de EODHD-aantallen.** Het jaarcijfer van Sligro (2024) is gelijk aan het
  gewogen gemiddelde uit het verslag, dus EODHD put waarschijnlijk uit dezelfde verslagen. De controle
  toetst samenhang en is geen onafhankelijke tweede bron.
- **Recente intrekking of inkoop.** Loopt EODHD achter, dan slagen beide controles met een te hoog
  aantal. Volgens de [bronproef van stap 07](../../features/.archive/07-huidige-prijs/spec.md) had
  Sligro na 21 augustus 2026 nog 42.308.257 aandelen uitgegeven; EODHD noemt 44.016.815, ongeveer 4%
  meer. Deze grens bestaat al en blijft bij de tegel vermeld.
- **Banken en verzekeraars** vallen buiten dit herstel. Hun winst voor aandeelhouders ontbreekt in
  de gebruikte jaarreeks.
- **Na het verslageinde.** Een nieuwe soort aandelen blijft onzichtbaar tot het aantal of een
  volgend verslag haar laat zien. Ahold heeft een optie op preferente aandelen uitstaan bij Stichting
  Continuïteit Ahold Delhaize.

## Reparatie

**Oorzaak in de code.** `_beurswaarde` in `analyse/prijs.py` liet het aantal alleen toe bij bewezen klassebewijs. Dat
bewijs beantwoordt een andere vraag dan of het aantal compleet is.

**Herstel.**

- **Normalisatie** levert naast het laatste kwartaalaantal nu ook het jaarcijfer van EODHD over het laatste boekjaar, en doet
  dat ook bij SEC-ondernemingen. EODHD dateert op het einde van de maand; een jaarcijfer telt binnen tien dagen van het
  boekjaareinde. Is een jaarverslag onbereikbaar, dan staat dat als kenmerk bij het klassebewijs.
- **Analyse** rekent het aantal na in `_nagerekend`, alleen als het klassebewijs open is en elk verslag bereikbaar was. Het
  aantal uit de winst komt uit de bestaande afleiding in `kapitaalallocatie.py`, inclusief `_grondslag`.
- **Afronding** telt als te grof wanneer zij het verschil over de marge van 5% kan brengen.
- **Bovengrens.** Is van de winst voor gewone aandeelhouders alleen een bovengrens bekend, dan is het werkelijke aantal hoogstens
  lager. Dat wijst niet op ontbrekende aandelen, dus de controle blijft geldig.
- **Rapportage** toont in Herkomst van het aantal beide verschillen met teken en onderliggende aantallen, of de reden van
  de controle die niet slaagt. De rij heet "Beurswaarde van de gewone aandelen".
- Klassebewijs, tekstregels en de route van banken en verzekeraars zijn niet gewijzigd. Bewaarde uitkomsten worden opnieuw
  berekend door hogere versies van publicatiekeuze en prijs.

**Bewijs met de gebouwde code**, op `proef-09k` en de registerleveringen van Sligro, Netflix en Micron:

- Van de 22 ondernemingen slagen er 18, tegen 6 eerder. De verschillen komen overeen met de tabel in Bronproef, op de punten hieronder na.
- Ahold in de browser, met de opgeslagen koersbronnen: 31.882 miljoen EUR, kasrendement 7,5%, uitkeringsrendement 6,5%, en
  in Herkomst −0,1% en −0,9%.
- Met de opgeslagen koersbronnen van `main` tonen ook Sligro (408 miljoen EUR), Disney (225.716 miljoen USD) en Micron
  (871.769 miljoen USD) een beurswaarde. Voor de overige ondernemingen zonder opgeslagen koers is een vaste proefkoers
  zonder splitsingen gebruikt; daar zijn dus alleen de twee controles bewezen.
- Shell en Netflix houden met hun echte koers exact dezelfde beurswaarde. De andere vier bewezen ondernemingen slaan het narekenen over.
- `vergelijk.sh bc1db88`: 59 verschillen, alle in de toegevoegde EODHD-velden onder `per_aandeel · aantal`. Verdienkracht,
  boekwaarde en klassebewijs zijn gelijk. Daarna is alleen de prijsanalyse en de weergave nog aangepast.
- De regressietest bewaakt een onvolledig aantal zoals bij Alphabet, een te laag jaarcijfer en een onbereikbaar verslag.

**Afwijkingen van de tabel.**

- **Ford** heeft over het boekjaar geen +0,2% maar een open controle: het laatste boekjaar is een verliesjaar. Ford blijft
  al open door "meer".
- **Alphabet** heeft voor "nu" geen percentage, omdat het SEC-voorblad geen totaal meldt. Alphabet blijft al open door "meer".
- **Sligro** komt over het boekjaar op −0,7% in plaats van −0,6%.

**Langsgelopen routes.** ESEF en SEC; tegel, kasrendement en uitkeringsrendement, ook op een eerdere rekendag; bewezen, meer,
open en onbereikbaar. Banken en verzekeraars volgen `_boekwaarde` en krijgen geen narekening.

**Open.** De tabel van Vereiste groei staat nog niet in de app en is dus niet beproefd. `docs/roadmap.md` noemt dit
herstel nog "niet gebouwd"; dat is hier niet aangepast.
