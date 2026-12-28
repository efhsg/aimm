# Mijn aandelen als overzicht

**Status:** accepted · op de [roadmap](../../../docs/roadmap.md)

## Resultaat

**Welke aandelen heb ik onderzocht, en hoe open ik er snel één?** Mijn aandelen is één rustig
overzicht. Al mijn aandelen staan per sector in beeld en één klik opent een aandeel. Bij dertien
aandelen hoef ik op een laptop niet te scrollen. Het scherm is geen tabel meer en geen werklijst.

Per aandeel staan er twee regels. Meer komt er alleen bij als iets mijn aandacht vraagt.

```
Communication Services                        Rendement
Netflix Inc                                       30,5%
NFLX · 65,59 USD                                   2025
Walt Disney Company                                9,0%
DIS · 132,15 USD                  2026 · met voorbehoud
```

Het scherm toont dezelfde opgeslagen uitkomsten als nu, met minder woorden. Er komt geen nieuwe
bron, berekening of maat bij. Volg het [ontwerp](../../../docs/ontwerp/design.md) en werk daarin
de paragraaf Mijn aandelen bij. Deze stap vervangt de tabel van
[Mijn aandelen compact](../.archive/mijn-aandelen-compact/spec.md) en behoudt de indeling en herkomst
van [Mijn aandelen per sector](../.archive/mijn-aandelen-per-sector/spec.md).

## Schermontwerp

De voorbeelden staan op het [canvas](https://claude.ai/artifact/QyetMmqTnmB3TsM6xo13ZV#artboard-OverzichtCijfer)
en in de repository. De cijfers en koersen zijn die van AIMM op 27 december 2026.

- [Overzicht](../../../docs/ontwerp/mijn-aandelen-overzicht/overzicht.html): het gekozen ontwerp.
  Het toont de derde regels van Sligro en Alibaba uit de bronproef. Op 1280 × 800 eindigt het
  laatste blok op 552 px en de voetregel op 637 px.
- [Beslissingen en signalen](../../../docs/ontwerp/mijn-aandelen-overzicht/signalen.html): de derde
  regel. De meldingen bij Sligro en Alibaba horen bij de bronproef. De overige signalen en
  beslissingen zijn voorbeelden.
- [Beheren](../../../docs/ontwerp/mijn-aandelen-overzicht/beheren.html): de beheerstand.

Op 390 px breed staan dezelfde blokken in één kolom, zonder horizontaal scrollen.

## Afspraken

- **Blokken.** Elke GICS-sector is een blok met haar naam erboven, op alfabet, met “Sector nog
  onbekend” onderaan. Binnen een blok staan de aandelen op naam. Op een breed scherm staan de
  blokken in drie kolommen, smaller in twee of één. Een blok breekt niet over twee kolommen.
  Het aantal aandelen per sector vervalt.
- **Eén klik.** Het hele vlak van een aandeel opent Verdienkracht van dat aandeel, ook met het
  toetsenbord. De koers is geen eigen link meer. Alleen de regel met een beslissing heeft een
  eigen link, naar Beslissing.
- **Eerste regel.** Links de naam zoals de bron haar geeft. Rechts het rendement van het laatste
  opgeslagen boekjaar volgens het eigen model, met één decimaal. De cijfers staan binnen een
  kolom recht onder elkaar.
- **Tweede regel.** Links de ticker en de laatst opgeslagen slotkoers van deze notering met
  valuta. Rechts het boekjaar van het rendement.
- **Rendement, geen kwaliteitsoordeel.** Boven elk blok staat rechts het woord “Rendement”.
  De kolom heet niet langer Kwaliteit en krijgt geen kleur, score of rangorde. Eén voetregel
  noemt elke maat die in de lijst voorkomt, met de naam en afkorting uit de analyse. De meest
  voorkomende staat eerst, elke andere met haar aandelen erbij. De regel boven de lijst vervalt.
- **Onzekerheid in woorden.** Rust het rendement op een voorbehoud, dan staat naast het boekjaar
  “met voorbehoud” in `--warn`. De reden staat op Verdienkracht en in de details. Ontbreekt het
  rendement, dan staat er een streep met de reden eronder, zoals “geen jaarcijfers”. Zonder
  opgeslagen koers staat er “nog geen koers”. Is de opgeslagen koers onbruikbaar, dan staat er
  “Koers ontbreekt” met de reden in de details. Ontbrekend is geen nul en geen leeg vlak.
- **Stand per veld.** Laden, niet geladen, niet te lezen en ontbreken blijven verschillende
  woorden, per veld. Wat wel bekend is, blijft staan. Na een wissel van notering toont het vlak
  nooit de oude koers of beslissing.
- **Derde regel alleen bij aandacht.** Een aandeel krijgt een derde regel als er jaarcijfers
  worden opgehaald, als ophalen of vernieuwen mislukte of als de jaarcijfers achterlopen.
  Ook een niet geladen of onleesbare beslissing en het voorbehoud
  “Mogelijk niet de nieuwste indeling. Zie Herkomst per aandeel.” horen op de derde regel.
  Behoud alle toepasselijke meldingen in de woorden van nu. Eén keer per melding volstaat.
  Een aandeel zonder signaal of beslissing houdt twee regels.
- **Beslissing.** Een actieve beslissing staat als derde regel met keuze en stand, als link naar
  Beslissing. De meldingen bij de beslissing blijven zichtbaar. Ontbreekt in de huidige
  jaarcijfers het boekjaar waarop de stand rust, dan staat bij de beslissing “Dit is de laatste
  bekende stand.” Buiten de grens krijgt zij een rand in `--warn`, een vlak in `--warn-bg`, vette
  tekst en het aantal jaren op rij. Staat vast dat er geen beslissing is, dan staat er voor
  de beslissing niets, ook geen streep. De regel met boekjaar en ophaaldatum staat alleen
  nog op Beslissing.
- **Beheren.** Al in het gewone overzicht is duidelijk dat de details via Beheren te vinden
  zijn. Pas verwijzingen naar de details zo nodig aan. Eén knop naast “+ Aandeel toevoegen”
  zet de lijst in de beheerstand. Elk aandeel
  toont dan zijn knop ⋮ met ISIN, beurs, valuta, industrie, de toelichting voluit, notering
  wijzigen en verwijderen. Het rendement is in die stand verborgen. “Klaar met beheren” zet de
  lijst terug. Toevoegen blijft altijd direct bereikbaar. Toetsenbord, aanraking, Escape en de
  teruggave van de focus werken als nu.
- **Herkomst.** Onderaan staat ingeklapt “Indeling: GICS via EODHD · Herkomst per aandeel”.
  Daar staat elk aandeel uit de lijst met sector, industrie, ophaaldatum van de indeling en
  koersdatum. Ook zonder indeling blijft de koersdatum zichtbaar. Bij een mogelijk verouderde
  indeling staat het voorbehoud met de reden. De voetregel noemt de oudste en de nieuwste
  koersdatum in de lijst. Ontbreekt de sector, dan staat de reden in de details van het aandeel.
- **Alleen lezen.** Openen leest de opgeslagen standen, haalt niets extern op en wijzigt niets.
  De wijziging ligt in Rapportage. De lijst volgt een lopende opvraag vanzelf, zoals nu.

## Bronproef

Op 27 december 2026 staan 13 noteringen in Mijn aandelen, in zes GICS-sectoren en één blok
zonder sector. Negen hebben een opgeslagen koers, twaalf een jaarrendement en geen een actieve
beslissing. Vijf rendementen rusten op een voorbehoud. De koersdatums zijn 22 en 24 december 2026.
De bron is de opgeslagen stand per notering met de bestaande beoordeling van de actualiteit
op die dag.

| Notering | Eerste regel | Tweede regel |
|---|---|---|
| NFLX.US | Netflix Inc · 30,5% | NFLX · 65,59 USD · 2025 |
| DIS.US | Walt Disney Company · 9,0% | DIS · 132,15 USD · 2026 · met voorbehoud |
| BAC.US | Bank of America Corp · 12,6% | BAC · 46,53 USD · 2025 |
| ASML.AS | ASML Holding N.V. · 37,9% | ASML · nog geen koers · 2025 |
| SLIGR · Amsterdam | Sligro Food Group NV · 5,2% | SLIGR · 9,28 EUR · 2024 |
| BABA.US | Alibaba Group Holding Ltd · – | BABA · nog geen koers · geen jaarcijfers |

Bij Sligro staat op de derde regel “2025 ontbreekt in de jaarcijfers”, zoals bij
[Actualiteit van de winst](../.archive/07c-actualiteit-van-de-winst/spec.md). Bij Alibaba staat
bijvoorbeeld “ophalen mislukt, zie Beheren”. De details noemen de mislukte identificatie uit
[Mijn aandelen compact](../.archive/mijn-aandelen-compact/spec.md).

Elf noteringen gebruiken het rendement op aangewend kapitaal (ROCE). Bank of America gebruikt
het rendement op eigen vermogen vóór belasting. Alibaba heeft geen rendementsmaat.
De voetregel luidt dan: “Rendement op aangewend
kapitaal (ROCE) over het laatste boekjaar. Bij Bank of America Corp: rendement op eigen vermogen
vóór belasting. Slotkoersen van 22 tot en met 24 december 2026.”

## Acceptatietest eigenaar

1. Open Mijn aandelen op 1280 × 800 bij 100% zoom, met de lijst van 13 zonder beslissingen.
   Ik zie alle dertien aandelen inclusief hun meldingen volledig, in zeven blokken en drie
   kolommen, zonder scrollen.
   Voorheen waren dat er negen op 1351 × 832. Elk blok staat op naam.
2. Vergelijk de zes voorbeelden inclusief meldingen met het scherm en de opgeslagen uitkomsten
   van dezelfde versie. Bij nieuwere data geldt de nieuwe stand. De voetregel noemt Bank of America
   bij naam. Openen haalt niets extern op.
3. Klik op de koers van Netflix. Verdienkracht van Netflix opent. Ga terug en loop met Tab door
   de lijst: elk aandeel krijgt één keer de focus en Enter opent het.
4. Leg in een geïsoleerde kopie bij één aandeel een beslissing vast die buiten de grens valt.
   Dat aandeel krijgt een derde regel met rand en vette tekst, die Beslissing opent. De andere
   aandelen houden hun eigen regels en signalen. Laat in de kopie het nieuwste boekjaar uit
   de jaarcijfers weg. Bij de beslissing lees ik dat dit de laatste bekende stand is.
   Wissel daarna de notering bij gelijk ISIN.
   De beslissing van de vorige notering verdwijnt.
5. Zoek vanuit het gewone overzicht van de proeflijst de details van Alibaba.
   Via Beheren en ⋮ lees ik waarom de identificatie mislukte en waarom de sector ontbreekt.
   Elk aandeel toont in Beheren ⋮ met ISIN, beurs, valuta en industrie.
   Wijzig een notering, annuleer en verwijder een aandeel. Kies “Klaar met beheren”: de
   rendementen staan er weer.
6. Open “Herkomst per aandeel” bij de lijst van dertien. Alle aandelen staan erin, ook Alibaba
   zonder sector.
   Bij Netflix staan sector, industrie, de ophaaldatum van de indeling en de koersdatum
   24 december 2026.
7. Herhaal stap 1, 3, 5 en 6 op 390 px breed. De blokken staan in één kolom en niets schuift opzij.
