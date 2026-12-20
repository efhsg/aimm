# Wanneer is een aankoopregel het volledige bedrag aan kasinvesteringen?

Onderzoek voor [09f](../../.ai/features/09f-bruto-kasinvesteringen/spec.md), 20 december 2026.
Bedragen in miljoenen van de verslagvaluta. De bronproef hieronder controleert de
publicaties. De nieuwe beslisregel is nog niet in AIMM gebouwd.

## Waar het misging

De [proef van 06](../../.ai/features/.archive/06-winstkwaliteit/spec.md) laat voor Ahold in
2025 een betaling van 2.564 zien. Het standaardbegrip in de kasstroomstaat beschrijft
materiële activa. De onderneming omschrijft de aankoop van vaste activa breder.
De oude code koppelde twee tabellen op omschrijving, jaren, eenheid en bedragen.
Een sluitende uitsplitsing naar activa was geen voorwaarde. Zo kan een investering
in software buiten beeld blijven en de vrije kasstroom te hoog uitvallen.

In [09d, herstelronde 2](../../.ai/features/.archive/09d-naamregels/implementation/report.md#herstelronde-2)
verviel die herkenning. De [test met alleen een omschrijving en hetzelfde bedrag](../../backend/tests/test_verdienkracht.py#L829)
moet open blijven. De verplichte proef van 09d bij Ahold betrof het bedrijfsresultaat.
Het [verlies van zes kasstroomjaren](../../.ai/features/.archive/09d-naamregels/implementation/report.md#veldverschillen-en-hun-reden)
werd verklaard en geaccepteerd. De vergelijking van 09e vertrok vervolgens van die
nieuwe stand. Een vergelijking met alleen de vorige versie kan zo een eerder
bewezen uitkomst uit het oog verliezen.

## Bruikbare bestaande werkwijzen

| Bron | Wat AIMM overneemt | Grens |
|---|---|---|
| [XBRL International over Inline XBRL](https://www.xbrl.org/guidance/xbrl-and-ixbrl/) en [EdgarTools over standaardisatie](https://edgartools.readthedocs.io/en/latest/xbrl/concepts/standardization/) | Bewaar het oorspronkelijke feit en de oorspronkelijke omschrijving naast de gestandaardiseerde betekenis. | Een leesbare tabel in hetzelfde document kan ook cellen zonder XBRL-tag bevatten. Een omschrijving bewijst geen volledigheid. |
| [ESMA, APM-vraag 16](https://www.esma.europa.eu/print/pdf/node/204270#page=2) | Volg de door de onderneming gepubliceerde cijfermatige aansluiting van een alternatieve maatstaf op de jaarrekening. Controleer de aanpassingen afzonderlijk. | Een aansluiting op een ander begrip, zoals netto-investeringen, beantwoordt de vraag naar bruto uitgaven nog niet. |
| [SEC, vraag 102.07](https://www.sec.gov/rules-regulations/staff-guidance/corporation-finance-interpretations/non-gaap-financial-measures) | Laat de definitie en berekening zien. De vrije kasstroom van de onderneming kan anders zijn samengesteld. | Neem de gepubliceerde vrije kasstroom nooit over als die van AIMM. |
| [XBRL Calculations 1.1](https://www.xbrl.org/guidance/adopting-calc1-1/) | Toets aansluitingen met de gerapporteerde nauwkeurigheid. | Rekenkundige verenigbaarheid bewijst geen betekenis. Voor ongetagde cellen is de omgang met afronding een eigen controle van AIMM. |

De bestaande [SEC-segmentcontrole](../../backend/aimm/normalisatie/ondernemingen/kasposten.py#L37)
gebruikt de onderverdeling van dezelfde betaling als tegenproef. Bij Ahold geven
de segmenten juist **toevoegingen** inclusief overnames en gebruiksrechten.
In 2025 staat in `DisclosureOfEntitysReportableSegmentsExplanatory` (f-406)
6.166. De gewone investeringen bedragen 4.161 en de kasuitgave is 2.564.
Voor de aanvullende controle volstaat de gepubliceerde koppeling van de
aankoop aan de bruto kasinvesteringen, getoetst aan de kasbedragen in
dezelfde publicatie. Alleen een herhaling van het bedrag volstaat niet.

## Bronproef Ahold Delhaize

Ik heb de vijf rapportpakketten uit het ESEF-register vergeleken. Elke regel
hieronder gebruikt de kasstroomstaat, het investeringsoverzicht en de
mutatiestaten uit **dezelfde** publicatie. Voor de oudere jaren is ook de
vergelijkende kolom van de volgende publicatie gebruikt. Volg de link per regel
naar het pakket. De bedragen zijn in miljoenen euro.

**Gebruik in AIMM.** Lees in de tabel hieronder eerst de drie rechterkolommen.
De onderneming koppelt de aankoop in het kasstroomoverzicht aan de bruto
kasinvesteringen. Controleer de getagde aankoop en verkoop tegen de
gepubliceerde netto-investeringen. Gebruik voor de vrije kasstroom de
oorspronkelijke bruto betaling. Een tegenstrijdige bronpost vraagt nader
onderzoek. Laat bij blijvende twijfel de betaling met haar beperking zien.

**Onafhankelijke bronproef.** De eerste twee cijferkolommen onderbouwen de
referentiewaarden voor deze zes jaren. De volgende stappen beschrijven hoe
die referenties zijn gecontroleerd. De normalisatie hoeft de mutatiestaten
hiervoor niet te reconstrueren.

1. Lees in de mutatiestaten de toevoegingen aan materiële vaste activa,
   immateriële activa en vastgoedbeleggingen in eigendom. Neem de bedragen
   vóór interne overboekingen. Laat toevoegingen uit bedrijfsovernames,
   gebruiksrechten en herwaarderingen buiten deze som.
2. Controleer deze som tegen de reguliere investeringen exclusief
   gebruiksrechten. Volg de gepubliceerde correctie voor crediteuren en andere
   niet-kasmutaties naar de bruto betaling. Een verschilpost zelf uitrekenen
   zou deze controle zinloos maken.
3. Vergelijk met de getagde aankoop in de kasstroomstaat. Controleer dat
   verkoopontvangsten pas daarna van het brutobedrag afgaan. De nettokolom
   hieronder bevat het door de onderneming getoonde saldo.

| Jaar en ESEF-pakket | Materieel + immaterieel + vastgoed | Regulier − gebruiksrechten + correctie | Bruto XBRL-uitgave | Verkoop | Netto gepubliceerd |
|---|---:|---:|---:|---:|---:|
| [2020 in 2021](https://filings.xbrl.org/724500C9GNBV20UYRX36/2022-01-02/ESEF/NL/0/aholddelhaize-2022-01-02-en.zip) | 2.256 + 428 + 8 = 2.692 | 4.448 − 1.756 − 33 | 2.659 | 108 | 2.550 |
| [2021 in 2022](https://filings.xbrl.org/724500C9GNBV20UYRX36/2023-01-01/ESEF/NL/0/aholddelhaize-2023-01-01-en.zip) | 1.942 + 468 + 29 = 2.439 | 4.187 − 1.748 − 68 | 2.371 | 82 | 2.289 |
| [2022 in 2023](https://filings.xbrl.org/724500C9GNBV20UYRX36/2023-12-31/ESEF/NL/0/aholddelhaize-2023-12-31-en.zip) | 1.918 + 535 + 9 = 2.462 | 4.053 − 1.591 + 28 | 2.490 | 288 | 2.202 |
| [2023 in 2024](https://filings.xbrl.org/724500C9GNBV20UYRX36/2024-12-29/ESEF/NL/0/aholddelhaize-2024-12-29-en.zip) | 1.872 + 485 + 10 = 2.367 | 4.051 − 1.683 + 66 | 2.434 | 136 | 2.298 |
| [2024 in 2025](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/724500C9GNBV20UYRX36-2025-12-28.xbri) | 1.756 + 531 + 11 = 2.298 | 3.673 − 1.375 + 1 | 2.299 | 250 | 2.049 |
| [2025](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/724500C9GNBV20UYRX36-2025-12-28.xbri) | 1.981 + 544 + 6 = 2.531 | 4.161 − 1.630 + 33 | 2.564 | 82 | 2.482 |

**Afronding bij de investeringen.** In 2023 geeft 4.051 − 1.683 een bedrag van 2.368
tegenover 2.367 uit de mutatiestaten. In 2020 geeft 2.659 − 108 een bedrag van
2.551 tegenover 2.550. Beide verschillen passen bij afronding op miljoenen.
In alle zes jaren sluit de gepubliceerde berekening van de bruto betaling
precies aan op het XBRL-feit. De uitgave blijft het oorspronkelijke feit.

**Afzonderlijke controle op gebruiksrechten.** Neem in noten 12 en 13 per
jaar de toevoegingen plus de netto herbeoordelingen en wijzigingen. Gebruik
in noot 13 alleen de kolom gebruiksrechten. De vier termen geven in 2020
630 + 1.102 + 18 + 5 = 1.755, in 2021 726 + 1.012 + 2 + 7 = 1.747,
in 2022 559 + 1.035 + 2 − 5 = 1.591 en in 2023 588 + 1.080 + 5 + 11 = 1.684.
Ook hier passen de afwijkingen van één miljoen in 2020, 2021 en 2023 binnen
de afronding van de vier termen. In 2024 en 2025 sluiten de sommen exact.

### Hoe de proef van 2025 te herhalen

- De [kasstroomstaat](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/aholddelhaize-2025-12-28-en/reports/ixbrlviewer.html#f-f-317)
  bevat aankoop f-317 en verkoop f-319. De vergelijkende kolom bevat f-318
  en f-320. De standaardbegrippen zijn respectievelijk
  `ifrs-full:PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities`
  en `ifrs-full:ProceedsFromOtherLongtermAssetsClassifiedAsInvestingActivities`.
- In de [XBRL-tekstblokken](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/aholddelhaize-2025-12-28-en.json)
  van noten 11, 14 en 13 staan de toevoegingen in f-458, f-467 en f-465.
  Neem bij vastgoed de kolom in eigendom (6). Het totaal van 8 bevat ook 2
  aan gebruiksrechten. De correctie voor gebruiksrechten volgt uit f-464
  en f-465 samen, 485 + 1.147 + 2 − 4 = 1.630.
- De tabellen met de [kasstromen](https://media.aholddelhaize.com/media/toibtcys/ahold-delhaize-annual-report-2025-interactive.pdf#page=56)
  en [investeringen](https://media.aholddelhaize.com/media/toibtcys/ahold-delhaize-annual-report-2025-interactive.pdf#page=57)
  staan ook in het XHTML-bestand in het pakket. De aansluitingsregels zijn
  daar ongetagd. Ze verbinden de aankoop van vaste activa expliciet met de
  bruto kasuitgave. De cijfers 6.989, −2.564 en +82 zijn terug te vinden in
  beide kasstroomoverzichten. De pdf-links dienen alleen voor de lezer.
- De toelichting op het overige saldo (f-539) verklaart 60 van de 61 aan
  netto-uitstroom als mutatie in verstrekte leningen. Daaruit is geen bruto
  aankoop af te leiden. Het overige saldo blijft onverdeeld. De onafhankelijke
  aansluiting van de volledige uitgave maakt het overbodig dat saldo te schatten.

**Vormverschillen.** Het pakket over 2021 gebruikt gepositioneerde tekstvakken
voor de tabellen. Latere pakketten bevatten tabelcellen. De omschrijving van
de kasuitgave verschilt tussen de verslagen over 2023, 2024 en 2025. In het
verslag over 2025 ontbreekt de vroegere tussenregel met overname-investeringen
in de aansluiting. Vaste teksten, rijnummers en een vaste reeks correcties
zijn daarom ongeschikt. In de eerste publicatie zijn de mutatiestaten ook
zonder afzonderlijke tekstbloktag te controleren in hetzelfde Inline-document.
Zo sluiten de boekwaarden van materiële activa, immateriële activa inclusief
goodwill en vastgoedbeleggingen aan op de getagde balansstanden van respectievelijk
11.838, 12.770 en 708 in 2021 en 10.696, 11.565 en 739 in 2020.

## Tegenproeven

- [Alphabet, 10-K 2025](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm)
  meldt 91.447 aan materiële aankopen en 1.592 in één post voor overnames na
  aftrek van verworven kas en aankopen van immateriële activa. Dat geeft noch
  de volledige bruto uitgave noch het ontbrekende deel. Ook een herhaling van
  91.447 onder de kop investeringen zou dat probleem niet oplossen.
- [Disney, 10-K 2025](https://www.sec.gov/Archives/edgar/data/1744489/000174448925000155/dis-20250927.htm)
  specificeert 8.024 naar onderdelen, 1.155 + 3 + 5.271 + 1.158 + 437.
  Behoud de segmentcontrole. Tel een subtotaal en zijn delen nooit samen.
  [Apple, 10-K 2025](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm)
  blijft een controle op de bestaande route voor 12.715.
- De [praktijkproef van 09](groei-en-herinvestering.md) onderscheidt ook
  Sanofi (voortgezette activiteiten), Airbus (andere mogelijk relevante
  betaalregel) en Air Liquide (dezelfde betaling onder twee begrippen).
  Een sluitende berekening met een verkeerde groep of dubbeltelling valt af.

**Conclusie.** De belegger heeft twee verschillende feiten nodig. Welk bedrag is
betaald en welke activa vallen eronder? Het XBRL-feit levert het bedrag. Waar
de gewone controles tekortschieten, kan een expliciete koppeling met het
gerapporteerde brutototaal en de aansluiting op de overige kasbedragen
de reikwijdte bevestigen. De mutatiestaten dienen hier als tegenproef. Dit is
onderzocht op twee documentvormen bij één uitgever. De andere voorbeelden
toetsen de grenzen en bestaande routes. Brede dekking is nog niet aangetoond.
