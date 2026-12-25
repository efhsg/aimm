# Fundamentele kengetallen voor AIMM

Onderzoeksrapport · 25 december 2026 · status: onderzoek, geen specificatie

Dit rapport beantwoordt de vraag welke financiële kengetallen AIMM moet tonen, in welke volgorde, en welke het
bewust moet weglaten. Het is geschreven voor productontwikkeling, data-engineering en interfaceontwerp. Het
wijzigt geen bestaande definitie. Wat hier als nieuw staat, is een voorstel: Erwin kiest de volgende stap en de
bouwer beslist met bronbewijs welke bewerking nodig is.

**Hoe het is gemaakt**

- **89 kengetallen** zijn in hetzelfde format beoordeeld: de kandidaten uit de opdracht en zes aanvullingen.
- **Ahold Delhaize** is nagerekend uit de XBRL-feiten van vijf jaarverslagen in de gedeelde broncache, buiten de
  rekencode van AIMM om. Elk bedrag kwam gelijk uit met de app.
- **Bronnen** zijn alleen genoemd als zij op 25 december 2026 zijn opgehaald en gelezen. Van wetenschappelijke
  artikelen is bijna altijd alleen de samenvatting gelezen. Paragraaf 18 noemt ook wat niet is geraadpleegd.

**Leeswijzer**

| Paragraaf | Inhoud |
|---|---|
| 1 | Managementsamenvatting |
| 2 | Gerangschikte lijst van alle kengetallen, en de toets van de weging |
| 3 · 4 · 5 | De tien primaire kengetallen, de verdieping en de marktwaardering |
| 6 | Matrix per bedrijfsmodel |
| 7 | Elk kengetal in het vaste format |
| 8 | Koers / winst als praktijktest |
| 9 · 10 · 11 | Formuleboek, databronnen, datakwaliteit en validatie |
| 12 | Praktijkcasus Ahold Delhaize |
| 13 | Voorstel voor de bedrijfspagina |
| 14 | Implementatieroadmap |
| 15 | Bewust afgewezen kengetallen |
| 16 | Onzekerheden van dit onderzoek |
| 17 | Antwoord op de slotvraag |
| 18 | Bronnen |

## 1. Managementsamenvatting

### 1.1 De kern

AIMM heeft de meeste kengetallen die ertoe doen al. Van de 21 kengetallen in de hoogste categorie bestaan er 16
en staan er 3 in de gereviewde spec van stap 10. Meer verhoudingen maken het beeld niet beter. De winst zit in
vier dingen:

1. **Eén noemer herstellen.** Koers / winst op de gemiddelde winst per aandeel meet nu drie dingen tegelijk: het
   winstniveau, het aantal aandelen en de geldontwaarding.
2. **Eén ontleding toevoegen.** Welk deel van het koersrendement kwam uit meer winst, welk deel uit minder
   aandelen en welk deel uit een hogere waardering?
3. **De eigen bandbreedte als vaste vergelijking.** Elk getal staat naast zijn laagste, middelste en hoogste
   waarde. Geen norm, geen kleur.
4. **Eén eenvoudige kaart over verwachtingen.** Welke groei vraagt de koers, bij welke rendementseis?

Veertien bekende kengetallen horen er bewust niet in, en geen optelsom tot één score.

### 1.2 Welke nieuwe kengetallen, in welke volgorde

| # | Stap | Waarom op deze plaats | Omvang |
|---|---|---|---|
| 0 | Herstel: de herkenning van "één soort aandelen" | Voorwaarde. Zonder beurswaarde blijven kasrendement, uitkeringsrendement en vereiste groei open. Het jaarverslag bevat een verklaring die het bewijs lijkt te leveren (12.5) | Bugfixloop |
| 1 | Koers / winst op de gemiddelde winst per aandeel van het laatste boekjaar, en bij de gemiddelde marge | Herstelt een bestaand getal dat nu iets anders meet dan het zegt. Volledig uit XBRL | Klein |
| 2 | Rendementsontleding: winst, aantal aandelen, koers / winst, dividend | Beantwoordt het scherpst of de groei bij de aandeelhouder aankomt. Alle bouwstenen bestaan | Klein tot middel |
| 3 | Weerbaarheid: rentedekking met leaserente, kas tegenover wat binnen een jaar vervalt | Een van de twee beleggersvragen zonder kaart. De spec is gereviewd | Middel |
| 4 | Bandbreedte op de bestaande tegels, en "laatste drie jaren" bij kas tegenover winst | Maakt elk bestaand getal leesbaar zonder oordeel | Klein |
| 5 | Kaart "Groeit mijn aandeel in het bedrijf?": ingehouden winst, netto uitkering, aandelenbeloning tegenover inkoop | Verklaart waarom de winst wel of niet groeit | Klein |
| 6 | Vereiste groei in eenvoudige vorm, met gevoeligheidstabel, het deel van de koers zonder groei en het impliciete rendement | Draait de waardering om tot een toetsbare vraag. Vraagt een rentebron | Middel |

Daarna volgen, in deze volgorde: de tegels op het overzicht, koers / winst met de toen bekende winst als dagband, bijzondere posten in het
resultaat, nettoschuld met wat daarvan afhangt, een marktpagina, en de volledige waardering van stap 14.
Paragraaf 14 werkt dit uit, paragraaf 17 geeft de redenen.

### 1.3 Wat het onderzoek overlaat van de voorlopige hypothese

| Hypothese | Uitkomst | Toelichting |
|---|---|---|
| P0 Historische koers / winst | **Bevestigd** | Bestaat. Verfijning: de dagband met de toen bekende winst (P1) |
| P0 Meerjarige gemiddelde winstgrondslag | **Vraag bevestigd, uitvoering weerlegd** | Het nominale gemiddelde van de winst per aandeel mengt drie effecten. Bij Ahold komt ruim de helft van het verschil tussen 14,6 en 16,5 uit de inkoop van aandelen. Vervangen door de gemiddelde winst per aandeel van het laatste boekjaar (P0) en de winst bij gemiddelde marge (P1) |
| P0 Free cash flow yield | **Bevestigd** | Bestaat als kasrendement. Hangt aan het bewijs van de aandelenstand |
| P0 ROIC en ROCE | **Half** | ROCE bevestigd en bestaand. ROIC naar P2: zelfde verloop, en de nettoschuld is onder ESEF vaak alleen als grens te bepalen |
| P0 Nettoschuld en rentedekking | **Half** | Rentedekking P0. Nettoschuld naar P2, om dezelfde reden |
| P0 Cash conversion | **Bevestigd in de vorm van AIMM** | Kas na leases en rente tegenover groepswinst. De gangbare vorm, operationele kasstroom ÷ winst, is afgewezen: bij Ahold 309% |
| P1 Shareholder yield | **Bevestigd** | Bruto bestaat. De aanvulling is netto van uitgifte |
| P1 Incrementele ROIC | **Weerlegd bij vijf jaren** | Bij Ahold +6%, −26%, −15% of +132%, naar gelang begin- en eindjaar. P2, alleen bij acht of meer jaren. De ingehouden winst met het rendement beantwoordt de vraag stabieler |
| P1 Reverse DCF | **Bevestigd** | In eenvoudige vorm, altijd als gevoeligheidstabel |
| P1 PEG | **Weerlegd** | Uitsluiten. Bij Ahold 1,6, 4,1 of onbepaald, naar gelang de groei-invoer |
| P2 CAPE | **Gesplitst** | Voor de markt P2, op een eigen pagina. Voor één aandeel P3 |
| P2 Margegecorrigeerde koers / winst | **Gesplitst** | Voor één aandeel bevorderd naar P1, als winst bij gemiddelde marge. De marktmaat van Hussman is uitgesloten |

De zeven getallen uit "de vergelijking die mijn lezing draagt" zijn alle juist gerekend. Twee dragen een andere
conclusie dan zij lijken te dragen. De 16,5 zegt weinig over het winstjaar. De 92,9% kas per 100 winst komt geheel
uit 2021 en 2022 en is over de laatste drie jaren 114%.

### 1.4 Wat AIMM bewust weglaat

PEG en PEGY, EV / EBITDA, Tobin's Q, CROIC, Economic Value Added, operationele kasstroom ÷ winst, schuld ÷ eigen
vermogen, current en quick ratio, Altman Z-score, Beneish M-score en de margegecorrigeerde marktmaat van Hussman.
Daarnaast: geen kleur voor goed of slecht, geen vaste grenswaarden en geen samengestelde score. Paragraaf 15 en
13.5 geven per keuze de reden en de bron.

Eén keuze verdient nadruk omdat zij tegen het bewijs in lijkt te gaan. EV / EBITDA kwam in vergelijkend onderzoek naar voren als de best presterende waarderingsmaat
([Gray en Vogel 2012](https://api.openalex.org/works/doi:10.3905/jpm.2012.39.1.112); alleen de samenvatting gelezen).
AIMM sluit haar toch uit. Het doel is één bedrijf begrijpen, niet een mandje aandelen selecteren. Bij Ahold is het
resultaat vóór afschrijvingen 7,3 miljard EUR en de kas na leases en rente 2,4 miljard EUR. Onder IFRS valt de
huur uit de maat, onder US GAAP niet.

### 1.5 Wat de casus liet zien

- **De getallen onder de acht bevindingen kloppen.** Vier bevindingen (1, 2, 4 en 6) dragen een zwakkere conclusie
  dan zij suggereren, omdat zij aan het beginjaar of aan één definitie hangen. De achtste klopt voor AIMM, maar
  vermoedelijk niet voor de bron.
- **Het beeld van Ahold in één zin:** de omzet groeide door prijsstijging, wisselkoers en overnames, de winst
  bleef in geld gelijk, het bedrijf keerde vrijwel alle winst en kas uit, en de winst per aandeel groeide doordat
  het elk jaar ruim 3% van de aandelen inkocht.
- **Van de koersstijging sinds eind 2021 kwam 4% uit meer winst, 70% uit minder aandelen en 26% uit een hogere
  koers / winst.** Dat staat nu nergens in AIMM. Ook hier telt het beginjaar: vanaf eind 2022 daalde de winst 11%
  en kwam de stijging vooral uit een hogere koers / winst (8.3).
- **Een vermoedelijke fout.** De app toont voor Ahold geen beurswaarde, terwijl het jaarverslag in het XBRL-tekstblok
  over het geplaatste kapitaal verklaart dat de gewone aandelen het hele kapitaal vormen. Dit is niet hersteld:
  het hoort in een bugfixloop.

### 1.6 Wat onzeker blijft

- De scores in de ranglijst zijn een oordeel, geen meting. De volgorde bleek wel bestand tegen andere gewichten.
- Vijf boekjaren zonder recessie zijn weinig voor een band of een gemiddelde.
- De casus is één bedrijf. De aanbevelingen zijn nog niet getoetst op een Amerikaanse indiener, een bank of een
  verlieslatend bedrijf.
- De opmerking over beleggingsaanbevelingen in 13.5 is een eigen afleiding en geen juridisch advies.
- De reële cijfers rekenen met de prijsindex van het eurogebied, terwijl Ahold het grootste deel van de omzet in de
  Verenigde Staten haalt.

## 2. Gerangschikte lijst van alle onderzochte kengetallen

### 2.1 Hoe de lijst is gemaakt

Elk kengetal kreeg per criterium een cijfer van 1 tot 5, met de voorlopige gewichten uit de opdracht.

| Afkorting | Criterium | Gewicht |
|---|---|---:|
| TW | Toegevoegde waarde voor de belegger | 25% |
| BT | Betrouwbaarheid | 20% |
| DB | Databeschikbaarheid | 15% |
| BG | Begrijpelijkheid | 15% |
| WO | Wetenschappelijke onderbouwing | 10% |
| OV | Onderscheidend vermogen | 5% |
| TH | Technische haalbaarheid | 5% |
| BO | Beperkte overlap | 5% |

Drie regels bepalen de categorie.

- **De score ordent.** Zij beslist niet alleen.
- **De poort.** Een kengetal met minder dan 3 voor betrouwbaarheid of databeschikbaarheid krijgt een † en kan niet
  in P0 of P1 komen. Zo compenseert een hoge totaalscore geen zwakke gegevens.
- **De vraag.** P0 is wat de basis draagt: een kengetal dat een van de negen beleggersvragen beantwoordt en al
  bestaat of onmisbaar is. Een kengetal met een hoge score dat alleen herhaalt of verfijnt, komt lager. Daarom
  staat de effectieve belastingdruk (3,70) in P2 en de bestaande regel investeringen ÷ afschrijvingen (3,25) in P0.

De groepen A tot en met G volgen de opdracht. X zijn aanvullingen uit dit onderzoek.

### 2.2 De lijst

| # | Kengetal | Groep | TW | BT | DB | BG | WO | OV | TH | BO | Score | Categorie | Stand in AIMM |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 1 | Operationele marge | B | 5 | 4 | 5 | 5 | 4 | 3 | 5 | 3 | 4,50 | P0 | bestaat (01–02) |
| 2 | Totaalrendement (koers plus dividend) | X | 4 | 5 | 5 | 5 | 3 | 3 | 5 | 3 | 4,35 | P0 | bestaat (07a, 07e) |
| 3 | Rendementsontleding: winst, aantal aandelen, koers / winst, dividend | C | 5 | 4 | 4 | 4 | 4 | 5 | 4 | 4 | 4,30 | P0 | nieuw |
| 4 | Koers / winst op de laatste jaarwinst | A | 5 | 3 | 5 | 5 | 4 | 2 | 5 | 3 | 4,25 | P0 | bestaat (07) |
| 5 | Rendement op aangewend kapitaal (ROCE, voor belasting) | B | 5 | 4 | 5 | 4 | 3 | 3 | 5 | 3 | 4,25 | P0 | bestaat (04) |
| 6 | Rentedekking inclusief leaserente | E | 5 | 4 | 4 | 4 | 3 | 4 | 4 | 4 | 4,15 | P0 | gereviewde spec (10) |
| 7 | Omzetgroei, cumulatief en per jaar | C | 4 | 4 | 5 | 5 | 3 | 2 | 5 | 3 | 4,10 | P0 | bestaat (groeikaart) |
| 8 | Brutowinstmarge | B | 4 | 4 | 4 | 5 | 4 | 3 | 5 | 3 | 4,10 | P0 | bestaat (kostprijs per 100 omzet) |
| 9 | Stabiliteit van marge en rendement (bandbreedte) | B | 4 | 4 | 5 | 4 | 3 | 4 | 5 | 4 | 4,10 | P1 | verfijning van bestaande tegels |
| 10 | Kas na leases en rente / groepswinst | D | 5 | 4 | 3 | 4 | 3 | 4 | 5 | 4 | 4,05 | P0 | bestaat (06a) |
| 11 | Koers / gemiddelde winst per aandeel van het laatste boekjaar (ook reëel) | A | 5 | 4 | 4 | 3 | 3 | 4 | 4 | 3 | 3,95 | P0 | herziening van 07f |
| 12 | Winstgroei (bedrijfsresultaat, groepswinst) | C | 4 | 3 | 5 | 5 | 3 | 2 | 5 | 3 | 3,90 | P0 | bestaat (groeikaart) |
| 13 | Dekking van dividend en inkoop door kas | D | 5 | 4 | 3 | 4 | 2 | 4 | 5 | 3 | 3,90 | P0 | bestaat (07e) |
| 14 | Aandeleninkoop (bedrag en deel van de winst) | C | 4 | 4 | 4 | 4 | 3 | 3 | 5 | 3 | 3,85 | P0 | bestaat (11) |
| 15 | Groei van de winst per aandeel | C | 4 | 3 | 5 | 5 | 3 | 2 | 5 | 2 | 3,85 | P0 | bestaat (groeikaart) |
| 16 | Kapitaalomloop | B | 4 | 4 | 5 | 3 | 3 | 3 | 5 | 3 | 3,85 | P0 | bestaat (04) |
| 17 | Kasrendement (kas na leases en rente / beurswaarde) | A | 5 | 3 | 3 | 4 | 3 | 4 | 5 | 3 | 3,80 | P0 | bestaat (07b) |
| 18 | Aandelenbeloning tegenover inkoop en kas | C | 4 | 4 | 4 | 3 | 3 | 4 | 5 | 4 | 3,80 | P1 | bedrag bestaat; verhouding nieuw |
| 19 | Verandering van het aantal aandelen | C | 5 | 3 | 3 | 4 | 3 | 4 | 4 | 3 | 3,75 | P0 | bestaat (11), afgeleid |
| 20 | Effectieve belastingdruk | X | 3 | 4 | 5 | 4 | 2 | 3 | 5 | 4 | 3,70 | P2 | nieuw |
| 21 | Koers / winst naast eigen historie met de toen bekende winst | X | 4 | 4 | 4 | 3 | 3 | 4 | 4 | 3 | 3,70 | P1 | verfijning van 07b–07c |
| 22 | Gevoeligheidstabel | G | 4 | 4 | 4 | 3 | 3 | 3 | 4 | 3 | 3,65 | P1 | vorm van stap 13 |
| 23 | Reverse DCF (vereiste groei of marge) | G | 5 | 3 | 3 | 3 | 3 | 5 | 3 | 4 | 3,65 | P1 | stap 13 |
| 24 | Groei van het dividend per aandeel | C | 3 | 4 | 4 | 5 | 2 | 2 | 5 | 3 | 3,60 | P2 | nieuw |
| 25 | Kostenopbouw per 100 omzet | X | 3 | 4 | 4 | 5 | 2 | 3 | 4 | 3 | 3,60 | P2 | deels bestaand |
| 26 | Reële rente | F | 3 | 4 | 5 | 3 | 3 | 3 | 5 | 3 | 3,60 | P2 | marktpagina en invoer |
| 27 | Koers / gemiddelde winst per aandeel, nominaal | A | 4 | 2 | 5 | 4 | 3 | 3 | 5 | 2 | 3,55 † | Vervangen | bestaat (07f); noemer herzien |
| 28 | Koers / winst bij gemiddelde marge (margegenormaliseerd) | A | 4 | 3 | 5 | 3 | 2 | 4 | 4 | 3 | 3,55 | P1 | nieuw |
| 29 | Goodwill en overnames in het kapitaal | X | 3 | 4 | 4 | 3 | 3 | 4 | 4 | 4 | 3,50 | P2 | nieuw |
| 30 | Herinvesteringsgraad | C | 4 | 3 | 4 | 3 | 3 | 4 | 4 | 3 | 3,50 | P1 | nieuw |
| 31 | Impliciet rendement (uitkeringsrendement plus groei) | G | 4 | 3 | 3 | 4 | 3 | 4 | 4 | 3 | 3,50 | P1 | nieuw |
| 32 | Nettowinstmarge | B | 3 | 3 | 5 | 5 | 2 | 2 | 5 | 2 | 3,50 | P1 | bouwsteen, geen eigen kaart |
| 33 | Uitkeringsrendement, netto (shareholder yield) | C | 4 | 3 | 3 | 4 | 4 | 3 | 4 | 2 | 3,50 | P1 | bruto bestaat (07e) |
| 34 | Investeringen / omzet | D | 3 | 4 | 4 | 4 | 2 | 2 | 5 | 3 | 3,45 | P2 | nieuw, regel in de herinvesteringskaart |
| 35 | Koers / omzet | A | 2 | 4 | 5 | 4 | 3 | 2 | 5 | 3 | 3,45 | P2 | bouwsteen van de margegenormaliseerde koers / winst |
| 36 | Rendement op eigen vermogen (ROE), regulier | B | 3 | 3 | 5 | 4 | 3 | 2 | 5 | 2 | 3,45 | P2 | bestaat voor banken en verzekeraars |
| 37 | Werkkapitaalontwikkeling | D | 4 | 3 | 4 | 3 | 3 | 3 | 4 | 3 | 3,45 | P0 | bestaat (kasbrug) |
| 38 | Winstrendement (earnings yield) | A | 3 | 3 | 5 | 4 | 4 | 1 | 5 | 1 | 3,45 | P1 | tweede weergave van koers / winst, geen eigen kaart |
| 39 | Earnings power value (deel van de koers zonder groei) | G | 4 | 3 | 4 | 3 | 2 | 4 | 4 | 3 | 3,40 | P1 | eerste regel van stap 13 |
| 40 | Kas tegenover wat binnen een jaar vervalt | E | 4 | 3 | 3 | 4 | 2 | 4 | 3 | 4 | 3,40 | P0 | gereviewde spec (10) |
| 41 | Koers / winst op de laatste twaalf maanden | A | 4 | 3 | 3 | 4 | 4 | 2 | 3 | 2 | 3,40 | P1 | bestaat voor SEC-indieners (07d) |
| 42 | Leases in de schuld (leasegecorrigeerd) | E | 4 | 4 | 3 | 3 | 3 | 3 | 3 | 2 | 3,40 | P0 | uitgangspunt in elke schuldmaat |
| 43 | Waardeverminderingen en boekresultaten in het resultaat | X | 4 | 3 | 3 | 3 | 3 | 4 | 3 | 4 | 3,35 | P2 | nieuw |
| 44 | Impliciete risicopremie op aandelen | F | 4 | 2 | 4 | 2 | 4 | 4 | 4 | 4 | 3,30 † | P2 | invoer voor stap 13, geen tegel |
| 45 | Investeringen / afschrijvingen | D | 4 | 3 | 3 | 3 | 2 | 3 | 5 | 3 | 3,25 | P0 | bestaat (09) |
| 46 | Koers / boekwaarde (reguliere onderneming) | A | 2 | 3 | 5 | 3 | 4 | 2 | 5 | 3 | 3,20 | P3 | bestaat voor banken en verzekeraars (07g) |
| 47 | Nettoschuld / kas na leases en rente (aflossingsjaren) | E | 4 | 3 | 2 | 4 | 2 | 3 | 3 | 3 | 3,15 † | P2 | nieuw, na vaststelling van de nettoschuld |
| 48 | Duurzame groeivoet | C | 4 | 2 | 4 | 2 | 3 | 4 | 4 | 3 | 3,15 † | P2 | toets binnen stap 13 |
| 49 | ROIC na belasting | B | 4 | 3 | 2 | 3 | 4 | 3 | 3 | 2 | 3,15 † | P2 | nieuw, na vaststelling van schuld en kas |
| 50 | Shiller-CAPE van de markt | F | 3 | 3 | 3 | 3 | 4 | 4 | 3 | 3 | 3,15 | P2 | marktpagina |
| 51 | Organische groei | C | 4 | 3 | 1 | 4 | 2 | 5 | 1 | 5 | 3,10 † | P3 | niet in XBRL; alleen als signaal |
| 52 | Rendement op totale activa (ROA) | B | 2 | 3 | 5 | 4 | 3 | 1 | 5 | 1 | 3,10 | P3 | — |
| 53 | EV / EBIT | A | 4 | 3 | 2 | 2 | 4 | 3 | 3 | 3 | 3,05 † | P2 | nieuw, na vaststelling van de nettoschuld |
| 54 | Winstrendement tegenover obligatierente | F | 3 | 3 | 4 | 3 | 2 | 3 | 4 | 2 | 3,05 | P2 | referentielijn, geen oordeel |
| 55 | Koers / verwachte winst (forward) | A | 3 | 2 | 3 | 4 | 3 | 3 | 4 | 3 | 3,00 † | P2 | nieuw, alleen als gemarkeerde verwachting |
| 56 | Onderhouds- tegenover groei-investeringen | D | 4 | 2 | 3 | 3 | 2 | 3 | 4 | 2 | 2,95 † | P2 | bestaat als schatting (09) |
| 57 | Owner earnings yield | A | 4 | 2 | 3 | 3 | 2 | 3 | 4 | 2 | 2,95 † | P2 | variant van het kasrendement, geschat |
| 58 | Rendement op aanvullend kapitaal (ROIIC) | B | 4 | 2 | 3 | 2 | 2 | 4 | 4 | 3 | 2,90 † | P2 | nieuw, alleen bij acht of meer jaren |
| 59 | Residual income (vereist rendement op eigen vermogen) | G | 3 | 2 | 4 | 2 | 4 | 3 | 3 | 3 | 2,90 † | P2 | banken en verzekeraars |
| 60 | Solvabiliteit (eigen vermogen / balanstotaal) | E | 2 | 3 | 5 | 3 | 2 | 1 | 5 | 2 | 2,90 | P3 | wel bij banken en verzekeraars |
| 61 | Current ratio | E | 2 | 2 | 5 | 4 | 2 | 1 | 5 | 2 | 2,85 † | Uitsluiten | — |
| 62 | Aflossingsschema en kredietruimte | E | 4 | 3 | 1 | 3 | 2 | 4 | 1 | 3 | 2,80 † | P3 | staat alleen in de toelichting |
| 63 | Cash conversion cycle | D | 3 | 3 | 3 | 2 | 2 | 3 | 4 | 3 | 2,80 | P2 | nieuw; retail en industrie |
| 64 | Excess CAPE Yield | F | 3 | 3 | 3 | 2 | 3 | 3 | 3 | 2 | 2,80 | P3 | marktpagina |
| 65 | Nettoschuld / EBITDA | E | 4 | 2 | 2 | 3 | 2 | 3 | 3 | 3 | 2,80 † | P2 | nieuw; alleen leaseconsistent |
| 66 | Scenarioanalyse | G | 4 | 2 | 2 | 3 | 2 | 3 | 2 | 3 | 2,75 † | P2 | stap 14–15 |
| 67 | Buffett-indicator | F | 2 | 2 | 4 | 4 | 2 | 2 | 4 | 2 | 2,70 † | P3 | marktpagina |
| 68 | Discounted cash flow (volledige waardering) | G | 4 | 2 | 2 | 2 | 3 | 3 | 2 | 2 | 2,65 † | P2 | stap 14 |
| 69 | Groei van de vrije kasstroom per aandeel | C | 3 | 2 | 3 | 3 | 2 | 2 | 4 | 2 | 2,65 † | P3 | — |
| 70 | Operationele kasstroom / winst (cash conversion) | D | 2 | 2 | 5 | 3 | 2 | 1 | 5 | 1 | 2,65 † | Uitsluiten | vervangen door kas na leases en rente |
| 71 | Piotroski F-score | E | 2 | 3 | 4 | 2 | 3 | 2 | 4 | 1 | 2,65 | P3 | de negen signalen staan al als verloop |
| 72 | Quick ratio | E | 2 | 2 | 5 | 3 | 2 | 1 | 5 | 1 | 2,65 † | Uitsluiten | — |
| 73 | ROIC min WACC | B | 4 | 2 | 2 | 2 | 3 | 3 | 2 | 2 | 2,65 † | P2 | onderdeel van stap 13–14 |
| 74 | Shiller-CAPE voor één aandeel (10 jaar, reëel) | A | 3 | 3 | 2 | 3 | 2 | 2 | 3 | 2 | 2,65 † | P3 | nieuw; in de EU te weinig XBRL-jaren |
| 75 | Historische marktwaarderingen | F | 2 | 3 | 3 | 3 | 3 | 2 | 3 | 1 | 2,60 | P3 | marktpagina |
| 76 | Accrual ratio | D | 3 | 2 | 4 | 1 | 3 | 2 | 4 | 1 | 2,55 † | P3 | de kasbrug toont hetzelfde in bedragen |
| 77 | Dividend discount model | G | 2 | 2 | 4 | 3 | 3 | 1 | 4 | 1 | 2,55 † | P3 | — |
| 78 | Altman Z-score | E | 2 | 2 | 4 | 1 | 3 | 2 | 4 | 2 | 2,35 † | Uitsluiten | — |
| 79 | Beneish M-score | E | 2 | 2 | 3 | 1 | 3 | 3 | 3 | 4 | 2,30 † | Uitsluiten | — |
| 80 | EV / vrije kasstroom | A | 3 | 2 | 2 | 2 | 2 | 2 | 3 | 2 | 2,30 † | P3 | — |
| 81 | Schuld / eigen vermogen | E | 2 | 2 | 3 | 3 | 2 | 1 | 4 | 1 | 2,30 † | Uitsluiten | — |
| 82 | Tobin's Q van de markt | F | 2 | 2 | 3 | 2 | 3 | 2 | 3 | 2 | 2,30 † | Uitsluiten | — |
| 83 | EV / EBITDA | A | 2 | 2 | 2 | 2 | 4 | 2 | 3 | 2 | 2,25 † | Uitsluiten | — |
| 84 | PEG | A | 2 | 1 | 3 | 3 | 2 | 2 | 4 | 2 | 2,20 † | Uitsluiten | — |
| 85 | CROIC | B | 2 | 2 | 2 | 2 | 1 | 2 | 3 | 1 | 1,90 † | Uitsluiten | — |
| 86 | Economic Value Added | B | 2 | 2 | 2 | 2 | 2 | 1 | 2 | 1 | 1,90 † | Uitsluiten | — |
| 87 | PEGY | A | 2 | 1 | 3 | 2 | 1 | 1 | 4 | 1 | 1,85 † | Uitsluiten | — |
| 88 | Hussman margegecorrigeerde koers / winst (markt) | F | 2 | 2 | 2 | 1 | 1 | 2 | 2 | 2 | 1,75 † | Uitsluiten | — |
| 89 | Tobin's Q (onderneming) | A | 1 | 1 | 1 | 1 | 3 | 2 | 1 | 3 | 1,35 † | Uitsluiten | — |

† = betrouwbaarheid of databeschikbaarheid lager dan 3.

| Categorie | Aantal | Waarvan |
|---|---:|---|
| P0 · essentieel voor de basis | 21 | 16 bestaan, 3 horen bij stap 10, 2 zijn nieuw |
| P1 · hoge toegevoegde waarde | 13 | 1 bestaat voor SEC-indieners, 12 zijn nieuw of een verfijning van wat bestaat |
| P2 · geschikt voor verdieping | 26 | |
| P3 · specialistisch of experimenteel | 14 | |
| Uitsluiten | 14 | |
| Vervangen | 1 | De bestaande noemer van 07f |

### 2.3 Moet de weging anders?

**De volgorde hangt nauwelijks aan de gewichten.** De lijst is opnieuw gerangschikt met drie andere wegingen. De
rangcorrelatie met de lijst hierboven bleef 0,98 of hoger, en 23 of 24 van de eerste 25 kengetallen bleven
dezelfde.

| Andere weging | Rangcorrelatie | Zelfde kengetallen in de eerste 25 |
|---|---:|---:|
| Alle acht criteria even zwaar | 0,98 | 23 |
| Het voorstel hieronder | 0,98 | 24 |
| Zonder wetenschappelijke onderbouwing | 0,99 | 24 |

De gewichten verfijnen dus weinig. Vier keuzes doen er wel toe.

1. **Maak van datakwaliteit een poort en geen gewicht.** De opdracht zegt het al: een hoge totaalscore mag
   onvoldoende datakwaliteit niet compenseren. Met gewichten gebeurt dat toch. De impliciete risicopremie scoort
   3,30 met een 2 voor betrouwbaarheid. De poort houdt 37 van de 89 kengetallen buiten P0 en P1, ongeacht hun score.
2. **Voeg onderscheidend vermogen en beperkte overlap samen.** In de scores van dit onderzoek hangen zij sterk
   samen (correlatie 0,78), net als databeschikbaarheid en technische haalbaarheid (0,85). Acht criteria meten
   ongeveer vijf dingen.
3. **Meet toegevoegde waarde tegenover wat er al staat.** De vijfde marge is minder waard dan de eerste. Zonder
   die regel wint elke variant van een goed kengetal.
4. **Splits wetenschappelijke onderbouwing in twee vragen.** "Voorspelt het rendement?" is iets anders dan "meet
   het wat het belooft?". Voor AIMM telt de tweede vraag zwaarder: de belegger wil één bedrijf beoordelen, geen
   mandje selecteren. EV / EBITDA presteerde in vergelijkend onderzoek het best en is toch afgewezen (paragraaf 15).
   Veel gepubliceerde verbanden verzwakken bovendien: rendementen liggen na publicatie gemiddeld 58% lager
   ([McLean en Pontiff 2016](https://api.openalex.org/works/doi:10.1111/jofi.12365)) en 65% van 452 onderzochte
   verbanden haalt de gangbare drempel niet bij herhaling
   ([Hou, Xue en Zhang 2020](https://ideas.repec.org/a/oup/rfinst/v33y2020i5p2019-2133..html)). Een tegengeluid:
   volgens [Jensen, Kelly en Pedersen (2021)](https://www.nber.org/papers/w28432) is de meerderheid wel te herhalen.

**Voorstel.** Betrouwbaarheid en databeschikbaarheid elk minstens 3 als poort voor P0 en P1. Daarboven:
toegevoegde waarde tegenover het bestaande 30%, begrijpelijkheid 20%, betrouwbaarheid 15%, voegt iets toe 15%
(samenvoeging van OV en BO), databeschikbaarheid 10%, onderbouwing 5% en technische haalbaarheid 5%.
Begrijpelijkheid weegt zwaarder omdat AIMM ook voor minder ervaren beleggers leesbaar moet zijn.

De scores zelf blijven een oordeel van dit onderzoek. Een andere beoordelaar geeft andere cijfers. De poort en de
motivering per kengetal in paragraaf 7 zijn daarom belangrijker dan het tweede cijfer achter de komma.

## 3. De primaire selectie: hooguit tien kengetallen

Het overzicht beantwoordt twee vragen met elk vijf tegels. Is dit een goed bedrijf? Wat betaal ik ervoor? Elke
tegel is een vraag met één getal, de periode, de eenheid en de status in woorden.

| # | Vraag op de tegel | Kengetal | Vergelijking op de tegel | Beleggersvraag uit de opdracht | Stand |
|---:|---|---|---|---|---|
| 1 | Wat blijft over van 100 omzet? | Operationele marge | Eigen band over de jaren | Hoe goed verdient het bedrijf? Hoe duurzaam? | Bestaat; band nieuw |
| 2 | Wat verdient het per 100 kapitaal? | Rendement op aangewend kapitaal | Eigen band | Hoe efficiënt wordt kapitaal ingezet? | Bestaat; band nieuw |
| 3 | Groeit de winst mee met de omzet? | Groei van omzet en van winst per aandeel, met het aandeel van minder aandelen | Naast elkaar | Komt de groei bij de aandeelhouder terecht? | Bestaat; het aandeel is nieuw |
| 4 | Wordt de winst kas? | Kas na leases en rente per 100 groepswinst | Hele periode en laatste drie jaren | Wordt de winst daadwerkelijk kas? | Bestaat; drie jaren nieuw |
| 5 | Kan het een klap aan? | Rentedekking met leaserente | Krapste jaar | Hoe financieel weerbaar is het bedrijf? | Stap 10 |
| 6 | Hoeveel keer de jaarwinst? | Koers / winst met de leeftijd van de winst | Eigen historie | Hoeveel betaal ik? Hoe verhoudt dat zich tot de eigen historie? | Bestaat |
| 7 | En op de gemiddelde winst? | Koers / gemiddelde winst per aandeel van het laatste boekjaar, en bij de gemiddelde marge | Naast tegel 6 | Hoe afhankelijk is de waardering van het laatste jaar? | Nieuw (herziening 07f) |
| 8 | Hoeveel kas op de prijs? | Kasrendement | Naast het winstrendement | Hoeveel betaal ik voor de verdienkracht? | Bestaat |
| 9 | Hoeveel keert het bedrijf uit? | Dividend en inkoop als deel van de kas | Eén jaar en de periode | Komt de groei bij de aandeelhouder terecht? | Bestaat |
| 10 | Welke groei vraagt de koers? | Vereiste groei bij een rendementseis | Groei van de getoonde jaren | Welke prestaties veronderstelt de koers? | Stap 13 |

Drie keuzes vragen uitleg.

- **Het aantal aandelen heeft geen eigen tegel.** Het staat in tegel 3 als verklaring van het verschil tussen
  groepswinst en winst per aandeel. Daar hoort het.
- **De sector en de markt staan niet in het overzicht.** De vergelijking is de eigen historie. Een
  sectorvergelijking kiest de belegger zelf (8.6); de markt krijgt een eigen pagina (paragraaf 5).
- **Tien is een bovengrens.** In een experiment hielp een beter leesbare opzet beleggers met weinig kennis niet: zij
  raakten door de beslissing als geheel overweldigd
  ([Agnew en Szykman 2004](https://crr.bc.edu/asset-allocation-and-information-overload-the-influence-of-information-display-asset-choice-and-investor-experience/)).
  Deelname aan pensioenregelingen is hoger bij een handvol fondsen dan bij tien of meer
  ([Iyengar, Huberman en Jiang 2003](https://pensionresearchcouncil.wharton.upenn.edu/?p=643)). Dat onderzoek gaat
  over fondskeuze en niet over kengetallen. De richting is wel duidelijk: minder en beter uitgelegd.

Bij banken en verzekeraars wisselt de selectie (paragraaf 6): kosten tegenover baten, rendement op eigen vermogen en
koers / boekwaarde vervangen marge, kapitaalrendement en kasrendement.

## 4. De selectie voor gevorderde beleggers

Deze kengetallen staan op niveau 2, in de kaarten van **Verdienkracht** en **Prijs**. Zij verklaren een tegel uit
het overzicht. Geen ervan staat los.

| Kaart of regel | Verklaart tegel | Wat de gevorderde belegger ermee ziet | Prioriteit |
|---|---:|---|---|
| Rendementsontleding | 3, 6 | Welk deel van het koersrendement kwam uit winst, aandelen, waardering en dividend | P0 |
| Koers / winst met de toen bekende winst, als dagband | 6 | De plaats in de eigen historie zonder kennis achteraf | P1 |
| Winstrendement als as | 6, 8 | Leesbaar bij verlies en bij winst rond nul | P1 |
| Koers / winst op de laatste twaalf maanden | 6 | Actueler, waar tussentijdse XBRL bestaat | P1 |
| Ingehouden winst, netto uitkering, aandelenbeloning tegenover inkoop | 3, 9 | Waarom de winst wel of niet groeit, en of de inkoop het aantal aandelen echt verkleint | P1 |
| Deel van de koers zonder groei, impliciet rendement, gevoeligheidstabel | 10 | Hoe gevoelig de vereiste groei is voor de rendementseis | P1 |
| Kostenopbouw per 100 omzet | 1 | Of een margeverandering uit inkoop, verkoop of overhead komt | P2 |
| Waardeverminderingen en boekresultaten | 1 | Hoe bijzonder het resultaat van een jaar was | P2 |
| Goodwill en overnames in het kapitaal | 2 | Hoeveel van het rendement aan betaalde overnameprijzen hangt | P2 |
| Effectieve belastingdruk, ROIC na belasting | 2 | Het rendement na belasting, naast de rendementseis | P2 |
| Nettoschuld tegenover kas (aflossingsjaren), EV / EBIT | 5, 6 | Hoeveel van de prijs schuld is | P2 |
| Onderhoud tegenover groei, owner earnings | 4, 8 | De kas als het bedrijf alleen in stand houdt wat er is, met ≈ | P2 |
| Cash conversion cycle | 4 | Wie het werkkapitaal financiert. Alleen handel en industrie | P2 |
| Rendement op aanvullend kapitaal | 2 | Alleen bij acht of meer vergelijkbare jaren | P2 |
| Koers / verwachte winst | 6 | Alleen als gemarkeerde verwachting met de winstdefinitie | P2 |
| Volledige waardering, scenario's, residual income | 10 | Stap 14 en 15; residual income voor banken en verzekeraars | P2 |

## 5. De selectie voor marktwaardering

**Aanbeveling: een aparte marktpagina, niet de bedrijfspagina.** Daar zijn drie redenen voor.

- **De maten zeggen iets over de markt over lange perioden, niet over dit aandeel nu.** Waarderingsratio's
  voorspellen vooral latere koersveranderingen over lange perioden
  ([Campbell en Shiller 2001](https://www.nber.org/papers/w8221)). Modellen die het marktrendement voorspellen,
  presteren bovendien zwak, binnen en buiten de steekproef
  ([Welch en Goyal 2008](https://ideas.repec.org/a/oup/rfinst/v21y2008i4p1455-1508.html)).
- **De lange reeksen bestaan alleen voor de Verenigde Staten** ([Shiller](http://www.econ.yale.edu/~shiller/data.htm)).
  Naast een Europees aandeel suggereren zij een verband dat de gegevens niet dragen.
- **Op een bedrijfspagina leest een marktmaat als een oordeel over het aandeel.**

| Kengetal | Plaats | Prioriteit | Motivering |
|---|---|---|---|
| Shiller-CAPE, Verenigde Staten | Marktpagina | P2 | De best gedocumenteerde marktmaat. Altijd met het voorbehoud dat boekhoudregels de reeks veranderen ([Siegel 2016](https://rpc.cfainstitute.org/research/financial-analysts-journal/2016/the-shiller-cape-ratio-a-new-look)) |
| Reële rente | Marktpagina, en invoer voor stap 13 | P2 | Verklaart een deel van de hoogte van alle waarderingen |
| Impliciete risicopremie | Invoer voor de rendementseis | P2 | Geen tegel. De uitkomst hangt aan het model en het moment: 4,23% op 1 januari 2026 ([Damodaran 2026](https://aswathdamodaran.blogspot.com/2026/01/data-update-2-for-2026-equities-get.html)) en 4,62% op 1 december 2026 ([Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/home.htm)); ongeveer 3% in een ander model en een andere periode ([Claus en Thomas 2001](https://ideas.repec.org/a/bla/jfinan/v56y2001i5p1629-1666.html)) |
| Risicovrije rente naast het winstrendement | Bedrijfspagina, als lijn | P2 | Alleen de lijn, nooit het verschil als signaal. De vergelijking zet een reëel naast een nominaal getal ([Asness 2003](https://www.aqr.com/Insights/Research/Journal-Article/Fight-the-Fed-Model)) |
| Excess CAPE Yield | Marktpagina, tweede lijn | P3 | Vergelijkt met de reële rente en ontloopt daarmee, naar eigen afleiding, het bezwaar van Asness ([Shiller, Black en Jivraj 2020](https://www.fa-mag.com/news/making-sense-of-sky-high-stock-prices-59173.html)). Jong en weinig getoetst |
| Buffett-indicator | Marktpagina | P3 | Buffett deelde door het nationaal inkomen en noemde zelf beperkingen ([Buffett 2001](https://fortune.com/2001/12/10/warren-buffett-stock-market/)). De band tussen een bedrijf en zijn thuiseconomie wordt zwakker ([Vohra 2021](https://rpc.cfainstitute.org/blogs/enterprising-investor/2021/the-buffett-indicator-revisited-market-cap-to-gdp-and-valuations)) |
| Historische marktwaarderingen | Marktpagina | P3 | Achtergrond bij CAPE |
| Tobin's Q van de markt | — | Uitsluiten | De gangbare benadering met boekwaarde mist immateriële activa ([Bartlett en Partnoy 2020](https://corpgov.law.harvard.edu/2018/03/02/the-misuse-of-tobins-q/)) |
| Margegecorrigeerde koers / winst van Hussman | — | Uitsluiten | Eigen marktcommentaar van één vermogensbeheerder. De correlaties die hij voor zijn eigen maten meldt, zijn eigen opgave en niet onafhankelijk getoetst ([Hussman 2015](https://www.hussmanfunds.com/wmc/wmc150518.htm); [2017](https://www.hussmanfunds.com/wmc/wmc170904.htm)) |

De marktpagina is geen voorwaarde voor de bedrijfspagina. Alleen de rente en de risicopremie zijn eerder nodig, als
invoer voor de rendementseis in stap 13.

## 6. Matrix per bedrijfsmodel

### 6.1 Heeft elk bedrijfsmodel een eigen selectie nodig?

Nee, niet twaalf. De twaalf groepen uit de opdracht zijn van twee soorten.

- **Vier vragen een ander financieel model:** banken, verzekeraars, vastgoed, en in mindere mate grondstoffen. Bij
  een bank is schuld de grondstof en geen financiering
  ([Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/financialsvccompanies.htm)). Marge,
  kapitaalrendement, nettoschuld en vrije kasstroom verliezen daar hun betekenis. AIMM kent dit onderscheid al:
  Normalisatie kiest het model eenmaal uit de publicatie.
- **De andere acht zijn eigenschappen die uit de cijfers zelf blijken.** "Cyclisch" is een brede band.
  "Kapitaalintensief" is een hoge verhouding van investeringen tot omzet. "Verlieslatend" is een negatieve winst.
  "Retail" is een grote leaseverplichting en een negatieve geldcyclus. Een kaart kan verschijnen of wegblijven op
  grond van wat de publicatie bevat, zonder sectorlabel.

Dat past bij twee vaste uitgangspunten van AIMM: geen uitzonderingen per onderneming, en alleen publieke bronnen.
Een vrij beschikbare sectorindeling per onderneming bestaat bovendien alleen voor SEC-indieners, als SIC-code. ICB
vraagt een licentie ([LSEG](https://www.lseg.com/en/ftse-russell/industry-classification-benchmark-icb)); de voorwaarden van
GICS zijn niet geverifieerd.

### 6.2 Universeel

Deze kengetallen gelden voor elk bedrijfsmodel, met de genoemde uitzondering.

| Kengetal | Uitzondering |
|---|---|
| Omzetgroei, winstgroei en groei van de winst per aandeel, met het aandeel van minder aandelen | Bij banken en verzekeraars baten in plaats van omzet |
| Verandering van het aantal aandelen, inkoop en uitgifte | — |
| Dividend en inkoop tegenover wat is verdiend | Bij banken en verzekeraars tegenover de winst, niet de kas |
| Koers / winst naast de eigen historie | Niet bij verlies. Niet als hoofdmaat bij vastgoed |
| Totaalrendement en rendementsontleding | De ontleding vervalt bij verlies in begin- of eindjaar |
| Bandbreedte van de kernmaat van het model | Minstens drie jaren |

### 6.3 Per bedrijfsmodel

| Bedrijfsmodel | Kern | Toevoegen | Ongeschikt of alleen met voorbehoud | Bron |
|---|---|---|---|---|
| Retail en supermarkten | Operationele marge, kapitaalrendement, kas na leases en rente, rentedekking met leaserente | Leases als deel van de schuld. Werkkapitaal en geldcyclus. Kostenopbouw per 100 omzet. Vergelijkbare omzet staat alleen in tekst | Current en quick ratio (structureel onder 1). EV / EBITDA tussen IFRS en US GAAP. Operationele kasstroom ÷ winst. Altman Z-score | [IASB 2016](https://www.ifrs.org/news-and-events/news/2016/01/iasb-shines-light-on-leases-by-bringing-them-onto-the-balance-sheet/); [ACCA](https://www.accaglobal.com/gb/en/student/exam-support-resources/fundamentals-exams-study-resources/f9/technical-articles/wcm.html) |
| Industriële ondernemingen | Het reguliere model volledig | Investeringen tegenover afschrijvingen. Geldcyclus. Goodwill en overnames | Koers / boekwaarde als hoofdmaat | Paragraaf 7 |
| Technologie en software | Brutomarge, operationele marge, kas | Aandelenbeloning tegenover inkoop en kas. Netto verandering van het aantal aandelen. Onderzoekskosten als deel van de omzet | Koers / boekwaarde en Tobin's Q: zelf ontwikkelde activa ontbreken. Kapitaalrendement alleen met voorbehoud, om dezelfde reden. Investeringen ÷ afschrijvingen | [Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/intangiblevaluedriver.htm); [Damodaran 2014](https://aswathdamodaran.blogspot.com/2014/02/stock-based-employee-compensation-value.html); [Lev en Srivastava 2022](https://ideas.repec.org/a/now/jnlcfr/104.00000115.html) |
| Banken | Rendement op eigen vermogen, koers / boekwaarde, kosten tegenover baten | Kernkapitaal tegenover risicogewogen activa, rentemarge en kredietverliezen. Het kernkapitaal is een toezichtcijfer en staat niet in de hoofdstaten | Marge, kapitaalrendement, elke maat met ondernemingswaarde, nettoschuld, rentedekking, kasrendement, geldcyclus, current ratio | [Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/bankvaluedriver.htm); [Damodaran 2011](https://aswathdamodaran.blogspot.com/2011/03/breach-of-trust-bank-valuation-after.html); [BIS 2019](https://www.bis.org/publications/fsi-summary-definition-capital-basel-iii-executive-summary); [EBA 2026](https://www.eba.europa.eu/publications-and-media/press-releases/eueea-banks-maintain-strong-profitability-lending-growth-continues-pace-and-capital-ratios-show-some) |
| Verzekeraars | Rendement op eigen vermogen, koers / boekwaarde | Schade en kosten tegenover premie (combined ratio). Solvabiliteit volgens Solvency II, uit het toezichtverslag | Als bij banken. Reeksen van vóór en na IFRS 17 (2023) niet middelen zonder voorbehoud | [Richtlijn 2009/138/EG](https://www.legislation.gov.uk/eudr/2009/138/article/101); [IFRS 17](https://www.ifrs.org/issued-standards/list-of-standards/ifrs-17-insurance-contracts/); [Verisk 2017](https://www.verisk.com/blog/insurance-fundamentals-interpret-combined-ratios-related-metrics/) |
| Vastgoed en REIT's | Koers tegenover vermogenswaarde, schuld tegenover vastgoedwaarde, rentedekking | Resultaat zonder herwaarderingen en verkoopresultaten (FFO, EPRA Earnings). Dit zijn maatstaven van brancheorganisaties en geen standaardbegrippen in XBRL | Koers / winst op de nettowinst: herwaarderingen lopen door de winst. Kapitaalrendement. Maten met afschrijvingen | [Nareit](https://www.reit.com/glossary/funds-operation-ffo); [EPRA](https://www.epra.com/finance/guidelines); [IAS 40](https://www.ifrs.org/issued-standards/list-of-standards/ias-40-investment-property/) |
| Energie en grondstoffen | Winst bij gemiddelde marge en gemiddelde reële winst over een volle cyclus. Bandbreedte. Rentedekking in het krapste jaar | Kas na investeringen over de cyclus. Reserves staan niet in XBRL | Koers / winst op één jaar. PEG. Groei tussen twee jaren. Eeuwige groei in een waardering: reserves zijn eindig | [Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/commoditycompanies.htm); [Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/commodityvaluedrivers.htm); [SPE](https://www.spe.org/en/industry/reserves/) |
| Nutsbedrijven | Rentedekking, investeringen tegenover afschrijvingen, dekking van het dividend | Schuld tegenover de gereguleerde activa en het toegestane rendement. Die komen van de toezichthouder en staan niet in XBRL | Kasrendement als oordeel: de kas is door investeringen vaak structureel laag. Ingehouden winst als maat voor groei | [CEER 2025](https://www.ceer.eu/publication/report-on-regulatory-frameworks-for-european-energy-networks-2024/); [Oxera 2013](https://www.oxera.com/insights/agenda/articles/what-is-the-future-of-financeability-tests/) |
| Farmacie | Brutomarge, operationele marge, kas | Onderzoekskosten als deel van de omzet. Goodwill en overnames | Kapitaalrendement zonder voorbehoud: onderzoek is een investering die als kosten is geboekt. Koers / boekwaarde | [Damodaran 1999](https://ideas.repec.org/p/fth/nystfi/99-024.html) |
| Kapitaalintensieve ondernemingen | Kapitaalrendement, omloop, kas na leases en rente, rentedekking | Investeringen tegenover afschrijvingen. Onderhoud tegenover groei, met ≈ | EV / EBITDA: de maat laat juist de investeringen weg. Operationele kasstroom ÷ winst | [Buffett 1987](https://www.berkshirehathaway.com/letters/1986.html); [Peddireddy 2021](https://api.openalex.org/works?search=%22Estimating%20Maintenance%20CapEx%22&per-page=3) |
| Cyclische ondernemingen | Bandbreedte. Koers / winst op de gemiddelde winst en bij de gemiddelde marge | Rentedekking in het krapste jaar. Kas over de hele cyclus | Koers / winst op een piek- of daljaar zonder context. Groei tussen twee jaren. PEG | [CFA Institute 2026](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/market-based-valuation-price-enterprise-value-multiples) |
| Verlieslatende groeibedrijven | Omzetgroei, brutomarge, kasverbruik, verandering van het aantal aandelen | Aantal jaren kas bij het huidige verbruik. Koers / omzet met de marge die de koers vraagt. Aandelenbeloning | Koers / winst, PEG, kasrendement, rentedekking, uitkering. Het winstrendement blijft wel bepaald. De "regel van 40" is een vuistregel zonder vaste winstdefinitie | [Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/younggrowthvaluedrivers.htm); [Damodaran 2016](https://aswathdamodaran.blogspot.com/2016/08/the-bonfire-of-venture-capital-good-bad.html); [Feld 2015](https://feld.com/archives/2015/02/rule-40-healthy-saas-company/) |

### 6.4 Wat dit voor AIMM betekent

1. **Twee modellen bestaan: regulier, en banken met verzekeraars.** Vastgoed is het derde dat een eigen model
   verdient. De kernmaten daarvan staan buiten XBRL, dus dat vraagt een besluit van Erwin over tekst.
2. **Binnen het reguliere model verschijnen kaarten op grond van de publicatie.** Geen kostprijs in de winststaat:
   geen brutomarge. Geen handelsposten op de balans: geen geldcyclus. Verlies: geen koers / winst, wel het
   winstrendement en het kasverbruik.
3. **Sectorcijfers van toezichthouders en brancheorganisaties blijven open** tot een stap ze uitdrukkelijk toelaat.
   Dat geldt voor kernkapitaal, Solvency II-ratio, EPRA-maatstaven, reserves en gereguleerde activa.
4. **Wat hier niet in de gelezen bronnen is bevestigd:** het rendement op tastbaar eigen vermogen als benoemde
   maatstaf, de rekenregels van AFFO en EPRA NTA, en schuldmaatstaven van kredietbeoordelaars voor nutsbedrijven.
   Zij staan daarom niet in de matrix.

## 7. Elk kengetal in het vaste format

De opdracht vraagt vijftien onderdelen per kengetal. Zij staan in twee tabellen per groep, zodat elke tabel
leesbaar blijft.

- **7.1 Betekenis:** beleggersvraag, definitie, formule, interpretatie, valkuilen, bedrijfsmodel en overlap.
- **7.2 Uitvoering:** brondata, historie, betrouwbaarheid, wetenschappelijk bewijs, databeschikbaarheid,
  implementatie, visualisatie en prioriteit, met het oordeel.

Koers / winst staat daarnaast volledig uitgewerkt in paragraaf 8. De bedragen voor Ahold komen uit paragraaf 12.

Een aantal kandidaten uit de opdracht staat onder een andere naam.

| Kandidaat uit de opdracht | Staat hier als |
|---|---|
| Genormaliseerde koers / winst | Koers / gemiddelde winst per aandeel van het laatste boekjaar, en koers / winst bij gemiddelde marge |
| Price-to-free-cash-flow en free cash flow yield | Kasrendement |
| Cash conversion ratio | Operationele kasstroom ÷ winst |
| Free cash flow conversion, kasstroom na leaseverplichtingen | Kas na leases en rente ÷ groepswinst |
| Verwatering | Verandering van het aantal aandelen |
| Nettoschuld ÷ vrije kasstroom, schuldaflossingscapaciteit | Nettoschuld ÷ kas na leases en rente, en aflossingsschema |
| Liquiditeitspositie | Kas tegenover wat binnen een jaar vervalt |
| Leasegecorrigeerde schuld | Leases in de schuld |
| Equity risk premium | Impliciete risicopremie |
| Impliciete groeiverwachtingen | Reverse DCF |
| Impliciete rendementsverwachtingen | Impliciet rendement |

### 7.1 Betekenis per kengetal

#### A · Waardering

| Kengetal | Beleggersvraag | Definitie en formule | Interpretatie | Valkuilen | Bedrijfsmodel | Overlap |
|---|---|---|---|---|---|---|
| Koers / winst, laatste jaarwinst | Hoeveel keer de jaarwinst betaal ik? | Koers ÷ verwaterde winst per gewoon aandeel van het laatste gepubliceerde boekjaar | Aantal jaarwinsten in de koers. Leesbaar naast de eigen historie en de leeftijd van de winst | Eén jaar kan een piek of dal zijn. De winst bevat eenmalige posten. Onbepaald bij verlies. De winst blijft tot veertien maanden na het boekjaareinde in gebruik | Positieve, redelijk stabiele winst. Niet voor vastgoed en verlieslatende groeiers | Winstrendement, kasrendement |
| Koers / winst, laatste twaalf maanden | Wat betaal ik voor de recentste winst? | Koers ÷ (jaarwinst + lopend jaar tot nu − dezelfde periode een jaar eerder), per aandeel | Actueler dan de jaarwinst | Tussentijdse cijfers zijn niet gecontroleerd. In ESEF ontbreken ze. Een splitsing tussen de perioden vraagt omrekening | Als hierboven | Laatste jaarwinst |
| Koers / verwachte winst | Wat betaal ik voor de winst die analisten verwachten? | Koers ÷ gemiddelde verwachting van de winst per aandeel voor het volgende boekjaar | Lager dan op de gemelde winst: analisten verwachten groei, of zij rekenen met een andere winst | Verwachtingen vallen gemiddeld te hoog uit. Zij gelden vaak een aangepaste winst en niet de gemelde winst. Niet herleidbaar tot een jaarverslag | Breed gevolgde ondernemingen | Laatste jaarwinst |
| Koers / gemiddelde winst per aandeel, nominaal | Hoe afhankelijk is de waardering van het laatste winstjaar? | Koers ÷ gemiddelde van de gemelde winst per aandeel over vijf boekjaren | Hoger dan op de jaarwinst: het laatste jaar ligt boven het gemiddelde | Mengt drie dingen: het winstniveau, het aantal aandelen en de geldontwaarding. Bij Ahold verklaart het aantal aandelen ruim de helft van het verschil | Geen | De twee regels hieronder |
| Koers / gemiddelde winst per aandeel van het laatste boekjaar, ook reëel | Wat betaal ik voor de winst die het bedrijf gemiddeld maakte, verdeeld over de aandelen van het laatste boekjaar? | Koers ÷ (gemiddelde winst voor gewone aandeelhouders in het prijspeil van het laatste boekjaar ÷ gemiddeld aantal aandelen van het laatste boekjaar) | Het verschil met de jaarwinst toont alleen nog het winstniveau | Structurele groei of krimp maakt een gemiddelde achterhaald. Met aandelen betaalde overnames verhogen de totale winst. De inflatie van de verslagvaluta past niet altijd bij de afzetlanden | Cyclisch, kapitaalintensief, energie. Minder bij snelle groeiers | Margegenormaliseerd, CAPE |
| Koers / winst bij gemiddelde marge | Wat betaal ik als de marge terugkeert naar haar gemiddelde? | (Koers ÷ omzet per aandeel van het laatste boekjaar) ÷ gemiddelde nettomarge over de jaren | Hoger dan op de jaarwinst: de marge ligt nu boven haar gemiddelde | Veronderstelt terugkeer naar het gemiddelde en mist een blijvende verandering. De omzet zelf kan een piek zijn | Stabiele omzet met wisselende marge: retail, industrie, consumentengoederen. Niet bij grondstoffen en banken | Gemiddelde winst per aandeel van het laatste boekjaar |
| Shiller-CAPE voor één aandeel | Wat betaal ik over een hele winstcyclus? | Koers ÷ tienjarig gemiddelde van de reële winst per aandeel | Als de regel hierboven, met een langere cyclus | Tien jaar is voor één bedrijf zelden vergelijkbaar (overnames, afsplitsingen, IFRS 16). Hetzelfde aandelenprobleem als bij het nominale gemiddelde | Lang bestaande cyclische ondernemingen | Gemiddelde winst per aandeel van het laatste boekjaar |
| Winstrendement | Welk rendement levert de winst op de koers? | Winst per aandeel ÷ koers × 100% | Vergelijkbaar met rente en kasrendement. Ook bij verlies bepaald | Winst is geen uitkering. Een reëel rendement vergelijken met een nominale rente misleidt | Als koers / winst | Zelfde informatie als koers / winst |
| PEG | Hoe verhoudt de prijs zich tot de groei? | (Koers ÷ winst) ÷ jaarlijkse groei van de winst per aandeel in procenten | Onder 1 heet goedkoop. Dat is een vuistregel | Het lineaire verband heeft geen grondslag. De groei-invoer is willekeurig: bij Ahold 1,6, 4,1 of onbepaald. Negeert risico, herinvestering en rente. Groei door inkoop telt mee als groei | Geen | Reverse DCF beantwoordt de vraag beter |
| PEGY | Idem, met dividend | (Koers ÷ winst) ÷ (groei + dividendrendement) | Als PEG | Als PEG. Telt een rendement op bij een groeivoet | Geen | PEG |
| Koers / boekwaarde | Hoeveel keer het eigen vermogen betaal ik? | Koers ÷ eigen vermogen per gewoon aandeel, ook zonder goodwill | Alleen leesbaar naast het rendement op dat eigen vermogen | Inkoop en afgeboekte goodwill verlagen de boekwaarde. Zelf ontwikkelde merken en software staan niet op de balans. Eigen vermogen kan negatief zijn | Banken, verzekeraars, vastgoed. Nauwelijks bij merken en software | Rendement op eigen vermogen |
| Koers / omzet | Hoeveel betaal ik per euro omzet? | Beurswaarde ÷ omzet | Alleen leesbaar met de marge: koers / winst = (koers / omzet) ÷ nettomarge | Negeert schuld en marge. Een bedrijf met een lage marge lijkt altijd goedkoop | Verlieslatende groeiers, en als bouwsteen | Margegenormaliseerde koers / winst |
| Kasrendement | Hoeveel kas levert het bedrijf op de prijs die ik betaal? | Kas na leases en rente ÷ beurswaarde. Omgekeerd: koers ÷ vrije kasstroom | Naast het winstrendement: draagt de kas de winst? | Kas schommelt door werkkapitaal en investeringsgolven. Groei-investeringen drukken het getal. De beurswaarde vraagt een bewezen aandelenstand | Niet-financiële ondernemingen | Winstrendement, owner earnings yield |
| EV / EBITDA | Hoeveel betaal ik voor het bedrijf tegenover het resultaat vóór afschrijvingen? | (Beurswaarde + nettoschuld + minderheidsbelang) ÷ (bedrijfsresultaat + afschrijvingen) | Lager heet goedkoper | Negeert afschrijvingen en daarmee de investeringen en de huur. Onder IFRS 16 zit huur niet in EBITDA, onder US GAAP wel. Bij Ahold ≈ 6,4 tegenover ≈ 13,2 op het bedrijfsresultaat | Gebruik in overnamepraktijk | EV / EBIT |
| EV / EBIT | Hoeveel betaal ik voor het hele bedrijf, schuld inbegrepen? | Ondernemingswaarde ÷ bedrijfsresultaat | Vergelijkt bedrijven met verschillende schuld. Naast koers / winst zie ik hoeveel van de prijs schuld is | Vraagt volledige schuld met leases, kas en minderheidsbelangen. Het resultaat is vóór belasting | Niet-financiële ondernemingen met veel schuld of veel kas | Koers / winst, ROCE |
| EV / vrije kasstroom | Idem, tegenover kas | Ondernemingswaarde ÷ vrije kasstroom vóór rente | Als kasrendement, voor het hele bedrijf | Vraagt een kasstroom vóór financiering, dus een extra bewerking | Niet-financiële ondernemingen | Kasrendement |
| Tobin's Q | Betaal ik meer dan het kost om het bedrijf na te bouwen? | Marktwaarde ÷ vervangingswaarde van de activa | Boven 1: de markt waardeert boven herbouwkosten | De vervangingswaarde staat in geen jaarverslag. Boekwaarde is geen vervangingswaarde | Geen | Koers / boekwaarde |
| Owner earnings yield | Wat verdient het bedrijf voor mij als het alleen in stand houdt wat er is? | (Kas na leases en rente + investeringen − geschatte vervangingsbehoefte) ÷ beurswaarde | Hoger dan het kasrendement: het bedrijf investeert in groei | De vervangingsbehoefte is een schatting. Bij inflatie kost vervanging meer dan de afschrijving | Kapitaalintensief met groei-investeringen | Kasrendement |

#### B · Verdienkracht en kwaliteit

| Kengetal | Beleggersvraag | Definitie en formule | Interpretatie | Valkuilen | Bedrijfsmodel | Overlap |
|---|---|---|---|---|---|---|
| Brutowinstmarge | Wat blijft over na de inkoop of productie? | (Omzet − kostprijs) ÷ omzet | Een dalende brutomarge wijst op prijsdruk of duurdere inkoop | Wat in de kostprijs zit, verschilt per bedrijf. Bij een winststaat naar kostensoort ontbreekt de post | Handel, industrie, software. Niet bij banken en verzekeraars | Operationele marge |
| Operationele marge | Hoeveel blijft over van elke 100 omzet? | Bedrijfsresultaat ÷ netto-omzet | Verloop en bandbreedte zeggen meer dan één jaar | Eenmalige posten. Leases: onder IFRS zit de leaserente buiten het resultaat, onder US GAAP erin | Reguliere ondernemingen | Brutomarge, ROCE |
| Nettowinstmarge | Wat blijft over na rente en belasting? | Groepswinst ÷ omzet | Vooral nuttig als bouwsteen | Mengt bedrijfsvoering, financiering en belasting | Reguliere ondernemingen | Operationele marge |
| Rendement op eigen vermogen | Wat verdient het bedrijf op het geld van de aandeelhouders? | Winst voor aandeelhouders ÷ gemiddeld eigen vermogen | Hoog is alleen goed als het niet uit schuld komt | Schuld en inkoop verhogen het rendement zonder betere bedrijfsvoering. Onbepaald bij negatief eigen vermogen | Banken, verzekeraars. Bij reguliere ondernemingen alleen ontleed | ROCE |
| Rendement op totale activa | Wat verdient het bedrijf op alles wat het bezit? | Groepswinst ÷ gemiddelde activa | Laag bij kapitaalintensief, hoog bij kapitaallicht | Winst na rente tegenover activa vóór financiering: teller en noemer passen niet | Banken, als aanvulling | ROCE |
| ROCE, voor belasting | Wat verdient het bedrijf per 100 aangewend kapitaal? | Bedrijfsresultaat ÷ gemiddelde (totale activa − kortlopende verplichtingen) | Verloop, en de ontleding in marge en omloop | Kas blijft in het kapitaal. Kortlopende financiering verlaagt het. Goodwill telt mee | Reguliere ondernemingen | ROIC |
| ROIC, na belasting | Wat verdient het bedrijf op het geïnvesteerde kapitaal, na belasting? | Bedrijfsresultaat × (1 − belastingdruk) ÷ gemiddeld (eigen vermogen + bruto schuld met leases − kas) | Vergelijkbaar met de kapitaalkosten | Vraagt volledige schuld en kas. De belastingdruk is een keuze. Afgeboekte goodwill verhoogt het rendement | Reguliere ondernemingen | ROCE |
| CROIC | Idem, in kas | Vrije kasstroom ÷ geïnvesteerd kapitaal | Als ROIC, op kasbasis | Erft de schommeling van de kasstroom en de onzekerheid van het kapitaal | Geen | ROIC, kas tegenover winst |
| Rendement op aanvullend kapitaal | Wat levert nieuw geïnvesteerd kapitaal op? | Verandering van het bedrijfsresultaat ÷ verandering van het aangewende kapitaal over dezelfde jaren | Hoger dan het gemiddelde rendement: groei schept waarde | Zeer gevoelig voor begin- en eindjaar. Bij Ahold +6%, −26%, −15% of +132%, naar gelang de jaren | Alleen met lange reeksen | ROCE, herinvesteringsgraad |
| ROIC min WACC | Verdient het bedrijf meer dan zijn kapitaal kost? | ROIC na belasting − gewogen kapitaalkosten | Positief: waardecreatie | De kapitaalkosten zijn een aanname. Een verschil van één procentpunt valt binnen de onzekerheid | Reguliere ondernemingen | Reverse DCF |
| Economic Value Added | Idem, in geld | (ROIC − WACC) × geïnvesteerd kapitaal | Als hierboven | Als hierboven, plus tientallen correcties in de oorspronkelijke methode | Geen | ROIC min WACC |
| Stabiliteit van marge en rendement | Hoe vast is de verdienkracht? | Laagste, middelste en hoogste waarde over de jaren, en de grootste daling tussen twee jaren | Een smalle band wijst op voorspelbaarheid | Vijf jaar bevat vaak geen crisis. Een smalle band is geen belofte | Alle | Weerbaarheid |
| Kapitaalomloop | Hoeveel omzet haalt het bedrijf uit 100 kapitaal? | Omzet ÷ gemiddeld aangewend kapitaal | Verklaart samen met de marge het rendement | Inflatie en wisselkoersen verhogen de omzet sneller dan de boekwaarde van oudere activa | Reguliere ondernemingen | ROCE |

#### C · Groei en aandeelhouderswaarde

| Kengetal | Beleggersvraag | Definitie en formule | Interpretatie | Valkuilen | Bedrijfsmodel | Overlap |
|---|---|---|---|---|---|---|
| Omzetgroei | Groeit het bedrijf? | Omzet eindjaar ÷ omzet beginjaar − 1, en per jaar | Naast de winstgroei | Bevat overnames, wisselkoersen, inflatie en soms een 53e week. Gevoelig voor het beginjaar | Alle | Organische groei |
| Winstgroei | Groeit de winst mee? | Idem voor bedrijfsresultaat en groepswinst | Minder dan de omzet: de marge daalt | Beginjaar bepaalt de uitkomst. Onbepaald bij een verliesjaar als begin | Alle | Marge |
| Groei van de winst per aandeel | Komt de groei bij mij aan? | Idem voor de verwaterde winst per aandeel | Meer dan de groepswinst: minder aandelen | Bij Ahold +15,2% vanaf 2021 en −1,6% vanaf 2022 | Alle | Verandering aantal aandelen |
| Groei van de vrije kasstroom per aandeel | Groeit de kas per aandeel? | Idem voor kas na leases en rente ÷ aantal aandelen | Als winst per aandeel | De kasstroom schommelt sterker dan de winst, dus de groei tussen twee jaren zegt weinig | Geen | Winst per aandeel, kas tegenover winst |
| Organische groei | Hoeveel groei komt uit de eigen bedrijfsvoering? | Omzetgroei zonder overnames, afstotingen en wisselkoersen | De zuiverste groeimaat | Eigen maatstaf van het bedrijf, zonder vaste definitie en niet in XBRL | Alle | Omzetgroei |
| Herinvesteringsgraad | Welk deel van de winst blijft in het bedrijf? | 1 − (dividend + inkoop) ÷ winst. Of: (investeringen boven vervanging + toename werkkapitaal + overnames) ÷ winst | Laag met hoog rendement: het bedrijf vindt weinig om in te investeren | Twee definities geven verschillende uitkomsten. Overnames maken het grillig | Reguliere ondernemingen | Uitkering, duurzame groei |
| Duurzame groeivoet | Welke groei kan het bedrijf zelf betalen? | Herinvesteringsgraad × rendement op het herinvesteerde kapitaal | Een hogere geëiste groei vraagt nieuw geld of een hoger rendement | Een identiteit bij vaste verhoudingen, geen voorspelling | Reguliere ondernemingen | Reverse DCF |
| Aandeleninkoop | Hoeveel geeft het bedrijf uit aan eigen aandelen? | Betaalde inkoop, in geld en als deel van de winst | Naast de daling van het aantal aandelen | Zegt niets over de prijs die is betaald. Kan uitgifte voor beloning slechts compenseren | Alle | Aantal aandelen |
| Verandering van het aantal aandelen | Groeit mijn aandeel in het bedrijf? | Aantal aandelen eindjaar ÷ beginjaar − 1 | Daling: een groter deel van de winst per aandeel | Een gewogen jaargemiddelde loopt achter op de stand. Afgeleid uit winst en winst per aandeel is het een schatting | Alle | Inkoop, winst per aandeel |
| Aandelenbeloning | Hoeveel van de inkoop compenseert alleen de beloning? | Kosten van aandelenbeloning ÷ operationele kasstroom, en ÷ inkoop | Hoog: de inkoop verkleint het aantal aandelen nauwelijks | De kosten zijn een schatting op de toekenningsdatum | Technologie, software. Elders klein | Inkoop, kas tegenover winst |
| Groei van het dividend per aandeel | Groeit wat ik ontvang? | Dividend per aandeel eindjaar ÷ beginjaar − 1 | Naast de groei van de winst per aandeel | Kan komen uit een hogere uitkering of minder aandelen, niet uit meer winst | Dividendbetalers | Winst per aandeel, uitkering |
| Uitkeringsrendement, netto | Hoeveel keert het bedrijf per jaar uit op de prijs? | (Dividend + inkoop − uitgifte) ÷ beurswaarde | Naast de dekking door kas | Inkoop wisselt per jaar. Uit schuld betaalde uitkering is niet vol te houden | Alle met uitkering | Kasrendement, dividendrendement |
| Rendementsontleding | Waar kwam het koersrendement vandaan? | Koersverandering = groei groepswinst × verandering aantal aandelen × verandering koers / winst, plus dividend | Onderscheidt wat het bedrijf verdiende van wat de markt ervoor betaalde | Het aantal aandelen is afgeleid. Bij verlies in begin- of eindjaar vervalt de ontleding | Alle met winst in beide jaren | Groei, koers / winst |

#### D · Kasstroom en winstkwaliteit

| Kengetal | Beleggersvraag | Definitie en formule | Interpretatie | Valkuilen | Bedrijfsmodel | Overlap |
|---|---|---|---|---|---|---|
| Operationele kasstroom / winst | Wordt winst kas? | Operationele kasstroom ÷ groepswinst | Boven 100% heet goed | De operationele kasstroom is vóór investeringen en onder IFRS vóór leases. Bij Ahold 309% | Geen | Kas na leases en rente |
| Kas na leases en rente / groepswinst | Wordt winst kas, na investeringen, huur en rente? | (Operationele kasstroom − bruto investeringen − leasebetalingen − rente per saldo) ÷ groepswinst, per jaar en over de periode | Rond 100%: de winst wordt kas | Groei-investeringen drukken de kas. De indeling van rente en leases verschilt per grondslag | Reguliere ondernemingen | Accrual ratio |
| Accrual ratio | Hoeveel van de winst is nog geen kas? | (Winst − operationele kasstroom) ÷ gemiddelde activa | Hoog en positief: winst loopt voor op kas | Afschrijvingen en leases maken het getal structureel negatief. Moeilijk uit te leggen | Geen | Kasbrug |
| Investeringen / omzet | Hoe kapitaalintensief is het bedrijf? | Bruto investeringen ÷ omzet | Stijgend: groei of duurdere vervanging | Zonder overnames en leases onvolledig | Reguliere ondernemingen | Investeringen / afschrijvingen |
| Investeringen / afschrijvingen | Investeert het bedrijf boven vervanging? | Bruto investeringen ÷ afschrijvingen op dezelfde activa | Boven 1: uitbreiding of duurdere vervanging | Afschrijving is geen vervangingsprijs | Kapitaalintensief | Herinvestering |
| Onderhoud tegenover groei | Welk deel van de investeringen houdt het bedrijf alleen in stand? | Afschrijvingen als schatting van de vervangingsbehoefte; het meerdere als groei | Scheidt uitkeerbare kas van groeigeld | Een ruwe schatting. Geen bedrijf meldt dit in XBRL | Kapitaalintensief | Owner earnings |
| Werkkapitaalontwikkeling | Financiert het bedrijf zijn groei met voorraden en crediteuren? | Verandering van voorraden, debiteuren en crediteuren in de kasbrug | Een structurele bijdrage van crediteuren is eindig | Verzamelposten mengen handels- en overige schulden | Handel, industrie | Cash conversion cycle |
| Cash conversion cycle | Hoe lang zit geld vast in de bedrijfsvoering? | Voorraaddagen + debiteurendagen − crediteurendagen | Negatief: leveranciers financieren het bedrijf | Balansstanden van één dag. Verzamelposten | Retail, industrie. Niet bij software en financiële bedrijven | Werkkapitaal |
| Dekking van dividend en inkoop | Draagt de kas de uitkering? | (Dividend + inkoop) ÷ kas na leases en rente | Boven 100%: uit schuld of reserves betaald | Eén jaar zegt weinig. Overnames staan er niet in | Alle met uitkering | Uitkeringsrendement |

#### E · Financiële gezondheid

| Kengetal | Beleggersvraag | Definitie en formule | Interpretatie | Valkuilen | Bedrijfsmodel | Overlap |
|---|---|---|---|---|---|---|
| Nettoschuld / EBITDA | Hoe zwaar is de schuld tegenover het resultaat? | (Schuld met leases − kas) ÷ (bedrijfsresultaat + afschrijvingen) | Lager betekent minder schuld tegenover het resultaat | Teller en noemer moeten leases gelijk behandelen. EBITDA is geen kas. Onder ESEF vaak alleen grenzen | Niet-financiële ondernemingen | Aflossingsjaren |
| Nettoschuld / kas na leases en rente | Hoeveel jaar kas is nodig om de schuld af te lossen? | (Leningen − kas) ÷ kas na leases en rente. Leases staan al in de kas | Jaren, bij gelijke kas en zonder uitkering | De kas schommelt. Leases lopen door en worden niet afgelost | Niet-financiële ondernemingen | Nettoschuld / EBITDA |
| Rentedekking | Hoeveel keer dekt het resultaat de rente? | Bedrijfsresultaat ÷ (rentelast + rente op leases) | Naast het krapste jaar | Onder US GAAP zit de rente op operationele leases in het resultaat | Niet-financiële ondernemingen | Nettoschuld |
| Schuld / eigen vermogen | Hoeveel schuld per euro eigen vermogen? | Schuld ÷ eigen vermogen | Hoger heet riskanter | Inkoop verkleint de noemer. Onbepaald bij negatief eigen vermogen | Geen | Solvabiliteit |
| Solvabiliteit | Welk deel van de balans is eigen geld? | Eigen vermogen ÷ balanstotaal | Bij banken een kernmaat, in hun eigen definitie | Als hierboven | Banken, verzekeraars | Schuld / eigen vermogen |
| Current ratio | Kan het bedrijf zijn korte schulden betalen? | Vlottende activa ÷ kortlopende verplichtingen | Boven 1 heet veilig | Een supermarkt met snelle voorraad en leverancierskrediet staat structureel onder 1. Ahold: 0,71 | Geen | Kas tegenover wat vervalt |
| Quick ratio | Idem, zonder voorraden | (Vlottende activa − voorraden) ÷ kortlopende verplichtingen | Als hierboven | Als hierboven | Geen | Current ratio |
| Kas tegenover wat binnen een jaar vervalt | Volstaat de kas voor wat financiers binnen een jaar terugvragen? | Kas ÷ kortlopende financiële verplichtingen, met grenzen | Onder 1: afhankelijk van nieuwe financiering | Kredietruimte en nieuwe kasstroom staan er niet in | Niet-financiële ondernemingen | Current ratio |
| Aflossingsschema en kredietruimte | Wanneer moet het bedrijf herfinancieren? | Aflossingen per jaar en ongebruikte kredietlijnen | Een piek binnen twee jaar is een risico | Staat alleen in tekst en tabellen van de toelichting | Niet-financiële ondernemingen | Kas tegenover wat vervalt |
| Leases in de schuld | Telt de huur mee als verplichting? | Leaseverplichtingen precies eenmaal in elke schuldmaat | Bij retail en luchtvaart het grootste deel van de schuld | Onder US GAAP staan operationele leases apart | Retail, luchtvaart, horeca | Alle schuldmaten |
| Altman Z-score | Loopt het bedrijf kans op faillissement? | 1,2 × werkkapitaal/activa + 1,4 × ingehouden winst/activa + 3,3 × bedrijfsresultaat/activa + 0,6 × beurswaarde/vreemd vermogen + 1,0 × omzet/activa | Onder 1,81 heet gevaar, boven 2,99 veilig | Gewichten uit een kleine groep industriële bedrijven van voor 1968. Straft negatief werkkapitaal en leases. Ahold ≈ 2,8: grijze zone voor een stabiele supermarktketen | Oorspronkelijk beursgenoteerde industrie | Rentedekking |
| Piotroski F-score | Verbetert de financiële positie? | Negen ja/nee-signalen over winst, kas, schuld, liquiditeit, uitgifte, marge en omloop | 8–9 heet sterk | Elk signaal weegt even zwaar. Meer schuld kan een punt opleveren via de liquiditeit. Getoetst op goedkope aandelen | Oorspronkelijk aandelen met hoge boekwaarde tegenover koers | Bestaande kaarten tonen dezelfde signalen als verloop |
| Beneish M-score | Is de winst gemanipuleerd? | Acht indexcijfers over debiteuren, marge, activa, omzetgroei, afschrijving, kosten, schuld en accruals | Boven een vaste grens heet verdacht | Een fraudemodel dat volgens de auteur ongeveer de helft van de gevallen herkent. Het aantal valse meldingen is in dit onderzoek niet geverifieerd. Een verdenking zonder bewijs past niet in een app die herleidbaarheid belooft | Geen | Kasbrug |

#### F · Markt en macro-economie

| Kengetal | Beleggersvraag | Definitie en formule | Interpretatie | Valkuilen | Plaats | Overlap |
|---|---|---|---|---|---|---|
| Shiller-CAPE | Is de markt als geheel duur? | Indexkoers ÷ tienjarig gemiddelde van de reële indexwinst | Hoog: lager verwacht rendement over lange perioden | Zegt weinig over de komende jaren. Boekhoudregels en inkoop veranderen de reeks | Marktpagina | Excess CAPE Yield |
| Excess CAPE Yield | Wat bieden aandelen boven obligaties? | 1 ÷ CAPE − reële tienjaarsrente | Hoog: aandelen aantrekkelijk tegenover obligaties | Erft de zwaktes van CAPE en de schatting van de reële rente | Marktpagina | CAPE, reële rente |
| Buffett-indicator | Idem, tegenover de economie | Beurswaarde van alle aandelen ÷ bruto nationaal product. In de praktijk vaak het bruto binnenlands product | Hoog heet duur | Bedrijven verdienen steeds meer buiten hun thuisland. Het aandeel beursgenoteerd verandert | Marktpagina | CAPE |
| Tobin's Q van de markt | Idem, tegenover herbouwkosten | Marktwaarde ÷ vervangingswaarde van alle bedrijfsactiva | Boven het langjarig gemiddelde heet duur | Immateriële activa ontbreken. Alleen voor de VS beschikbaar | Geen | CAPE |
| Hussman margegecorrigeerde koers / winst | Idem, bij normale marges | CAPE gecorrigeerd voor de afwijking van de winstmarge tot haar norm | Als CAPE | Eigen maatstaf van één vermogensbeheerder, niet onafhankelijk getoetst. Veronderstelt terugkeer van marges | Geen | CAPE |
| Impliciete risicopremie | Welk extra rendement eist de markt nu? | Het rendement dat de indexkoers gelijkstelt aan verwachte kasstromen, min de risicovrije rente | Invoer voor de kapitaalkosten | Rust op verwachte kasstromen en dus op aannames | Invoer voor stap 13 | Kapitaalkosten |
| Winstrendement tegenover obligatierente | Wat levert het aandeel boven een staatsobligatie? | Winstrendement − tienjaarsrente in de valuta van de koers | Een referentie, geen oordeel | Vergelijkt een reëel met een nominaal rendement | Bedrijfspagina, als lijn | Excess CAPE Yield |
| Reële rente | Wat levert risicovrij sparen na inflatie? | Rente op inflatiegeïndexeerde staatsobligaties | Verklaart een deel van de hoogte van alle waarderingen | Voor het eurogebied geen eenduidige reeks | Marktpagina, invoer | — |
| Historische marktwaarderingen | Hoe duur was de markt eerder? | Reeksen van de bovenstaande maten | Context | Lange reeksen bestaan vooral voor de VS | Marktpagina | CAPE |

#### G · Waardering op basis van verwachtingen

| Kengetal | Beleggersvraag | Definitie en formule | Interpretatie | Valkuilen | Bedrijfsmodel | Overlap |
|---|---|---|---|---|---|---|
| Discounted cash flow | Wat is het bedrijf waard? | Contante waarde van verwachte kasstromen plus eindwaarde | Eén waarde per aandeel | De eindwaarde bepaalt het grootste deel. Kleine wijzigingen in groei en kapitaalkosten verschuiven de uitkomst sterk | Reguliere ondernemingen met positieve kas | Reverse DCF |
| Reverse DCF | Welke groei of marge vraagt de koers? | Los de groei of marge op waarbij de contante waarde gelijk is aan de koers, bij vaste kapitaalkosten | Vergelijk de geëiste prestatie met de historie | De kapitaalkosten blijven een aanname. Bij een stabiel bedrijf is de uitkomst bijna rendementseis min kasrendement | Reguliere ondernemingen | Impliciet rendement |
| Dividend discount model | Wat zijn de dividenden waard? | Dividend volgend jaar ÷ (rendementseis − groei) | Bruikbaar bij stabiele uitkeerders | Zeer gevoelig voor het verschil tussen eis en groei. Negeert inkoop | Nutsbedrijven, banken | Reverse DCF |
| Residual income | Welk rendement op eigen vermogen vraagt de koers? | Boekwaarde + contante waarde van (rendement op eigen vermogen − kosten eigen vermogen) × boekwaarde | Koers / boekwaarde boven 1 vraagt een rendement boven de kosten | Rust op de boekwaarde en dus op boekhoudkeuzes | Banken, verzekeraars | Koers / boekwaarde |
| Earnings power value | Welk deel van de koers verklaart de huidige winst zonder groei? | (Genormaliseerde winst ÷ rendementseis) ÷ koers | De rest van de koers is betaald voor groei | Genormaliseerde winst en rendementseis zijn keuzes | Stabiele ondernemingen | Reverse DCF |
| Scenarioanalyse | Wat gebeurt er als het anders loopt? | Waardering onder samenhangende economische toestanden | Toont de bandbreedte van de waarde | Scenario's worden snel losse gunstige en ongunstige getallen | Alle | DCF |
| Gevoeligheidstabel | Hoe gevoelig is de uitkomst voor mijn aannames? | Uitkomst bij een raster van twee invoerwaarden | Laat zien welke aanname het oordeel draagt | Suggereert dat alle cellen even waarschijnlijk zijn | Alle | Reverse DCF |
| Impliciet rendement | Welk rendement biedt de koers als de winst niet groeit, of groeit zoals voorheen? | Uitkeringsrendement + groei van de totale winst | Vergelijk met de eigen rendementseis | Veronderstelt een gelijke waardering bij verkoop | Stabiele uitkeerders | Reverse DCF |

#### Aanvullingen uit dit onderzoek

| Kengetal | Beleggersvraag | Definitie en formule | Interpretatie | Valkuilen | Bedrijfsmodel | Overlap |
|---|---|---|---|---|---|---|
| Koers / winst met de toen bekende winst | Is deze prijs hoog voor dit bedrijf? | Per koersdag de koers ÷ de laatste jaarwinst die op die dag was gepubliceerd; daaruit laagste, middelste en hoogste waarde | Een plaats in de eigen historie zonder kennis achteraf | De reeks verspringt op elke publicatiedag. Vlak daarvoor is de winst het oudst | Als koers / winst | Koers / winst per boekjaareinde |
| Effectieve belastingdruk | Hoeveel van de winst gaat naar belasting? | Winstbelasting ÷ resultaat vóór belasting | Een sprong wijst op een eenmalige post | Latente belasting en verliescompensatie | Reguliere ondernemingen | Nettomarge |
| Kostenopbouw per 100 omzet | Waar verandert de marge? | Kostprijs, verkoopkosten en algemene kosten, elk ÷ omzet | Toont of een margeherstel uit inkoop, winkels of overhead komt | De indeling verschilt per bedrijf | Winststaat naar functie | Marges |
| Goodwill en overnames in het kapitaal | Hoeveel van het kapitaal is betaald voor overnames? | Goodwill en immateriële activa ÷ aangewend kapitaal; overnames ÷ alle investeringen | Hoog: het rendement hangt af van de betaalde overnameprijzen | Zelf ontwikkelde immateriële activa ontbreken | Overnemers | ROCE |
| Waardeverminderingen en boekresultaten | Hoeveel van het resultaat is bijzonder? | Bijzondere waardeverminderingen en resultaat op verkoop van activa ÷ bedrijfsresultaat | Groot en wisselend: het resultaat is geen goede maat voor één jaar | Herstructurering en schikkingen staan er niet in | Reguliere ondernemingen | Marge |
| Totaalrendement | Wat leverde het aandeel op? | Koersverandering plus dividend | Naast de ontleding | Zonder herbelegging en belasting | Alle | Rendementsontleding |

### 7.2 Uitvoering per kengetal

Historie: minimaal en ideaal aantal boekjaren. Bewijs: **E** empirisch verband, **T** theoretisch model of standaard,
**P** praktijkregel, **D** definitie, **O** eigen ontwerpkeuze of eigen narekening. Van wetenschappelijke artikelen is de
samenvatting gelezen, niet de volledige tekst (zie paragraaf 16).

#### A · Waardering

| Kengetal | Brondata | Historie | Betrouwbaarheid | Wetenschappelijk bewijs | Databeschikbaarheid | Implementatie | Visualisatie | Prioriteit en oordeel |
|---|---|---|---|---|---|---|---|---|
| Koers / winst op de laatste jaarwinst | Slotkoers. Verwaterde winst per aandeel. Publicatiedatum | 1 · 10 | De deling is exact. De winst is één jaar, met eenmalige posten | **E** Goedkope aandelen rendeerden gemiddeld hoger ([Fama en French 1992](https://ideas.repec.org/a/bla/jfinan/v47y1992i2p427-65.html); [Lakonishok, Shleifer en Vishny 1994](https://www.nber.org/papers/w4360)). Modellen die het marktrendement voorspellen, presteren zwak ([Welch en Goyal 2008](https://ideas.repec.org/a/oup/rfinst/v21y2008i4p1455-1508.html)) | Volledig, ESEF en SEC | Bestaat | Getal met de leeftijd van de winst, naast de band van de eigen historie | **P0** (4,25). Houden als ingang van **Prijs**. Nooit zonder leeftijd en historie |
| Koers / gemiddelde winst per aandeel van het laatste boekjaar (ook reëel) | Koers. Winst voor gewone aandeelhouders per jaar. Winst per aandeel van het laatste jaar. Prijsindex voor de reële variant | 3 · 10 | Het aantal aandelen is afgeleid (≈). De reële variant hangt aan de prijsindex | **E** Een lang gemiddelde van reële winst voorspelt latere dividenden op marktniveau ([Campbell en Shiller 1988](https://www.nber.org/papers/w2511)). Op aandeelniveau voegt een meerjarige maat weinig toe voor rendement ([Gray en Vogel 2012](https://api.openalex.org/works/doi:10.3905/jpm.2012.39.1.112)). **T** Variant bestand tegen uitkeringsbeleid ([Bunn en Shiller 2014](https://www.nber.org/papers/w20370)). **O** De vorm per aandeel van het laatste boekjaar | Volledig. Prijsindex is nieuw | Klein: andere noemer in een bestaande kaart | Punt naast de jaarwinst, met één zin over het verschil | **P0** (3,95). Eerste nieuwe stap. Herstelt een getal dat nu iets anders meet dan het zegt |
| Kasrendement (kas na leases en rente / beurswaarde) | Kas na leases en rente. Koers. Aandelenstand per soort | 1 · 5 | De kas schommelt. De beurswaarde vraagt bewijs van de aandelenstand | **T** Kas is wat het bedrijf kan uitkeren. Geen empirische bron gelezen voor precies deze definitie. Verwant: totale uitkering voorspelt rendement beter dan dividend ([Boudoukh e.a. 2007](https://www.nber.org/papers/w10651)) | ESEF: alleen bij bewezen aandelenstand. SEC: ja | Bestaat | Getal naast het winstrendement, met het gemiddelde van de kas | **P0** (3,80). Houden. Hangt aan het bewijs van de aandelenstand (12.5) |
| Koers / gemiddelde winst per aandeel, nominaal | Koers. Winst per aandeel van vijf jaren | 3 · 10 | Mengt winstniveau, aantal aandelen en inflatie | **T** Inkoop verandert de groei van de winst per aandeel en daarmee het gemiddelde ([Shiller](http://www.econ.yale.edu/~shiller/data.htm); [Bunn en Shiller 2014](https://www.nber.org/papers/w20370)). **O** Narekening in paragraaf 8 | Volledig | Bestaat (07f) | — | **Vervangen** (3,55). Vervangen door de gemiddelde winst per aandeel van het laatste boekjaar |
| Koers / winst bij gemiddelde marge (margegenormaliseerd) | Koers. Omzet en winst per jaar. Aantal aandelen (≈) | 3 · 10, liefst een volle cyclus | Veronderstelt terugkeer naar het gemiddelde | **E** Winstgevendheid keert terug naar het gemiddelde, ongeveer 38% per jaar ([Fama en French 2000](https://ideas.repec.org/a/ucp/jnlbus/v73y2000i2p161-75.html)). **P** Gemiddelde marge maal huidige omzet ([Damodaran, grondstoffen](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/commodityvaluedrivers.htm)); winst normaliseren bij cyclische bedrijven ([CFA Institute 2026](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/market-based-valuation-price-enterprise-value-multiples)) | Volledig | Klein | Punt naast de jaarwinst | **P1** (3,55). Samen met de gemiddelde winst per aandeel van het laatste boekjaar. Scheidt het winstniveau van de marge |
| Koers / omzet | Beurswaarde. Omzet | 1 · 10 | Exact, maar zonder marge betekenisloos | **T** Identiteit: koers / winst = (koers / omzet) ÷ nettomarge | Bij bewezen beurswaarde | Klein | Regel in de onderbouwing | **P2** (3,45). Bouwsteen. Eigen tegel alleen bij verlieslatende groeiers |
| Winstrendement (earnings yield) | Als koers / winst | 1 · 10 | Als koers / winst | **T** Bij winst rond nul is een rangorde op winstrendement zinvol en op koers / winst niet ([CFA Institute 2026](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/market-based-valuation-price-enterprise-value-multiples)) | Volledig | Klein | As van de grafiek en schakelaar op de kaart | **P1** (3,45). Geen eigen kaart. Wel de as waarop verlies en bijna-nulwinst leesbaar blijven |
| Koers / winst op de laatste twaalf maanden | Koers. Winst per aandeel over het jaar, de lopende periode en dezelfde periode een jaar eerder | 1 jaar en 2 tussentijdse perioden | Tussentijdse cijfers zijn niet gecontroleerd. Drie perioden moeten aansluiten | **P** Standaard bij platforms ([Koyfin 2026](https://www.koyfin.com/help/koyfin-data-dictionary/); [Finviz](https://finviz.com/help/screener.ashx)) | Alleen SEC. ESEF kent geen tussentijdse XBRL | Bestaat (07d) | Tweede punt naast de jaarwinst | **P1** (3,40). Houden waar de bron het draagt. Niet aanvullen met tekst uit halfjaarberichten |
| Koers / boekwaarde (reguliere onderneming) | Koers. Eigen vermogen. Aantal aandelen | 1 · 10 | De boekwaarde mist zelf ontwikkelde immateriële activa en daalt door inkoop | **E** Verklaart rendementsverschillen ([Fama en French 1992](https://ideas.repec.org/a/bla/jfinan/v47y1992i2p427-65.html)), maar wordt overbodig naast winstgevendheid en investeringen ([Fama en French 2015](https://ideas.repec.org/a/eee/jfinec/v116y2015i1p1-22.html)). Meet waarde slecht bij immateriële activa ([Lev en Srivastava 2022](https://ideas.repec.org/a/now/jnlcfr/104.00000115.html)) | Volledig bij bewezen aandelenstand | Bestaat voor banken en verzekeraars | — | **P3** (3,20). Hoofdmaat bij banken, verzekeraars en vastgoed. Niet bij reguliere ondernemingen |
| EV / EBIT | Als EV / EBITDA, zonder afschrijvingen | 1 · 10 | Middel. Vraagt volledige schuld, kas en minderheidsbelang | **P** Winstmaat in de formule van Greenblatt ([Wikipedia, secundair](https://en.wikipedia.org/wiki/Magic_formula_investing)). **E** Het rendement daarvan komt vooral uit bekende stijlfactoren ([Schwartz en Hanauer 2025](https://api.openalex.org/works/doi:10.3905/jpm.2025.1.691)) | ESEF: vaak alleen een grens. SEC: meestal | Groot, na vaststelling van de nettoschuld | Punt naast koers / winst, met de schuld als verschil | **P2** (3,05). Later. Zinvol zodra de schuld vaststaat |
| Koers / verwachte winst (forward) | Koers. Gemiddelde analistenverwachting van de winst per aandeel | Geen | Laag. De grondslag van de verwachte winst staat er meestal niet bij, en zij is niet herleidbaar | **E** Over langere horizons is doortrekken van de laatste winst nauwkeuriger dan analisten ([Bradshaw e.a. 2012](https://scholarsarchive.byu.edu/facpub/8400/)). Groeiverwachtingen zijn te extreem ([La Porta 1996](https://ideas.repec.org/a/bla/jfinan/v51y1996i5p1715-42.html); [Bordalo e.a. 2019](https://ideas.repec.org/a/bla/jfinan/v74y2019i6p2839-2874.html)). **P** De verwachte winst is pro forma ([Koyfin 2026](https://www.koyfin.com/help/koyfin-data-dictionary/)) | Via de koersbron, zonder verslag als bron | Klein. Vraagt de status "verwacht" | Gemarkeerd punt, los van gemelde winst | **P2** (3,00). Alleen als context, met de winstdefinitie erbij. Bij Ahold vermoedelijk een andere winstdefinitie |
| Owner earnings yield | Kas na leases en rente. Investeringen. Afschrijvingen. Beurswaarde | 3 · 10 | Laag. De vervangingsbehoefte is een schatting | **P** [Buffett 1987](https://www.berkshirehathaway.com/letters/1986.html): vervanging vraagt vaak meer dan de afschrijving. **E** De mediane onderneming schrijft 25% minder af dan haar geschatte onderhoud ([Peddireddy 2021](https://api.openalex.org/works?search=%22Estimating%20Maintenance%20CapEx%22&per-page=3)) | Volledig, als schatting | Klein: regel op de kaskaart | Eén regel met ≈ naast het kasrendement | **P2** (2,95). Later, als regel. Geen eigen tegel |
| Shiller-CAPE voor één aandeel (10 jaar, reëel) | Koers. Tien jaar winst per aandeel. Prijsindex | 10 · 10 | Tien jaar is voor één bedrijf zelden vergelijkbaar | **E** Getoetst voor de markt ([Campbell en Shiller 2001](https://www.nber.org/papers/w8221)), niet voor één aandeel ([Gray en Vogel 2012](https://api.openalex.org/works/doi:10.3905/jpm.2012.39.1.112)). **P** Vertekent bij snelle groeiers ([GuruFocus 2012](https://www.gurufocus.com/news/180780/how-to-apply-the-shiller-pe-to-individual-stocks)) | De XBRL-reeksen in de broncache zijn korter dan tien jaar | Middel | — | **P3** (2,65). De vijfjarige regel per aandeel van het laatste boekjaar beantwoordt dezelfde vraag |
| EV / vrije kasstroom | Ondernemingswaarde. Kasstroom vóór rente | 1 · 5 | Laag. Erft de schommeling van de kas en de onzekerheid van de schuld | Geen eigen bron gelezen | Als EV / EBIT | Groot | — | **P3** (2,30). Het kasrendement beantwoordt de vraag voor de aandeelhouder |
| EV / EBITDA | Beurswaarde. Schuld met leases. Kas. Minderheidsbelang. Bedrijfsresultaat. Afschrijvingen | 1 · 10 | Laag tussen grondslagen: onder IFRS 16 valt de huur uit het resultaat vóór afschrijvingen, onder US GAAP niet ([IASB 2016](https://www.ifrs.org/content/dam/ifrs/project/leases/ifrs/published-documents/ifrs16-effects-analysis.pdf)) | **E** Best presterende maat in één vergelijkend onderzoek ([Gray en Vogel 2012](https://api.openalex.org/works/doi:10.3905/jpm.2012.39.1.112)); een eigen premie van 5,28% per jaar ([Loughran en Wellman 2011](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/new-evidence-on-the-relation-between-the-enterprise-multiple-and-average-stock-returns/5CD22A12A06AFCDC5233E477757FB659)). **P** Gangbaar bij kapitaalintensieve bedrijven ([CFA Institute 2026](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/market-based-valuation-price-enterprise-value-multiples)) | ESEF: schuld vaak alleen als grens | Groot | — | **Uitsluiten** (2,25). Uitsluiten, ondanks dit rendementsbewijs. Zie paragraaf 15 |
| PEG | Koers / winst. Een groeivoet, historisch of verwacht | Geen | Zeer laag. De groei-invoer is vrij te kiezen | **T** Delen door de groei neutraliseert de groei niet ([Damodaran, PEG Ratios](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/lectures/peg.htm)). PEG veronderstelt dat de korte groei ook de lange termijn beschrijft ([Easton 2004](https://api.openalex.org/works/doi:10.2308/accr.2004.79.1.73)). **E** Winstgroei houdt niet aan boven toeval ([Chan, Karceski en Lakonishok 2003](https://www.nber.org/papers/w8282)). **P** Vaste grenzen van 1 en 2 ([Yahoo](https://help.yahoo.com/kb/SLN29279.html)) | Reproduceerbaar, maar willekeurig | Klein | — | **Uitsluiten** (2,20). Uitsluiten. Bij Ahold 1,6, 4,1 of onbepaald |
| PEGY | Als PEG, plus dividendrendement | Geen | Zeer laag | Geen onderbouwing gevonden in de geraadpleegde bronnen | Als PEG | Klein | — | **Uitsluiten** (1,85). Uitsluiten |
| Tobin's Q (onderneming) | Marktwaarde. Vervangingswaarde van de activa | 1 · 10 | Zeer laag. De vervangingswaarde staat in geen verslag | **T** [Nobelcomité 1981](https://www.nobelprize.org/prizes/economic-sciences/1981/press-release/). **E** De gangbare benadering met boekwaarde mist immateriële activa ([Bartlett en Partnoy 2020](https://corpgov.law.harvard.edu/2018/03/02/the-misuse-of-tobins-q/); [Peters en Taylor 2017](https://ideas.repec.org/a/eee/jfinec/v123y2017i2p251-272.html)) | Niet reproduceerbaar | Niet te bouwen zonder schatting | — | **Uitsluiten** (1,35). Uitsluiten |

#### B · Verdienkracht en kwaliteit

| Kengetal | Brondata | Historie | Betrouwbaarheid | Wetenschappelijk bewijs | Databeschikbaarheid | Implementatie | Visualisatie | Prioriteit en oordeel |
|---|---|---|---|---|---|---|---|---|
| Operationele marge | Bedrijfsresultaat. Netto-omzet | 3 · 10 | Hoog. Let op eenmalige posten en de behandeling van leases | **E** Winstgevendheid hangt samen met rendement ([Fama en French 2015](https://ideas.repec.org/a/eee/jfinec/v116y2015i1p1-22.html)) en keert terug naar het gemiddelde ([Fama en French 2000](https://ideas.repec.org/a/ucp/jnlbus/v73y2000i2p161-75.html)). **T** Vanaf 2027 een gedefinieerd bedrijfsresultaat ([IFRS 18](https://www.ifrs.org/issued-standards/list-of-standards/ifrs-18-presentation-and-disclosure-in-financial-statements/)) | Volledig | Bestaat | Tijdreeks met band | **P0** (4,50). Houden. Eerste tegel van het overzicht |
| Rendement op aangewend kapitaal (ROCE, voor belasting) | Bedrijfsresultaat. Totale activa. Kortlopende verplichtingen, begin en eind | 3 · 10 | Hoog. Kas en goodwill tellen mee in het kapitaal | **E** Een stijgend rendement op kapitaal gaat samen met hoger aandeelhoudersrendement ([Mauboussin en Callahan 2023](https://prod-mssip.morganstanley.com/im/en-ch/intermediary-investor/insights/consilient-observer/roic-and-the-investment-process.html)). **P** Boekhoudkeuzes bepalen de uitkomst ([Damodaran 2025](https://aswathdamodaran.blogspot.com/2025/02/data-update-7-for-2025-end-game-in.html)). Zelfde definitie als [Simply Wall St 2024](https://raw.githubusercontent.com/SimplyWallSt/Company-Analysis-Model/master/MODEL.markdown) | Volledig | Bestaat | Tijdreeks met band en de ontleding in marge en omloop | **P0** (4,25). Houden |
| Brutowinstmarge | Omzet. Kostprijs van de omzet | 3 · 10 | Exact. De indeling van kosten verschilt per bedrijf | **E** Brutowinst tegenover activa voorspelt rendement ongeveer zo goed als boekwaarde tegenover koers ([Novy-Marx 2013](https://ideas.repec.org/a/eee/jfinec/v108y2013i1p1-28.html)). Let op: gedeeld door activa, niet door omzet | Alleen bij een winststaat naar functie | Bestaat als kostprijs per 100 omzet | Tijdreeks | **P0** (4,10). Houden |
| Stabiliteit van marge en rendement (bandbreedte) | De bestaande reeksen | 3 · 10, liefst met een recessie | Hoog als beschrijving, geen voorspelling | **E** Terugkeer naar het gemiddelde, sneller bij grote afwijking ([Fama en French 2000](https://ideas.repec.org/a/ucp/jnlbus/v73y2000i2p161-75.html)). **O** De vorm: laagste, midden, hoogste en grootste daling | Volledig | Klein | Band achter de tijdreeks en in de tegel | **P1** (4,10). Hoge waarde, weinig werk. Maakt elk bestaand getal leesbaar |
| Kapitaalomloop | Omzet. Aangewend kapitaal | 3 · 10 | Hoog. Inflatie verhoogt de omzet sneller dan oude boekwaarden | **T** Identiteit: marge × omloop = rendement | Volledig | Bestaat | Tijdreeks, in de ontleding van het rendement | **P0** (3,85). Houden |
| Nettowinstmarge | Groepswinst. Omzet | 3 · 10 | Exact. Mengt bedrijfsvoering, financiering en belasting | **T** Bouwsteen van de winst bij gemiddelde marge | Volledig | Klein | Regel in de onderbouwing | **P1** (3,50). Bouwsteen, geen eigen kaart |
| Rendement op eigen vermogen (ROE), regulier | Winst voor aandeelhouders. Eigen vermogen begin en eind | 3 · 10 | Middel. Schuld en inkoop verhogen de uitkomst | **T** Kernmaat bij banken ([Damodaran, banken](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/bankvaluedriver.htm)) | Volledig | Bestaat voor banken en verzekeraars | Tijdreeks | **P2** (3,45). Bij reguliere ondernemingen alleen als invoer voor de duurzame groei |
| ROIC na belasting | Bedrijfsresultaat. Belastingdruk. Eigen vermogen. Schuld met leases. Kas | 3 · 10 | Middel. Belastingdruk en overtollige kas zijn keuzes. Platforms rekenen verschillend ([Koyfin 2026](https://www.koyfin.com/help/koyfin-data-dictionary/); [Finviz](https://finviz.com/help/screener.ashx)) | **D** [Damodaran, definities](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/variable.htm). **E** [Mauboussin en Callahan 2023](https://prod-mssip.morganstanley.com/im/en-ch/intermediary-investor/insights/consilient-observer/roic-and-the-investment-process.html). **P** Basis van het begrip "moat" ([Morningstar 2026](https://www.morningstar.com.au/stocks/do-ai-labs-like-anthropic-openai-have-economic-moats)) | ESEF: schuld vaak alleen als grens | Middel, na vaststelling van de nettoschuld | Tijdreeks naast het rendement op aangewend kapitaal | **P2** (3,15). Later. Bij Ahold zelfde verloop als het rendement op aangewend kapitaal |
| Rendement op totale activa (ROA) | Groepswinst. Activa begin en eind | 3 · 10 | Middel. Teller na rente, noemer vóór financiering | Geen eigen bron gelezen | Volledig | Klein | — | **P3** (3,10). Het rendement op aangewend kapitaal beantwoordt de vraag beter |
| Rendement op aanvullend kapitaal (ROIIC) | Bedrijfsresultaat en aangewend kapitaal over twee tijdstippen | 8 · 15 | Laag bij korte reeksen. Begin- en eindjaar bepalen de uitkomst | **T** Groei schept alleen waarde bij een rendement boven de kapitaalkosten ([Damodaran 2012](https://aswathdamodaran.blogspot.com/2012/05/how-much-is-growth-worth.html); [Greenwald 2004](https://www.fool.com/investing/general/2004/08/12/identifying-franchises.aspx)). Geen eigen bron voor de maatstaf gevonden. **O** Narekening Ahold | Volledig, maar zelden acht vergelijkbare jaren | Klein | Voortschrijdende perioden van vijf jaar | **P2** (2,90). Later, alleen bij acht of meer jaren |
| ROIC min WACC | ROIC. Kapitaalkosten | 3 · 10 | Laag. De kapitaalkosten zijn een aanname | **T** [Damodaran 2012](https://aswathdamodaran.blogspot.com/2012/05/how-much-is-growth-worth.html). **P** [Morningstar 2026](https://www.morningstar.com.au/stocks/do-ai-labs-like-anthropic-openai-have-economic-moats) | Vraagt ROIC en een rendementseis | Middel | Lijn van de rendementseis in de grafiek van het rendement | **P2** (2,65). Geen eigen getal. Onderdeel van stap 13 en 14 |
| CROIC | Vrije kasstroom. Geïnvesteerd kapitaal | 3 · 10 | Laag. Erft twee onzekerheden | Geen bron gevonden | Als ROIC | Middel | — | **Uitsluiten** (1,90). Uitsluiten |
| Economic Value Added | Als ROIC min WACC, in geld | 3 · 10 | Laag | **D** [Stern Value Management](https://sternvaluemanagement.com/economic-value-added-eva/). **E** EVA verklaart rendement en waarde niet beter dan de nettowinst ([Biddle, Bowen en Wallace 1999](https://api.openalex.org/works/doi:10.1111/j.1745-6622.1999.tb00008.x)) | Als ROIC min WACC | Groot in de oorspronkelijke vorm | — | **Uitsluiten** (1,90). Uitsluiten |

#### C · Groei en aandeelhouderswaarde

| Kengetal | Brondata | Historie | Betrouwbaarheid | Wetenschappelijk bewijs | Databeschikbaarheid | Implementatie | Visualisatie | Prioriteit en oordeel |
|---|---|---|---|---|---|---|---|---|
| Rendementsontleding: winst, aantal aandelen, koers / winst, dividend | Koers begin en eind. Groepswinst. Winst per aandeel. Dividend per aandeel | 2 · 10 | Hoog. De identiteit sluit; het aantal aandelen is afgeleid | **T/E** Rendement = dividendrendement + winstgroei + verandering van de waardering ([Bogle en Nolan, digest 2016](https://rpc.cfainstitute.org/research/cfa-digest/2016/04/occams-razor-redux-establishing-reasonable-expectations-for-financial-market-returns-digest-s)); met het aantal aandelen als eigen term ([Wikipedia, secundair](https://en.wikipedia.org/wiki/Grinold_and_Kroner_Model)). **O** Toepassing op één aandeel en een gekozen periode | Volledig | Klein tot middel | Waterval | **P0** (4,30). Tweede nieuwe stap. Scheidt wat het bedrijf verdiende van wat de markt ervoor betaalde |
| Omzetgroei, cumulatief en per jaar | Omzet per jaar | 2 · 10 | Exact. Het beginjaar bepaalt de uitkomst | **E** Groei houdt niet aan boven toeval ([Chan, Karceski en Lakonishok 2003](https://www.nber.org/papers/w8282)) | Volledig | Bestaat | Staven per jaar en cumulatief | **P0** (4,10). Houden. Toon in de onderbouwing de groei vanaf elk beginjaar |
| Winstgroei (bedrijfsresultaat, groepswinst) | Bedrijfsresultaat en groepswinst per jaar | 2 · 10 | Middel. Onbepaald bij een verliesjaar als begin | **E** [Chan, Karceski en Lakonishok 2003](https://www.nber.org/papers/w8282) | Volledig | Bestaat | Als omzetgroei | **P0** (3,90). Houden |
| Aandeleninkoop (bedrag en deel van de winst) | Betaald voor eigen aandelen. Groepswinst | 3 · 10 | Hoog voor het bedrag. Zegt niets over de betaalde prijs | **P** Alleen zinvol onder de intrinsieke waarde ([Buffett 2000](https://www.berkshirehathaway.com/letters/1999htm.html)). **E** Inkoop om een winst per aandeel te halen gaat samen met minder investeringen ([Almeida, Fos en Kronlund 2016](https://ideas.repec.org/a/eee/jfinec/v119y2016i1p168-185.html)) | Volledig | Bestaat | Staven per jaar | **P0** (3,85). Houden |
| Groei van de winst per aandeel | Verwaterde winst per aandeel per jaar | 2 · 10 | Middel. Mengt winst en aantal aandelen | **T** Minder aandelen is niet vanzelf meer waarde per aandeel ([Damodaran 2014](https://aswathdamodaran.blogspot.com/2014/09/stock-buybacks-they-are-big-they-are.html)). **P** De winst per aandeel kan stijgen terwijl de winst daalt ([McKinsey via Morningstar, secundair](https://www.morningstar.in/library/article.aspx?p=37272)) | Volledig | Bestaat | Naast de groepswinst, met het aandeel van minder aandelen | **P0** (3,85). Houden, altijd naast de groei van de groepswinst |
| Aandelenbeloning tegenover inkoop en kas | Kosten van aandelenbeloning. Inkoop. Operationele kasstroom | 3 · 10 | Middel. De kosten zijn een schatting op de toekenningsdatum | **P** Beloning in aandelen is beloning in natura en hoort niet teruggeteld ([Damodaran 2014](https://aswathdamodaran.blogspot.com/2014/02/stock-based-employee-compensation-value.html)) | Meestal een eigen post in het kasstroomoverzicht | Klein | Regel in de kaart over het aantal aandelen | **P1** (3,80). Onmisbaar bij technologie, elders klein |
| Verandering van het aantal aandelen | Winst ÷ winst per aandeel (≈), of het gemelde aantal | 2 · 10 | Middel. Afgeleid en een jaargemiddelde | **T** [Damodaran 2014](https://aswathdamodaran.blogspot.com/2014/09/stock-buybacks-they-are-big-they-are.html) | ESEF: afgeleid. SEC: gemeld | Bestaat | Staven per jaar | **P0** (3,75). Houden. Kern van de vraag of groei de aandeelhouder bereikt |
| Groei van het dividend per aandeel | Dividend per aandeel per jaar | 3 · 10 | Hoog voor het bedrag. Kan uit een hogere uitkering komen | **T** Het dividendmodel is zeer gevoelig voor de groei ([CFA Institute 2026](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/discounted-dividend-valuation)) | Via de koersbron | Klein | Lijn naast de winst per aandeel | **P2** (3,60). Later, als regel |
| Herinvesteringsgraad | Groepswinst. Dividend. Inkoop. Uitgifte | 3 · 10 | Middel. Overnames uit schuld blijven buiten beeld | **T** Groei = herinvesteringsgraad × rendement op kapitaal ([Damodaran 2016](https://aswathdamodaran.blogspot.com/2016/11/myth-53-growth-is-good-more-growth-is.html)) | Volledig | Klein | Regel per jaar in de kaart over het aantal aandelen | **P1** (3,50). Verklaart waarom de winst wel of niet groeit |
| Uitkeringsrendement, netto (shareholder yield) | Dividend. Inkoop. Uitgifte. Beurswaarde | 1 · 5 | Middel. Inkoop wisselt per jaar | **E** Totale uitkering voorspelt rendement beter dan dividend alleen ([Boudoukh e.a. 2007](https://www.nber.org/papers/w10651); [Straehl en Ibbotson 2017](https://rpc.cfainstitute.org/research/financial-analysts-journal/2017/the-long-run-drivers-of-stock-returns-total-payouts-and-the-real-economy)) | Bij bewezen beurswaarde | Klein: uitgifte aftrekken | Gestapelde staaf: dividend, inkoop, min uitgifte | **P1** (3,50). Aanvulling op de bestaande uitkeringskaart |
| Duurzame groeivoet | Herinvesteringsgraad. Rendement op eigen vermogen | 3 · 10 | Laag als voorspelling. Het is een identiteit bij vaste verhoudingen | **T** [Higgins 1977](https://api.openalex.org/works/doi:10.2307/3665251); [Damodaran 2016](https://aswathdamodaran.blogspot.com/2016/11/myth-53-growth-is-good-more-growth-is.html) | Volledig | Klein | Eén zin met ≈ bij de vereiste groei | **P2** (3,15). Toets binnen stap 13, geen eigen tegel |
| Organische groei | Opgave van het bedrijf in tekst | 2 · 5 | Middel. Elk bedrijf definieert haar zelf | **T** De definitie is "entity-specific" ([ESMA 2017](https://www.esma.europa.eu/publications-data/questions-answers/1881)) | Niet in XBRL | Groot: vraagt tekst en toestemming per stap | Regel naast de omzetgroei, met "volgens het bedrijf" | **P3** (3,10). Waardevol, maar buiten de bron die AIMM toestaat |
| Groei van de vrije kasstroom per aandeel | Kas na leases en rente. Aantal aandelen (≈) | 5 · 10 | Laag. De kas schommelt sterker dan de winst | Geen eigen bron gelezen | Volledig | Klein | — | **P3** (2,65). De som over jaren op de kaskaart zegt meer |

#### D · Kasstroom en winstkwaliteit

| Kengetal | Brondata | Historie | Betrouwbaarheid | Wetenschappelijk bewijs | Databeschikbaarheid | Implementatie | Visualisatie | Prioriteit en oordeel |
|---|---|---|---|---|---|---|---|---|
| Kas na leases en rente / groepswinst | Operationele kasstroom. Investeringen. Leasebetalingen. Rente. Groepswinst | 3 · 10 | Middel. De conclusie kan omslaan met één andere, verdedigbare definitie | **E** Winst met een groot deel dat nog geen kas is, houdt minder goed stand ([Sloan 1996](https://www.econbiz.de/Record/do-stock-prices-fully-reflect-information-in-accruals-and-cash-flows-about-future-earnings-sloan-richard/10012789468); [Richardson e.a. 2005](https://academicnewsletter.sufe.edu.cn/info/412636)). Het rendementseffect is na publicatie verdwenen ([Green, Hand en Soliman 2011](https://ideas.repec.org/a/inm/ormnsc/v57y2011i5p797-816.html)) | Ja, als leases en rente een eigen post hebben | Bestaat | Staven per jaar en de som, ook over de laatste drie jaren | **P0** (4,05). Houden. Toevoegen: de laatste drie jaren |
| Dekking van dividend en inkoop door kas | Dividend. Inkoop. Kas na leases en rente | 3 · 10 | Middel. Eén jaar zegt weinig | **P** [Buffett 2000](https://www.berkshirehathaway.com/letters/1999htm.html) | Volledig | Bestaat | Staven: kas tegenover uitkering | **P0** (3,90). Houden |
| Investeringen / omzet | Bruto investeringen. Omzet | 3 · 10 | Hoog | Geen eigen bron gelezen | Volledig | Klein | Regel in de herinvesteringskaart | **P2** (3,45). Later, als regel |
| Werkkapitaalontwikkeling | Verandering van voorraden, debiteuren en crediteuren | 3 · 10 | Middel. Verzamelposten mengen handels- en overige posten | **P** [ACCA](https://www.accaglobal.com/gb/en/student/exam-support-resources/fundamentals-exams-study-resources/f9/technical-articles/wcm.html) | Volledig | Bestaat (kasbrug) | Waterval | **P0** (3,45). Houden |
| Investeringen / afschrijvingen | Bruto investeringen. Afschrijvingen op dezelfde activa | 3 · 10 | Middel. Afschrijving is geen vervangingsprijs | **P** Afschrijving als benadering van onderhoud ([CFI 2020, secundair](https://corporatefinanceinstitute.com/resources/valuation/growth-capex/)). **E** Zij ligt bij de mediane onderneming 25% onder het geschatte onderhoud ([Peddireddy 2021](https://api.openalex.org/works?search=%22Estimating%20Maintenance%20CapEx%22&per-page=3)) | Volledig; afschrijvingen soms afgeleid | Bestaat (09) | Staven per jaar | **P0** (3,25). Houden, met ≈ |
| Onderhouds- tegenover groei-investeringen | Investeringen. Afschrijvingen. Of vaste activa en omzet | 5 · 10 | Laag. Geen bedrijf meldt dit als bedrag | **P** [Buffett 1987](https://www.berkshirehathaway.com/letters/1986.html); vaste activa ÷ omzet maal omzetgroei ([Greenwald via ValueWalk, secundair](https://www.valuewalk.com/calculate-maintenance-capital-expenditure/)). De behoefte wordt meestal onderschat ([Mauboussin en Callahan 2022](https://prod-mssip.morganstanley.com/im/en-ch/intermediary-investor/insights/consilient-observer/underestimating-the-red-queen.html)) | Alleen als schatting | Bestaat als schatting (09) | Gestapelde staaf met ≈ | **P2** (2,95). Houden als schatting. Niet verfijnen zonder bron |
| Cash conversion cycle | Voorraden. Handelsdebiteuren. Handelscrediteuren. Kostprijs. Omzet | 3 · 10 | Middel. Balansstanden van één dag | **P** Bij een supermarkt kan de cyclus negatief zijn ([ACCA](https://www.accaglobal.com/gb/en/student/exam-support-resources/fundamentals-exams-study-resources/f9/technical-articles/wcm.html)) | Alleen bij handelsposten als eigen post | Klein | Tijdreeks in dagen | **P2** (2,80). Later, alleen voor handel en industrie |
| Operationele kasstroom / winst (cash conversion) | Operationele kasstroom. Groepswinst | 3 · 10 | Laag. Onder IFRS 16 staan leasebetalingen buiten de operationele kasstroom ([IASB 2016](https://www.ifrs.org/content/dam/ifrs/project/leases/ifrs/published-documents/ifrs16-effects-analysis.pdf)) | **O** Bij Ahold 309% | Volledig | Klein | — | **Uitsluiten** (2,65). Uitsluiten. Vervangen door kas na leases en rente ÷ groepswinst |
| Accrual ratio | Winst. Operationele kasstroom. Activa | 3 · 10 | Middel. Structureel negatief door afschrijvingen en leases | **E** [Sloan 1996](https://www.econbiz.de/Record/do-stock-prices-fully-reflect-information-in-accruals-and-cash-flows-about-future-earnings-sloan-richard/10012789468); [Green, Hand en Soliman 2011](https://ideas.repec.org/a/inm/ormnsc/v57y2011i5p797-816.html) | Volledig | Klein | — | **P3** (2,55). De kasbrug toont hetzelfde in bedragen |

#### E · Financiële gezondheid

| Kengetal | Brondata | Historie | Betrouwbaarheid | Wetenschappelijk bewijs | Databeschikbaarheid | Implementatie | Visualisatie | Prioriteit en oordeel |
|---|---|---|---|---|---|---|---|---|
| Rentedekking inclusief leaserente | Bedrijfsresultaat. Rentelast. Rente op leases | 3 · 10 | Hoog | **T** IFRS 16 verhoogt resultaat en rentelast tegelijk; het effect op de dekking hangt af van het bedrijf ([IASB 2016](https://www.ifrs.org/content/dam/ifrs/project/leases/ifrs/published-documents/ifrs16-effects-analysis.pdf)) | Meestal; soms alleen een grens | Gereviewde spec (stap 10) | Tijdreeks met het krapste jaar | **P0** (4,15). Derde stap. Vult een van de twee beleggersvragen zonder kaart |
| Kas tegenover wat binnen een jaar vervalt | Kas. Kortlopende financiële verplichtingen | 1 · 5 | Middel. Vaak alleen grenzen | **O** Eigen vorm uit de spec van stap 10 | Met grenzen | Gereviewde spec (stap 10) | Twee staven met de band | **P0** (3,40). Derde stap, samen met de rentedekking |
| Leases in de schuld (leasegecorrigeerd) | Leaseverplichtingen, lang en kort | 1 · 10 | Hoog | **T** Ruim 85% van de leaseverplichtingen stond vóór IFRS 16 buiten de balans ([IASB 2016, persbericht](https://www.ifrs.org/news-and-events/news/2016/01/iasb-shines-light-on-leases-by-bringing-them-onto-the-balance-sheet/)); maatstaven vragen aanpassing ([Damodaran 1999](https://ideas.repec.org/p/fth/nystfi/99-023.html)) | Als de balans de leaseverplichting als eigen post toont; anders alleen een grens | Uitgangspunt van stap 10 | Gestapelde staaf: leningen en leases | **P0** (3,40). Geen kengetal maar een regel: leases tellen precies eenmaal |
| Nettoschuld / kas na leases en rente (aflossingsjaren) | Leningen. Kas. Kas na leases en rente | 3 · 10 | Middel. De kas schommelt | **O** Eigen vorm die leases precies eenmaal telt | ESEF: leningen vaak niet gescheiden van leases | Middel | Getal in jaren | **P2** (3,15). Later. Begrijpelijker dan schuld tegenover resultaat |
| Solvabiliteit (eigen vermogen / balanstotaal) | Eigen vermogen. Balanstotaal | 3 · 10 | Middel | **T** Bij banken geldt een eigen definitie van kapitaal ([BIS 2019](https://www.bis.org/publications/fsi-summary-definition-capital-basel-iii-executive-summary)) | Volledig | Klein | — | **P3** (2,90). Alleen bij banken en verzekeraars, in hun eigen definitie |
| Current ratio | Vlottende activa. Kortlopende verplichtingen | 3 · 10 | Laag. Het bedrijfsmodel bepaalt de uitkomst | **P** [ACCA](https://www.accaglobal.com/gb/en/student/exam-support-resources/fundamentals-exams-study-resources/f9/technical-articles/wcm.html). **O** Ahold 0,71 | Volledig | Klein | — | **Uitsluiten** (2,85). Uitsluiten |
| Aflossingsschema en kredietruimte | Tabel in de toelichting | 1 · 1 | Hoog als de bron leesbaar is | **T** De toelichting is in ESEF alleen als blok gemarkeerd ([ESMA](https://www.esma.europa.eu/issuer-disclosure/electronic-reporting)) | ESEF: nee. SEC: ja | Groot | Staven per vervaljaar | **P3** (2,80). Waardevol, maar onder ESEF buiten bereik |
| Nettoschuld / EBITDA | Schuld met leases. Kas. Bedrijfsresultaat. Afschrijvingen | 3 · 10 | Laag tussen grondslagen. IFRS 16 verhoogt schuld en resultaat vóór afschrijvingen tegelijk ([IASB 2016](https://www.ifrs.org/content/dam/ifrs/project/leases/ifrs/published-documents/ifrs16-effects-analysis.pdf)) | **P** Toezichthouders toetsen kredietverhoudingen, zoals nettoschuld tegenover gereguleerde activa ([Oxera 2013](https://www.oxera.com/insights/agenda/articles/what-is-the-future-of-financeability-tests/)). Geen bron gelezen voor deze maat zelf | ESEF: vaak alleen een grens | Middel | Tijdreeks | **P2** (2,80). Later, en alleen met leases in teller en noemer gelijk behandeld |
| Piotroski F-score | Negen signalen uit twee jaarverslagen | 2 · 2 | Middel. Elk signaal weegt even zwaar | **E** Getoetst op aandelen met een hoge boekwaarde tegenover de koers; het voordeel zat bij kleine, weinig gevolgde bedrijven ([Piotroski 2000](https://api.openalex.org/works/doi:10.2307/2672906)) | Volledig | Klein | — | **P3** (2,65). De negen signalen staan in AIMM al als verloop. Geen score |
| Quick ratio | Als de current ratio, zonder voorraden | 3 · 10 | Laag | **O** Ahold 0,42 | Volledig | Klein | — | **Uitsluiten** (2,65). Uitsluiten |
| Altman Z-score | Vijf verhoudingen uit balans, winststaat en beurswaarde | 1 · 5 | Laag buiten de oorspronkelijke groep | **E** Ontworpen voor Amerikaanse industriële bedrijven ([Altman 2018](https://api.openalex.org/works?search=fifty-year%20retrospective%20on%20credit%20risk%20models%20Altman%20Z-score%20family&per-page=3)), oorspronkelijk op 66 bedrijven ([Wikipedia, secundair](https://en.wikipedia.org/wiki/Altman_Z-score)). De latere variant voor andere bedrijven haalt internationaal een nauwkeurigheid van ongeveer 0,75; volgens sommige studies doen andere modellen het beter ([Altman e.a. 2017](https://api.openalex.org/works/doi:10.1111/jifm.12053)) | Bij bewezen beurswaarde | Klein | — | **Uitsluiten** (2,35). Uitsluiten. Bij Ahold de grijze zone naast een kredietoordeel BBB+ |
| Beneish M-score | Acht indexcijfers uit twee jaarverslagen | 2 · 2 | Laag | **E** Herkent volgens de auteur ongeveer de helft van de manipulerende bedrijven vóór ontdekking ([Beneish 1999](https://rpc.cfainstitute.org/research/financial-analysts-journal/1999/the-detection-of-earnings-manipulation)). Foutpercentages niet geverifieerd | Deels: niet elke post is een standaardbegrip | Middel | — | **Uitsluiten** (2,30). Uitsluiten. Een verdenking zonder bewijs past niet bij herleidbaarheid |
| Schuld / eigen vermogen | Schuld. Eigen vermogen | 3 · 10 | Laag. Inkoop verkleint de noemer | Geen eigen bron gelezen | Volledig | Klein | — | **Uitsluiten** (2,30). Uitsluiten |

#### F · Markt en macro-economie

| Kengetal | Brondata | Historie | Betrouwbaarheid | Wetenschappelijk bewijs | Databeschikbaarheid | Implementatie | Visualisatie | Prioriteit en oordeel |
|---|---|---|---|---|---|---|---|---|
| Reële rente | Rente op inflatiegeïndexeerde staatsobligaties | Lange reeks | Hoog voor de Verenigde Staten | **D** Onderdeel van de Excess CAPE Yield ([Shiller, Black en Jivraj 2020](https://www.fa-mag.com/news/making-sense-of-sky-high-stock-prices-59173.html)) | Verenigde Staten: ja. Eurogebied: geen eenduidige reeks gevonden | Klein | Tijdreeks | **P2** (3,60). Later, op de marktpagina en als invoer |
| Impliciete risicopremie op aandelen | Indexstand. Verwachte uitkeringen. Risicovrije rente | Geen | Laag. De uitkomst verschuift met het moment (4,23% op 1 januari 2026, 4,62% op 1 december 2026) en met het model | **T** [Damodaran 2026](https://aswathdamodaran.blogspot.com/2026/01/data-update-2-for-2026-equities-get.html). **E** Een ander model kwam in een eerdere periode op ongeveer 3% ([Claus en Thomas 2001](https://ideas.repec.org/a/bla/jfinan/v56y2001i5p1629-1666.html)) | Via Damodaran, één auteur | Klein als invoer | Regel in de onderbouwing van de rendementseis | **P2** (3,30). Invoer voor stap 13, geen tegel |
| Shiller-CAPE van de markt | Indexkoers. Tien jaar reële indexwinst | Lange reeks | Middel. Boekhoudregels en inkoop veranderen de reeks | **E** Voorspelt vooral latere koersveranderingen over lange perioden ([Campbell en Shiller 2001](https://www.nber.org/papers/w8221)). Kritiek op de reeks: [Siegel 2016](https://rpc.cfainstitute.org/research/financial-analysts-journal/2016/the-shiller-cape-ratio-a-new-look). Modellen die het marktrendement voorspellen, presteren zwak ([Welch en Goyal 2008](https://ideas.repec.org/a/oup/rfinst/v21y2008i4p1455-1508.html)) | Alleen de Verenigde Staten, via Shiller | Middel: eigen pagina en bron | Tijdreeks met band | **P2** (3,15). Later, op een marktpagina |
| Winstrendement tegenover obligatierente | Winstrendement. Tienjaarsrente in de valuta van de koers | 1 · 10 | Middel | **E** Vergelijkt een reëel met een nominaal getal en voorspelt het reële rendement op lange termijn niet ([Asness 2003](https://www.aqr.com/Insights/Research/Journal-Article/Fight-the-Fed-Model)) | Rente via ECB en H.15 | Klein | Referentielijn in de grafiek van het winstrendement | **P2** (3,05). Alleen de lijn. Nooit het verschil als signaal |
| Excess CAPE Yield | CAPE. Reële tienjaarsrente | Lange reeks | Middel. Erft de zwaktes van CAPE en van de reële rente | **D** [Shiller, Black en Jivraj 2020](https://www.fa-mag.com/news/making-sense-of-sky-high-stock-prices-59173.html) | Alleen de Verenigde Staten | Klein, na CAPE | Tweede lijn bij CAPE | **P3** (2,80). Experimenteel |
| Buffett-indicator | Beurswaarde van alle aandelen. Nationaal inkomen | Lange reeks | Laag. Bedrijven verdienen steeds meer buiten hun thuisland | **P** [Buffett 2001](https://fortune.com/2001/12/10/warren-buffett-stock-market/), met eigen voorbehoud. Beperkingen: [Vohra 2021](https://rpc.cfainstitute.org/blogs/enterprising-investor/2021/the-buffett-indicator-revisited-market-cap-to-gdp-and-valuations) | Macrobronnen | Middel | — | **P3** (2,70). Voegt weinig toe aan CAPE |
| Historische marktwaarderingen | De reeksen van CAPE, rente en risicopremie | Lange reeks | Middel | **E** [Welch en Goyal 2008](https://ideas.repec.org/a/oup/rfinst/v21y2008i4p1455-1508.html) | Vooral de Verenigde Staten | Middel | Tijdreeks | **P3** (2,60). Alleen als achtergrond bij CAPE |
| Tobin's Q van de markt | Marktwaarde en vervangingswaarde van alle bedrijfsactiva | Lange reeks | Laag. Immateriële activa ontbreken | **T** [Nobelcomité 1981](https://www.nobelprize.org/prizes/economic-sciences/1981/press-release/). **E** [Bartlett en Partnoy 2020](https://corpgov.law.harvard.edu/2018/03/02/the-misuse-of-tobins-q/) | Alleen de Verenigde Staten | Middel | — | **Uitsluiten** (2,30). Uitsluiten |
| Hussman margegecorrigeerde koers / winst (markt) | CAPE. Winstmarge van het bedrijfsleven | Lange reeks | Laag. Veronderstelt terugkeer naar een vaste marge | **P** Eigen marktcommentaar, niet onafhankelijk getoetst ([Hussman 2017](https://www.hussmanfunds.com/wmc/wmc170904.htm)) | Niet reproduceerbaar uit vrije bronnen | Groot | — | **Uitsluiten** (1,75). Uitsluiten |

#### G · Waardering op basis van verwachtingen

| Kengetal | Brondata | Historie | Betrouwbaarheid | Wetenschappelijk bewijs | Databeschikbaarheid | Implementatie | Visualisatie | Prioriteit en oordeel |
|---|---|---|---|---|---|---|---|---|
| Gevoeligheidstabel | De invoer van de vereiste groei | Geen | Hoog: zij toont de gevoeligheid zelf | **D** [CFA Institute 2026](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/equity-valuation-applications-and-processes). De regels voor beleggingsaanbevelingen vragen bij een waardering ook een gevoeligheidsanalyse ([Verordening 2016/958](https://www.legislation.gov.uk/eur/2016/958/adopted)) | Volledig | Klein | Tabel met twee invoerwaarden | **P1** (3,65). De vorm waarin stap 13 verschijnt |
| Reverse DCF (vereiste groei of marge) | Koers. Kas per aandeel. Rendementseis | 3 · 10 | Middel. De rendementseis blijft een aanname | **P** Los op wat de koers vraagt ([Mauboussin en Rappaport 2022](https://www.fool.com/investing/2022/01/19/expectations-investing-qanda-mauboussin-rappaport/); [Damodaran 2025](https://aswathdamodaran.blogspot.com/2025/12/trillion-dollar-market-caps-fairy-tale.html)). **T** De impliciete groei volgt uit het groeimodel ([CFA Institute 2026](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/discounted-dividend-valuation)). **E** Toets aan wat groei doorgaans doet ([Chan, Karceski en Lakonishok 2003](https://www.nber.org/papers/w8282)) | Bij bewezen beurswaarde. Rente is nieuw | Middel | Gevoeligheidstabel met de historie ernaast | **P1** (3,65). Zesde stap. Draait de waardering om tot een toetsbare vraag |
| Impliciet rendement (uitkeringsrendement plus groei) | Dividend. Inkoop. Uitgifte. Beurswaarde. Groei van de groepswinst | 3 · 10 | Middel. Veronderstelt een gelijke waardering bij verkoop | **E** [Bogle en Nolan, digest 2016](https://rpc.cfainstitute.org/research/cfa-digest/2016/04/occams-razor-redux-establishing-reasonable-expectations-for-financial-market-returns-digest-s); [Straehl en Ibbotson 2017](https://rpc.cfainstitute.org/research/financial-analysts-journal/2017/the-long-run-drivers-of-stock-returns-total-payouts-and-the-real-economy) | Bij bewezen beurswaarde | Klein | Twee regels: zonder groei en met de groei van de getoonde jaren | **P1** (3,50). Eenvoudige tegenhanger van de vereiste groei |
| Earnings power value (deel van de koers zonder groei) | Winst per aandeel. Rendementseis. Koers | 1 · 5 | Middel. Rendementseis en winstniveau zijn keuzes | **P** Waarde zonder groei = winst ÷ kapitaalkosten ([GuruFocus 2014, secundair](https://www.gurufocus.com/news/295099/bruce-greenwalds-earnings-power-value)); boven ongeveer 12,5 keer de winst betaalt de belegger voor toekomstige waardecreatie ([Mauboussin 2014](https://www.fool.com/investing/general/2014/03/09/exposing-the-flaws-of-the-most-commonly-used-inves.aspx)) | Volledig | Klein | Eén balk: deel verklaard door de huidige winst | **P1** (3,40). Eerste regel van stap 13 |
| Residual income (vereist rendement op eigen vermogen) | Boekwaarde. Rendement op eigen vermogen. Kosten van eigen vermogen | 3 · 10 | Middel. Rust op boekhoudkeuzes | **T** [Ohlson 1995](https://api.crossref.org/works/10.1111/j.1911-3846.1995.tb00461.x); [CFA Institute 2026](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/residual-income-valuation). **E** [Frankel en Lee 1998](https://academicnewsletter.sufe.edu.cn/info/412731); [Gebhardt, Lee en Swaminathan 2001](https://ideas.repec.org/a/bla/joares/v39y2001i1p135-176.html) | Volledig | Middel | Koers / boekwaarde tegenover rendement op eigen vermogen | **P2** (2,90). Later, voor banken en verzekeraars |
| Scenarioanalyse | Samenhangende aannames per economische toestand | 5 · 10 | Laag | **P** [Damodaran 2016](https://aswathdamodaran.blogspot.com/2016/05/dcf-myth-32-if-you-don-look-its-not.html) | Aannames | Groot | Band met de onderliggende aannames | **P2** (2,75). Stap 14 en 15 |
| Discounted cash flow (volledige waardering) | Kasstromen. Groei. Marge. Investeringen. Kapitaalkosten. Eindwaarde | 5 · 10 | Laag. De eindwaarde bepaalt het grootste deel | **T** [CFA Institute 2026](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/equity-valuation-applications-and-processes). **P** Ruim 80% van de waarde zit in de eindwaarde; een kleine wijziging geeft een factor drie verschil ([Greenwald 2020](https://insights.latticework.com/bruce-greenwald-on-the-second-edition-of-value-investing/)). Groei nadert de rendementseis: de uitkomst loopt op ([Damodaran, Terminal Value](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/terminalvalue.htm)) | Invoer deels aannames | Groot | Scenario's met een band | **P2** (2,65). Stap 14. Na de eenvoudige vorm van stap 13 |
| Dividend discount model | Dividend. Groei. Rendementseis | 5 · 10 | Laag. Zeer gevoelig voor het verschil tussen eis en groei | **T** [CFA Institute 2026](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/discounted-dividend-valuation). **E** Op dividend alleen onderschat het model het verwachte rendement ([Straehl en Ibbotson 2017](https://rpc.cfainstitute.org/research/financial-analysts-journal/2017/the-long-run-drivers-of-stock-returns-total-payouts-and-the-real-economy)) | Volledig | Klein | — | **P3** (2,55). Het impliciete rendement met de totale uitkering is beter |

#### Aanvullingen uit dit onderzoek

| Kengetal | Brondata | Historie | Betrouwbaarheid | Wetenschappelijk bewijs | Databeschikbaarheid | Implementatie | Visualisatie | Prioriteit en oordeel |
|---|---|---|---|---|---|---|---|---|
| Totaalrendement (koers plus dividend) | Koers begin en eind. Dividend per aandeel | 1 · 10 | Hoog | **D** Definitie | Volledig | Bestaat | Lijn naast de koers | **P0** (4,35). Houden |
| Effectieve belastingdruk | Winstbelasting. Resultaat vóór belasting | 3 · 10 | Hoog | **P** Een dataleverancier rekent met één vast tarief van 37,5% voor alle bedrijven ([Koyfin 2026](https://www.koyfin.com/help/koyfin-data-dictionary/)) | Volledig | Klein | Tijdreeks | **P2** (3,70). Later. Nodig voor ROIC |
| Koers / winst naast eigen historie met de toen bekende winst | Dagkoersen. Winst per aandeel met publicatiedatum | 3 · 10 | Hoog. Vlak voor een publicatie is de winst het oudst | **E** Onderzoek rekent met een vertraging om kennis achteraf te vermijden ([French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/det_form_btm.html)); herziene databanken brengen die kennis toch binnen ([Lyle, Siano en Yohn 2024](https://som.yale.edu/sites/default/files/2024-07/Re-Standardized%20Financial%20Statement%20Data.pdf)). **O** De dagband | Volledig; de publicatiedatum is bewaard | Middel | Band achter de punten per boekjaareinde | **P1** (3,70). Verfijning. Geen gelezen platform documenteert dit |
| Kostenopbouw per 100 omzet | Kostprijs. Verkoopkosten. Algemene kosten. Omzet | 3 · 10 | Hoog. De indeling verschilt per bedrijf | **O** Bij Ahold verklaart zij het margeherstel | Alleen bij een winststaat naar functie | Klein: uitbreiding van een bestaande kaart | Gestapelde staaf per 100 omzet | **P2** (3,60). Later |
| Goodwill en overnames in het kapitaal | Goodwill. Immateriële activa. Betaald voor overnames. Aangewend kapitaal | 3 · 10 | Hoog | **P** Goodwill verandert het rendement sterk; te veel betaalde goodwill hoort in het kapitaal te blijven ([Damodaran 2010](https://aswathdamodaran.blogspot.com/2010/03/goodwill-plug-variable-or-real-asset.html)) | Volledig | Klein | Regel bij het rendement op kapitaal | **P2** (3,50). Later |
| Waardeverminderingen en boekresultaten in het resultaat | Bijzondere waardeverminderingen. Resultaat op verkoop van activa. Bedrijfsresultaat | 3 · 10 | Middel. Herstructurering en schikkingen ontbreken | **T** Eigen maatstaven vragen een aansluiting op de jaarrekening ([ESMA 2015](https://www.esma.europa.eu/sites/default/files/library/2015/10/2015-esma-1415en.pdf)); vanaf 2027 staan zij in één toelichting ([IFRS Foundation 2024](https://www.ifrs.org/content/dam/ifrs/project/primary-financial-statements/ifrs-standard/projectsummary-ifrs18-april2024.pdf)) | Als de posten apart in het kasstroomoverzicht staan | Klein | Staven per jaar naast de marge | **P2** (3,35). Later. Benadert de aangepaste winst zonder tekst |

### 7.3 Groei door betere prestaties of door minder aandelen

De opdracht vraagt nadrukkelijk hoe AIMM dit onderscheid zichtbaar maakt. Het antwoord is vier regels op drie
niveaus: het bedrijf, het aandeel en de belegger.

| Niveau | Wat AIMM toont | Bij Ahold, 2021–2025 |
|---|---|---|
| Bedrijf | Groei van omzet, bedrijfsresultaat en groepswinst | +22,2% · +6,7% · +0,8% |
| Aandeel | Groei van de winst per aandeel, met het deel dat uit minder aandelen komt: ln(aantal begin ÷ aantal eind) ÷ ln(winst per aandeel eind ÷ begin) | +15,2%, waarvan ≈ 94% door minder aandelen |
| Aandeel | Of de inkoop het aantal echt verkleint: betaalde inkoop naast aandelenbeloning en uitgifte | Inkoop ≈ 1 miljard EUR per jaar, aandelenbeloning 42 tot 70 miljoen EUR |
| Belegger | De rendementsontleding: winst × aantal aandelen × koers / winst, plus dividend | Vanaf eind 2021: 4% · 70% · 26% van de koersstijging. Vanaf eind 2022: de winst daalde en de waardering droeg de stijging (8.3) |

Drie grenzen horen erbij.

- **Het beginjaar bepaalt het antwoord.** Vanaf 2022 daalde de winst per aandeel 1,6% en de groepswinst 11,1%. De
  kaart toont daarom het verloop per jaar en niet alleen begin en eind.
- **Het afgeleide aantal is een gewogen jaargemiddelde.** Het loopt achter op de stand. Het sluit wel op wat het
  bedrijf meldt: 905,6 tegenover 905 miljoen.
- **AIMM zegt niet of de inkoop waarde schiep.** Minder aandelen betekent niet vanzelf meer waarde per aandeel; bij
  een verkeerde prijs verschuift waarde tussen verkopende en blijvende aandeelhouders
  ([Damodaran 2014](https://aswathdamodaran.blogspot.com/2014/09/stock-buybacks-they-are-big-they-are.html);
  [Buffett 2000](https://www.berkshirehathaway.com/letters/1999htm.html)). Dat oordeel vraagt een waardering en
  hoort bij stap 14.

### 7.4 Reverse DCF: welke prestatie verklaart de koers?

**Wat de praktijk doet.** Er bestaan drie vormen. Zij houden alle de kapitaalkosten vast en lossen één grootheid op.

| Vorm | Opgelost wordt | Bron |
|---|---|---|
| Verwachtingen in de koers | Het aantal jaren dat de verwachte prestatie moet aanhouden | [Mauboussin en Rappaport 2022](https://www.fool.com/investing/2022/01/19/expectations-investing-qanda-mauboussin-rappaport/) |
| Terugrekenen vanaf de beurswaarde | De omzet die bij een aangenomen marge nodig is | [Damodaran 2025](https://aswathdamodaran.blogspot.com/2025/12/trillion-dollar-market-caps-fairy-tale.html) |
| Impliciete groei | De blijvende groei in het groeimodel | [CFA Institute 2026](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/discounted-dividend-valuation) |

**De eenvoudige vorm voor AIMM** is de derde. Uit koers = kas per aandeel × (1 + groei) ÷ (rendementseis − groei)
volgt:

vereiste groei = (rendementseis × koers − kas per aandeel) ÷ (koers + kas per aandeel)

Voor Ahold staat de uitkomst in 13.3. Vier dingen maken deze vorm bruikbaar en eerlijk.

1. **De uitkomst is bijna rendementseis min kasrendement.** Bij 8% en een kasrendement van ≈ 7,5% blijft ≈ 0,5%
   over. De rendementseis bepaalt dus het antwoord. Daarom verschijnt het kengetal nooit als één getal, maar altijd
   als tabel over meerdere rendementseisen. Kleine verschuivingen in aannames geven grote verschillen in waarde
   ([Greenwald 2020](https://insights.latticework.com/bruce-greenwald-on-the-second-edition-of-value-investing/)).
2. **Twee grondslagen voor de kas.** De kas van het laatste jaar en het gemiddelde van de getoonde jaren. Bij Ahold
   scheelt dat 1,2 procentpunt vereiste groei.
3. **Drie toetsen ernaast.** De groei die het bedrijf liet zien (groepswinst 0,2% per jaar, winst per aandeel 3,6%).
   De groei die het zelf kan betalen uit ingehouden winst (≈ 1%). En de ervaring dat hoge groei zelden aanhoudt:
   voor winstgroei over lange perioden is er geen volharding boven toeval
   ([Chan, Karceski en Lakonishok 2003](https://www.nber.org/papers/w8282)).
4. **Een grens waarboven de vorm niet meer past.** Blijvende groei hoort niet boven de risicovrije rente te liggen
   ([Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/terminalvalue.htm)). Vraagt de koers
   meer, dan toont AIMM geen percentage maar de zin: "De koers vraagt meer dan blijvende groei kan leveren. De
   eenvoudige vorm volstaat hier niet." Dat geldt voor snelle groeiers en voor bedrijven zonder kas. Voor hen is
   stap 14 nodig, met de omzet of de marge als opgeloste grootheid.

**De rendementseis** is een zichtbare invoer. De belegger kiest haar zelf, met als vertrekpunt de risicovrije rente
plus een risicopremie, elk met bron. Er is geen verborgen berekening van kapitaalkosten.

**Waarom niet meteen een volledig kasstroommodel?** Ruim 80% van de waarde zit daarin doorgaans in de eindwaarde
(Greenwald 2020). Het model voegt dan vooral aannames toe. De eenvoudige vorm laat dezelfde gevoeligheid zien in
één tabel. Naast de vereiste groei staat één regel uit dezelfde invoer: het deel van de koers dat de huidige winst
zonder groei verklaart. Boven ongeveer 12,5 keer de winst betaalt de belegger voor toekomstige waardecreatie
([Mauboussin 2014](https://www.fool.com/investing/general/2014/03/09/exposing-the-flaws-of-the-most-commonly-used-inves.aspx)).
Dat getal is 1 gedeeld door een rendementseis van 8%.

## 8. Koers / winst als praktijktest

Koers / winst is het bekendste kengetal en tegelijk het gemakkelijkst verkeerd te lezen. Deze paragraaf werkt uit
hoe AIMM er volgens dit onderzoek mee omgaat. Dezelfde aanpak geldt voor elk ander kengetal: één vraag, één
definitie, de bron van teller en noemer, en zichtbaar wat de uitkomst niet bewijst.

### 8.1 Het kengetal in het vaste format

| Onderdeel | Koers / winst |
|---|---|
| Beleggersvraag | Hoeveel keer de winst betaal ik, en is dat veel voor dit bedrijf? |
| Definitie | De koers van één gewoon aandeel gedeeld door de winst die aan dat aandeel toekomt |
| Formule | Slotkoers ÷ verwaterde winst per gewoon aandeel (IAS 33, ASC 260) over een genoemde periode |
| Brondata | Koers per notering met datum en valuta. Winst per aandeel uit XBRL: `ifrs-full:DilutedEarningsLossPerShare`, `us-gaap:EarningsPerShareDiluted`. Publicatiedatum van het verslag. Splitsingen |
| Historie | Minimaal één boekjaar. Voor een plaats in de eigen historie vijf boekjaren, liefst tien |
| Interpretatie | Geen norm. Leesbaar tegenover de eigen historie, de leeftijd van de winst, het winstniveau en het kasrendement |
| Betrouwbaarheid | De deling is exact. De winst is het zwakke punt: één jaar, met eenmalige posten, en tot veertien maanden na het boekjaareinde in gebruik |
| Wetenschappelijk bewijs | Op marktniveau voorspellen waarderingsratio's vooral latere koersveranderingen over lange perioden ([Campbell en Shiller 2001](https://www.nber.org/papers/w8221)), terwijl modellen die het marktrendement voorspellen zwak presteren ([Welch en Goyal 2008](https://ideas.repec.org/a/oup/rfinst/v21y2008i4p1455-1508.html)). Op aandeelniveau hebben goedkope aandelen gemiddeld hoger gerendeerd ([Fama en French 1992](https://ideas.repec.org/a/bla/jfinan/v47y1992i2p427-65.html); [Lakonishok, Shleifer en Vishny 1994](https://www.nber.org/papers/w4360)) |
| Valkuilen | Verlies, bijna-nulwinst, piek- of daljaar, verouderde winst, inkoop, andere winstdefinitie bij verwachtingen |
| Bedrijfsmodel | Niet voor vastgoed (herwaarderingen) en verlieslatende groeiers. Bij banken en verzekeraars naast koers / boekwaarde |
| Overlap | Winstrendement is dezelfde informatie. Kasrendement toetst of de kas de winst draagt |
| Databeschikbaarheid | Volledig reproduceerbaar uit XBRL en dagkoersen |
| Implementatie | Bestaat (07, 07b, 07c, 07d, 07f). Dit onderzoek stelt drie verfijningen voor |
| Visualisatie | Eén punt per winstgrondslag naast de band van de eigen historie; koers en winst als twee lijnen op dezelfde tijdas |
| Prioriteit | P0 |

### 8.2 Welke winst in de noemer?

Bedragen voor Ahold Delhaize, koers 36,52 EUR op 24 december 2026.

| Winstgrondslag | Winst per aandeel | Koers / winst | Soort | Oordeel |
|---|---:|---:|---|---|
| Laatste jaarwinst (2025) | 2,50 | 14,6 | Gerapporteerd | Basis. Toon de leeftijd van de winst (nu elf maanden na het boekjaareinde) |
| Laatste twaalf maanden | — | — | Berekend | Alleen bij tussentijdse XBRL-cijfers. Ahold meldt ze niet in ESEF |
| Verwachte winst 2026 | 2,66 | 13,7 | Verwacht | De koersbron vermeldt de grondslag niet. Vermoedelijk is het de aangepaste winst van het bedrijf: die was over 2025 al 2,67. Niet te herleiden tot het jaarverslag. Alleen tonen als gemarkeerde verwachting, nooit op dezelfde as als gemelde winst |
| Gemiddelde winst per aandeel 2021–2025, nominaal | 2,208 | 16,5 | Berekend | Bestaande regel (07f). Mengt winstniveau, aantal aandelen en inflatie |
| Gemiddelde winst 2021–2025 per aandeel van 2025, nominaal | ≈ 2,36 | ≈ 15,5 | Berekend, aantal afgeleid | Haalt het effect van de inkoop eruit |
| Gemiddelde reële winst 2021–2025 per aandeel van 2025 | ≈ 2,54 | ≈ 14,4 | Berekend, met prijsindex | Haalt ook de geldontwaarding eruit |
| Winst bij gemiddelde marge 2021–2025 | ≈ 2,52 | ≈ 14,5 | Berekend | Gemiddelde nettomarge 2,47% × omzet 2025, per aandeel van 2025 |

**De vondst.** Het verschil tussen 14,6 en 16,5 lijkt te zeggen dat 2025 een goed winstjaar was. Dat klopt voor
minder dan de helft. De groepswinst over 2025 (2.264 miljoen EUR) ligt 5,9% boven het vijfjarig gemiddelde
(2.139 miljoen EUR). De rest van het verschil, een factor 1,070, komt doordat de winst per aandeel van 2021 over
1.035 miljoen aandelen is verdeeld en die van 2025 over 906 miljoen. Wie vandaag koopt, koopt een deel van het
bedrijf met het aantal aandelen van nu. De nettomarge over 2025 (2,45%) is vrijwel gelijk aan het gemiddelde
(2,47%). Bij Ahold is het laatste winstjaar dus geen uitschieter. In geld van 2025 ligt de winst over 2025 zelfs 1,7% onder het
vijfjarig gemiddelde: de prijzen in het eurogebied stegen in die jaren met bijna een vijfde
([Eurostat](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/prc_hicp_ainr?format=JSON&lang=EN&geo=EA&unit=RCH_A_AVG&coicop18=TOTAL&sinceTimePeriod=2020)).

Bij een bedrijf dat aandelen uitgeeft, werkt de vertekening de andere kant op: het nominale gemiddelde vleit.
Voor indexen beschrijft [Shiller](http://www.econ.yale.edu/~shiller/data.htm) hetzelfde effect: inkoop verandert de groei van de winst per aandeel en
daarmee de CAPE. [Bunn en Shiller (2014)](https://www.nber.org/papers/w20370) stellen daarom een variant voor die bestand is tegen
veranderingen in het uitkeringsbeleid.

**Welk aantal aandelen?** Het aantal van het laatste boekjaar is het gewogen gemiddelde over 2025 (≈ 906 miljoen).
Dat is hetzelfde aantal als onder de winst per aandeel van 2025. Zo meet het verschil tussen 14,6 en ≈ 15,5
alleen nog het winstniveau, en komt alles uit XBRL. De stand op de koersdatum is lager: 873,0 miljoen volgens de
koersbron. Daarmee is het ≈ 14,9, maar dan hoort de jaarwinst op dezelfde manier te worden omgerekend (≈ 14,1).
De verhouding tussen beide blijft 1,06.

**Aanbeveling.** Vervang de noemer van 07f door de gemiddelde winst per aandeel van het laatste boekjaar en toon
ernaast de winst bij gemiddelde marge. Laat de belegger het verschil in één zin lezen: "De winst over 2025 ligt 6% boven het
gemiddelde van vijf jaar. De marge is gelijk aan haar gemiddelde." De correctie voor inflatie is een tweede, kleinere
stap. Toon haar pas als de prijsindex een vaste bron heeft.

Een kanttekening uit de literatuur: [Gray en Vogel (2012)](https://api.openalex.org/works/doi:10.3905/jpm.2012.39.1.112) vinden volgens hun samenvatting dat
meerjarige winstmaten weinig toevoegen aan eenjarige als het om latere rendementen gaat. De meerjarige grondslag
dient in AIMM dus het begrip van één bedrijf en is geen selectiemiddel.

### 8.3 Koers of winst: waardoor verandert het getal?

De koers verandert elke dag, de winst in de noemer één keer per jaar. Op de dag van publicatie verspringt het getal
zonder dat de koers beweegt.

| Publicatie jaarverslag | Koers dag ervoor → dag zelf | Koers / winst dag ervoor → dag zelf |
|---|---|---|
| 2 maart 2023 (boekjaar 2022) | 29,40 → 29,81 | 13,5 → 11,7 |
| 5 maart 2024 (boekjaar 2023) | 27,52 → 27,48 | 10,8 → 14,2 |
| 26 februari 2025 (boekjaar 2024) | 34,70 → 34,33 | 17,9 → 18,2 |
| 25 februari 2026 (boekjaar 2025) | 41,33 → 41,10 | 21,9 → 16,4 |

Op 24 februari 2026 stond koers / winst op 21,9, het hoogste punt van de reeks. Een dag later was het 16,4. De
markt kende de winst over 2025 toen al uit het persbericht over het vierde kwartaal. Het getal van 21,9 mat de
winst over een boekjaar dat veertien maanden eerder was geëindigd.

**Ontleding over een periode.** Van eind 2021 tot 24 december 2026:

| | Verandering | Aandeel in de koersstijging |
|---|---:|---:|
| Koers (30,14 → 36,52 EUR) | +21,2% | 100% |
| Groepswinst (2.246 → 2.264 miljoen EUR) | +0,8% | 4% |
| Aantal aandelen (≈ 1.035 → ≈ 906 miljoen) | −12,5%, dus +14,3% winst per aandeel | 70% |
| Koers / winst (13,9 → 14,6) | +5,2% | 26% |

De drie factoren vermenigvuldigen tot de koersverandering (1,008 × 1,143 × 1,052 = 1,212). De aandelen in de
laatste kolom zijn de logaritmen. Daarbij komt 5,59 EUR dividend per aandeel, betaald in 2022 tot en met 2026
volgens de koersbron.

**Het beginjaar bepaalt de verdeling.** Dezelfde ontleding vanaf elk boekjaareinde, tot 24 december 2026:

| Vanaf eind | Koers | Groepswinst | Minder aandelen | Koers / winst | Dividend sindsdien (EUR) |
|---|---:|---:|---:|---:|---:|
| 2021 | +21,2% | +0,8% | +14,3% | +5,2% | 5,59 |
| 2022 | +36,1% | −11,1% | +10,7% | +38,2% | 4,61 |
| 2023 | +40,4% | +20,8% | +6,7% | +8,9% | 3,53 |
| 2024 | +16,0% | +28,3% | +3,1% | −12,3% | 2,42 |

Vanaf eind 2021 lijkt de inkoop bijna alles te verklaren. Vanaf eind 2022 is het de hogere koers / winst, vanaf
eind 2023 de winst. De kaart toont daarom de ontleding voor de periode die de belegger kiest, en in de
onderbouwing vanaf elk boekjaareinde. Alleen de bijdrage van minder aandelen is in elke periode positief.

**Welke grafiek?** Drie vormen zijn overwogen.

| Vorm | Sterk | Zwak | Advies |
|---|---|---|---|
| Twee lijnen op één tijdas: koers en winst per aandeel, beide op 100 gezet bij het begin, de winst als trap die op de publicatiedag verspringt. Daaronder koers / winst | Toont direct of de koers de winst volgde, en waar de sprongen vandaan komen | Vraagt uitleg van de trap | Hoofdvorm op niveau 2 |
| Waterval voor de gekozen periode: koers begin → winst → aantal aandelen → koers / winst → koers nu, met dividend ernaast | Eén oogopslag, sluit aan op de bestaande kasbrug | Alleen begin en eind | Bij de lijnen, voor de gekozen periode |
| Spreidingsdiagram met winst per aandeel horizontaal en koers verticaal, met stralen van gelijke koers / winst | Elegant voor wie het kent | Voor de meeste beleggers onleesbaar | Niet bouwen |

### 8.4 Historische vertekening voorkomen

**Regel.** Op elke koersdatum telt alleen de winst uit het laatste verslag dat op die datum was gepubliceerd.
AIMM bewaart die datum al per feit (`bekend_op`). Bij ESEF is dat de publicatie van het jaarverslag. Dat is later
dan het persbericht en dus voorzichtig: de reeks gebruikt nooit kennis die de belegger nog niet had. Een later
herziene winst vervangt de oorspronkelijke niet in de historie.

**Proef.** Van 16 maart 2022 tot 24 december 2026 zijn er 1.223 koersdagen.

| Koers / winst met de toen bekende winst | Laagste | 10% | 25% | Midden | 75% | 90% | Hoogste | Nu |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Ahold Delhaize | 10,0 | 11,4 | 12,3 | 14,1 | 16,7 | 18,5 | 21,9 | 14,6 |

De koers / winst van nu is hoger dan op 59% van de dagen. De bestaande kaart (07b) vergelijkt met vijf
boekjaareinden en komt op een midden van 13,8. Beide lezingen zeggen: iets boven het midden. De dagreeks geeft
een band in plaats van vijf punten, en zij laat zien dat de bovenkant van de band (17 tot 22) bestaat uit dagen
waarop de winst oud en laag was. Met de winst van het lopende boekjaar, dus met kennis achteraf, zou het hoogste
punt 17,6 zijn in plaats van 21,9.

**Aanbeveling.** Houd de vergelijking per boekjaareinde als hoofdregel: zij vergelijkt winsten van gelijke leeftijd
(07c). Voeg de dagband toe als grijze achtergrond in de grafiek, en noem bij een percentiel altijd het aantal
dagen en de periode. Toon geen percentiel bij minder dan drie volledige boekjaren.

### 8.5 Moeilijke gevallen

| Situatie | Regel | Wat de belegger ziet |
|---|---|---|
| Verlies | Geen koers / winst. Het winstrendement (winst ÷ koers) blijft bepaald en is negatief | "Verlies van 1,20 per aandeel", zoals nu. In de grafiek loopt het winstrendement door onder nul |
| Winst bijna nul | Geen grens voor "te hoog". De grafiek gebruikt het winstrendement als as, zodat een bijna-nulwinst niet de schaal opblaast | Het getal staat er, met de winst per aandeel ernaast |
| Verliesjaren in de historie | Tellen niet mee in laagste, midden en hoogste. Hun aantal staat erbij | "Midden van 7 winstjaren; 3 verliesjaren" |
| Uitzonderlijk resultaat | AIMM corrigeert de winst niet. De winst bij gemiddelde marge en de kaart over waardeverminderingen en boekresultaten laten zien hoe bijzonder het jaar was | Twee punten naast elkaar, met de reden van het verschil |
| Ontbrekend kwartaal | Geen laatste twaalf maanden. Terug naar de jaarwinst, met de reden | "Geen tussentijdse cijfers in XBRL" |
| Verouderde winst | De leeftijd in maanden staat bij het getal. Vergelijkingen gebruiken winsten van gelijke leeftijd | Bestaat (07c) |
| Splitsing | De winst per aandeel van vóór de splitsing wordt omgerekend met de factor uit het verslag of de koersbron | Bestaat (groeikaart) |
| Meerdere soorten aandelen | Koers / winst per aandeel kan. Beurswaarde en alles wat daarvan afhangt alleen bij bewezen aandelenstand per soort | Bestaat (07a) |
| Andere valuta voor koers en winst | Omrekenen met de wisselkoers van de koersdatum, en die tonen | Bestaat (07) |

### 8.6 Vergelijking met sectorgenoten

Een vergelijking met andere bedrijven is alleen zinvol bij gelijke groei, risico en rendement op kapitaal.
[Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/lectures/peg.htm) laat zien dat zelfs delen door de groei die verschillen niet wegneemt. Het
[kwaliteitskader](../theorie/kwaliteitskader.md) zegt hetzelfde: sectorgenoten zijn een mogelijk anker, geen
automatisch juiste maatstaf.

**Aanbeveling.** Geen automatisch sectorgemiddelde. Laat de belegger zelf twee of drie aandelen uit **Mijn
aandelen** naast elkaar zetten, in een tabel met per bedrijf koers / winst, de marge, het rendement op kapitaal en
de groei van de groepswinst. Een vrij beschikbare sectorindeling per onderneming ontbreekt bovendien (zie
paragraaf 10).

### 8.7 Samenhang met rentabiliteit en groei

Voor een stabiel bedrijf volgt uit het groeimodel van Gordon:

koers / winst = (1 − groei ÷ rendement op eigen vermogen) ÷ (rendementseis − groei)

Bij Ahold, met een rendementseis van 8%, een groei van 1,5% en een rendement op eigen vermogen van 15%:
(1 − 0,10) ÷ 0,065 = 13,8. De waargenomen 14,6 past daar ongeveer bij. De formule is een denkraam en geen
waardering: zij laat zien dat een hogere koers / winst een hogere groei, een hoger rendement of een lagere
rendementseis moet betekenen. AIMM toont dit verband het best omgekeerd, in stap 13: welke groei vraagt de koers?

## 9. Formuleboek

Dit formuleboek beschrijft de kengetallen die dit onderzoek aanbeveelt of die al bestaan. De bestaande
definities blijven gelden zoals ze staan in [doel en gegevens](../theorie/ondernemingen/doel-en-gegevens.md) en het
[rekenkader](../theorie/ondernemingen/rekenkader.md). Nieuwe formules zijn een voorstel: de bouwer beslist met
bronbewijs welke bewerking nodig is.

Status van een uitkomst: **gerapporteerd** (staat zo in het verslag), **berekend** (uit gerapporteerde bedragen),
**≈ geschat** (rust op een aanname die erbij staat), **verwacht** (van analisten of het bedrijf), **open** (niet te
bepalen, met de reden).

### 9.1 Bouwstenen

| Symbool | Betekenis | Bron | Status |
|---|---|---|---|
| K | Slotkoers per gewoon aandeel, met datum en valuta | Koersbron | Gerapporteerd |
| WPA[j] | Verwaterde winst per gewoon aandeel over boekjaar j | XBRL | Gerapporteerd |
| W[j] | Winst voor gewone aandeelhouders over boekjaar j | XBRL | Gerapporteerd |
| GW[j] | Groepswinst | XBRL | Gerapporteerd |
| N[j] | Gewogen gemiddeld aantal aandelen in boekjaar j | W[j] ÷ WPA[j], met het bereik door afronding | ≈ Geschat, tot het verslag het aantal als feit meldt |
| S | Aantal uitstaande gewone aandelen op de koersdatum | Koersbron, getoetst aan het verslag | Gerapporteerd, of open |
| B | Beurswaarde = K × S, per soort aandelen opgeteld | Berekend | Open zolang de aandelenstand per soort niet bewezen is |
| O[j], BR[j] | Netto-omzet en bedrijfsresultaat | XBRL | Gerapporteerd of berekend |
| KNL[j] | Kas na leases en rente | Bestaande definitie | Berekend |
| DIV[j], INK[j], UIT[j] | Betaald dividend, betaalde inkoop, ontvangen bij uitgifte | XBRL-kasstroomoverzicht | Gerapporteerd |
| P[j] | Prijspeil van boekjaar j in de valuta van het verslag | Eurostat HICP, BLS CPI | Gerapporteerd |
| r | Rendementseis | Invoer van de belegger of onderbouwde kapitaalkosten | Aanname |

### 9.2 Prijs

| Kengetal | Formule | Niet tonen als | Uitzondering |
|---|---|---|---|
| Koers / winst | K ÷ WPA[laatste] | WPA ≤ 0: toon het verlies per aandeel | Andere valuta: omrekenen op de koersdatum. Splitsing na het verslag: WPA omrekenen |
| Winstrendement | WPA[laatste] ÷ K | Nooit, ook bij verlies bepaald | Dezelfde omrekeningen |
| Koers / winst, laatste twaalf maanden | K ÷ (WPA[jaar] + WPA[lopend tot nu] − WPA[zelfde periode vorig jaar]) | Een van de drie perioden ontbreekt of sluit niet aan op de jaarbedragen | Alleen bij tussentijdse XBRL |
| Koers / gemiddelde winst per aandeel van het laatste boekjaar | K ÷ (gemiddelde van W[j] over n jaren ÷ N[laatste]) | Minder dan drie vergelijkbare jaren; gemiddelde ≤ 0; N niet af te leiden | Verliesjaren tellen mee in het gemiddelde. Een ander boekjaareinde of valuta sluit het jaar uit, met de reden |
| Idem, reëel | Als hierboven, met W[j] × P[laatste] ÷ P[j] | De prijsindex ontbreekt voor de valuta | Het prijspeil is dat van de verslagvaluta |
| Koers / winst bij gemiddelde marge | K ÷ ((som W[j] ÷ som O[j]) × O[laatste] ÷ N[laatste]) | Omzet open in een van de jaren; marge ≤ 0 | Banken en verzekeraars: niet van toepassing |
| Plaats in de eigen historie | Laagste, middelste en hoogste K[d] ÷ WPA[bekend op d] over de koersdagen d, en per boekjaareinde | Minder dan drie boekjaren met winst | Verliesdagen tellen niet mee; hun aantal staat erbij |
| Kasrendement | KNL[laatste] ÷ B, en met het gemiddelde van KNL | B open; KNL open of alleen een grens | Bij een bovengrens: "hoogstens" |
| Uitkeringsrendement, netto | (DIV + INK − UIT) ÷ B | B open | UIT ontbreekt: bruto tonen, met het voorbehoud |
| Rendementsontleding | K[eind] ÷ K[begin] = (GW[eind] ÷ GW[begin]) × (N[begin] ÷ N[eind]) × ((K ÷ WPA)[eind] ÷ (K ÷ WPA)[begin]). Dividend per aandeel apart opgeteld | WPA ≤ 0 in begin of eind; splitsing zonder factor | Verschilt W van GW, dan staat het minderheidsbelang als vierde factor |
| Vereiste groei (eenvoudig) | g = (r × K − c) ÷ (K + c), met c = KNL ÷ S | B open; c ≤ 0 | De groei houdt blijvend aan. Toon een tabel voor r en twee grondslagen van c |
| Deel van de koers zonder groei | (WPA ÷ r) ÷ K | WPA ≤ 0 | Zelfde r als hierboven |
| Impliciet rendement | Uitkeringsrendement netto + groei van de groepswinst per jaar | B open | Twee regels: zonder groei, en met de groei van de getoonde jaren |

### 9.3 Verdienkracht en groei

| Kengetal | Formule | Niet tonen als | Uitzondering |
|---|---|---|---|
| Operationele marge | BR ÷ O | Bestaande regels | Bestaat |
| Brutomarge en kostenopbouw | (O − kostprijs) ÷ O; verkoopkosten ÷ O; algemene kosten ÷ O | De winststaat is naar kostensoort ingedeeld | Alleen standaardposten uit de koppeltabel |
| ROCE | BR ÷ gemiddelde (activa − kortlopende verplichtingen) | Bestaande regels | Bestaat |
| Bandbreedte | Laagste, middelste, hoogste waarde en grootste daling tussen twee jaren | Minder dan drie jaren | Altijd met het aantal jaren |
| Groei over een periode | X[eind] ÷ X[begin] − 1, met het verloop per jaar | X[begin] ≤ 0 | Een boekjaar van 53 weken krijgt een voorbehoud |
| Aandeel van minder aandelen in de groei per aandeel | ln(N[begin] ÷ N[eind]) ÷ ln(WPA[eind] ÷ WPA[begin]) | WPA daalt of is ≤ 0 | Bij tegengestelde richtingen staan beide veranderingen los vermeld |
| Herinvesteringsgraad | 1 − (DIV + INK − UIT) ÷ GW, per jaar en over de periode | GW ≤ 0 over de periode | Negatief betekent: meer uitgekeerd dan verdiend |
| Duurzame groei | Herinvesteringsgraad × W ÷ gemiddeld eigen vermogen | Eigen vermogen ≤ 0 | ≈ geschat: veronderstelt gelijke verhoudingen |
| Aandelenbeloning | Kosten ÷ operationele kasstroom, en ÷ INK | Kosten niet gemeld | — |
| Waardeverminderingen en boekresultaten | (Bijzondere waardeverminderingen + resultaat op verkoop van activa) ÷ BR | De posten zijn niet afzonderlijk gemeld | Het bedrijfsresultaat zelf blijft ongewijzigd |
| Effectieve belastingdruk | Winstbelasting ÷ resultaat vóór belasting | Resultaat vóór belasting ≤ 0 | — |

### 9.4 Kas en weerbaarheid

| Kengetal | Formule | Niet tonen als | Uitzondering |
|---|---|---|---|
| Kas na leases en rente | Operationele kasstroom − bruto investeringen − leasebetalingen − rente per saldo | Bestaande regels, met grenzen | Bestaat |
| Kas tegenover winst | Som KNL ÷ som GW over dezelfde jaren | Bestaande regels | Toevoeging: ook over de laatste drie jaren |
| Dekking van de uitkering | (DIV + INK) ÷ KNL | KNL ≤ 0: toon de bedragen | Bestaat |
| Rentedekking | BR ÷ (rentelast + rente op leases) | Volgens de spec van stap 10 | Bij verlies het woord "verlies" |
| Kas tegenover wat binnen een jaar vervalt | Kas ÷ kortlopende financiële verplichtingen, met grenzen | Volgens de spec van stap 10 | — |
| Aflossingsjaren | (Leningen − kas) ÷ KNL | Leningen niet gescheiden van leases; KNL ≤ 0 | Leases staan al in KNL en tellen niet in de teller |
| Cash conversion cycle | 365 × (voorraden ÷ kostprijs + handelsdebiteuren ÷ omzet − handelscrediteuren ÷ kostprijs) | Verzamelposten in plaats van handelsposten; geen kostprijs | Alleen retail en industrie |

### 9.5 Regels die voor elk kengetal gelden

1. **Teller en noemer horen bij dezelfde groep, periode, valuta en grondslag.** Anders blijft de uitkomst open.
2. **Een noemer van nul of minder geeft geen verhouding.** Toon de bedragen en zeg waarom.
3. **Een grens blijft een grens.** "Minstens" en "hoogstens" gaan mee naar elke uitkomst die erop rust.
4. **Afronden gebeurt alleen bij weergave.** Een conclusie rond een omslagpunt toont genoeg cijfers om haar te volgen.
5. **Een schatting draagt haar aanname.** Het teken `≈` staat bij het getal en bij elke uitkomst die erop rust.
6. **Een verwachting staat nooit op dezelfde as als een gemeld bedrag** zonder zichtbaar onderscheid.
7. **Geen kengetal krijgt een norm, kleur of oordeel.** De vergelijking is de eigen historie, of een aandeel dat de
   belegger zelf kiest.

## 10. Benodigde databronnen

| Bron | Levert | Voor welke kengetallen | Betrouwbaarheid en beperking | Stand in AIMM |
|---|---|---|---|---|
| ESEF-jaarverslagen (iXBRL, filings.xbrl.org) | Alle bedragen uit balans, winststaat, kasstroomoverzicht en vermogensverloop. De toelichting alleen als tekstblok | Marge, rendement, kas, uitkering, groei, rentedekking | Hoofdstaten zijn verplicht in detail gemarkeerd; de toelichting sinds boekjaar 2022 alleen in blokken ([ESMA](https://www.esma.europa.eu/issuer-disclosure/electronic-reporting)). Het aantal aandelen en de uitsplitsing van schuld naar soort en looptijd staan dus niet gegarandeerd als feit in de bron. Geen tussentijdse cijfers | In gebruik |
| SEC XBRL (data.sec.gov) | Dezelfde bedragen, ook uit de toelichting en uit kwartaalberichten. Aantal aandelen op het voorblad | Als hierboven, plus laatste twaalf maanden en aandelenstand | Elk bedrag in de toelichting is afzonderlijk gemarkeerd ([17 CFR 232.405](https://www.ecfr.gov/api/renderer/v1/content/enhanced/current/title-17?part=232&section=232.405)). Elk feit heeft een indieningsdatum | In gebruik |
| Koersbron (EODHD) | Dagkoersen, dividend per aandeel, splitsingen, aandelenstand, analistenverwachtingen | Koers / winst, rendementen, totaalrendement, verwachtingen | De aanbieder haalt Amerikaanse cijfers van sec.gov en rekent ze zelf om; handcontrole alleen bij grotere ondernemingen ([EODHD](https://eodhd.com/financial-apis/our-data-sources-and-data-partners)). ESEF wordt niet genoemd. Gebruik alleen koers, dividend, splitsing en aandelenstand, en toets de laatste aan het verslag | In gebruik |
| Eurostat HICP, jaargemiddelde | Prijspeil eurogebied | Reële winst | Vrij te hergebruiken met bronvermelding. Maandelijks bijgewerkt ([Eurostat](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/prc_hicp_ainr?format=JSON&lang=EN&geo=EA&unit=RCH_A_AVG&coicop18=TOTAL&sinceTimePeriod=2020)) | Nieuw |
| BLS CPI (via FRED of BLS) | Prijspeil Verenigde Staten | Reële winst in USD | Commercieel gebruik van FRED vraagt toestemming en een sleutel ([FRED](https://fred.stlouisfed.org/legal/)). De BLS zelf is niet geraadpleegd | Nieuw, bron nog te kiezen |
| ECB-rentecurve eurogebied | Risicovrije rente per looptijd | Rendementseis, referentielijn | Elke werkdag bijgewerkt, vrij met bronvermelding ([ECB](https://www.ecb.europa.eu/stats/financial_markets_and_interest_rates/euro_area_yield_curves/html/index.en.html)) | Nieuw (stap 13) |
| Amerikaanse staatsrente, nominaal en reëel | Risicovrije rente in USD | Rendementseis, Excess CAPE Yield | Dagelijks, Board of Governors H.15 | Nieuw (stap 13) |
| Damodaran, impliciete risicopremie | Risicopremie voor de Amerikaanse markt | Kapitaalkosten | Eén auteur, eigen model. Jaarlijkse datasets, maandelijkse premie op de startpagina ([Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/home.htm)). Gebruiksvoorwaarden niet gelezen | Vakbron van AIMM; reeks nieuw |
| Shiller, marktreeksen | Koers, winst, dividend en prijspeil S&P 500 sinds 1871 | CAPE, Excess CAPE Yield | Alleen de Verenigde Staten. Licentie en bijwerkfrequentie niet vermeld ([Shiller](http://www.econ.yale.edu/~shiller/data.htm)) | Nieuw (marktpagina) |
| Analistenverwachtingen (via de koersbron) | Verwachte omzet en winst per aandeel | Koers / verwachte winst | Aangepaste winst, niet herleidbaar tot een verslag. Zie paragraaf 8 | Wens, apart van feiten |
| Sectorindeling | Bedrijfsmodel per onderneming | Keuze van de kaarten | Alleen de SIC-code is vrij per onderneming op te vragen, en alleen voor SEC-indieners. ICB vraagt een licentie ([LSEG](https://www.lseg.com/en/ftse-russell/industry-classification-benchmark-icb)); de voorwaarden van GICS zijn niet geverifieerd | Normalisatie kiest het model uit de publicatie zelf |

**Welk kengetal is met welke bron betrouwbaar te berekenen?**

| | IFRS via ESEF | US GAAP via SEC | Extra nodig |
|---|---|---|---|
| Marge, ROCE, omloop, groei | Ja | Ja | — |
| Winst per aandeel en afgeleid aantal aandelen | Ja | Ja; het gewogen aantal is ook gemeld | — |
| Kas na leases en rente | Ja, als leases en rente een eigen post hebben | Ja; operationele leases zitten al in de operationele kasstroom | — |
| Rentedekking | Meestal; soms alleen een grens | Ja | — |
| Koers / winst en haar varianten | Ja | Ja, ook laatste twaalf maanden | Koers |
| Beurswaarde, kasrendement, uitkeringsrendement | Alleen bij bewezen aandelenstand per soort | Ja, uit het voorblad | Koers, aandelenstand |
| Nettoschuld, ROIC, ondernemingswaarde | Vaak alleen grenzen | Meestal | Schuld uit de toelichting |
| Organische groei, aangepaste winst | Nee | Nee | Tekst; toestemming per stap |
| Reële winst | Ja | Ja | Prijsindex |
| Vereiste groei | Ja, bij beurswaarde | Ja | Rente en rendementseis |
| Marktwaardering | — | — | Shiller, rente, risicopremie |

## 11. Datakwaliteit en validatie

### 11.1 Regels per risico

| Risico | Regel | Raakt vooral |
|---|---|---|
| Ontbrekend gegeven | Ontbrekend is geen nul. De uitkomst en wat ervan afhangt blijven open, met de reden. Wat zelfstandig vaststaat, blijft staan | Alle |
| Verschillende soorten aandelen | Winst per aandeel en koers / winst gelden per soort. Beurswaarde alleen als elke soort een stand en een koers heeft, of als het verslag verklaart dat er één soort uitstaat | Beurswaarde, rendementen, ondernemingswaarde |
| Gewogen gemiddelde tegenover uitstaand | Het gewogen gemiddelde hoort bij winst per aandeel over een periode ([IAS 33.19](https://www.ifrs.org/content/dam/ifrs/publications/html-standards/english/2026/issued/ias33.html)). De stand op de koersdatum hoort bij de beurswaarde. Meng ze niet | Gemiddelde winst per aandeel van het laatste boekjaar, beurswaarde |
| Aandelensplitsing | De winst per aandeel wordt met terugwerkende kracht aangepast (IAS 33.64). AIMM rekent oudere verslagen om met de factor uit het verslag of de koersbron en toont die | Koers / winst, groei per aandeel |
| Wijziging van verslaggevingsregels | Een breuk krijgt een melding bij het eerste jaar na de wijziging. Jaren ervoor en erna worden niet gemiddeld zonder voorbehoud | IFRS 16 (2019), IFRS 17 (2023), IFRS 18 (2027) |
| Herziening van jaarcijfers | Bestaande regel uit het kwaliteitskader: melden vanaf 1% en de helft van de getoonde verandering. Voor koers / winst in de historie geldt het oorspronkelijk gepubliceerde bedrag | Groei, historie van koers / winst |
| IFRS 16 en leases | Leases tellen precies eenmaal in schuld en in kas. EBITDA is onder IFRS en US GAAP niet vergelijkbaar: onder IFRS 16 valt de huur eruit, onder US GAAP blijft zij in de bedrijfslasten ([IASB 2016](https://www.ifrs.org/content/dam/ifrs/project/leases/ifrs/published-documents/ifrs16-effects-analysis.pdf)) | Kas, schuld, rentedekking, elke maat met EBITDA |
| Goodwill en overnames | Het rendement op kapitaal telt goodwill mee. Toon het aandeel van goodwill en van overnames in de investeringen. Een overname in het jaar krijgt een voorbehoud bij de groei | ROCE, groei |
| Eenmalige baten en lasten | AIMM corrigeert het resultaat niet. Het toont de gemelde waardeverminderingen en boekresultaten ernaast, en de winst bij gemiddelde marge | Marge, koers / winst |
| Noemer nul, negatief of bijna nul | Geen verhouding bij een noemer van nul of minder. Bij bijna nul geen afkapgrens: de grafiek gebruikt de omgekeerde maat (winstrendement) | Koers / winst, groei, dekking |
| Verschillende valuta | Reken een koers om naar de verslagvaluta met de wisselkoers van de koersdatum, en toon die. Tel nooit jaren in verschillende valuta op | Koers / winst, beurswaarde, meerjarige sommen |
| Verschillende boekjaareinden | Vergelijk koers / winst op de eigen boekjaareinden. Een boekjaar van 53 weken krijgt een voorbehoud bij de groei | Groei, historie |
| Publicatievertraging | De winst telt vanaf de publicatiedatum van het verslag. De leeftijd van de winst staat bij het getal | Koers / winst, percentielen |
| Later beschikbaar gekomen gegevens | Een historische reeks gebruikt per datum alleen wat toen was gepubliceerd. Een later verslag vervangt een eerder cijfer alleen in de huidige stand | Historie, percentielen |

IFRS 18 verdient aparte aandacht. De standaard geldt voor boekjaren vanaf 1 januari 2027 en verplicht een
gedefinieerd bedrijfsresultaat ([IFRS Foundation](https://www.ifrs.org/issued-standards/list-of-standards/ifrs-18-presentation-and-disclosure-in-financial-statements/)).
Het voorgaande jaar wordt herzien ([IFRS Foundation 2024](https://www.ifrs.org/content/dam/ifrs/project/primary-financial-statements/ifrs-standard/projectsummary-ifrs18-april2024.pdf)).
Volgens de IASB meldden van 100 onderzochte ondernemingen ruim 60 een bedrijfsresultaat, op minstens negen
manieren berekend ([IASB 2024](https://www.ifrs.org/news-and-events/news/2024/04/new-ifrs-accounting-standard-will-aid-investor-analysis-of-companies-financial-performance/)).
Vanaf de jaarverslagen over 2027 worden marge en ROCE dus beter vergelijkbaar tussen ondernemingen, en ontstaat er
per onderneming een breuk tussen 2025 en 2026. De eigen prestatiemaatstaven van het management komen dan in één
toelichting met aansluiting op een IFRS-subtotaal. Rente en dividend krijgen een vaste plaats in het
kasstroomoverzicht. Dat vereenvoudigt de regels voor kas na leases en rente.

### 11.2 Wanneer AIMM een kengetal beter niet toont

| Situatie | Wat er staat in plaats van het getal |
|---|---|
| De noemer is nul of negatief | De bedragen, en "verlies" of "geen verhouding" |
| Minder dan drie vergelijkbare jaren voor een band, gemiddelde of percentiel | De losse jaren |
| Minder dan acht jaren voor het rendement op aanvullend kapitaal | "Te weinig jaren", met de reden |
| Teller en noemer uit verschillende groep, valuta of grondslag | "Niet vergelijkbaar", met het jaar en de reden |
| De beurswaarde is niet bewezen | Het bedrag in geld, zonder rendement |
| Het bedrijfsmodel past niet | De kaart ontbreekt. Bij een bank geen kasrendement, bij vastgoed geen koers / winst als hoofdmaat |
| Alleen een aangepaste maatstaf van het bedrijf is beschikbaar | Niets, tot Erwin tekst voor die stap toestaat. Dan met "volgens het bedrijf" |
| De uitkomst zou een oordeel suggereren dat de gegevens niet dragen | Het getal zonder label. Nooit "goedkoop", "veilig" of "verdacht" |

### 11.3 Validatieplan

| Controle | Wat zij bewijst | Hoe |
|---|---|---|
| Aansluiting op de bron | Elk bedrag is een XBRL-feit of een genoemde berekening | Bestaat: **Herkomst** |
| Narekening buiten de code | De rekenkern rekent zoals de definitie zegt | Per nieuw kengetal één bronproef op echte publicaties, zoals in paragraaf 12 |
| Identiteiten | De onderdelen sluiten | Marge × omloop = ROCE. Winst ÷ aantal = winst per aandeel binnen de afronding. De drie factoren van de rendementsontleding vermenigvuldigen tot de koersverandering |
| Vergelijking met het bedrijf | Een afgeleid getal ligt in de buurt van wat het bedrijf zelf meldt | Afgeleid aantal aandelen tegenover het gemelde aantal. Bij Ahold 905,6 tegenover 905 miljoen |
| Vergelijking EU en VS | Dezelfde definitie werkt onder beide grondslagen | Elke stap toont een Europese en een Amerikaanse onderneming uit de broncache |
| Gevoeligheid voor het beginjaar | Een groeivoet of gemiddelde hangt niet aan één jaar | Toon de uitkomst vanaf elk beginjaar in de proef |
| Geen kennis achteraf | Een historische reeks gebruikt alleen toen bekende cijfers | Reken één datum na met de hand uit het verslag dat toen het nieuwste was |
| Bestaande cijfers blijven gelijk | Een nieuwe kaart verandert geen oude uitkomst | Bestaat: `sh scripts/vergelijk.sh` |

De kwaliteit van de bron zelf is niet vanzelfsprekend. ESMA onderzocht in 2024 de markering bij 716 uitgevende
instellingen en meldt dat de leesbaarheid van tekstblokken een probleem blijft ([ESMA 2025](https://www.esma.europa.eu/sites/default/files/2025-04/ESMA32-193237008-8791_Report_on_2024_Corporate_reporting_enforcement_and_regulatory_activities.pdf)).
Gestandaardiseerde databanken wijken aantoonbaar af van de ingediende cijfers ([Du, Huddart en Jiang 2023](https://ideas.repec.org/a/eee/jaecon/v76y2023i1s0165410122000969.html)).
Dat ondersteunt de keuze van AIMM om rechtstreeks uit de ingediende XBRL te rekenen.

## 12. Praktijkcasus Ahold Delhaize

### 12.1 Werkwijze

Drie bronnen zijn naast elkaar gelegd.

1. **De uitkomst van AIMM** zoals de app die op 25 december 2026 toonde: analyseversie 31, prijsversie 19, koers
   36,52 EUR op 24 december 2026, jaarverslagen 2021–2025 (ESEF, IFRS).
2. **Een eigen narekening** uit de XBRL-feiten van dezelfde vijf jaarverslagen in de gedeelde broncache, buiten de
   rekencode van AIMM om.
3. **De toelichting en het persbericht van het bedrijf**, voor wat niet in XBRL staat: de eigen aangepaste maatstaven,
   het aantal aandelen en de schuld. Die cijfers dienen hier als controle. Ze staan in tekst en tellen in AIMM niet mee
   zonder toestemming per stap.

Bedragen in miljoenen EUR. De narekening kwam op elk bedrag gelijk uit met AIMM.

| | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|
| Omzet | 75.601 | 86.984 | 88.734 | 89.356 | 92.352 |
| Bedrijfsresultaat | 3.320 | 3.768 | 2.846 | 2.784 | 3.542 |
| Groepswinst | 2.246 | 2.546 | 1.874 | 1.764 | 2.264 |
| Verwaterde winst per aandeel (EUR) | 2,17 | 2,54 | 1,94 | 1,89 | 2,50 |
| Operationele marge | 4,39% | 4,33% | 3,21% | 3,12% | 3,84% |
| Rendement op aangewend kapitaal | 11,2% | 11,6% | 8,7% | 8,4% | 10,6% |
| Kas na leases en rente | 1.434 | 1.785 | 2.173 | 2.170 | 2.378 |
| Dividend en inkoop | 1.850 | 1.976 | 2.043 | 2.037 | 2.078 |

### 12.2 Toets van de acht bevindingen

| # | Bevinding | Narekening | Oordeel | Wat de bevinding niet zegt |
|---|---|---|---|---|
| 1 | Koers / winst op de jaarwinst verschilt van die op de gemiddelde winst | 36,52 ÷ 2,50 = 14,6. 36,52 ÷ 2,208 = 16,5 | Juist gerekend | Het verschil komt voor ruim de helft door de inkoop van aandelen. Per aandeel van het laatste boekjaar is het ≈ 15,5, in prijzen van 2025 ≈ 14,4. Gemeten met de prijsindex van het eurogebied ligt de winst over 2025 1,7% onder het vijfjarig gemiddelde, niet erboven |
| 2 | De winst per aandeel groeit veel sneller dan de groepswinst | +15,2% tegenover +0,8% over 2021–2025 | Juist | De uitkomst hangt aan het beginjaar. Vanaf 2022: −1,6% en −11,1%. Vanaf 2023: +28,9% en +20,8% |
| 3 | Het afgeleide aantal aandelen wijst op inkoop als verklaring | ≈ 1.035 → ≈ 906 miljoen, −12,5%. Dat verklaart 94% van de groei per aandeel | Juist. Het bedrijf meldt zelf 1.034 en 905 miljoen | Het bedrijf kocht in 2021–2025 172,9 miljoen aandelen in voor gemiddeld 28,91 EUR. Of dat waarde schiep, vraagt een waardering |
| 4 | De operationele marge is hersteld | 3,12% → 3,84% | Deels juist | De marge ligt nog onder 2021–2022. De brutomarge daalde elk jaar, van 27,4% naar 26,5%. De dip van 2023–2024 zit in de algemene kosten (4,6% en 4,8% van de omzet tegenover 3,7–4,0%). Het bedrijf noemt een onderliggende marge van 4,4 · 4,3 · 4,1 · 4,0 · 4,0%: geen herstel, wel een langzame daling |
| 5 | Het rendement reageert op marge en omloop | De lagere marge kostte 1,47 procentpunt, de hogere omloop leverde 0,91 op | Juist | De omzet steeg mede door inflatie en de dollar. De boekwaarde van oudere activa stijgt niet mee, dus een deel van de hogere omloop is geen betere benutting |
| 6 | De kas na leases en rente blijft over meerdere jaren achter bij de groepswinst | 9.940 ÷ 10.694 = 92,9% | Juist gerekend, zwak als conclusie | Het tekort komt geheel uit 2021–2022 (64% en 70%). Over 2023–2025 is het 114%. Met de ontvangen onderverhuur (598) is het 98,5%. Het bedrijf rekent zelf met 11.376 vrije kasstroom, 106% van de winst, omdat het ook de verkoop van activa (838) en de ontvangen leasebetalingen (598) meetelt. Bij alleen vervangingsinvesteringen is het ≈ 109% |
| 7 | Dividend en inkoop gebruiken vrijwel alle kas | 9.984 ÷ 9.940 = 100,4% over vijf jaar; 87,4% in 2025 | Juist | In 2021 en 2022 was het 129% en 111%. Het bedrijf keerde ook 93% van de winst uit en hield 7% in. Overnames (1.806 in vijf jaar) kwamen daar nog bij |
| 8 | De beurswaarde en wat daarvan afhangt staan onvoldoende vast | AIMM laat de beurswaarde open: niet bewezen dat er één soort aandelen uitstaat | Juist voor AIMM, niet voor de bron | Het jaarverslag over 2025 zegt in het XBRL-tekstblok over het geplaatste kapitaal: "the common shares comprise 100% of the issued share capital. Ahold Delhaize had no cumulative preferred shares and no cumulative preferred financing shares outstanding". AIMM herkent die verklaring niet. Zie 12.5 |

### 12.3 Welke aanvullende kengetallen leveren hier iets nieuws op?

| Kengetal | Uitkomst bij Ahold | Nieuw inzicht? |
|---|---|---|
| Gemiddelde winst per aandeel van 2025, en bij gemiddelde marge | Koers / winst ≈ 15,5 en ≈ 14,5 in plaats van 16,5 | **Ja.** Het laatste winstjaar is geen uitschieter. De nettomarge (2,45%) is gelijk aan haar gemiddelde (2,47%) |
| Rendementsontleding | Koers +21,2% sinds eind 2021 = winst +0,8% × minder aandelen +14,3% × koers / winst +5,2% | **Ja.** Vanaf eind 2021 komt 70% van de koersstijging uit minder aandelen en 4% uit meer winst. Vanaf een ander beginjaar is de verdeling anders (8.3) |
| Kostenopbouw per 100 omzet | Kostprijs 72,6 → 73,5. Verkoopkosten 19,7 → 19,2. Algemene kosten 3,9 · 3,7 · 4,6 · 4,8 · 4,0 | **Ja.** Het margeherstel komt uit lagere algemene kosten, niet uit de inkoop |
| Waardeverminderingen en boekresultaten | 2023: 552, dat is 19% van het bedrijfsresultaat. 2024: 401 (14%). 2025: 127 (4%) | **Ja.** Zonder deze posten is de marge 4,37 · 4,37 · 3,83 · 3,56 · 3,97%. De waardeverminderingen (61 · 235 · 375 · 229 · 147) zijn gelijk aan wat het bedrijf zelf meldt |
| Rentedekking met leaserente | 6,4 · 6,2 · 4,0 · 3,7 · 4,3 | **Ja.** De rentelast steeg 57%, het resultaat 7% |
| Herinvesteringsgraad en duurzame groei | 7% van de winst ingehouden. Bij ≈ 15% rendement op eigen vermogen: ≈ 1% groei per jaar | **Ja.** Het verklaart de vlakke groepswinst en geeft een toets voor de groei die de koers vraagt |
| Vereiste groei (stap 13, eenvoudig) | Bij 8% rendementseis: 0,5% op de kas van 2025, 1,7% op de gemiddelde kas | **Ja.** De koers vraagt weinig groei. De uitkomst is bijna rendementseis min kasrendement |
| Impliciet rendement | Dividend ≈ 3,4% + inkoop ≈ 3,2% = ≈ 6,5%, plus de groei van de totale winst | **Ja**, als eenvoudige tegenhanger van de vereiste groei |
| Organische groei | Vergelijkbare omzet +14,4% over 2022–2025, tegen constante koersen +18,7%, gemeld +22,2%. De prijzen in het eurogebied stegen 19,5% | **Ja**, maar het staat alleen in tekst. De vergelijkbare omzet steeg minder dan de prijzen in het eurogebied. Of het volume groeide, is daarmee niet vastgesteld: het grootste deel van de omzet is Amerikaans |
| Groei van het dividend per aandeel | 0,95 → 1,24 EUR, +30,5%. Betaald dividend +25%, groepswinst +0,8% | **Beperkt.** De groei komt uit een hogere uitkering (38% → 47% van de winst) en minder aandelen |
| Nettoschuld tegenover resultaat en kas | Bedrijf: 14.699 nettoschuld, waarvan 65% van de bruto schuld leases. ≈ 2,0 keer het aangepaste resultaat vóór afschrijvingen, stabiel sinds 2022 | **Beperkt.** Bevestigt stabiliteit. Uit de hoofdstaten alleen als bovengrens te berekenen (≈ 2,1) |
| ROIC na belasting | ≈ 9,9 · 9,9 · 7,6 · 7,3 · 9,2% | **Nee.** Zelfde verloop als het rendement op aangewend kapitaal |
| Rendement op eigen vermogen | 17,2 · 17,5 · 12,4 · 11,7 · 15,3% | **Beperkt.** Het eigen vermogen bleef rond 14 miljard doordat vrijwel alle winst is uitgekeerd |
| Rendement op aanvullend kapitaal | +6% (2021→2025), −26% (2022→2025), −15% (2021→2024), +132% (2023→2025) | **Nee.** Onbruikbaar bij vijf jaren |
| Cash conversion cycle | −15,6 → −11,8 dagen | **Nee.** Bevestigt dat leveranciers de voorraad financieren |
| Koers / verwachte winst | 36,52 ÷ 2,66 = 13,7 | **Vermoedelijk misleidend.** De aangepaste winst per aandeel van het bedrijf was over 2025 al 2,67. Sluit de verwachting daarop aan, dan is de schijnbare groei van 6% een verschil in definitie. De koersbron vermeldt de grondslag niet |
| PEG | 1,6 op de verwachte groei van 2026 naar 2027 (9,0%), 2,3 op die van 2025 naar 2026, 4,1 op de groei sinds 2021, onbepaald vanaf 2022 | **Misleidend** |
| EV / EBITDA | ≈ 6,4, tegenover ≈ 13,2 op het bedrijfsresultaat | **Misleidend.** Het resultaat vóór afschrijvingen is 7,3 miljard, de kas na leases en rente 2,4 miljard |
| Operationele kasstroom / winst | 309% | **Misleidend** |
| Current en quick ratio | 0,71 en 0,42 | **Misleidend** voor een supermarkt |
| Accrual ratio | −9,4% | **Misleidend.** Vooral afschrijving op gehuurde winkels |
| Altman Z-score | ≈ 2,8, de grijze zone | **Misleidend.** De kredietbeoordelaars geven BBB+ en Baa1 met stabiele vooruitzichten |
| Piotroski F-score | 5 over 2024, 7 over 2025 | **Beperkt.** In 2024 gaf de extra schuld een punt voor liquiditeit en kostte zij een punt voor schuld |

De rijen met ≈ voor beurswaarde, ondernemingswaarde en rendementen rekenen met 873,0 miljoen aandelen uit de
koersbron. AIMM toont die bedragen nu niet.

### 12.4 Het beeld dat de combinatie geeft

Ahold Delhaize is in deze vijf jaar een bedrijf dat in omzet groeide door prijsstijging, wisselkoers en overnames
(1.806 miljoen EUR betaald), terwijl de winst in geld gelijk bleef en, gemeten met de prijsindex van het
eurogebied, in koopkracht daalde. Het keerde vrijwel alle winst en alle kas uit. De
aandeelhouder zag zijn winst per aandeel toch groeien, doordat het bedrijf elk jaar ruim 3% van de aandelen
inkocht. De koers vraagt daarbij weinig: bij een rendementseis van 8% volstaat een blijvende groei van de kas van
ongeveer 0,5% tot 1,7% per jaar.

Dat beeld ontstaat uit acht getallen die AIMM grotendeels al heeft. Het ontstaat niet uit koers / winst alleen, en
het zou vertroebelen door er scores, vaste grenzen of een tiental extra verhoudingen naast te zetten. De
ontwerpregel uit de vraagstelling houdt dus stand, met één aanscherping: kies kengetallen die elkaar verklaren, en
laat weg wat alleen herhaalt.

### 12.5 Bevinding uit de casus: de beurswaarde

De app toonde op 25 december 2026 geen beurswaarde, geen kasrendement en geen uitkeringsrendement voor Ahold
Delhaize. De reden luidt: "Het tekstblok over het aandelenkapitaal in het jaarverslag over 2025 zegt niet
uitdrukkelijk dat er op het verslageinde één soort aandelen is."

Het tekstblok `ifrs-full:DisclosureOfIssuedCapitalExplanatory` in de levering van het jaarverslag over 2025 bevat de
zin die hierboven bij bevinding 8 staat. De gewone aandelen vormen volgens die zin het hele geplaatste kapitaal,
en er staan geen preferente aandelen uit. Dit lijkt een herkenningsfout en geen gebrek van de bron. Volgens de
werkwijze van AIMM hoort dit in een bugfixloop. Het is in dit onderzoek niet hersteld. Twee kanttekeningen horen
erbij. De verklaring geldt voor het boekjaareinde van 28 december 2025, de koers is van 24 december 2026. En
volgens hetzelfde jaarverslag bestaat de optie van de Stichting Continuïteit Ahold Delhaize op cumulatief
preferente aandelen nog; er stonden er geen uit. Of de regel van AIMM dit moet aanvaarden, beslist de bouwer. Op 22 december 2026 toonde
het cijferpakket nog wel een beurswaarde van ongeveer 31 miljard EUR.

Het gevolg reikt verder dan Ahold: het kasrendement, het uitkeringsrendement, de vereiste groei en elke maat met
ondernemingswaarde hangen aan dit ene bewijs.

### 12.6 Wat de casus leert over de methode

- **Begin- en eindjaar bepalen elke groeivoet.** Toon groei altijd met het verloop per jaar, en waar het kan vanaf
  elk beginjaar.
- **Een gemiddelde per aandeel is geen gemiddelde van het bedrijf.** Reken met totalen en deel door het aantal
  aandelen van het laatste boekjaar.
- **De eigen maatstaf van het bedrijf verklaart veel, maar staat niet in XBRL.** De waardeverminderingen en
  boekresultaten uit het kasstroomoverzicht benaderen haar voor een deel, zonder tekst.
- **Een conclusie op 7% verschil is geen conclusie.** "Minder kas dan winst" keert om met één andere, verdedigbare
  definitie. Toon de band waarin de conclusie omslaat.
- **Leases bepalen bij een winkelbedrijf elke kas- en schuldmaat.** Zonder leases lijkt Ahold bijna schuldenvrij
  (1,1 jaar kas), met leases draagt het 6,2 jaar kas aan schuld.

## 13. Voorstel voor de bedrijfspagina

### 13.1 Drie niveaus in de bestaande indeling

De drie gevraagde niveaus bestaan in AIMM al in aanleg. Er is geen nieuwe navigatie nodig.

| Niveau | Plaats in AIMM | Inhoud |
|---|---|---|
| 1 · Overzicht | Tabblad **Overzicht** (gepland vanaf stap 12) | Hooguit tien tegels in twee kolommen: kwaliteit en prijs |
| 2 · Verdieping | Kaarten op **Verdienkracht** en **Prijs** | Per vraag één kaart met het verloop, de vergelijking en de verklaring |
| 3 · Onderbouwing | **Bekijk bedragen** en **Herkomst** bij elke kaart, en het cijferpakket | Formule, bronbedragen, verslagperiode, publicatiedatum, aannames en wat open is |

### 13.2 Niveau 1: het overzicht

```
┌───────────────────────────────────────────────────────────────────────────────────────────┐
│ Koninklijke Ahold Delhaize NV · Euronext Amsterdam · EUR                                    │
│ [Overzicht]  Verdienkracht  Prijs  Beslissing          Jaarverslag 2025 · koers 24 dec 2026 │
├─────────────────────────────────────────────┬─────────────────────────────────────────────┤
│ IS DIT EEN GOED BEDRIJF?                    │ WAT BETAAL IK?                              │
│                                             │                                             │
│ Wat blijft over van 100 omzet?              │ Hoeveel keer de jaarwinst?                  │
│  3,8   2025   ▇▇▂▁▅   band 3,1–4,4          │  14,6   winst 2025, 11 maanden oud          │
│  gerapporteerd                              │  eigen historie 10,6 ─────●──── 16,6        │
│                                             │                                             │
│ Wat verdient het per 100 kapitaal?          │ En op de gemiddelde winst van 5 jaar?       │
│  10,6  2025   ▆▇▂▁▅   band 8,4–11,6         │  ≈ 15,5 per aandeel van 2025                │
│  gerapporteerd                              │  ≈ 14,5 bij de gemiddelde marge             │
│                                             │                                             │
│ Groeit de winst mee met de omzet?           │ Hoeveel kas op de prijs?                    │
│  omzet +22% · winst per aandeel +15%        │  open: aandelenstand niet bewezen           │
│  2021–2025 · waarvan ≈ 94% door minder      │  kas 2025: 2.378 mln EUR                    │
│  aandelen                                   │                                             │
│                                             │ Hoeveel keert het bedrijf uit?              │
│ Wordt de winst kas?                         │  87% van de kas in 2025 · 100% over 5 jaar  │
│  93 per 100 winst · 2021–2025               │                                             │
│  laatste 3 jaar: 114                        │ Welke groei vraagt de koers?                │
│                                             │  nog niet berekend (stap 13)                │
│ Kan het een klap aan?                       │                                             │
│  resultaat dekt de rente 4,3 keer           │                                             │
│  krapste jaar 2024: 3,7                     │                                             │
├─────────────────────────────────────────────┴─────────────────────────────────────────────┤
│ Open: beurswaarde · schuld binnen een jaar. Wat betekent dat voor de conclusies? →          │
└───────────────────────────────────────────────────────────────────────────────────────────┘
```

Regels voor het overzicht:

- **Elke tegel is een vraag met één getal, de periode, de eenheid en de status in woorden.** De minigrafiek en de band
  van de eigen historie geven context. Er is geen kleur voor goed of slecht.
- **Een open tegel blijft staan**, met de reden en het bedrag dat wel vaststaat.
- **De onderste regel verzamelt wat open is** en verwijst naar de conclusies die ervan afhangen.
- **De selectie wisselt per bedrijfsmodel** (zie paragraaf 6). Een bank krijgt kostenratio, rendement op eigen vermogen en
  koers / boekwaarde in plaats van marge, kapitaalrendement en kasrendement.

### 13.3 Niveau 2: kaarten vanuit beleggersvragen

Elke kaart heeft dezelfde opbouw: de vraag, het antwoord in hooguit twee zinnen met de getallen, één beeld, en
daaronder wat de kaart niet bewijst.

**Hoeveel betaal ik voor de winst? Is deze prijs hoog voor dit bedrijf?**

```
┌───────────────────────────────────────────────────────────────────────────────┐
│ Ik betaal 14,6 keer de winst over 2025. Dat ligt iets boven het midden van    │
│ de eigen historie (13,8). Op de gemiddelde winst van vijf jaar is het ≈ 15,5. │
│                                                                               │
│ koers / winst    10     12     14     16     18     20     22                 │
│ dagen 2022–2026  ░░░░░░▒▒▒▒▒▒▓▓▓▓▓▓▓▒▒▒▒▒▒▒▒░░░░░░░░░░░░░░░                    │
│ boekjaareinden          ●      ●●●       ●                                    │
│ nu, winst 2025                    ◆ 14,6                                      │
│ nu, gemiddelde winst per aandeel 2025   ◆ ≈ 15,5                              │
│ nu, gemiddelde marge              ◆ ≈ 14,5                                    │
│                                                                               │
│ [Toon als winstrendement]   [Koers en winst in de tijd]                       │
│                                                                               │
│ Wat dit niet bewijst: de band rust op vijf boekjaren zonder recessie. Een     │
│ hoge waarde aan de rechterkant komt van dagen met een oude, lage winst.       │
└───────────────────────────────────────────────────────────────────────────────┘
```

**Koers en winst in de tijd** (tweede beeld op dezelfde kaart):

```
 index  │                                                  ╭─╮
  140   │                                                ╭─╯ ╰──╮
  120   │            ┏━━━━━━━━━━━┓            ╭──────────╯┏━━━━━╰━━   ─ koers
  100   │━━━━━━━━━━━━┛╮  ╭──╮    ┃        ╭───╯           ┃            ━ winst per aandeel,
   80   │             ╰──╯  ╰────┗━━━━━━━━━━━━━━━━━━━━━━━━┛              bekend op de dag zelf
        └──────────────────────────────────────────────────────────
         2022        2023        2024        2025        2026
 Schematisch. De winst per aandeel verspringt op elke publicatiedag: 2,17 · 2,54 · 1,94 · 1,89 · 2,50.
 Periode eind 2021–2026:  koers +21% = winst +1% × minder aandelen +14% × koers / winst +5%
                          daarnaast 5,59 EUR dividend per aandeel
```

**Hoeveel winst wordt daadwerkelijk kas?** De bestaande kaart blijft. Toevoeging: naast het totaal over de periode
staat het totaal van de laatste drie jaren, en één regel "bij alleen vervangingsinvesteringen" met `≈`.

**Groeit mijn aandeel in het bedrijf?**

```
┌───────────────────────────────────────────────────────────────────────────────┐
│ Het aantal aandelen daalde in 2021–2025 met ≈ 12,5%. De winst per aandeel     │
│ groeide 15,2%, de groepswinst 0,8%.                                           │
│                                                                               │
│ aantal aandelen (mln, ≈)   1.035  1.002   966   933   906                     │
│                            █████  ████▊  ████▌ ████▎ ████                     │
│ betaald voor inkoop (mln)    994    997   999  1.000 1.008                    │
│ aandelenbeloning (mln)        48     65    53     42    70                    │
│ ingehouden winst            18%    22%   −9%   −15%    8%                     │
│                                                                               │
│ Over vijf jaar hield het bedrijf 7% van de winst in. Bij een rendement op     │
│ eigen vermogen van ≈ 15% past daar een groei van ≈ 1% per jaar bij.           │
│                                                                               │
│ Wat dit niet bewijst: of de inkoop goed geprijsd was.                         │
└───────────────────────────────────────────────────────────────────────────────┘
```

**Wat verdient het bedrijf op nieuw geïnvesteerd kapitaal?** Alleen bij acht of meer vergelijkbare jaren. De kaart
toont het extra bedrijfsresultaat tegenover het extra kapitaal over voortschrijdende perioden van vijf jaar. Bij
minder jaren staat er: "Te weinig jaren. Tussen twee losse jaren verspringt dit getal van −26% naar +132%."

**Welke groei zit in de koers verwerkt?** (stap 13, eenvoudige vorm)

```
┌───────────────────────────────────────────────────────────────────────────────┐
│ Bij een rendementseis van 8% vraagt de koers dat de kas per aandeel blijvend  │
│ ≈ 0,5% tot 1,7% per jaar groeit. De groepswinst groeide in 2021–2025 0,2% per │
│ jaar, de winst per aandeel 3,6%.                                              │
│                                                                               │
│ Vereiste groei per jaar            rendementseis                              │
│                                    7%      8%      9%     10%                 │
│ op de kas over 2025              −0,4%    0,5%    1,4%    2,4%                │
│ op de gemiddelde kas 2021–2025    0,7%    1,7%    2,6%    3,5%                │
│                                                                               │
│ Zonder groei verklaart de winst over 2025 bij 8% ≈ 86% van de koers.          │
│                                                                               │
│ Aanname: de groei houdt blijvend aan en de uitkering volgt de kas.            │
│ ≈ beurswaarde op de aandelenstand van de koersbron (873 mln).                 │
└───────────────────────────────────────────────────────────────────────────────┘
```

**Waar kwam mijn rendement vandaan?** De waterval uit het tweede beeld, als eigen kaart op **Prijs**, met de
periodekeuze van de koersgrafiek.

### 13.4 Welke weergave bij welk soort kengetal

| Weergave | Geschikt voor | Niet voor |
|---|---|---|
| Tijdreeks | Marge, rendement, omloop, aantal aandelen, rentedekking | Getallen die door de noemer verspringen, zoals koers / winst rond nul |
| Historische bandbreedte | Koers / winst, kasrendement, marge | Reeksen korter dan drie jaar |
| Percentiel | Alleen als getal bij de band, met het aantal waarnemingen | Als zelfstandig oordeel |
| Staafdiagram | Bedragen per jaar: kas, uitkering, investeringen | Verhoudingen |
| Waterval | Bruggen: winst naar kas, koersverandering naar haar bronnen | Meer dan zes stappen |
| Spreidingsdiagram | Vergelijking van eigen aandelen: rendement tegenover koers / winst | Het overzicht |
| Vergelijkingstabel | Zelf gekozen aandelen naast elkaar, met gelijke definities | Automatische sectorgemiddelden |
| Scenario's | Stap 14 en verder | Historie |
| Gevoeligheidstabel | Vereiste groei, impliciet rendement | Meer dan twee invoerwaarden tegelijk |

### 13.5 Risico's van kleurcodes, vaste grenzen en totaalscores

**Kleur.** In acht experimenten veranderde rood de risicobereidheid, de rendementsverwachting en de
handelsbeslissing van deelnemers. Het effect ontbrak bij kleurenblinden en bij geel of blauw
([Bazley, Cronqvist en Mormann 2021](https://econpapers.repec.org/RePEc:inm:ormnsc:v:67:y:2021:i:9:p:5616-5641)).
De Britse toezichthouder noemt lijsten die met rood en groen knipperen als zorgpunt. Dat eerste onderzoek toonde
samenhang en geen oorzaak ([FCA 2022](https://www.fca.org.uk/publications/research-articles/gaming-trading-how-trading-apps-could-be-engaging-consumers-worse)).
Volgens een later experiment met ruim 9.000 deelnemers kunnen zulke ontwerpkeuzes handelsfrequentie en risico
verhogen ([FCA 2024](https://www.fca.org.uk/publications/research-notes/research-note-digital-engagement-practices-trading-apps-experiment); alleen de samenvatting gelezen).
De AFM vraagt aanbieders hun keuzeomgeving bewust in te richten
([AFM 2023](https://www.afm.nl/nl-nl/sector/actueel/2023/februari/bewustere-inrichting-online-beleggingsplatform)).
Die onderzoeken gaan over handelsapps en koersen, niet over kengetallen. De les is toch bruikbaar: kleur stuurt
gedrag voordat de belegger heeft gelezen.

**Een samengesteld oordeel wordt de beslissing.** Bij beleggingsfondsen stuurt de wijziging van de sterwaardering
zelf de geldstromen, niet de verandering in de onderliggende prestatie
([Del Guercio en Tkac 2008](https://econpapers.repec.org/RePEc:cup:jfinqa:v:43:y:2008:i:04:p:907-936_01)).
Beleggers leunen op eenvoudige signalen
([Ben-David e.a. 2022](https://econpapers.repec.org/RePEc:oup:rfinst:v:35:y:2022:i:4:p:1723-1774)). Een score in AIMM
zou hetzelfde doen: zij vervangt het lezen dat de app juist wil ondersteunen.

**Wat bestaande platforms doen, en wat daarbij misgaat.**

| Platform | Aanpak | Risico |
|---|---|---|
| [Simply Wall St](https://raw.githubusercontent.com/SimplyWallSt/Company-Analysis-Model/master/MODEL.markdown) | Dertig ja/nee-toetsen met vaste grenzen (rendement op eigen vermogen boven 20%, groei boven 20%), samengevat in een figuur die groener wordt | Elke toets weegt even zwaar. Een grens geldt voor elk bedrijfsmodel |
| [Yahoo](https://help.yahoo.com/kb/SLN29279.html) | Onder- of overgewaardeerd volgens koers / winst gedeeld door groei: onder 1 of boven 2 | Eén vuistregel wordt een oordeel over de waarde |
| [Seeking Alpha](https://help.seekingalpha.com/premium/quant-ratings-and-factor-grades-faq) | Eindoordeel van "Strong Buy" tot "Strong Sell" uit meer dan honderd maatstaven | De weging is niet openbaar |
| [GuruFocus](https://www.gurufocus.com/news/279047/quickly-gain-a-wealth-of-information-from-the-gurufocus-summary-page-using-apple-as-an-example) | Scores op tien, waarschuwingen met een ernst, gekleurde balken | Het eigen voorbeeld toont een ernstige waarschuwing die na controle meeviel |
| [Morningstar](https://www.morningstar.com.au/stocks/why-dont-good-returns-guarantee-5-star-rating) | Sterren uit de koers tegenover de waardering van een eigen analist | Rust op een niet-herleidbare schatting |

Geen van de gelezen pagina's beschrijft of een historische koers / winst op de toen bekende winst berust, en geen
ervan koppelt elk bedrag aan een bronpost met publicatiedatum. Daar ligt het onderscheid van AIMM.

**Vaste grenzen kloppen niet over bedrijfsmodellen heen.** Ahold heeft een current ratio van 0,71 en een Altman
Z-score in de grijze zone, naast een stabiel kredietoordeel. Samengestelde scores zijn bovendien getoetst op een
smallere groep dan waarop zij worden toegepast: de F-score op aandelen met een hoge boekwaarde tegenover de koers
([Piotroski 2000](https://api.openalex.org/works/doi:10.2307/2672906)), de Z-score op Amerikaanse industriële bedrijven
([Altman 2018](https://api.openalex.org/works?search=fifty-year%20retrospective%20on%20credit%20risk%20models%20Altman%20Z-score%20family&per-page=3)).

**Een label kan een aanbeveling zijn.** De Europese regels noemen als beleggingsaanbeveling ook "any opinion as to
the present or future value or price" van een financieel instrument, bestemd voor het publiek
([Verordening 596/2014, artikel 3](https://www.legislation.gov.uk/eur/2014/596/article/3/adopted)). De AFM schrijft
over sociale media dat bij een mening over de waarde of koers van een aandeel "al snel sprake" is van een
beleggingsaanbeveling ([AFM](https://www.afm.nl/nl-nl/sector/themas/digitalisering/finfluencing)). ESMA vraagt dat
feiten duidelijk zijn onderscheiden van interpretaties, schattingen en meningen
([ESMA 2024](https://www.esma.europa.eu/press-news/esma-news/requirements-when-posting-investments-recommendations-social-media)).
Of een automatisch label "goedkoop" bij een aandeel onder die definitie valt, is hier niet juridisch beoordeeld. De
afleiding van dit onderzoek is dat AIMM er verstandig aan doet zulke labels niet te tonen. De bestaande regel
past daarbij: gerapporteerd, berekend, geschat en verwacht blijven zichtbaar gescheiden.

**Onzekerheid tonen kost weinig vertrouwen.** In vijf experimenten daalde het vertrouwen in een getal en in de bron
maar licht wanneer de onzekerheid erbij stond
([Van der Bles e.a. 2020](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:32205438%20AND%20SRC:MED&format=json&resultType=core)).
Dat steunt de keuze om "open", "minstens" en ≈ te tonen. Twee kanttekeningen bij grafieken: ongeveer een derde
van de onderzochte volwassenen heeft zowel een lage grafiek- als een lage rekenvaardigheid
([Galesic en Garcia-Retamero 2011](https://econpapers.repec.org/RePEc:sae:medema:v:31:y:2011:i:3:p:444-457)), en er is
weinig experimenteel bewijs over welke weergave van onzekerheid het best wordt begrepen
([Spiegelhalter, Pearson en Short 2011](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:21903802%20AND%20SRC:MED&format=json&resultType=core)).
Elke grafiek krijgt daarom een zin die hetzelfde zegt, en Erwins proef beslist of een vorm werkt.

**Wat AIMM in de plaats doet**

| In plaats van | Toont AIMM |
|---|---|
| Groen en rood | De huisstijl zonder betekeniskleur. Status in woorden |
| Een vaste grens | De eigen band: laagste, middelste en hoogste waarde, met het aantal jaren |
| Een totaalscore | Tien vragen met elk één getal, en onderaan wat open is |
| "Goedkoop" of "duur" | Wat de koers vraagt, naast wat het bedrijf heeft laten zien |
| Een waarschuwing met een ernst | De reden in een zin, met het bedrag dat wel vaststaat |

## 14. Implementatieroadmap

Elke stap levert één zichtbaar resultaat met een proef op echte publicaties uit de gedeelde broncache. De volgorde
is een advies. Erwin kiest de volgende stap. De omvang is een schatting van dit onderzoek en geen planning.

| # | Stap | Zichtbaar resultaat | Proef met Ahold uit dit onderzoek | Hangt af van | Omvang |
|---|---|---|---|---|---|
| 0 | Herstel: herkenning van "één soort aandelen" | Beurswaarde, kasrendement en uitkeringsrendement zijn weer bepaald | Het tekstblok over het geplaatste kapitaal in het jaarverslag over 2025 (12.5) | Bugfixloop | Klein |
| 1 | Koers / winst op de gemiddelde winst, herzien | In de kaart van 07f: per aandeel van het laatste boekjaar, en bij de gemiddelde marge, met één zin over het verschil | 16,5 wordt ≈ 15,5 en ≈ 14,5, naast 14,6 | — | Klein |
| 2 | Rendementsontleding | Kaart "Waar kwam mijn rendement vandaan?" op **Prijs**, voor de gekozen periode | Vanaf eind 2021: koers +21,2% = winst +0,8% × aandelen +14,3% × koers / winst +5,2%; dividend 5,59 EUR. Vanaf eind 2022: +36,1% = −11,1% × +10,7% × +38,2% | — | Klein tot middel |
| 3 | Weerbaarheid (stap 10) | Kaart "Kan het een klap aan?" | Rentedekking 3,7 over 2024 en 4,3 over 2025, volgens de gereviewde spec | Spec staat klaar | Middel |
| 4 | Bandbreedte | Band op marge, kapitaalrendement en koers / winst. Bij kas tegenover winst ook de laatste drie jaren | Marge 3,1–4,4. Kas per 100 winst: 93 over vijf jaar, 114 over drie | — | Klein |
| 5 | Kaart "Groeit mijn aandeel in het bedrijf?" | Aantal aandelen, inkoop, aandelenbeloning, ingehouden winst en netto uitkering in één kaart | 7% van de winst ingehouden. Bij ≈ 15% rendement past ≈ 1% groei | Uitgifte als eigen post | Klein |
| 6 | Vereiste groei, eenvoudig (stap 13) | Gevoeligheidstabel, het deel van de koers zonder groei en het impliciete rendement | Bij 8%: 0,5% op de kas van 2025, 1,7% op de gemiddelde kas. Zonder groei ≈ 86% van de koers verklaard | Stap 0. Een rentebron en een keuze voor de rendementseis | Middel |
| 7 | Tegels op het tabblad **Overzicht** (gepland vanaf stap 12) | De tien tegels uit paragraaf 3 | Het schema in 13.2 | Stappen 1 tot en met 6 | Middel |
| 8 | Koers / winst met de toen bekende winst | Dagband achter de punten per boekjaareinde, en de grafiek van koers en winst | Midden 14,1 over 1.223 dagen; nu op 59% | — | Middel |
| 9 | Bijzondere posten | Waardeverminderingen en boekresultaten naast de marge. Kostenopbouw. Belastingdruk. Goodwill | 2023: 19% van het bedrijfsresultaat. 2025: 4% | — | Klein per regel |
| 10 | Nettoschuld en wat daarvan afhangt | Aflossingsjaren, ROIC na belasting, EV / EBIT. Alleen waar de bron leningen, leases en kas scheidt | 6,2 jaar met leases, 1,1 zonder | Een regel voor schuld uit de hoofdstaten. Eerst SEC-indieners | Groot |
| 11 | Marktpagina | CAPE, reële rente en risicopremie voor de Verenigde Staten | — | Nieuwe bronnen | Middel |
| 12 | Volledige waardering (stap 14 en 15) | Kasstroommodel met scenario's. Residual income voor banken en verzekeraars | — | Stap 6 | Groot |

Drie opmerkingen bij de volgorde.

- **Stappen 1, 2 en 4 vragen geen nieuwe bron.** Zij gebruiken alleen wat Opslag al heeft. Dat maakt ze goedkoop
  en veilig, en zij veranderen geen bestaande uitkomst behalve de noemer van 07f.
- **Stap 0 is geen nieuw kengetal, maar bepaalt twee van de vijf prijstegels.** Zonder beurswaarde blijven het
  kasrendement en de vereiste groei open bij elk bedrijf waar de herkenning mist.
- **Elke stap hoort een Europese en een Amerikaanse onderneming te tonen** (11.3). Voor stap 1 is een bedrijf dat
  aandelen uitgeeft de nuttigste tweede proef: daar werkt de vertekening de andere kant op.

Twee veranderingen van buiten horen in de planning. IFRS 18 geldt voor boekjaren vanaf 1 januari 2027 en verandert
de definitie van het bedrijfsresultaat. De eerste jaarverslagen daarmee verschijnen in 2028. De herziening van de
ESEF-regels voor de toelichting loopt nog ([ESMA](https://www.esma.europa.eu/issuer-disclosure/electronic-reporting)).
Stap 10 wordt eenvoudiger als schuld en aantallen aandelen als afzonderlijke feiten beschikbaar komen.

## 15. Bewust afgewezen kengetallen

| Kengetal | Waarom niet | Wat AIMM in de plaats toont | Bewijs |
|---|---|---|---|
| PEG | Het lineaire verband tussen koers / winst en groei heeft geen grondslag. De groei-invoer is vrij: bij Ahold 1,6, 4,1 of onbepaald. Groei door inkoop telt als groei | Vereiste groei naast de groei van de getoonde jaren | **T** [Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/lectures/peg.htm); [Easton 2004](https://api.openalex.org/works/doi:10.2308/accr.2004.79.1.73). **E** [Chan, Karceski en Lakonishok 2003](https://www.nber.org/papers/w8282) |
| PEGY | Als PEG, en het telt een rendement op bij een groeivoet | Impliciet rendement | Geen onderbouwing gevonden |
| EV / EBITDA | Laat afschrijvingen weg en daarmee de investeringen en, onder IFRS 16, de huur. Niet vergelijkbaar tussen IFRS en US GAAP. Bij Ahold 6,4 tegenover 13,2 op het bedrijfsresultaat | Kasrendement nu, EV / EBIT later | **E** vóór de maat: [Gray en Vogel 2012](https://api.openalex.org/works/doi:10.3905/jpm.2012.39.1.112); [Loughran en Wellman 2011](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/new-evidence-on-the-relation-between-the-enterprise-multiple-and-average-stock-returns/5CD22A12A06AFCDC5233E477757FB659). **T** ertegen: [IASB 2016](https://www.ifrs.org/content/dam/ifrs/project/leases/ifrs/published-documents/ifrs16-effects-analysis.pdf) |
| Tobin's Q, onderneming en markt | De vervangingswaarde staat in geen verslag. Boekwaarde als benadering mist immateriële activa | Goodwill in het kapitaal; koers / boekwaarde bij banken | **E** [Bartlett en Partnoy 2020](https://corpgov.law.harvard.edu/2018/03/02/the-misuse-of-tobins-q/); [Peters en Taylor 2017](https://ideas.repec.org/a/eee/jfinec/v123y2017i2p251-272.html) |
| CROIC | Stapelt de schommeling van de kas op de onzekerheid van het kapitaal | Kapitaalrendement en kas tegenover winst, elk apart | Geen bron gevonden |
| Economic Value Added | Vraagt kapitaalkosten als aanname en veel correcties. Verklaart rendement en waarde niet beter dan de nettowinst | De rendementseis als lijn bij het rendement, in stap 13 | **E** [Biddle, Bowen en Wallace 1999](https://api.openalex.org/works/doi:10.1111/j.1745-6622.1999.tb00008.x) |
| Operationele kasstroom ÷ winst | Vóór investeringen en, onder IFRS 16, vóór leasebetalingen. Bij Ahold 309% | Kas na leases en rente per 100 groepswinst | **T** [IASB 2016](https://www.ifrs.org/content/dam/ifrs/project/leases/ifrs/published-documents/ifrs16-effects-analysis.pdf). **O** paragraaf 12 |
| Schuld ÷ eigen vermogen | Inkoop verkleint de noemer zonder dat de schuld verandert. Onbepaald bij negatief eigen vermogen | Rentedekking; later aflossingsjaren | **O** |
| Current en quick ratio | Het bedrijfsmodel bepaalt de uitkomst. Een supermarkt staat structureel onder 1 | Kas tegenover wat financiers binnen een jaar terugvragen | **P** [ACCA](https://www.accaglobal.com/gb/en/student/exam-support-resources/fundamentals-exams-study-resources/f9/technical-articles/wcm.html). **O** Ahold 0,71 en 0,42 |
| Altman Z-score | Ontworpen voor Amerikaanse industriële bedrijven. Straft negatief werkkapitaal en leases. Vaste grenzen | Rentedekking en kas tegenover wat vervalt | **E** [Altman 2018](https://api.openalex.org/works?search=fifty-year%20retrospective%20on%20credit%20risk%20models%20Altman%20Z-score%20family&per-page=3); [Altman e.a. 2017](https://api.openalex.org/works/doi:10.1111/jifm.12053) |
| Beneish M-score | Een verdenking van manipulatie zonder bewijs per bedrijf. Herkent volgens de auteur ongeveer de helft van de gevallen | De kasbrug en kas tegenover winst | **E** [Beneish 1999](https://rpc.cfainstitute.org/research/financial-analysts-journal/1999/the-detection-of-earnings-manipulation) |
| Margegecorrigeerde koers / winst van Hussman | Eigen marktcommentaar, niet onafhankelijk getoetst. Veronderstelt een vaste normale marge | Voor één aandeel: winst bij de eigen gemiddelde marge | **P** [Hussman 2017](https://www.hussmanfunds.com/wmc/wmc170904.htm) |
| Koers / gemiddelde winst per aandeel, nominaal | Mengt winstniveau, aantal aandelen en inflatie | De gemiddelde winst per aandeel van het laatste boekjaar | **O** paragraaf 8 |

Niet uitgesloten, wel zonder eigen plaats: de negen signalen van de Piotroski F-score (zij staan al als verloop in
de kaarten; de optelsom tot één cijfer toont AIMM niet), de accrual ratio (de kasbrug toont hetzelfde in bedragen), het dividendmodel (het impliciete rendement met
de totale uitkering is beter) en de CAPE voor één aandeel (de vijfjarige regel per aandeel van het laatste boekjaar
beantwoordt dezelfde vraag).

**Over samengestelde scores in het algemeen.** De drie scores uit de opdracht zijn elk voor een smalle toepassing
gemaakt en worden breed gebruikt. Zij vatten samen wat AIMM juist uit elkaar wil houden, zij hebben vaste grenzen,
en zij maken een oordeel onherleidbaar tot één bronpost. De signalen erin zijn bruikbaar; de optelsom niet.

## 16. Onzekerheden van dit onderzoek

**Over de bronnen**

- **Van wetenschappelijke artikelen is bijna altijd alleen de samenvatting gelezen.** Uitgevers blokkeerden de
  volledige tekst en het gebruikte gereedschap opent in de regel geen pdf. Enkele pdf's van standaardzetters en
  toezichthouders zijn langs een tweede route gelezen. Steekproeven, tabellen en voorbehouden uit de
  artikelen zelf zijn dus niet gecontroleerd. Waar een samenvatting via een index of een secundaire bron is gelezen,
  staat dat in paragraaf 18.
- **Een aantal oorspronkelijke publicaties is niet geraadpleegd**, waaronder Basu (1977), Altman (1968), Tobin (1969),
  Gordon (1959) en de boeken van Greenblatt, Greenwald en Stewart. Wat hierover in dit rapport staat, komt uit
  latere of secundaire bronnen en is zo aangeduid.
- **Het bewijs is vooral Amerikaans.** Bijna alle rendementsstudies gebruiken Amerikaanse aandelen. Of zij voor
  Europese ondernemingen onder IFRS gelden, is niet onderzocht.
- **De platformvergelijking berust op openbare documentatie**, niet op de producten zelf. Van enkele platforms was
  geen definitie te lezen.

**Over de casus**

- **Eén bedrijf, vijf jaren, geen recessie.** Een band of een gemiddelde over 2021–2025 bevat een inflatiegolf en
  geen krimp. De aanbevelingen zijn niet getoetst op een Amerikaanse indiener, een bank, een cyclisch bedrijf of een
  verlieslatend bedrijf.
- **De reële winst rekent met de prijsindex van het eurogebied.** Ahold haalde in deze jaren 57,5% tot 63,5% van de
  omzet in de Verenigde Staten. De keuze van de index verschuift de uitkomst, en daarmee de uitspraken over reële
  winst en volume.
- **De historische koers / winst gebruikt de publicatiedatum van het jaarverslag**, niet die van het persbericht.
  Dat is voorzichtig, maar de markt kende de winst enkele weken eerder.
- **Beurswaarde en wat daarvan afhangt** rekenen met 873,0 miljoen aandelen uit de koersbron. AIMM toont die
  bedragen nu niet. De uitkomsten met ≈ zijn een indicatie.
- **De cijfers "volgens het bedrijf"** komen uit tekst en tabellen van het jaarverslag en het persbericht. Zij
  dienden hier als controle en tellen in AIMM niet mee zonder toestemming per stap.

**Over de oordelen**

- **De scores zijn een oordeel van één beoordelaar.** De volgorde is bestand tegen andere gewichten (2.3), maar een
  andere beoordelaar geeft andere cijfers.
- **De omvang per stap in de roadmap is een schatting** zonder inzicht in de code.
- **De vermoedelijke fout bij de beurswaarde is vastgesteld aan de bron, niet aan de code.** De zin staat in het
  tekstblok. Waarom AIMM haar niet herkent, is niet onderzocht. De verklaring geldt het boekjaareinde, en de optie
  op preferente aandelen bestaat nog (12.5).
- **De rendementsontleding en elke groeivoet hangen aan het beginjaar.** De verdeling 4% · 70% · 26% geldt vanaf
  eind 2021 en ziet er vanaf elk ander jaar anders uit (8.3).
- **"Per aandeel van het laatste boekjaar" is het gewogen gemiddelde aantal, niet de stand van de koersdatum.**
  Dat is een keuze voor herleidbaarheid (8.2).
- **De opmerking over beleggingsaanbevelingen is een eigen afleiding** uit de definitie in de verordening en geen
  juridisch advies.
- **De eenvoudige vereiste groei veronderstelt blijvende groei en een uitkering die de kas volgt.** Bij een bedrijf
  met hoge groei of een sterk wisselende kas is die vorm te grof. Dan is stap 14 nodig.

## 17. Antwoord op de slotvraag

> Als AIMM slechts een beperkt aantal nieuwe financiële kengetallen kan ontwikkelen, welke moeten dat dan zijn, in
> welke volgorde en waarom?

Zes, in deze volgorde. Vooraf één herstel.

**Vooraf: herstel de herkenning van "één soort aandelen".** Dit is geen nieuw kengetal. Zonder beurswaarde blijven
kasrendement, uitkeringsrendement en vereiste groei open, terwijl het jaarverslag een verklaring bevat die het
bewijs lijkt te leveren.

1. **Koers / winst op de gemiddelde winst per aandeel van het laatste boekjaar, met de winst bij gemiddelde marge
   ernaast.** Eerst,
   omdat het een bestaand getal herstelt dat nu iets anders meet dan het zegt. Bij Ahold verklaart het aantal
   aandelen ruim de helft van het verschil tussen 14,6 en 16,5. Het vraagt geen nieuwe bron en weinig werk.
2. **De rendementsontleding.** Zij beantwoordt het scherpst of de groei bij de aandeelhouder aankomt, en scheidt wat
   het bedrijf verdiende van wat de markt ervoor betaalde. Alle bouwstenen bestaan. Bij Ahold vanaf eind 2021: 4%
   van de koersstijging uit winst, 70% uit minder aandelen, 26% uit waardering. Vanaf eind 2022 is de verdeling
   anders; de kaart toont daarom de periode die de belegger kiest.
3. **Rentedekking met leaserente, en kas tegenover wat binnen een jaar vervalt.** Weerbaarheid is een van de twee
   beleggersvragen zonder kaart, en de enige met een gereviewde spec. De rentelast van Ahold steeg tussen 2021 en 2025 met 57%,
   het resultaat met 7%.
4. **De bandbreedte op elke bestaande tegel.** Zij beantwoordt "hoe duurzaam?" en "is dit veel voor dit bedrijf?"
   zonder norm of kleur, met gegevens die er al zijn.
5. **Ingehouden winst, netto uitkering en aandelenbeloning tegenover inkoop.** Samen verklaren zij waarom de winst
   wel of niet groeit. Bij Ahold: 7% ingehouden, dus een vlakke winst is geen verrassing. Zij leveren ook de toets
   voor het volgende kengetal.
6. **De vereiste groei in eenvoudige vorm, als gevoeligheidstabel.** Zij komt als laatste van de zes omdat zij de
   beurswaarde, een rentebron en de vorige vijf als vergelijking nodig heeft. Zij is wel het kengetal dat de
   waardering omdraait tot een vraag die de belegger kan toetsen: is 0,5% tot 1,7% groei per jaar aannemelijk voor
   dit bedrijf?

**Waarom deze en niet de geavanceerdere.** Elk van de zes rust op gerapporteerde bedragen en een koers. Waar een
afleiding nodig is, zoals het aantal aandelen, of een aanname, zoals de rendementseis, staat die zichtbaar bij het
getal. Geen ervan vraagt een schatting van de schuld, een belastingtarief of kapitaalkosten als verborgen
aanname. ROIC, EV / EBIT en een volledig
kasstroommodel vragen dat wel, en voegden bij Ahold weinig toe aan wat het rendement op aangewend kapitaal, het
kasrendement en de eenvoudige vereiste groei al lieten zien. Een eenvoudig, controleerbaar kengetal dat een vraag
beantwoordt, eindigt hier dus boven een geavanceerd model.

**Wat AIMM daarmee laat zien dat andere platforms niet documenteren:** bij elk getal de bron, de periode en de
publicatiedatum; een historie zonder kennis achteraf; en een prijs die is uitgedrukt in wat zij van het bedrijf
vraagt, niet in een oordeel.

## 18. Bronnen

Alle bronnen hieronder zijn op 25 december 2026 opgehaald en gelezen. Achter elke bron staat wat is gelezen:
**(v)** de volledige pagina of tekst, **(s)** alleen de samenvatting bij de uitgever of het werkpaper, **(i)** de
samenvatting via een index of spiegel, **(2)** een secundaire weergave. Wat niet te openen was, staat in 18.11 en
is nergens in dit rapport als bron gebruikt.

### 18.1 Waardering op aandeel- en marktniveau

- Campbell, J. en Shiller, R. (1988). *Stock Prices, Earnings and Expected Dividends*. NBER Working Paper 2511. <https://www.nber.org/papers/w2511> (s)
- Campbell, J. en Shiller, R. (2001). *Valuation Ratios and the Long-Run Stock Market Outlook: An Update*. NBER Working Paper 8221. <https://www.nber.org/papers/w8221> (s)
- Shiller, R. *Online Data*. Yale University. <http://www.econ.yale.edu/~shiller/data.htm> (v)
- Bunn, O. en Shiller, R. (2014). *Changing Times, Changing Values*. NBER Working Paper 20370. <https://www.nber.org/papers/w20370> (s)
- Siegel, J. (2016). *The Shiller CAPE Ratio: A New Look*. Financial Analysts Journal 72(3). <https://rpc.cfainstitute.org/research/financial-analysts-journal/2016/the-shiller-cape-ratio-a-new-look> (s)
- Shiller, R., Black, L. en Jivraj, F. (30 november 2020). *Making Sense of Sky-High Stock Prices*. Project Syndicate, herpublicatie. <https://www.fa-mag.com/news/making-sense-of-sky-high-stock-prices-59173.html> (v)
- Shiller, R., Black, L. en Jivraj, F. (19 oktober 2020). *CAPE and the COVID-19 Pandemic Effect*. <https://spiral.imperial.ac.uk/handle/10044/1/86992> (s)
- Hussman, J. (18 mei 2015). *The "New Era" is an Old Story*. Weekly Market Comment. <https://www.hussmanfunds.com/wmc/wmc150518.htm> (v)
- Hussman, J. (4 september 2017). *Valuations, Sufficient Statistics, and Breathtaking Risks*. <https://www.hussmanfunds.com/wmc/wmc170904.htm> (v)
- Gray, W. en Vogel, J. (2012). *Analyzing Valuation Measures*. Journal of Portfolio Management 39(1). <https://api.openalex.org/works/doi:10.3905/jpm.2012.39.1.112> (i)
- Loughran, T. en Wellman, J. (2011). *New Evidence on the Relation between the Enterprise Multiple and Average Stock Returns*. JFQA 46(6). <https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/new-evidence-on-the-relation-between-the-enterprise-multiple-and-average-stock-returns/5CD22A12A06AFCDC5233E477757FB659> (s)
- Fama, E. en French, K. (1992). *The Cross-Section of Expected Stock Returns*. Journal of Finance 47(2). <https://ideas.repec.org/a/bla/jfinan/v47y1992i2p427-65.html> (s)
- Lakonishok, J., Shleifer, A. en Vishny, R. (1993; Journal of Finance 1994). *Contrarian Investment, Extrapolation, and Risk*. NBER Working Paper 4360. <https://www.nber.org/papers/w4360> (s)
- Easton, P. (2004). *PE Ratios, PEG Ratios, and Estimating the Implied Expected Rate of Return on Equity Capital*. The Accounting Review 79(1). <https://api.openalex.org/works/doi:10.2308/accr.2004.79.1.73> (i)
- Damodaran, A. *PEG Ratios*. Collegeaantekeningen, ongedateerd. <https://pages.stern.nyu.edu/~adamodar/New_Home_Page/lectures/peg.htm> (v)
- Boudoukh, J., Michaely, R., Richardson, M. en Roberts, M. (2004; Journal of Finance 2007). *On the Importance of Measuring Payout Yield*. NBER Working Paper 10651. <https://www.nber.org/papers/w10651> (s)
- Koninklijke Zweedse Academie van Wetenschappen (13 oktober 1981). Persbericht bij de prijs voor James Tobin. <https://www.nobelprize.org/prizes/economic-sciences/1981/press-release/> (v)
- Bartlett, R. en Partnoy, F. (2020; auteurssamenvatting 2 maart 2018). *The Misuse of Tobin's q*. Vanderbilt Law Review 73. <https://corpgov.law.harvard.edu/2018/03/02/the-misuse-of-tobins-q/> (v)
- Peters, R. en Taylor, L. (2017). *Intangible capital and the investment-q relation*. Journal of Financial Economics 123(2). <https://ideas.repec.org/a/eee/jfinec/v123y2017i2p251-272.html> (s)
- Buffett, W. en Loomis, C. (10 december 2001). *Warren Buffett on the stock market*. Fortune. <https://fortune.com/2001/12/10/warren-buffett-stock-market/> (v)
- Vohra, N. (29 januari 2021). *The Buffett Indicator Revisited*. CFA Institute Enterprising Investor. <https://rpc.cfainstitute.org/blogs/enterprising-investor/2021/the-buffett-indicator-revisited-market-cap-to-gdp-and-valuations> (v)
- Damodaran, A. (2024). *Equity Risk Premiums (ERP): Determinants, Estimation, and Implications*. <https://api.crossref.org/works/10.2139/ssrn.4751941> (i)
- Damodaran, A. Startpagina met de impliciete risicopremie per maand. <https://pages.stern.nyu.edu/~adamodar/New_Home_Page/home.htm> (v)
- Asness, C. (2003). *Fight the Fed Model*. Journal of Portfolio Management 30(1). <https://www.aqr.com/Insights/Research/Journal-Article/Fight-the-Fed-Model> (s)
- Welch, I. en Goyal, A. (2008). *A Comprehensive Look at The Empirical Performance of Equity Premium Prediction*. Review of Financial Studies 21(4). <https://ideas.repec.org/a/oup/rfinst/v21y2008i4p1455-1508.html> (s)
- CFA Institute (2026). *Market-Based Valuation: Price and Enterprise Value Multiples*. Refresher reading. <https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/market-based-valuation-price-enterprise-value-multiples> (v)

### 18.2 Verdienkracht, kwaliteit, kas en scores

- Novy-Marx, R. (2013). *The other side of value: The gross profitability premium*. Journal of Financial Economics 108(1). <https://ideas.repec.org/a/eee/jfinec/v108y2013i1p1-28.html> (s)
- Fama, E. en French, K. (2015). *A five-factor asset pricing model*. Journal of Financial Economics 116(1). <https://ideas.repec.org/a/eee/jfinec/v116y2015i1p1-22.html> (s)
- Fama, E. en French, K. (2000). *Forecasting Profitability and Earnings*. Journal of Business 73(2). <https://ideas.repec.org/a/ucp/jnlbus/v73y2000i2p161-75.html> (s)
- Asness, C., Frazzini, A. en Pedersen, L. (2019). *Quality minus junk*. Review of Accounting Studies 24(1). <https://ideas.repec.org/a/spr/reaccs/v24y2019i1d10.1007_s11142-018-9470-2.html> (s)
- Damodaran, A. Variabelendefinities bij de datasets. <https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/variable.htm> (v)
- Damodaran, A. (12 februari 2025). *Data Update 7 for 2025*. <https://aswathdamodaran.blogspot.com/2025/02/data-update-7-for-2025-end-game-in.html> (v)
- Damodaran, A. (31 maart 2010). *Goodwill: Plug Variable or Real Asset?* <https://aswathdamodaran.blogspot.com/2010/03/goodwill-plug-variable-or-real-asset.html> (v)
- Mauboussin, M. en Callahan, D. (6 juni 2023). *ROIC and the Investment Process*. Morgan Stanley, samenvattingspagina. <https://prod-mssip.morganstanley.com/im/en-ch/intermediary-investor/insights/consilient-observer/roic-and-the-investment-process.html> (s)
- Mauboussin, M. en Callahan, D. (28 januari 2022). *Underestimating the Red Queen*. Samenvattingspagina. <https://prod-mssip.morganstanley.com/im/en-ch/intermediary-investor/insights/consilient-observer/underestimating-the-red-queen.html> (s)
- Stern Value Management. *Economic Value Added*. <https://sternvaluemanagement.com/economic-value-added-eva/> (v)
- Biddle, G., Bowen, R. en Wallace, J. (1999). *Evidence on EVA*. Journal of Applied Corporate Finance 12(2). <https://api.openalex.org/works/doi:10.1111/j.1745-6622.1999.tb00008.x> (i)
- Sloan, R. (1996). *Do Stock Prices Fully Reflect Information in Accruals and Cash Flows about Future Earnings?* The Accounting Review 71(3). <https://www.econbiz.de/Record/do-stock-prices-fully-reflect-information-in-accruals-and-cash-flows-about-future-earnings-sloan-richard/10012789468> (i)
- Richardson, S., Sloan, R., Soliman, M. en Tuna, I. (2005). *Accrual reliability, earnings persistence and stock prices*. Journal of Accounting and Economics 39(3). <https://academicnewsletter.sufe.edu.cn/info/412636> (i)
- Green, J., Hand, J. en Soliman, M. (2011). *Going, Going, Gone? The Apparent Demise of the Accruals Anomaly*. Management Science 57(5). <https://ideas.repec.org/a/inm/ormnsc/v57y2011i5p797-816.html> (s)
- Piotroski, J. (2000). *Value Investing: The Use of Historical Financial Statement Information to Separate Winners from Losers*. Journal of Accounting Research 38. <https://api.openalex.org/works/doi:10.2307/2672906> (i)
- Altman, E. (2018). *A fifty-year retrospective on credit risk models, the Altman Z-score family of models and their applications to financial markets and managerial strategies*. Journal of Credit Risk 14(4). <https://api.openalex.org/works?search=fifty-year%20retrospective%20on%20credit%20risk%20models%20Altman%20Z-score%20family&per-page=3> (i)
- Altman, E. e.a. (2017). *Financial Distress Prediction in an International Context*. Journal of International Financial Management & Accounting 28(2). <https://api.openalex.org/works/doi:10.1111/jifm.12053> (i)
- Wikipedia (versie 5 december 2026). *Altman Z-score*. <https://en.wikipedia.org/wiki/Altman_Z-score> (2)
- Beneish, M. (1999). *The Detection of Earnings Manipulation*. Financial Analysts Journal 55(5). <https://rpc.cfainstitute.org/research/financial-analysts-journal/1999/the-detection-of-earnings-manipulation> (s)
- McLean, R. en Pontiff, J. (2016). *Does Academic Research Destroy Stock Return Predictability?* Journal of Finance 71(1). <https://api.openalex.org/works/doi:10.1111/jofi.12365> (i)
- Hou, K., Xue, C. en Zhang, L. (2020). *Replicating Anomalies*. Review of Financial Studies 33(5). <https://ideas.repec.org/a/oup/rfinst/v33y2020i5p2019-2133..html> (s)
- Jensen, T., Kelly, B. en Pedersen, L. (2021). *Is There a Replication Crisis in Finance?* NBER Working Paper 28432. <https://www.nber.org/papers/w28432> (s)
- Buffett, W. (27 februari 1987). Brief aan de aandeelhouders van Berkshire Hathaway over 1986, bijlage over owner earnings. <https://www.berkshirehathaway.com/letters/1986.html> (v)
- Peddireddy, V. (2021). *Estimating Maintenance CapEx*. Columbia University. <https://api.openalex.org/works?search=%22Estimating%20Maintenance%20CapEx%22&per-page=3> (i)
- ValueWalk (16 november 2016). Weergave van de methode van Greenwald voor onderhoudsinvesteringen. <https://www.valuewalk.com/calculate-maintenance-capital-expenditure/> (2)
- Corporate Finance Institute (16 februari 2020). *Growth Capex*. <https://corporatefinanceinstitute.com/resources/valuation/growth-capex/> (2)
- Wikipedia (versie 17 november 2026). *Magic formula investing*. <https://en.wikipedia.org/wiki/Magic_formula_investing> (2)
- Schwartz, M. en Hanauer, M. (2025). *Formula Investing*. Journal of Portfolio Management 51(6). <https://api.openalex.org/works/doi:10.3905/jpm.2025.1.691> (i)

### 18.3 Groei, uitkering en aandelen

- Chan, L., Karceski, J. en Lakonishok, J. (2001; Journal of Finance 2003). *The Level and Persistence of Growth Rates*. NBER Working Paper 8282. <https://www.nber.org/papers/w8282> (s)
- Higgins, R. (1977). *How Much Growth Can a Firm Afford?* Financial Management 6(3). <https://api.openalex.org/works/doi:10.2307/3665251> (i)
- Damodaran, A. (30 november 2016). *Myth 5.3: Growth is good, more growth is better*. <https://aswathdamodaran.blogspot.com/2016/11/myth-53-growth-is-good-more-growth-is.html> (v)
- Damodaran, A. (29 mei 2012). *How much is growth worth?* <https://aswathdamodaran.blogspot.com/2012/05/how-much-is-growth-worth.html> (v)
- Buffett, W. (1 maart 2000). Brief aan de aandeelhouders van Berkshire Hathaway over 1999. <https://www.berkshirehathaway.com/letters/1999htm.html> (v)
- Damodaran, A. (22 september 2014). *Stock Buybacks: They are big, they are back and they scare some people*. <https://aswathdamodaran.blogspot.com/2014/09/stock-buybacks-they-are-big-they-are.html> (v)
- Almeida, H., Fos, V. en Kronlund, M. (2016). *The real effects of share repurchases*. Journal of Financial Economics 119(1). <https://ideas.repec.org/a/eee/jfinec/v119y2016i1p168-185.html> (s)
- Morningstar India (23 juni 2016). Weergave van een McKinsey-artikel over inkoop en winst per aandeel. <https://www.morningstar.in/library/article.aspx?p=37272> (2)
- Damodaran, A. (13 februari 2014). *Stock-based Employee Compensation: Value and Pricing Effects*. <https://aswathdamodaran.blogspot.com/2014/02/stock-based-employee-compensation-value.html> (v)
- Jackson, M. (1 april 2016). Digest van Bogle en Nolan, *Occam's Razor Redux*. CFA Institute. <https://rpc.cfainstitute.org/research/cfa-digest/2016/04/occams-razor-redux-establishing-reasonable-expectations-for-financial-market-returns-digest-s> (2)
- Straehl, P. en Ibbotson, R. (2017). *The Long-Run Drivers of Stock Returns: Total Payouts and the Real Economy*. Financial Analysts Journal 73(3). <https://rpc.cfainstitute.org/research/financial-analysts-journal/2017/the-long-run-drivers-of-stock-returns-total-payouts-and-the-real-economy> (s)
- Wikipedia (versie 23 oktober 2026). *Grinold and Kroner Model*. <https://en.wikipedia.org/wiki/Grinold_and_Kroner_Model> (2)

### 18.4 Waardering op basis van verwachtingen

- Mauboussin, M. en Rappaport, A. (19 januari 2022). *Expectations Investing: A Q&A*. The Motley Fool. <https://www.fool.com/investing/2022/01/19/expectations-investing-qanda-mauboussin-rappaport/> (v)
- Mauboussin, M. (9 maart 2014). Interview over koers / winst. The Motley Fool. <https://www.fool.com/investing/general/2014/03/09/exposing-the-flaws-of-the-most-commonly-used-inves.aspx> (v)
- Damodaran, A. (3 december 2025). *Trillion Dollar Market Caps*. <https://aswathdamodaran.blogspot.com/2025/12/trillion-dollar-market-caps-fairy-tale.html> (v)
- Damodaran, A. *Terminal Value*. Pagina bij The Little Book of Valuation. <https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/terminalvalue.htm> (v)
- Damodaran, A. (23 januari 2026). *Data Update 2 for 2026*. <https://aswathdamodaran.blogspot.com/2026/01/data-update-2-for-2026-equities-get.html> (v)
- Damodaran, A. (23 mei 2016). *DCF Myth 3.2*. <https://aswathdamodaran.blogspot.com/2016/05/dcf-myth-32-if-you-don-look-its-not.html> (v)
- CFA Institute (2026). *Discounted Dividend Valuation*. Refresher reading. <https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/discounted-dividend-valuation> (v)
- CFA Institute (2026). *Residual Income Valuation*. Refresher reading. <https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/residual-income-valuation> (v)
- CFA Institute (2026). *Equity Valuation: Applications and Processes*. Refresher reading. <https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/equity-valuation-applications-and-processes> (v)
- Ohlson, J. (1995). *Earnings, Book Values, and Dividends in Equity Valuation*. Contemporary Accounting Research 11(2). <https://api.crossref.org/works/10.1111/j.1911-3846.1995.tb00461.x> (i)
- Frankel, R. en Lee, C. (1998). *Accounting valuation, market expectation, and cross-sectional stock returns*. Journal of Accounting and Economics 25(3). <https://academicnewsletter.sufe.edu.cn/info/412731> (i)
- Claus, J. en Thomas, J. (2001). *Equity Premia as Low as Three Percent?* Journal of Finance 56(5). <https://ideas.repec.org/a/bla/jfinan/v56y2001i5p1629-1666.html> (s)
- Gebhardt, W., Lee, C. en Swaminathan, B. (2001). *Toward an Implied Cost of Capital*. Journal of Accounting Research 39(1). <https://ideas.repec.org/a/bla/joares/v39y2001i1p135-176.html> (s)
- Greenwald, B. (10 december 2020). Interview. MOI Global. <https://insights.latticework.com/bruce-greenwald-on-the-second-edition-of-value-investing/> (v)
- Greenwald, B. (12 augustus 2004). *Identifying Franchises*. The Motley Fool. <https://www.fool.com/investing/general/2004/08/12/identifying-franchises.aspx> (v)
- GuruFocus (25 november 2014). *Bruce Greenwald's Earnings Power Value*. <https://www.gurufocus.com/news/295099/bruce-greenwalds-earnings-power-value> (2)
- Bradshaw, M., Drake, M., Myers, J. en Myers, L. (2012). *A Re-Examination of Analysts' Superiority over Time-Series Forecasts of Annual Earnings*. Review of Accounting Studies 17(4). <https://scholarsarchive.byu.edu/facpub/8400/> (s)
- La Porta, R. (1996). *Expectations and the Cross-Section of Stock Returns*. Journal of Finance 51(5). <https://ideas.repec.org/a/bla/jfinan/v51y1996i5p1715-42.html> (s)
- Bordalo, P., Gennaioli, N., La Porta, R. en Shleifer, A. (2019). *Diagnostic Expectations and Stock Returns*. Journal of Finance 74(6). <https://ideas.repec.org/a/bla/jfinan/v74y2019i6p2839-2874.html> (s)

### 18.5 Verslaggevingsstandaarden en toezicht op verslaggeving

- IASB (januari 2016). *IFRS 16 Leases – Effects Analysis*. <https://www.ifrs.org/content/dam/ifrs/project/leases/ifrs/published-documents/ifrs16-effects-analysis.pdf> (v)
- IFRS Foundation (13 januari 2016). Persbericht over IFRS 16. <https://www.ifrs.org/news-and-events/news/2016/01/iasb-shines-light-on-leases-by-bringing-them-onto-the-balance-sheet/> (v)
- IFRS Foundation (editie 2026). *IAS 33 Earnings per Share*. <https://www.ifrs.org/content/dam/ifrs/publications/html-standards/english/2026/issued/ias33.html> (v)
- IFRS Foundation. *IFRS 18 Presentation and Disclosure in Financial Statements*. <https://www.ifrs.org/issued-standards/list-of-standards/ifrs-18-presentation-and-disclosure-in-financial-statements/> (v)
- IFRS Foundation (april 2024). *Project Summary IFRS 18*. <https://www.ifrs.org/content/dam/ifrs/project/primary-financial-statements/ifrs-standard/projectsummary-ifrs18-april2024.pdf> (v)
- IASB (april 2024). Persbericht over IFRS 18. <https://www.ifrs.org/news-and-events/news/2024/04/new-ifrs-accounting-standard-will-aid-investor-analysis-of-companies-financial-performance/> (v)
- IFRS Foundation (editie 2026). *IAS 7 Statement of Cash Flows*. <https://www.ifrs.org/content/dam/ifrs/publications/html-standards/english/2026/issued/ias7.html> (v)
- IFRS Foundation. *IAS 40 Investment Property* en *IFRS 17 Insurance Contracts*. <https://www.ifrs.org/issued-standards/list-of-standards/ias-40-investment-property/> · <https://www.ifrs.org/issued-standards/list-of-standards/ifrs-17-insurance-contracts/> (v)
- ESMA. *Electronic Reporting*. <https://www.esma.europa.eu/issuer-disclosure/electronic-reporting> (v)
- ESMA (oktober 2025). *ESEF Reporting Manual*. <https://www.esma.europa.eu/sites/default/files/library/esma32-60-254_esef_reporting_manual.pdf> (v)
- ESMA (5 oktober 2015). *Guidelines on Alternative Performance Measures*. <https://www.esma.europa.eu/sites/default/files/library/2015/10/2015-esma-1415en.pdf> (v)
- ESMA (30 oktober 2017). Vraag en antwoord 1881 over organische groei. <https://www.esma.europa.eu/publications-data/questions-answers/1881> (v)
- ESMA (4 april 2025). *Report on 2024 Corporate reporting enforcement and regulatory activities*. <https://www.esma.europa.eu/sites/default/files/2025-04/ESMA32-193237008-8791_Report_on_2024_Corporate_reporting_enforcement_and_regulatory_activities.pdf> (v)
- SEC. 17 CFR 232.405 en Regulation G, 17 CFR 244.100. <https://www.ecfr.gov/api/renderer/v1/content/enhanced/current/title-17?part=232&section=232.405> · <https://www.ecfr.gov/api/renderer/v1/content/enhanced/current/title-17?part=244> (v)

### 18.6 Databronnen en datakwaliteit

- SEC. XBRL-gegevens per begrip. <https://data.sec.gov/api/xbrl/companyconcept/CIK0000320193/dei/EntityCommonStockSharesOutstanding.json> (v)
- EODHD. *Fundamentals API*, *Our Data Sources*, *End-of-Day API*, *Splits and Dividends API*. <https://eodhd.com/financial-apis/stock-etfs-fundamental-data-feeds> · <https://eodhd.com/financial-apis/our-data-sources-and-data-partners> · <https://eodhd.com/financial-apis/api-for-historical-data-and-volumes> · <https://eodhd.com/financial-apis/api-splits-dividends> (v)
- Eurostat. HICP eurogebied, jaargemiddelde (`prc_hicp_ainr`). <https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/prc_hicp_ainr?format=JSON&lang=EN&geo=EA&unit=RCH_A_AVG&coicop18=TOTAL&sinceTimePeriod=2020> · voorwaarden <https://ec.europa.eu/eurostat/help/copyright-notice> (v)
- ECB. Rentecurve eurogebied en voorwaarden. <https://www.ecb.europa.eu/stats/financial_markets_and_interest_rates/euro_area_yield_curves/html/index.en.html> · <https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html> (v)
- Federal Reserve Bank of St. Louis. FRED, reeksen en voorwaarden. <https://fred.stlouisfed.org/legal/> (gelezen via een samenvattend hulpmiddel; citaten niet tegen de ruwe tekst gecontroleerd)
- Damodaran, A. *Current Data*. <https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datacurrent.html> (v)
- French, K. *Detail for Portfolios Formed on Book-to-Market*. Data Library. <https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/det_form_btm.html> (v)
- Lyle, M., Siano, F. en Yohn, T. (juli 2024). *Re-Standardized Financial Statement Data*. <https://som.yale.edu/sites/default/files/2024-07/Re-Standardized%20Financial%20Statement%20Data.pdf> (v)
- Du, K., Huddart, S. en Jiang, X. (2023). *Lost in standardization*. Journal of Accounting and Economics 76(1). <https://ideas.repec.org/a/eee/jaecon/v76y2023i1s0165410122000969.html> (s)
- XBRL US. *Approved Validation Rules*. <https://xbrl.us/data-quality/rules-guidance/> (v)

### 18.7 Bedrijfsmodellen

- Damodaran, A. Pagina's bij The Little Book of Valuation, ongedateerd: financiële bedrijven <https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/financialsvccompanies.htm> · <https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/bankvaluedriver.htm> · grondstoffen <https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/commoditycompanies.htm> · <https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/commodityvaluedrivers.htm> · immateriële activa <https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/intangiblevaluedriver.htm> · jonge groeibedrijven <https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/youngrowth.htm> · <https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/younggrowthvaluedrivers.htm> · vergelijkbare bedrijven <https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/comparables.htm> · <https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/controldifferences.htm> (v)
- Damodaran, A. (29 maart 2011). *Breach of Trust: Bank Valuation after the banking crisis*. <https://aswathdamodaran.blogspot.com/2011/03/breach-of-trust-bank-valuation-after.html> (v)
- Damodaran, A. (19 augustus 2016). *The Bonfire of Venture Capital*. <https://aswathdamodaran.blogspot.com/2016/08/the-bonfire-of-venture-capital-good-bad.html> (v)
- Damodaran, A. (1999). *Research and Development Expense* en *Dealing with Operating Leases in Valuation*. NYU Stern Working Papers. <https://ideas.repec.org/p/fth/nystfi/99-024.html> · <https://ideas.repec.org/p/fth/nystfi/99-023.html> (s)
- Lev, B. en Srivastava, A. (2022). *Explaining the Recent Failure of Value Investing*. Critical Finance Review 11(2). <https://ideas.repec.org/a/now/jnlcfr/104.00000115.html> (s)
- Eisfeldt, A., Kim, E. en Papanikolaou, D. (2020). *Intangible Value*. NBER Working Paper 28056. <https://www.nber.org/papers/w28056> (s)
- BIS, Financial Stability Institute (27 juni 2019). *Definition of capital in Basel III – Executive Summary*. <https://www.bis.org/publications/fsi-summary-definition-capital-basel-iii-executive-summary> (v)
- EBA (21 december 2026). Persbericht bij het Risk Dashboard over het derde kwartaal van 2026. <https://www.eba.europa.eu/publications-and-media/press-releases/eueea-banks-maintain-strong-profitability-lending-growth-continues-pace-and-capital-ratios-show-some> (v)
- Richtlijn 2009/138/EG (Solvency II), artikel 100 en 101. <https://www.legislation.gov.uk/eudr/2009/138/article/101> (v)
- EIOPA. *Solvency II*. <https://www.eiopa.europa.eu/browse/regulation-and-policy/solvency-ii_en> (v)
- Verisk (11 juli 2017). *How to Interpret Combined Ratios and Related Metrics*. <https://www.verisk.com/blog/insurance-fundamentals-interpret-combined-ratios-related-metrics/> (v)
- Nareit. *Funds From Operation (FFO)* en *Glossary*. <https://www.reit.com/glossary/funds-operation-ffo> · <https://www.reit.com/glossary> (v)
- EPRA. *BPR reporting guidelines*. <https://www.epra.com/finance/guidelines> (v)
- SPE. *Petroleum Reserves and Resources Definitions*. <https://www.spe.org/en/industry/reserves/> (v)
- CEER (3 februari 2025). *Report on Regulatory Frameworks for European Energy Networks 2024*, landingspagina. <https://www.ceer.eu/publication/report-on-regulatory-frameworks-for-european-energy-networks-2024/> (s)
- Oxera (22 november 2013). *What is the future of financeability tests?* <https://www.oxera.com/insights/agenda/articles/what-is-the-future-of-financeability-tests/> (v)
- ACCA. *Working capital management*. <https://www.accaglobal.com/gb/en/student/exam-support-resources/fundamentals-exams-study-resources/f9/technical-articles/wcm.html> (v)
- Feld, B. (3 februari 2015). *The Rule of 40% For a Healthy SaaS Company*. <https://feld.com/archives/2015/02/rule-40-healthy-saas-company/> (v)
- LSEG. *Industry Classification Benchmark*. <https://www.lseg.com/en/ftse-russell/industry-classification-benchmark-icb> (v)

### 18.8 Platforms

- Simply Wall St (laatste wijziging 12 november 2024). *Company Analysis Model*. <https://raw.githubusercontent.com/SimplyWallSt/Company-Analysis-Model/master/MODEL.markdown> · databronnen <https://simplywall.st/analysis-and-financial-data-sources> (v)
- Morningstar (18 november 2026). *Why don't good returns guarantee a 5-star rating?* <https://www.morningstar.com.au/stocks/why-dont-good-returns-guarantee-5-star-rating> (v)
- Morningstar (12 oktober 2026). Artikel met de definitie van "economic moat". <https://www.morningstar.com.au/stocks/do-ai-labs-like-anthropic-openai-have-economic-moats> (v)
- GuruFocus (27 juni 2012). *How to Apply the Shiller P/E to Individual Stocks*. <https://www.gurufocus.com/news/180780/how-to-apply-the-shiller-pe-to-individual-stocks> (v)
- GuruFocus (17 september 2014). Uitleg van de overzichtspagina. <https://www.gurufocus.com/news/279047/quickly-gain-a-wealth-of-information-from-the-gurufocus-summary-page-using-apple-as-an-example> (v)
- Koyfin (bijgewerkt 1 juli 2026). *Koyfin Data Dictionary*. <https://www.koyfin.com/help/koyfin-data-dictionary/> (v)
- Finviz. *Screener Help*. <https://finviz.com/help/screener.ashx> (v)
- Yahoo. *Understand a company's fair value*. <https://help.yahoo.com/kb/SLN29279.html> (v)
- Seeking Alpha. *Quant Ratings and Factor Grades FAQ*. <https://help.seekingalpha.com/premium/quant-ratings-and-factor-grades-faq> (v)

### 18.9 Gedrag, vormgeving en regels voor aanbevelingen

- Bazley, W., Cronqvist, H. en Mormann, M. (2021). *Visual Finance: The Pervasive Effects of Red on Investor Behavior*. Management Science 67(9). <https://econpapers.repec.org/RePEc:inm:ormnsc:v:67:y:2021:i:9:p:5616-5641> (s)
- Del Guercio, D. en Tkac, P. (2008). *Star Power*. JFQA 43(4). <https://econpapers.repec.org/RePEc:cup:jfinqa:v:43:y:2008:i:04:p:907-936_01> (s)
- Ben-David, I., Li, J., Rossi, A. en Song, Y. (2022). *What Do Mutual Fund Investors Really Care About?* Review of Financial Studies 35(4). <https://econpapers.repec.org/RePEc:oup:rfinst:v:35:y:2022:i:4:p:1723-1774> (s)
- Agnew, J. en Szykman, L. (2004). *Asset Allocation and Information Overload*. CRR Working Paper 2004-15. <https://crr.bc.edu/asset-allocation-and-information-overload-the-influence-of-information-display-asset-choice-and-investor-experience/> (s)
- Iyengar, S., Huberman, G. en Jiang, W. (2003). *How Much Choice is Too Much?* Pension Research Council Working Paper 2003-10. <https://pensionresearchcouncil.wharton.upenn.edu/?p=643> (s)
- FCA (21 november 2022). *Gaming trading: how trading apps could be engaging consumers for the worse*. <https://www.fca.org.uk/publications/research-articles/gaming-trading-how-trading-apps-could-be-engaging-consumers-worse> (v)
- FCA (20 juni 2024). *Research Note: Digital engagement practices: a trading apps experiment*, landingspagina. <https://www.fca.org.uk/publications/research-notes/research-note-digital-engagement-practices-trading-apps-experiment> (s)
- AFM (februari 2023). *Bewustere inrichting online beleggingsplatforms noodzakelijk*. <https://www.afm.nl/nl-nl/sector/actueel/2023/februari/bewustere-inrichting-online-beleggingsplatform> (v)
- AFM. *Finfluencing*. <https://www.afm.nl/nl-nl/sector/themas/digitalisering/finfluencing> (v)
- ESMA (6 februari 2024). *Requirements when posting investment recommendations on social media*. <https://www.esma.europa.eu/press-news/esma-news/requirements-when-posting-investments-recommendations-social-media> (v)
- Verordening (EU) 596/2014, artikel 3, en Gedelegeerde Verordening (EU) 2016/958, artikel 3 en 4. <https://www.legislation.gov.uk/eur/2014/596/article/3/adopted> · <https://www.legislation.gov.uk/eur/2016/958/adopted> (v)
- Galesic, M. en Garcia-Retamero, R. (2011). *Graph Literacy*. Medical Decision Making 31(3). <https://econpapers.repec.org/RePEc:sae:medema:v:31:y:2011:i:3:p:444-457> (s)
- Spiegelhalter, D., Pearson, M. en Short, I. (2011). *Visualizing uncertainty about the future*. Science. <https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:21903802%20AND%20SRC:MED&format=json&resultType=core> (i)
- Van der Bles, A., Van der Linden, S., Freeman, A. en Spiegelhalter, D. (2020). *The effects of communicating uncertainty on public trust in facts and numbers*. PNAS. <https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:32205438%20AND%20SRC:MED&format=json&resultType=core> (i)

### 18.10 Ahold Delhaize en AIMM

- Koninklijke Ahold Delhaize N.V. Jaarverslagen over 2021 tot en met 2025 in ESEF, gelezen uit de gedeelde broncache. De controlesommen zijn gelijk aan die in de index van <https://filings.xbrl.org/api/filings?filter%5Bentity.identifier%5D=724500C9GNBV20UYRX36> (v)
- Koninklijke Ahold Delhaize N.V. Persbericht over het vierde kwartaal van 2025. <https://newsroom.aholddelhaize.com/ahold-delhaize-reports-strong-q4-2025-financial-results-priorities-and-outlook-for-2026-underpin-our-value-creation-and-progress-towards-our-growing-together-ambitions/> (v)
- AIMM. Opgeslagen uitkomsten voor Ahold Delhaize op 25 december 2026 (analyseversie 31, prijsversie 19), het [kwaliteitskader](../theorie/kwaliteitskader.md), de [roadmap](../roadmap.md), [doel en gegevens](../theorie/ondernemingen/doel-en-gegevens.md), het [rekenkader](../theorie/ondernemingen/rekenkader.md), de spec van [stap 10](../../.ai/features/.archive/10-weerbaarheid/spec.md) en het [cijferpakket van de verhaalproef](verhaalmodus-proef-ahold/pakket.md).

### 18.11 Niet geraadpleegd

Deze bronnen waren gewenst maar niet te openen. Zij zijn niet als bron gebruikt.

- **Oorspronkelijke artikelen:** Basu (1977); Brainard en Tobin (1968) en Tobin (1969); Lindenberg en Ross (1981);
  Altman (1968 en 2000); Gordon (1959); Grinold en Kroner (2002); Jivraj en Shiller (2017); Biddle, Bowen en
  Wallace (1997); Lev en Sougiannis (1996).
- **Volledige teksten** van vrijwel alle tijdschriftartikelen in 18.1 tot en met 18.4 en 18.9: betaalmuur, blokkade
  of alleen als pdf.
- **Boeken:** Greenblatt, Greenwald, Stewart, en Rappaport en Mauboussin.
- **Rapporten van Mauboussin en Callahan** in volledige tekst, en de artikelen van McKinsey over inkoop en over
  analistenverwachtingen.
- **Damodaran:** de papers over rendement op kapitaal (2007), over financiële bedrijven en over jonge
  groeibedrijven; de editie 2025 van het paper over de risicopremie.
- **Standaarden en toezicht:** Gedelegeerde Verordening (EU) 2019/815 via EUR-Lex; FASB ASC 842; de rapporten van
  IOSCO; het AFM-rapport over online beleggingsplatforms; de volledige onderzoeksnotitie van de FCA.
- **Brancheorganisaties en beoordelaars:** het FFO White Paper van Nareit, de volledige EPRA-richtlijnen, en de
  methodes van S&P en Moody's.
- **Dataleveranciers en platforms:** documentatie van Compustat en CRSP; de methodologie van Morningstar; de
  begrippenlijst van GuruFocus; Stockopedia; Stock Rover en TIKR (alleen navigatie leesbaar).
- **Macrobron:** de BLS zelf voor de Amerikaanse prijsindex.
