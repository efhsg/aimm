# 07m · Aantal aandelen: XBRL eerst

**Status:** accepted · [roadmap](../../../docs/roadmap.md#eerst-de-winst-toetsen-en-de-prijs-zichtbaar-maken) ·
volgt de regel over XBRL in de [architectuur](../../../CLAUDE.md#architectuur) (akkoord Erwin, 29 december 2026)

## Resultaat

**Van welke dag is het aantal aandelen onder de beurswaarde, en wie meldt het?**

Bij een Europese onderneming komt het aantal nu altijd van EODHD, zonder dag en zonder begrip.
Ik zie dan `≈` bij het uitkeringsrendement en weet niet hoe oud het aantal is.

Straks geldt voor elke onderneming dezelfde volgorde:

1. **Eerst de rechtstreeks gerapporteerde XBRL-post.** Meldt het laatste jaarverslag het aantal
   uitstaande aandelen als XBRL-feit onder een standaardbegrip, dan rekent AIMM daarmee.
2. **Dan een afleiding uit XBRL-posten van hetzelfde verslag.** Ontbreekt die post, maar meldt het
   verslag de uitgegeven en de ingekochte aandelen op dezelfde dag als XBRL-feiten die eenduidig bij
   elkaar horen, dan is het aantal uitstaande aandelen hun saldo.
3. **Pas dan een andere bron.** Ontbreekt het aantal ook dan, dan levert EODHD het, onder dezelfde
   naam en in dezelfde eenheid als een gerapporteerd aantal. EODHD noemt geen peildatum. Die blijft
   open en wordt niet ingevuld met de ophaaldag.

Bij 1 en 2 zie ik het begrip van de publicatie, de peildatum, de eenheid en een link naar de plek
in het verslag. Bij 3 zie ik dat het aantal van EODHD komt, wanneer het is opgehaald en waarom het
verslag het niet levert.

Voor Amerikaanse ondernemingen verandert niets: het aantal staat al als XBRL-feit op het
SEC-voorblad, met zijn peildatum. Deze stap vervangt de regel "gebruik anders EODHD" uit
[stap 07](../.archive/07-huidige-prijs/spec.md) door de volgorde hierboven.

Dit berust op de [bronproef](bronproef.md) op de gedeelde broncache. Van de 8 Europese
ondernemingen in het register krijgen er 2 een aantal uit XBRL met een peildatum:

| Onderneming | Aantal straks | Peildatum | Herkomst |
|---|---|---|---|
| ASML | 385,4 miljoen | 31 december 2025 | gerapporteerd |
| TotalEnergies | 2.142.883.014 | 31 december 2025 | afgeleid: 2.206.585.543 uitgegeven min 63.702.529 ingekocht |
| Ahold Delhaize, Shell, LVMH, Air Liquide, Iberdrola, Sligro | zoals nu | open | EODHD |

## Wat ik zie

- **Bij een aantal uit XBRL** (nu ASML en TotalEnergies): op **Prijs** staat bij de beurswaarde de
  peildatum van het aantal. Onder **Herkomst** staat het aantal als gerapporteerd of afgeleid, met
  het begrip, de peildatum, de eenheid aandelen en de link naar het jaarverslag. Bij een afleiding
  staan beide posten erbij. De reden "het aantal aandelen heeft geen peildatum" vervalt, en daarmee
  de `≈` die alleen daarop rust. Een `≈` om een andere reden, zoals geschatte kas, blijft.
- **Hoe oud het aantal is.** Een jaarverslag meldt de stand op het verslageinde. Die kan tot ruim
  een jaar oud zijn. De statusregel noemt daarom de peildatum en het verschil met het nieuwste
  gedateerde controlecijfer, zoals nu al bij een aantal zonder peildatum.
- **Bij een aantal van EODHD:** de statusregel zegt dat het aantal geen peildatum heeft en noemt het
  verschil met het controlecijfer. Het uitkeringsrendement houdt `≈` met die reden. Onder
  **Herkomst** staan de bron EODHD, de ophaaldag en de zin dat het jaarverslag het aantal niet in
  XBRL meldt.
- **Zonder kleur leesbaar.** Peildatum, eenheid en status staan in woorden.

## Afspraken

- Het aantal komt uit hetzelfde jaarverslag als de winst per aandeel van het laatste boekjaar en
  geldt op het verslageinde. Een vergelijkend cijfer van een eerder jaar telt niet.
- Een rechtstreeks gemeld aantal telt ook als het verslag het bij het onderdeel geplaatst kapitaal
  van het eigen vermogen meldt en onder dat begrip geen ander onderdeel noemt. ASML deed dat tot en
  met 2024.
- Een afleiding telt alleen met standaardbegrippen en standaardonderdelen van het eigen vermogen, op
  dezelfde dag en in dezelfde eenheid. Uitgegeven aandelen zonder gemeld aantal ingekochte aandelen
  zijn geen uitstaande aandelen; dan volgt de andere bron.
- AIMM trekt geen eigen aandelen af van een rechtstreeks gemeld aantal uitstaande aandelen. Het aantal
  staat onder het begrip van de publicatie.
- Melden meer indieningen over hetzelfde boekjaar een verschillend aantal, dan blijft het aantal
  open, met de reden.
- Meldt de publicatie het aantal per soort aandelen, dan staat elk aantal bij zijn soort. Een totaal
  telt alleen als de publicatie het zelf meldt. De cache bevat hiervan geen Europees voorbeeld.
- Het bewijs of alleen gewone aandelen uitstaan verandert niet. Rekent AIMM bij open bewijs de
  volledigheid na, dan blijft de controle via winst en winst per aandeel gelden. De stand uit XBRL
  op het verslageinde mag daarbij hooguit 5% afwijken van het EODHD-jaarcijfer over dat boekjaar.
  **Herkomst** toont die vergelijking. Het verschil met een later kwartaalcijfer is alleen ter
  informatie, ook boven 5%. Voor een aantal van EODHD blijft de bestaande marge gelden.
- Bij een splitsing na de peildatum van het XBRL-aantal blijft de beurswaarde net als bij het
  SEC-voorblad open met vermelding van de splitsingsdatum.
- Er komt geen regel per onderneming. De bouwer beslist welke bewerking nodig is, binnen de
  [architectuur](../../../CLAUDE.md#architectuur).

## Bronproef

De volledige [bronproef](bronproef.md) van 29 december 2026 leest alleen de gedeelde broncache.

| Vraag | Uitkomst |
|---|---|
| Wie meldt het aantal uitstaande aandelen als XBRL-feit? | Van de 8 Europese ondernemingen in het register alleen ASML. In de vaste lijst `proef-09k` ook Nordea. Samen 2 van 16. |
| Onder welk begrip, met welke peildatum en eenheid? | `ifrs-full:NumberOfSharesOutstanding`, op het verslageinde, in `xbrli:shares`. ASML rondt af op 0,1 miljoen, Nordea op 1 miljoen. |
| Per soort of in totaal? | Steeds één totaal, zonder uitsplitsing naar soort. |
| Ingekochte eigen aandelen? | ASML meldt de stand na inkoop. Nordea meldt onder hetzelfde begrip alle geregistreerde aandelen, met 14,0 miljoen eigen aandelen (0,4%) als apart feit. TotalEnergies meldt uitgegeven en ingekochte aandelen apart, in het mutatieoverzicht van het eigen vermogen. |
| Wat melden de anderen? | LVMH alleen uitgegeven aandelen, Heineken alleen gewogen gemiddelden. De overige 11 melden geen aantal als XBRL-feit. |
| Hoe verhoudt het zich tot EODHD? | ASML: 385.417.742 bij EODHD tegenover 385,4 miljoen in XBRL, een verschil van 0,005%. EODHD levert daar de stand van een jaar eerder, zonder dat te zeggen. TotalEnergies: EODHD ligt 1,7% boven de afgeleide stand. |
| Wat is het controlecijfer van EODHD? | Een gewogen gemiddelde over de periode, vaak verwaterd, en geen stand per dag. Bij ASML is het jaarcijfer 388,9 miljoen gelijk aan het verwaterde gemiddelde in XBRL. |
| Waarmee is EODHD te normaliseren? | Eenheid en bron wel. Een begrip alleen door toewijzing. Een peildatum niet: `SharesOutstanding` heeft geen datum en `UpdatedAt` is de dag van het bestand. |
| En Amerikaanse ondernemingen? | Bij 8 van de 9 met één totaal op het voorblad is het aantal van EODHD exact dat van het SEC-voorblad. |

## Acceptatietest eigenaar

Met de leveringen in de gedeelde broncache, zolang de jaarverslagen over 2025 de laatste zijn.

1. Open **ASML** (`ASML.AS`) op **Prijs**. De statusregel bij de beurswaarde noemt het aantal per
   31 december 2025 en een verschil van 0,5% met het kwartaalcijfer per 30 september 2026.
2. Open daar **Herkomst**. Het aantal is 385,4 miljoen aandelen, gerapporteerd, met het begrip
   `ifrs-full:NumberOfSharesOutstanding`. Bij de controle op volledigheid zie ik dat dit aantal
   0,9% onder het EODHD-jaarcijfer over 2025 ligt. De link opent het jaarverslag over 2025 bij het
   mutatieoverzicht van het eigen vermogen, regel "Balance at December 31, 2025".
3. Kijk bij het uitkeringsrendement van ASML. De reden "het aantal aandelen heeft geen peildatum"
   staat er niet meer.
4. Open **TotalEnergies** (`TTE.PA`) op **Prijs**. Het aantal is 2.142.883.014 per 31 december 2025,
   afgeleid. **Herkomst** noemt 2.206.585.543 uitgegeven en 63.702.529 ingekochte aandelen, elk met
   een link naar regel "Au 31 décembre 2025". De beurswaarde staat er, met een verschil van 5,1% met
   het kwartaalcijfer per 30 september 2026.
5. Open **Ahold Delhaize** (`AD.AS`) op **Prijs**. Het aantal is 873.011.999, van EODHD, zonder
   peildatum. **Herkomst** zegt dat het jaarverslag over 2025 het aantal niet in XBRL meldt. Het
   uitkeringsrendement houdt `≈` met die reden. Beurswaarde, kasrendement en uitkeringsrendement zijn
   gelijk aan die van vóór deze stap op dezelfde koers.
6. Open **LVMH** (`MC.PA`). Het aantal is 490.630.174, van EODHD, zonder peildatum: het verslag meldt
   alleen uitgegeven aandelen.
7. Open **Walmart** (`WMT.US`). Het aantal is 7.918.469.898 per 25 november 2026 van het
   SEC-voorblad, zoals nu.

Na verversen kan EODHD een ander aantal en een ander controlecijfer leveren. Een aantal uit XBRL
verandert pas met een nieuw jaarverslag.

## Buiten deze stap

- **Uitgegeven aandelen als bovengrens.** LVMH meldt alleen 500.341.700 uitgegeven aandelen.
- **Eigen aandelen aftrekken** van een rechtstreeks gemeld aantal, zoals bij Nordea.
- **Een bron met een peildatum** voor ondernemingen zonder aantal in XBRL, zoals de melding van het
  geplaatste kapitaal bij de toezichthouder. Dat is niet onderzocht.
- De naam van de controlecijfers van EODHD, nu "kwartaalcijfer" en "jaarcijfer".
- Het gewogen gemiddelde aantal en de winst per aandeel; die blijven bij
  [07i](../.archive/07i-gemiddelde-winst-per-aandeel/spec.md) en 11.
- Het bewijs voor één soort aandelen uit tekst; dat is een eigen regel op de
  [roadmap](../../../docs/roadmap.md#architectuur-bekende-afwijkingen).
- Amerikaanse ondernemingen met meer soorten aandelen.
- De dividendreeks van EODHD en de tussentijdse berichten onder dezelfde regel.
