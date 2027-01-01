# Rekenkader: hoe is het aandeel geprijsd?

## Uitgangspunten

De vakbron (besluit Erwin, 21 november 2026) is Aswath Damodaran, [Investment Valuation, derde editie][iv].
Hoofdstukken 10 en 14 behandelen FCFE, 11 en 12 herinvestering, 12 en 14 eindwaarde,
15 en 17–18 ondernemingswaarde en multiples, 7–8 kapitaalkosten.
Zie ook [de omgekeerde waardering van Con Ed][reverse]. De keuze voor omzetgroei in die
toets, de scenario’s en de persoonlijke rendementsnormen zijn eigen keuzes van AIMM.

| Onderwerp | Afspraak |
|---|---|
| Horizon | Onderscheid aandeelhoudershorizon **H** en expliciete bedrijfsprognose **N**; N is minimaal H en volgt de economische ontwikkeling. Standaard H is vijf jaar, tenzij expliciet anders gekozen. |
| Waardebegrippen | Bewaar economische waarde vandaag **V0**, modelverkoopwaarde **P[H]**, persoonlijke modelprijs en uiteindelijke koopgrens afzonderlijk. |
| Rendementseis | Het beslisprofiel levert q (10%) en de houdgrens (5%) nominaal per jaar vóór persoonlijke belasting en kosten, in de rekenvaluta. Modelkapitaalkosten zijn afzonderlijke aannames. |
| Tegenwind | Onderbouw de vier scenario’s en hun gewichten voor de persoonlijke prijsgrenzen. Reken met de gewogen ontvangsten. Het stresspad bepaalt mede de positiegrootte. |
| Tijdpaden | Gebruik volledige jaarreeksen. Ankerwaarden zijn toegestaan als de omzetting naar tussenjaren expliciet en reproduceerbaar is. Toets waar materieel vertraagd herstel. |
| Kasstromen | Verbind operationele prestaties, capex, afschrijvingen, belasting, werkkapitaal, schuld, SBC, uitkeringen en aandelen. Geen dubbeltelling van cash, schuld of inkoop. |
| Liquiditeit | Onderscheid financieringstekort, tekort tegenover de benodigde buffer en ontbrekende tussentijdse toets. Een ongedekte variant draagt geen bruikbare koopgrens; maatregelen worden eerst doorgerekend. |
| Eindfase | Gebruik een expliciete, passende eindwaarderingsmethode. Splits de operationele en financiële waardebijdrage; benoem herwaarderingsafhankelijkheid. |
| Advies | Onderscheid de berekende drempels, het gemotiveerde aandeeloordeel en de persoonlijke beslissing. |

Voor H vóór N ondersteunt de hoofdroute een expliciete vervolgwaarde. Een berekening
buiten de ondersteunde modelvorm krijgt een duidelijke beperking.

De eerste modelvorm ondersteunt gewone niet-financiële ondernemingen met expliciete bedrijfs-, schuld-, cash- en aandelenpaden. Banken, verzekeraars, complexe holdings, liquidaties en volledige optie- of converteerbare-instrumentmodellen vallen buiten deze modelvorm. Relevante niet-ondersteunde claims mogen niet stilzwijgend verdwijnen.

## Rendement op kapitaal

### Historische verdienkracht

**ROCE vóór belasting** laat zien hoeveel bedrijfsresultaat de onderneming per 100
aangewend kapitaal behaalde. AIMM volgt de [ROCE-definitie van ACCA](https://www.accaglobal.com/uk/en/student/exam-support-resources/fundamentals-exams-study-resources/f2/technical-articles/ratio-analysis.html)
en neemt het gemiddelde van de twee balansstanden om het kapitaal over het boekjaar te benaderen.

- Aangewend kapitaal op de balansdatum = totale activa − kortlopende verplichtingen.
- Gemiddeld aangewend kapitaal = (beginstand + eindstand) / 2.
- ROCE (%) = 100 × bedrijfsresultaat / gemiddeld aangewend kapitaal.

Gebruik de [gerapporteerde jaarbedragen](doel-en-gegevens.md). ROCE blijft open als
het bedrijfsresultaat ontbreekt, de aansluitende balansstanden onvolledig of
onvergelijkbaar zijn of het gemiddelde niet positief is. Een verlies geeft een negatieve ROCE.

Bij positieve omzet geldt ook ROCE (%) = operationele marge (%) × omzet per 100
aangewend kapitaal / 100. Zonder omzet kan ROCE nog steeds worden berekend.
De marge kan op haar beurt zonder balans.

Kas blijft in de activa en kortlopende financiering verlaagt het aangewende kapitaal.
Verschillen hierin kunnen de vergelijking tussen ondernemingen vertekenen.

### Waardering

Geïnvesteerd kapitaal = eigen vermogen + bruto schuld − kas en kortlopende beleggingen.
Bruto schuld omvat leaseverplichtingen precies eenmaal.

Vergelijk historische ROCE vóór belasting met de eigen historie en met vergelijkbare
ondernemingen op dezelfde grondslag. Het verschil met de WACC meet geen economische
meeropbrengst, omdat belastingbasis en kapitaaldefinitie verschillen.
Beoordeel [waardecreatie bij nieuwe investeringen](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/fmemail.html)
door de verwachte ROIIC na belasting te vergelijken met de WACC voor hetzelfde risico.
Vergelijk het rendement op nieuw eigen vermogen met de bijbehorende kosten van eigen
vermogen. Een hoge historische ROCE garandeert geen aantrekkelijke herinvesteringen.

## A. Financieel rekenkader

### Damodaran FCFE-rekengeval

[Damodarans `fcfest.xls`][fcfest], blad `NewFCFEStableGrowth`, gedownload op
21 november 2026. SHA-256
`04816a434a29cc9bdcf70a3f9787f999361fae95fe051fb6db0866b479a446b8`.

De werkbladinvoer per aandeel is winst 5,45 (D21), capex 2 (D23),
afschrijvingen 1,7469204927211646 (D24) en ΔWC 0,6 (D25), met
29,97% schuldfinanciering (D26 en D31). De actieve instellingen zijn geen
gelijkstelling van capex en afschrijvingen (G27), herinvestering uit
fundamentals (G29), duurzaam R_E = 12% (G30), CAPM (F33) met bèta 1,1 (D36),
Rf 7% (D37), ERP 5,5% (D38) en groei 6% (D40). De actieve route berekent
herinvestering als 6% / 12% = 50% van de winst en komt uit op FCFE 2,725 (F56)
en k_e 13,05% (D58).

Gebruik voor AIMM dezelfde uitkeerbare FCFE per blijvend aandeel, met vaste
aandelenbasis en zonder afzonderlijke overtollige cash of extra schuldcorrectie.
Met H = N = 1 is NI_norm[1] per aandeel 5,45 × 1,06 = 5,777. Dan is
D[1] = 5,777 × (1 − 0,5) = 2,8885, FCFE[2] = 2,8885 × 1,06 = 3,06181
en P[1] = 3,06181 / (0,1305 − 0,06).
De onafhankelijke verwachte **V0 is 40,97163120567375 per aandeel** (F61).
De werkbladwaarden horen bij dit rekengeval.

[iv]: https://pages.stern.nyu.edu/~adamodar/New_Home_Page/Inv3ed.htm
[reverse]: https://pages.stern.nyu.edu/~adamodar/pdfiles/dcfveg.pdf
[fcfest]: https://pages.stern.nyu.edu/~adamodar/pc/fcfest.xls

### A.1. Modelkeuzes

| Onderwerp | Keuze voor AIMM |
|---|---|
| Scenario's | Voor de gewogen beoordeling zijn de rollen vast: negatief/adverse, bescheiden tegenvaller/mild, basis/base en positief/optimistic. Een naam bewijst niet dat de aannames werkelijk die ernst hebben. |
| Koopcriteria | Gebruik de gewogen methode van A.10. Afzonderlijke scenario’s krijgen geen eigen rendementseis of harde verliesgrens. |
| Modelbereik | De terminale hoofdroute veronderstelt positieve duurzame winst, groei vanaf nul en vaste aandelen na N met cash-equivalente beloning. Structurele afbouw, voortdurende terminale verwatering of complexe claims vereisen een andere expliciete modelvorm. |

Een afwijking van de persoonlijke standaard wordt vooraf gemotiveerd en naast de standaard doorgerekend. Gewone cycliciteit, sector, valuta of een korte horizon zijn op zichzelf geen reden voor een andere persoonlijke norm.

### A.2. Notatie, gegevens en tijdas

| Symbool | Betekenis |
|---|---|
| t; H; N | Modelperiode; verkoopmoment van de belegger; einde van de expliciete bedrijfsprognose |
| P0; V0; P[H] | Aankoopkoers; economische waarde vandaag per aandeel; modelverkoopwaarde per aandeel op H, na de afzonderlijk getelde uitkering op H |
| R; EBIT; NI | Omzet; operationele winst na afschrijvingen en SBC; nettowinst voor gewone aandeelhouders op de gekozen consolidatiebasis |
| C; B; S; WC | Beschikbare cash; bruto schuld; uitstaande gewone aandelen; niet-financieel operationeel werkkapitaal |
| D[t] | Ontvangst voor één blijvend aandeel in periode t; dividend of expliciet gelabelde economische uitkeerbaarheid |
| k_e; WACC; q | Economische eigenvermogenskosten; gewogen bedrijfskapitaalkosten; persoonlijke rendementsnorm |
| g; ROIIC; R_E | Duurzame groei; rendement op nieuw operationeel kapitaal; rendement op nieuw eigen vermogen |
| L | Berekend nominaal stressverlies als fractie van de aankoopprijs |
| Verliesbudget | Persoonlijk aanvaardbaar verlies op deze positie als fractie van de portefeuille |
| Concentratiegrens | Maximale waarde van deze positie als fractie van de portefeuille |
| pi | Inflatieaanname |

Bedragen en aandelen gebruiken dezelfde schaal: miljoenen valuta gedeeld door miljoenen aandelen geeft valuta per aandeel. Percentages worden intern fracties. Iedere input heeft een definitie, eenheid, periode, bronversie, publicatie-/beschikbaarheidsmoment en status: gerapporteerd, managementverwachting, consensus of eigen schatting. Ontbrekend is geen nul. Normalisaties, schattingen en conflicterende bronnen blijven herkenbaar.

Gebruik actuele aandelenstanden voor eigendomsclaims; historische gewogen aandelen dienen bijvoorbeeld voor historische EPS. Leg aandelenklasse, split en ADS/ADR-conversie vast. Als één ADS a gewone aandelen vertegenwoordigt, is de equivalente ADS-telling S/a; prijs en dividend per ADS worden op dezelfde basis omgerekend. Een valutaomrekening vereist de gekozen wisselkoers en datum. Een EUR-rendement vraagt omrekening van iedere ontvangst op haar eigen modelmoment.

De eenvoudige jaarbrug gebruikt jaarultimo voor transacties en uitkeringen en openingssaldi voor rente. Leg een eventuele resterende deeljaarperiode expliciet vast. Bij materiële afwijkingen worden werkelijke tijdsfracties en betaalmomenten gebruikt. Een kwartaal maal vier is een actuele referentie, geen automatische jaarprognose. Jaarpaden zijn volledig opgeslagen; gebruik van ankerjaren vereist een exacte tussenjaarregel.

Valideer vóór berekening: eindige getallen; positieve omzet, aandelen en transactieprijzen waar vereist; positieve gehele H en N met N ≥ H; bij de gewogen beoordeling vier unieke scenariorollen; exact N jaarwaarden na uitklappen. Omzetgroei blijft boven −100%; belastingtarief en payout liggen tussen 0 en 1. Cash, schuld, capex, D&A, SBC en buffer zijn bij invoer niet-negatief; werkkapitaal en verklaarde correcties mogen getekend zijn. Een negatieve gemodelleerde cashstand is een financieringsuitkomst, geen input die naar nul mag worden gecorrigeerd. Meer specifieke beperkingen volgen uit de gekozen modelvorm.

### A.3. Centrale aannames en scenario-opbouw

Kies de aannames waarvan een verdedigbare verandering het oordeel wezenlijk kan veranderen. Deze beperking geldt voor de zichtbare kernonderbouwing; alle gebruikte inputs blijven opgeslagen. Toon per kernaanname:

| Verplicht onderdeel | Vastlegging |
|---|---|
| Waargenomen anker | Waarde, definitie, bron, periode en huidige voorlopende indicator |
| Economische verbinding | Hoe vraag, prijs, kosten, investeringen of financiering de kasstroom beïnvloeden |
| Verdedigbaar bereik | Historie, relevante peers, contracten, capaciteit of kostenstructuur die de bandbreedte dragen |
| Centrale keuze | Niveau én timing; waarom niet hoger of lager; concrete modelvelden en jaarwaarden |
| Tegenbewijs | Feiten of alternatieve verklaringen die de centrale keuze verzwakken |
| Omslagvoorwaarde | Observeerbaar signaal, grens of gebeurtenis, volgend toetsmoment en gevolg voor het scenario |

Vergelijk jaar 1 met recente prestaties op gelijke grondslag. Verklaar een verbetering meteen in jaar 1 met groei, seizoen, gerealiseerde maatregelen of aantoonbare timing. Bij beslissende verliezen of capexdruk komt er een variant waarin die druk langer aanhoudt. Leg duur, herstelpad en eindfase vast; ‘op huidig niveau’ zonder jaarreeks is onvoldoende.

Scenario's volgen de keten vraag/prijs → omzet → marge → belasting → herinvestering → financiering → kasstroom per aandeel. Benoem ernst, duur en herstel. De bescheiden tegenvaller is economisch minder gunstig dan basis en hoeft niet elk huidig probleem al in jaar 1 op te lossen. Een zware structurele achteruitgang mag niet als lichte tegenwind worden gelabeld. Geen willekeurige combinatie van losse uitersten en geen verzonnen kansen.

Onderbouw margeherstel vanuit brutomarge en bedrijfskosten, netto van benodigde marketing, R&D en overige kosten. Een achteraf uit een gewenste marge berekende kostenpost is geen bewijs. Een voorspeld hoog kapitaalrendement is evenmin onafhankelijk bewijs voor de groei die dat rendement veronderstelt.

### A.4. Jaarlijkse winst-, kas-, schuld- en aandelenbrug

EBITDA en adjusted EBITA worden eerst gereconcilieerd naar EBIT na D&A en SBC.

```text
R[t]              = R[t-1] × (1 + omzetgroei[t])
EBIT[t]           = R[t] × EBIT-marge[t]
D&A[t]            = R[t] × afschrijvingsratio[t]
SBC_kosten[t]     = R[t] × SBC-ratio[t]
Schuldrente[t]    = B[t-1] × schuldrentevoet[t]
Cashrente[t]      = C[t-1] × cashrentevoet[t]
EBT[t]            = EBIT[t] − Schuldrente[t] + Cashrente[t]
Belasting[t]      = max(EBT[t], 0) × belastingtarief[t]
NI[t]             = EBT[t] − Belasting[t]
WC[t]             = R[t] × werkkapitaalratio[t]
ΔWC[t]            = WC[t] − WC[t-1]
CFO[t]            = NI[t] + D&A[t] + SBC_addback[t]
                    + overige_nietkas[t] − ΔWC[t] + cashcorrectie[t]
Capex[t]          = R[t] × capexratio[t]
Leaseaflossing[t] = R[t] × leaseaflossingsratio[t]  # 0 bij operationele leases
Cash_FCF[t]       = CFO[t] − Capex[t] − Leaseaflossing[t]
Cash_FCFE[t]      = Cash_FCF[t] + Nieuwe_schuld[t] − Aflossing[t]
B[t]              = B[t-1] + Nieuwe_schuld[t] − Aflossing[t]
S[t]              = S[t-1] + SBC_aandelen[t] + Externe_aandelen[t]
                    − Ingekochte_aandelen[t]
Gewoon_dividend[t]= max(dividendvloer[t] × S[t],
                       payout[t] × max(Cash_FCFE[t], 0))
C_voor_sweep[t]   = C[t-1] + Cash_FCFE[t] + Emissieopbrengst[t]
                    − Inkoopcash[t] − Gewoon_dividend[t]
Extra_dividend[t] = max(C_voor_sweep[t] − Buffer[t], 0)  # alleen bij sweep
C[t]              = C_voor_sweep[t] − Extra_dividend[t]
D[t]              = (Gewoon_dividend[t] + Extra_dividend[t]) / S[t]
```

Bij andere cashbeleidsvormen is Extra_dividend nul. Een payout of dividendvloer is een beleidsaanname, geen garantie dat cash beschikbaar is. De eenvoudige belastingregel geeft geen automatische belastingontvangst bij verlies en modelleert geen verliescompensatie; materiële belastingverschillen vragen een onderbouwd belastingpad. Overige niet-kasposten en cashcorrecties mogen geen verborgen financiering bevatten. Aflossing overschrijdt in deze modelvorm de openingsschuld niet; intrajaarfinanciering vereist een passende uitbreiding.

Nieuwe leases houden de leaseschuld gelijk. Leaseaflossingsratio is niet-negatief en verplicht, behalve bij operationele leases; dan negeert de kern een opgegeven waarde en rekent hij met nul. Rente loopt één keer via de nettowinst.

De cashbrug gebruikt fysieke kasstromen. Economische kostenproxies staan apart. Schuldmutaties zitten al in Cash_FCFE; aandelenemissies komen afzonderlijk in de cashbrug. Inkoop verlaagt zowel cash als aandelen en is geen extra dividend voor de blijvende aandeelhouder. Uitgiften, inkoopprijzen en dividendmomenten moeten bij een andere timingconventie samen worden aangepast.

### A.5. Capex, herinvestering, SBC en cashbeleid

**Capex en afschrijvingen.** Onderscheid onderhoud, vervanging van wegvallende capaciteit en groei, met uitgaven, ingebruikname, opstart, levensduur en resterende verplichtingen. De ratio-invoer in A.4 is een opslagvorm; materiële D&A moet inhoudelijk aansluiten op bestaande activa en investeringsjaargangen. Afschrijving is geen automatisch juiste onderhoudscapex. Groei-capex terugtellen met behoud van de bijbehorende groei is onjuist.

Bij vaste EBITDA verlaagt hogere D&A de EBIT; het directe cashverschil loopt vooral via realiseerbare belastingeffecten. Bij vaste EBIT impliceert hogere D&A juist meer EBITDA en cash. Leg daarom bij een gevoeligheid vast welke grootheid gelijk blijft. Een kostenoverschrijding zonder extra opbrengst en een groeiproject met extra opbrengst zijn verschillende varianten. Uitstel verandert uitgaven én timing van baten.

**Operationele herinvestering.** Op een consistente operationele basis:

```text
NOPAT             = EBIT − operationele cashbelasting
Nettoherinvestering= Capex − D&A + ΔWC
Herinvesteringsgraad = Nettoherinvestering / NOPAT
Stabiele relatie  = g = Herinvesteringsgraad × ROIIC
```

De laatste relatie is alleen bruikbaar onder passende stabiele aannames. Groei gedeeld door de herinvesteringsgraad is een diagnose, geen gemeten ROIIC. Efficiëntieherstel, onbenutte capaciteit, timing en als kosten geboekte immateriële investeringen kunnen die interpretatie onbruikbaar maken. Geen ratio tonen bij een ongeschikte noemer. Groei creëert waarde als het rendement op de extra investering de bijbehorende kapitaalkosten overtreft.

**SBC.** Boekhoudkundige SBC zit al in EBIT. Kies één expliciete afwikkeling:

| Regel | Kas- en aandelengevolg |
|---|---|
| Cash-equivalente betaling | SBC_addback = 0; geen SBC-uitgifte. Een hypothetische vervanging blijft als zodanig gelabeld. |
| Expliciete uitgifte | SBC_addback = geboekte SBC; SBC-aandelen volgen een onderbouwd vestings-/uitgiftepad, in het eenvoudige model openingsaandelen × verwateringspercentage. |
| Afwikkelingsbudget | SBC_addback = geboekte SBC; SBC-aandelen = af te wikkelen beloningswaarde / exogene referentieprijs. Het budget is niet automatisch gelijk aan de geboekte kosten. |

Bij compensatie-inkoop: extra inkoopcash = SBC-aandelen × inkoopprijs; het ingekochte aantal verdwijnt weer uit S. Vrijwillige inkoop komt daar bovenop. Externe aandelen = emissieopbrengst / emissieprijs. Gebruik passende positieve prijzen en een positieve resterende aandelenstand. Geen circulaire uitgifteprijs gebaseerd op de eigen berekende eindkoers. Bestaande rechten en toekomstige beloningen worden gescheiden. Een eenvoudige budgetregel vervangt geen volledig cohort- of optiemodel.

**Cashbeleid.** Leg doel, duur, opbrengst en eindbestemming vast: vasthouden, geplande inkoop, of dividenduitkering boven de buffer. Bij een materiële cashopbouw vergelijk je vasthouden en uitkeren bij gelijke bedrijfsinvesteringen en geplande inkoop. Rente, belasting, cash en dividend worden opnieuw berekend. De sweep keert overtollige begincash pas op het eerste jaarultimo uit, niet op t=0. Een gewijzigde uitkeringsvariant vereist een eigen intrajaarliquiditeitstoets.

Cash is geen tweede waardepost als rente, uitkeringen en resterende hoofdsom al volledig in dezelfde waardering zitten. Een persoonlijke rendementseis boven de cashrente bewijst op zichzelf geen economische waardevernietiging; economische waardering moet het risico van cash afzonderlijk behandelen of de gehanteerde benadering expliciet onderbouwen.

### A.6. Liquiditeit, convenanten en blokkerende uitkomsten

Gebruik werkelijk beschikbare cash; restricted cash is niet automatisch bruikbaar. Onderbouw de buffer vanuit bedrijfskosten, seizoenswerkkapitaal, betaalmomenten, contracten en financieringsverval. Twee ondersteunde bufferregels:

```text
Expliciet: Buffer[t] = onderbouwd bufferpad[t]
Proxy:     Cashkosten[t] = max(0, R[t] − EBIT[t] − D&A[t] − SBC_addback[t])
           Buffer[t] = max(absolute_ondergrens[t], maanden/12 × Cashkosten[t])
Ruimte[t] = C[t] − Buffer[t]
```

De kostenproxy is geen volledige liquiditeitsbegroting en dekt niet automatisch belasting, schuldverval of seizoenspieken. Het aantal maanden is geen universele standaard. Rapporteer openingscash en openingsruimte, minimumcash, minimumruimte, toetsmoment, benodigde buffer en oorzaak. Het minimum geldt uitsluitend voor de daadwerkelijk getoetste momenten.

Bij krappe ruimte, grote vervaldagen, seizoenspatronen of herstel wordt ten minste de relevante eerste 12–24 maanden per kwartaal of maand uitgewerkt, zo nodig langer. Per subperiode:

```text
Eindcash = Begincash + Cash_FCFE + Emissieopbrengst − Inkoopcash
           − Gewoon_dividend − Extra_dividend
```

Gebruik per subperiode Cash_FCFE uit A.4. Trek de leaseaflossing daarin eenmaal af.
Bij een volledige leasebetaling in CFO vervalt de afzonderlijke aftrek.
Bijvoorbeeld, € 13 mln kas vóór € 5 mln leaseaflossing laat € 8 mln over.
Bij een buffer van € 10 mln ontbreekt € 2 mln.

De som van elke stroom sluit per jaar aan op A.4; de laatste subperiodebuffer sluit aan op de jaarbuffer. Geen uniforme kwartaalverdeling zonder onderbouwing. Een korte cashdip binnen een kwartaal kan een fijnere toets vereisen. De subperiodetoets wijzigt niet automatisch de op openingssaldi berekende jaarrente; een materieel rente-effect vraagt herberekening van de jaarbrug.

| Uitkomst | Betekenis en gevolg |
|---|---|
| Cash < 0 | Ongedekt financieringstekort. Geen bruikbare waardering of koopgrens van die ongedekte variant. Een technisch diagnostisch getal krijgt expliciet de status niet financierbaar. |
| Cash ≥ 0, ruimte < 0 | Buffertekort. Een modelwaarde kan conditioneel worden getoond; de koopgrens blijft geblokkeerd totdat maatregelen zijn doorgerekend. |
| Jaarstanden voldoen, tussentijdse toets ontbreekt | Reken door en vermeld dat de tussentijdse liquiditeit niet is vastgesteld. |
| Getoetste momenten voldoen | Financierbaar binnen de vastgelegde scope en aannames, onder voorbehoud van contractuele voorwaarden. |
| Kredietvoorwaarden onbekend | Reken door met zichtbare onzekerheid. Tel onbevestigde kredietruimte niet mee als financiering. |
| Convenant aantoonbaar geschonden | Blokkeer de koopgrens totdat de gevolgen en een uitvoerbare maatregel zijn doorgerekend. |

Toon per relevant convenant de contractdefinitie, grens, berekende uitkomst, ruimte en datum. Gebruik bijvoorbeeld de contractuele EBITDA, geen vrij gekozen proxy. Een ongebruikte faciliteit telt niet als cash; een trekking wordt pas Nieuwe_schuld wanneer beschikbaarheid, looptijd en voorwaarden onder stress zijn onderbouwd. Voorkom dubbeltelling van getrokken cash en dezelfde kredietruimte.

Scheid contractuele aflossing van vrijwillige schuldafbouw. Herfinanciering, waiver, emissie, dividendverlaging of investeringsuitstel zijn expliciete varianten met kosten, rente, aandelen, operationele gevolgen en eindwaarde. Laat negatieve cash niet doorlopen als gratis krediet. Controleer ook materiële verplichtingen na H. Een lagere aankoopkoers en een kleinere positie repareren geen bedrijfsfinancieringstekort.

### A.7. Economische eindfase op N

**FCFE-hoofdroute.** Normaliseer de laatstejaarswinst op een houdbare toestand, inclusief cash-equivalente beloning en eindschuld:

```text
SBC_cash_norm[N] = R[N] × terminale_cashbeloningsratio
EBIT_norm[N]    = EBIT[N] + geboekte_SBC[N] − SBC_cash_norm[N]
EBT_norm[N]     = EBIT_norm[N] − B[N] × laatste_schuldrentevoet
NI_norm[N]      = EBT_norm[N] − max(EBT_norm[N], 0) × laatste_belastingtarief
b_E             = g / R_E
NI[N+1]         = NI_norm[N] × (1 + g)
FCFE_norm[N+1]  = NI[N+1] × (1 − b_E)
TV_equity[N]    = FCFE_norm[N+1] / (k_e − g)
```

Cashrente blijft buiten NI_norm. Gebruik de [kapitaalkosten uit A.8](#kapitaalkosten) voor de eindfase. Voor deze modelvorm zijn NI_norm positief, g ≥ 0, k_e > g en R_E > g vereist. Na N zijn aandelen vast en beloningen cash-equivalent. R_E is rendement op nieuw eigen vermogen, niet historisch gemiddeld ROE of operationele ROIIC. Onderbouw groei, risico, beloning, financiering en duur van competitief voordeel. Toets R_E = k_e in elke analyse als variant totdat de gevoeligheden van A.11 beschikbaar zijn.

De herinvesteringsfractie omvat de benodigde eigenvermogensfinanciering van operationele groei én extra operationele cash, gegeven het duurzame schuldbeleid. Tel bufferinvesteringen niet nogmaals buiten dat budget. De code berekent geen volledige financieringsprojectie na N: de terminale balans en schuldstructuur moeten inhoudelijk houdbaar zijn. Leg de brug van laatstejaars fysieke kasstroom naar genormaliseerde terminale FCFE vast; grote sprongen in marge, capex, SBC of schuldbeleid vragen uitleg of een langere N.

```text
Overtollige_cash[N] = max(C[N] − Buffer[N], 0)
P[N] = (TV_equity[N] + Overtollige_cash[N]) / S[N]
```

Dit is reeds een eigenvermogenswaarde: schuld niet opnieuw aftrekken. Niet-operationele activa en overige claims worden alleen met expliciete uitbreiding toegevoegd als zij nog nergens verwerkt zijn. Operationele buffer blijft in het bedrijf. De verkoopwaarde is ex-dividend en telt overtollige cash eenmaal.

**FCFF-alternatief.** Voor een consistent ondernemingsmodel:

```text
FCFF = EBIT − operationele cashbelasting + D&A − Capex − ΔWC
FCFF[N+1] = NOPAT[N+1] × (1 − g/ROIIC)  # uitsluitend in passende stabiele fase
TV_enterprise[N] = FCFF[N+1] / (WACC_terminal − g)
```

Maak economische SBC consistent met de gekozen kasstroom-/aandelenbasis. Trek bij de brug naar gewone aandelen bruto schuld en overige niet-verwerkte claims af, en voeg afzonderlijk gewaardeerde overtollige cash en niet-operationele activa toe. Minderheidsbelangen worden afgetrokken als de bedrijfswaarde de betreffende dochter volledig omvat. Kies voor leases een consistente financierings- of operationele behandeling; geen volledige leasekosten én dezelfde leaseschuld nogmaals aftrekken. Neem toekomstige vervanging van gebruiksrechten mee.

**Multiples als kruistoets.** Op genormaliseerde jaar-N-cijfers volgt uit de FCFE-perpetuïteit:

```text
P/FCFE_N = (1 + g) / (k_e − g)
P/E_N    = (1 + g) × (1 − g/R_E) / (k_e − g)
```

Hoger R_E kan bij gelijkblijvende NI, groei en risico meer FCFE verklaren, maar geeft geen extra hogere P/FCFE boven op die hogere cashflow. Bij een multiple op N+1 ontbreekt de factor (1+g). Een beursmultiple is marktafhankelijk; verklaar maatstaf, periode, cash en schuld. Geen willekeurig gemiddelde van waarderingsroutes.

### A.8. V0, verkoopwaarde op H en persoonlijke modelprijs

#### Kapitaalkosten

Onderbouw de disconteringsvoet al bij de [omgekeerde toets met kapitaalkosten](#omgekeerde-toets-met-kapitaalkosten). Gebruik per
peildatum een risicovrije rente Rf passend bij valuta en looptijd, een bij de
markt passende risicopremie ERP en de gepubliceerde bèta zonder financieringshefboom van
vergelijkbare bedrijven. Vermeld bron, datum en keuze van de vergelijkingsgroep.

Bij eigen vermogen E en schuld B op marktwaardebasis, een verwaarloosbare
schuldbèta en een benutbaar belastingvoordeel tegen tarief T geldt de
[hefboomcorrectie van Damodaran](https://pages.stern.nyu.edu/~adamodar/pdfiles/papers/beta.pdf#page=26).
Gebruik dezelfde onderbouwde financieringsverhouding voor de
[gewogen kapitaalkosten](https://pages.stern.nyu.edu/~adamodar/pdfiles/eqnotes/dcfall.pdf#page=63).

```text
Bèta eigen vermogen   = sectorbèta zonder schuld × (1 + (1 − T) × B/E)
Kosten eigen vermogen = k_e = Rf + bèta eigen vermogen × ERP
Kosten schuld         = k_d = Rf + kredietopslag
WACC                  = (E × k_e + B × k_d × (1 − T)) / (E + B)
```

Onderbouw de opslag met het actuele kredietrisico. Bij een schuldenvrije
onderneming volstaat k_e. Licht afwijkende doelgewichten of een beperkt
belastingvoordeel toe en pas de berekening daarop aan. Een andere toetsprijs
verandert de financieringsaannames niet. Gebruik per jaar dezelfde economische
voet voor alle scenario’s binnen dezelfde waarderingsroute. Verwerk risico dat
al in de kasstromen en gewichten zit niet opnieuw als extra opslag.

#### Waarde per aandeel

V0 gebruikt economische discontering, de persoonlijke modelprijs gebruikt q. Bij jaarlijkse, mogelijk veranderende economische rente k[t] is de disconteringsfactor van a naar b: `DF(a,b) = product(1+k[j]), j=a+1..b`. WACC hoort bij FCFF en k_e bij FCFE. Bij een constante rente is dit `(1+k)^(b-a)`.

Voor het operationele FCFF-model:

```text
EV[0] = som(FCFF[t]/DF_WACC(0,t), t=1..N)
        + TV_enterprise[N]/DF_WACC(0,N)
V0    = (EV[0] + apart_gewaardeerde_activa[0] − relevante_claims[0]) / S[0]
EV[H] = som(FCFF[t]/DF_WACC(H,t), t=H+1..N)
        + TV_enterprise[N]/DF_WACC(H,N)
P[H]  = (EV[H] + apart_gewaardeerde_activa[H] − relevante_claims[H]) / S[H]
```

Cash, rente, schuldbeleid en balansclaims moeten op beide momenten aansluiten. Gebruik de resterende verplichtingen op H, niet automatisch de openingsschuld. Bij H=N is de som na H leeg. Een FCFF-waarde en een aandeelhoudersrendement moeten via hetzelfde financierings- en uitkeringsbeleid worden verbonden.

Als de hoofdroute rechtstreeks de ontvangsten per blijvend aandeel onder expliciet kapitaalbeleid waardeert, volgt op dezelfde economische disconteringsbasis:

```text
P[H] = som(D[t]/DF_e(H,t), t=H+1..N) + P[N]/DF_e(H,N)
V0   = som(D[t]/DF_e(0,t), t=1..H) + P[H]/DF_e(0,H)
M(q) = som(D[t]/(1+q)^t, t=1..H) + verkoop[H]/(1+q)^H
```

Hier zitten toekomstige verwatering, inkoop en eindcash al in D en P[N]; voeg C[H] niet nogmaals toe. De formule met één k_e voor alle ontvangsten veronderstelt een passende uniforme risicoaanname. Bij materiële cashopbouw worden bedrijfswaarde en financiële middelen afzonderlijk gewaardeerd of wordt een expliciete passende disconteringsbenadering toegepast. De persoonlijke modelprijs M is zonder die economische analyse geen V0.

Een berekening op economische uitkeerbaarheid wordt als capaciteitswaardering gelabeld. Zij is niet automatisch het rendement van feitelijk dividendbeleid. Materiële beleidsverschillen worden gereconcilieerd. Een gewijzigd H herverdeelt op een vast pad uitkeringen en restwaarde; het verandert V0 niet. Een andere realisatiekorting, eindmultiple of beleidsaanname is een afzonderlijke variant.

Toon bij het eindwaardegewicht dezelfde datum en basis in teller en noemer. Splits de contante operationele eindwaarde en de contante bijdrage van financiële middelen/claims. Bij V0 ≤ 0 geen percentage; meer dan 100% kan bij negatieve vroege kasstromen ontstaan en vraagt uitleg. Een hoog gewicht is een gevoeligheid, geen zelfstandig bewijs van een fout.

### A.9. Rendement, herwaardering en veiligheidsmarge

Voor conventionele ontvangsten van een blijvende aandeelhouder:

```text
0 = −P0 + som(D[t]/(1+IRR)^t, t=1..H) + verkoop[H]/(1+IRR)^H
```

De IRR is jaarlijks en omvat de uitkeringen. Bij afwijkende datums worden de werkelijke jaarfracties gebruikt. IRR veronderstelt geen herbelegging tegen de IRR; eindvermogen met herbelegging vraagt een aparte aanname. Latere stortingen en meerdere tekenwisselingen kunnen meerdere of geen bruikbare IRR's opleveren; gebruik dan een passende NPV-/kasstroomtoets. Toon scenario-IRR niet als kansgewogen verwacht rendement.

De benodigde verkoopprijs voor een jaarnorm q, bij vast dividendpad, is:

```text
P_vereist[H,q] = (P0 − som(D[t]/(1+q)^t, t=1..H)) × (1+q)^H
```

Toon bij materiële herwaarderingsafhankelijkheid de benodigde verkoopprijs/multiple bij q en bij 0%, op dezelfde vergelijkbare winst- of kasstroombasis. Vergelijk met een verdedigbare alternatieve marktwaardering en, waar bruikbaar, zonder multiple-expansie. Geen gegarandeerde koersconvergentie op H.

De kruistoets zonder multiple-expansie gebruikt `M_huidig = (P0 × S[0] − overtollige_begincash) / referentie_core_FCFE`. De referentiekasstroom is na rente en economische SBC, zonder cashrente, op een benoemde historische, genormaliseerde of forward periode. Bereken de multiple één keer uit de basisopeningsbuffer. De verkoopprijs is `(M_huidig × FCFE[H] + overtollige_cash[H]) / S[H]`. Voor een prijsgevoeligheid blijft deze bij de peilkoers vastgelegde vergelijkingsmultiple gelijk; haar opnieuw uit iedere onderzochte instapprijs afleiden zou de verkoopaanname ongemerkt mee veranderen.

Keer de gebruikte verkoopbrug om voor de omslagmultiple per scenario. Los voor de gewogen omslagmultiple één waarde op voor de scenario’s met dezelfde maat, waarbij het stresspad en eventuele andere verkoopaannames hun gekozen verkoop behouden.

Voor een volledig uitkeerbare reeks met passende stabiele per-aandeelgroei kan daarnaast het impliciete langetermijnrendement r worden opgelost:

```text
P0 = som(D[t]/(1+r)^t, t=1..N)
     + CF_per_aandeel[N+1] / ((r−g) × (1+r)^N), met r > g
```

Hier waardeert r ook de eindfase; dit verschilt van horizon-IRR met een vooraf bij k_e bepaalde verkoopwaarde. Kasstromen, cash en claims worden eenmaal verwerkt. Bij ongeschikt cashbeleid of ongeschikte perpetuïteit is deze kruistoets niet zonder uitbreiding bruikbaar. Toon beide maten naast elkaar wanneer herwaardering het oordeel draagt; vervang H niet stilzwijgend door de gunstigste maatstaf.

```text
Veiligheidsmarge      = 1 − P0/V0
Opwaarts_potentieel   = V0/P0 − 1
Prijs_bij_marge_m     = V0 × (1 − m)
```

De veiligheidsmarge vereist positieve bruikbare V0. Een negatieve marge is overbetaling tegenover die modelwaarde. De referenties 5%, 10%, 15% en 20% zijn kortingen op V0, geen rendementen of automatische extra koopvoorwaarden. Een korting op een onbruikbare modelwaarde maakt haar niet bruikbaar.

### A.10. Persoonlijke koopgrens en beslislogica

Los vóór de berekening q, houdgrens, verliesbudget en concentratiegrens op. Het
persoonlijke profiel begint op 10%, 5%, 4% en 10%. Een weggelaten norm erft de actuele
profielwaarde. Een expliciete houdgrens ligt tussen 0 en q, inclusief de grenzen.
`null` schakelt de houdgrens uit. De stressrol blijft expliciete modelinvoer.

Voor beide normen gelden dezelfde ontvangsten en gewichten:

```text
r      ∈ {q, houdgrens}
K_s(r) = Σ[t=1..H] D_s[t]/(1+r)^t + verkoop_s[H]/(1+r)^H
K(r)   = Σ[s] w_s × K_s(r)
```

K_s(q) is de persoonlijke modelprijs M(q) uit A.8 voor scenario s.
Normaliseer de vier niet-negatieve gewichten door hun positieve som. Bereken de gewogen
horizon-IRR uitsluitend uit de per tijdstip gewogen dividenden en de gewogen verkoop.
De grensafstand bij een bruikbare grens is K(r)/P0 − 1. Bij wijziging van alleen de
aankoopprijs blijven beleid, toekomstige inkoop- en uitgifteprijzen, aandelen en kasstromen gelijk.

**Onzekerheid en financierbaarheid.** Reken bij informatielacunes door voor zover de
invoer dat toelaat, ook bij beslissende onzekerheid (besluit Erwin, 2 december 2026).
Toon in analyse en rapport de beperking, de onderbouwing van eventuele schattingen
en welke conclusies standhouden. Ontbreekt essentiële invoer zonder bruikbare schatting,
laat alleen de afhankelijke uitkomsten open. Laat geen gewogen scenario weg om een
grens te kunnen berekenen.

Bij een vastgesteld ongedekt financierings- of buffertekort of een aangetoonde
convenantschending geldt A.6. Zolang de gekozen hoofdroute daardoor onuitvoerbaar
is, zijn K(q), K(houdgrens), de q-toets en de modelzone geblokkeerd met dezelfde reden.
Bij uitgeschakelde houdgrens blijven K(houdgrens) en de modelzone ‘niet van toepassing’.
Een blokkade gaat voor op de IRR. Alleen bij een actieve, ongeblokkeerde modelzone
geldt de volgende indeling.

- Bij een conditionele of ontbrekende IRR is de zone ‘conditioneel’ of ‘onbekend’, zonder handelingslabel.
- Bij een bruikbare, ongeronde gewogen IRR geldt **KOPEN** vanaf q, **HOUDEN** vanaf de houdgrens tot q en **VERKOPEN** onder de houdgrens.

De toets aan q blijft gelden als de houdgrens uitstaat.

Bereken het nominale verlies op het gekozen stresspad ook bij scenariogewicht nul.

```text
L = max(0, 1 − (Σ[t=1..H] D_stress[t] + verkoop_stress[H])/P0)
Maximale positie = min(verliesbudget/L, concentratiegrens)  bij L > 0
                 = concentratiegrens                        bij L = 0
```

Bij 4% verliesbudget en 10% concentratiegrens mag de positie bij 40% stressverlies
maximaal 10% van de portefeuille bedragen, bij 60% maximaal 6,67% afgerond.
Het werkelijke verlies kan groter zijn. De positielimiet verandert de koopgrens niet.

Bij een expliciete constante inflatie `pi` gelden de volgende aanvullende maatstaven:

```text
Reële_IRR       = (1+IRR)/(1+pi) − 1
Reële_ontvangst = Σ D[t]/(1+pi)^t + verkoop[H]/(1+pi)^H
Reëel_verlies   = max(0, 1 − Reële_ontvangst/P0)
```

Een inflatiepad defleert cumulatief tot het tijdstip van elke ontvangst.
Eindverlies meet de ontvangsten op het gekozen pad en laat tussentijdse koersdalingen buiten beschouwing.

De modelzone volgt de kasstromen en de normen. Het analistenadvies onderbouwt de plausibiliteit
en uitvoerbaarheid. De gebruikersbeslissing wordt afzonderlijk vastgelegd.

### A.11. Omgekeerde toets en gevoeligheden

#### Vereiste blijvende groei

Deze eenvoudige toets gaat vooraf aan het model van A.8. Zij gebruikt geen kapitaalkosten
per bedrijf en geeft geen economische waarde of prijsoordeel. Uit
`beurswaarde = kas × (1 + g) / (r − g)` volgt:

```text
y = kas na leases en rente / beurswaarde
g = (r − y) / (1 + y)
```

Toon g voor r = 7%, 8%, 9% en 10%, op de kas van het laatste jaar en op de gemiddelde kas.
Deze r is een verkenning, geen modelkapitaalkosten en geen persoonlijke norm q.
De toets veronderstelt eeuwige groei en een uitkering die de kas volgt. Zij vraagt
positieve kas. Ligt g boven de tienjaars risicovrije rente in de valuta van de kas, dan
volstaat deze vorm niet. Zij toetst niet of de groei te financieren is.

#### Winst over voor de vereiste groei

Deze toets legt de groei van hierboven naast wat de onderneming van haar winst overhield:

```text
overbleef = moederwinst − dividend − inkoop, per boekjaar
extra kapitaal per jaar = max(0, g) × kapitaal zonder kas aan het einde van het laatste boekjaar
```

De aanname is dat het kapitaal even hard groeit als de koers vraagt. De jaarcijfers meten dat
niet, dus het oordeel geldt alleen voor de gekozen r en het gekozen kasbedrag. Gebruik de winst
en niet de kas na investeringen: daarvan zijn de huidige investeringen al af.

Reken met grenzen. Een open betaling maakt wat overbleef hoogstens de winst min wat bekend is.
Rust het dividend op de aanname over de beginschuld, dan is de bovengrens die schuld hoger. Het
gemiddelde heeft alleen een ondergrens als elk jaar er een heeft. Het is genoeg als de ondergrens
van wat overbleef minstens de bovengrens van het bedrag is, en te weinig als de bovengrens eronder
ligt. Anders blijft het oordeel open. Een tekort kan uit kas of met leningen zijn betaald.

#### Omgekeerde toets met kapitaalkosten

Gebruik één onderbouwd pad zonder scenariogewichten. Los in het model van A.8
één onbekende op, bijvoorbeeld groei of marge, zodat V0 gelijk is aan P0.
Toon zoekinterval, vaste aannames, oplossing en terugrekening. Laat investeringen
en financiering meebewegen met de vereiste prestatie. Beoordeel de uitvoerbaarheid
volgens A.6. Meld het als geen oplossing binnen het interval bestaat.

De uitkomst geldt onder de gekozen aannames. Vergelijk haar eerst met de historie.
Reken daarna de eigen scenario’s vooruit met hetzelfde model voor het prijsoordeel.

Een variant vermeldt exact de gewijzigde velden, jaarwaarden, timing en eindfase; overige inputs blijven gelijk. Naast afzonderlijke gevoeligheden komt er een samenhangende, minder gunstige combinatie van de belangrijkste aannames. Waar materieel worden onderzocht: vertraagd herstel, langer hoge capex/verliezen, lagere uitgifteprijs, hogere kapitaalkosten met aangepaste eindwaarde, minder gunstige terminale groei/herinvestering, afwijkend cashbeleid en lagere realiseerbare verkoopwaarde.

Herbereken bij elke operationele of beleidswijziging de volledige brug, liquiditeitstoets en eindwaarde. Herbereken bij de persoonlijke beoordeling ook rendementen en koopgrens. Een gewijzigde groei krijgt passende investeringen; een zuivere kostenvariant mag opbrengsten gelijk houden als dat expliciet het experiment is.

### A.12. Doorgerekende voorbeelden

De voorbeelden hieronder staan los van elkaar en toetsen elk één onderdeel. Zij vormen geen bedrijfsdossier of koopadvies. Bedragen in voorbeeld 1 en 2 zijn in miljoenen euro; aandelen in miljoenen; prijzen en ontvangsten per aandeel in euro.

**Voorbeeld 1 — Eén jaar winst, cash en aandelen.** Openingsomzet 1.000, cash 120, schuld 100, aandelen 100, WC 100. Omzetgroei 5%; EBIT-marge 15% na D&A/SBC; belasting 25%; D&A 3%, SBC 2%, capex 5% en WC 10% van omzet. Schuld- en cashrente 5% en 2%. Aflossing 10; nieuwe schuld en externe emissie nul. SBC-uitgifte 1% van openingsaandelen, vrijwillige inkoop 10 tegen €20, payout 50%, dividendvloer nul, buffer 50, beleid vasthouden. Overige correcties nul; jaarultimo-transacties.

| Stap | Berekening | Uitkomst |
|---|---|---:|
| Omzet | 1.000 × 1,05 | 1.050 |
| EBIT | 1.050 × 15% | 157,5 |
| EBT | 157,5 − 100 × 5% + 120 × 2% | 154,9 |
| Belasting / NI | 154,9 × 25%; 154,9 − 38,725 | 38,725 / 116,175 |
| D&A / SBC / ΔWC | 1.050 × 3%; 1.050 × 2%; 105 − 100 | 31,5 / 21 / 5 |
| CFO | 116,175 + 31,5 + 21 − 5 | 163,675 |
| Cash-FCF / Cash-FCFE | 163,675 − 52,5; 111,175 − 10 | 111,175 / 101,175 |
| Eindschuld | 100 − 10 | 90 |
| Eindaandelen | 100 + 1 − 10/20 | 100,5 |
| Dividend / dividend per aandeel | 101,175 × 50%; 50,5875 / 100,5 | 50,5875 / 0,503358209 |
| Eindcash | 120 + 101,175 − 10 − 50,5875 | 160,5875 |
| Ruimte op jaarultimo | 160,5875 − 50 | 110,5875 |

De SBC-addback is fysieke cashlogica; de beloningslast werkt via de uitgifte door in het eigendom. De inkoop is geen extra ontvangst per aandeel. Jaarultimo-ruimte bewijst niet dat ieder kwartaal voldoende cash had.

**Voorbeeld 2 — Terminale eigenvermogenswaarde.** NI_norm[N] = 100 na rente en houdbare beloning, zonder cashrente; g = 2%, R_E = 12%, k_e van de analyse = 9%, eindaandelen 100, eindcash 80 en buffer 30. De duurzame financiering en cash-equivalente beloning zijn voor dit fictieve voorbeeld verondersteld onderbouwd.

```text
b_E = 0,02 / 0,12 = 1/6
NI[N+1] = 100 × 1,02 = 102
FCFE[N+1] = 102 × (1−1/6) = 85
TV_equity[N] = 85 / (0,09−0,02) = 1.214,285714286
P[N] = (1.214,285714286 + 80−30) / 100 = €12,642857143
P/FCFE_N = 1,02 / 0,07 = 14,571428571
P/E_N = 1,02 × (5/6) / 0,07 = 12,142857143
```

Schuld is al via rente en financieringsbasis verwerkt en wordt niet nogmaals afgetrokken. De eindcash van 80 wordt niet volledig toegevoegd: 30 blijft buffer.

**Voorbeeld 3 — H vóór N.** Een volledig uitgekeerde, vaste per-aandeelreeks heeft D[1..3] = [2; 2; 2], N = 3 en vanaf jaar 4 duurzame kasstroom 3 met daarna 2% groei. Ke is constant 10%; er zijn geen afzonderlijke cash- of schuldclaims. De sprong naar 3 is uitsluitend fictieve invoer voor deze rekentoets.

```text
TV[3] = 3/(0,10−0,02) = €37,50
V0 = 2/1,10 + 2/1,10² + (2+37,50)/1,10³ = €33,148009016
Bij H=2: P[2] = (2+37,50)/1,10 = €35,909090909
Controle: 2/1,10 + (2+35,909090909)/1,10² = €33,148009016
```

H verandert de verdeling tussen dividend en verkoop, niet V0. Hier bestaat 84,9955% van V0 uit de contante operationele eindwaarde; afzonderlijke financiële eindwaarde is nul.

**Voorbeeld 4 — Eén gewogen koopgrens.** De beurskoers is € 58 en de horizon is drie jaar.
Alle bedragen en gewichten zijn fictief. De financiering is uitvoerbaar.
De rendementseis is 10% per jaar en de houdgrens 5%.

| Scenario | Gewicht | Dividend jaar 1 / 2 / 3 | Verkoop na dividend | Contante waarde bij 10% |
|---|---:|---|---:|---:|
| Negatief | 15% | € 0 / 0 / 1 | € 35 | € 27,05 |
| Bescheiden tegenvaller | 25% | € 1 / 1 / 1 | € 55 | € 43,81 |
| Basis | 45% | € 2 / 2 / 2 | € 75 | € 61,32 |
| Positief | 15% | € 2 / 2 / 2 | € 95 | € 76,35 |

De gewogen ontvangsten per aandeel zijn € 1,45, € 1,45 en € 68,60 inclusief
verkoop. Volgens A.10 is K(r) = 1,45/(1+r) + 1,45/(1+r)² + 68,60/(1+r)³.
Dit geeft een koopgrens van **€ 54,06** en een houdgrens van **€ 61,96**.
Bij € 58 bedraagt de jaarlijkse IRR van deze ontvangsten **7,39%**.
De modelzone is **HOUDEN**. Het basisscenario alleen zou de koopnorm halen.

**Voorbeeld 5 — Liquiditeitsclassificatie.** Cash 25 en vereiste buffer 30 betekent ruimte −5: buffertekort, geen directe negatieve bankstand. Cash −5 betekent een ongedekt financieringstekort van 5. Als dat tekort in het tweede kwartaal ontstaat en het jaar eindigt met cash 20, blijft de financiering zonder expliciete maatregel ongedekt; positieve eindcash wist het kwartaaltekort niet uit.

### A.13. Financiële samenhang

Reken met ongeronde bedragen. Een afrondingsverschil is geen financiële tekortmarge.

| Controle | Te verifiëren eigenschap |
|---|---|
| Jaarbrug | Cash, schuld en aandelen sluiten; geen dubbele rente, cash, schuld, SBC of inkoop |
| Subperioden | Iedere stroom sluit aan op A.4, inclusief eenmalige verwerking van elke leasebetaling. Minimumruimte en oorzaak blijven zichtbaar. |
| Terminal | N/N+1, herinvestering, beloning, schuld, buffer en aandelen sluiten aan; k > g |
| Waarde en horizon | PV van uitkeringen tot H plus vervolgwaarde sluit op dezelfde economische basis; uitsluitend H wijzigen laat V0 gelijk |
| Rendement en koopgrens | K(IRR) reproduceert P0 voor de gewogen ontvangsten. Bij P0 = K(q) is de gewogen IRR gelijk aan q. Hetzelfde geldt voor de actieve houdgrens. |
| Normscheiding | Alleen q wijzigen verandert economische V0/P[H] niet; kapitaalkostenwijziging herberekent de passende eindfase |
| Prijsinvariantie | Alleen P0 wijzigen verandert bedrijfsprognose, financiering en toekomstige inkoop-/uitgifteprijzen niet |
| Dubbele route | Bij FCFF én FCFE worden financiering, belasting, claims en beleid eerst gelijkgetrokken; verschillen worden verklaard, geen geforceerde gelijkheid |
| Geldigheid | De gevolgen uit A.6 en A.10 blijven zichtbaar. Een informatielacune op zichzelf blokkeert geen berekenbare uitkomst. |

### Aanvullende maatstaven

| Maatstaf | Betekenis |
|---|---|
| Gewogen horizonrendement en prijsgrenzen | Alleen ontvangsten tot H en verkoop op H, met de gewichten en geldigheidsvoorwaarden uit A.10. |
| Modelzone en q-toets | Ongeronde IRR, A.10-statusvoorrang. |
| Grensafstanden | K(r)/P0 − 1 bij bruikbare K(r) en positieve P0. |
| Netto uitkeringsrendement | Dividend per aandeel/P0 plus (bruto inkoop − uitgifte)/beurswaarde. Inkoop is het bruto transactiebedrag. Uitgifte: emissie tegen geld als geplaatste aandelen × uitgifteprijs, aandelenbeloning als aan personeel geleverde aandelen × beurskoers op de leveringsdatum, kasbeloning nul. Elke transactie telt eenmaal, ook een nul vraagt een bron. Dividend, inkoop en uitgifte hebben dezelfde jaarperiode en grondslag, met een bron uiterlijk op de koersdatum van P0. Beurswaarde heeft een bron en geldt op die koersdatum. |
| Historische maatstaven | Boekjaren uit de analyseperiode. EBIT-marge bij positieve omzet, EBITDA en cash-FCF bij aanwezige bijbehorende posten. Multiples en bandbreedte volgen A.7. |
| Waarde en normverkoop | Gewogen V0 uit de economische paden, vereiste verkoop met vaste dividenden en terminale verkoop op H. Totaalrendement op P0 zonder herbelegging. |
| Waarderingscurve | Schaalfactor 0,05 tot en met 10. De factor schaalt per scenario de operationele verkoopwaarde per aandeel op H (de gekozen verkoopwaarde minus de netto brug). De netto brug voor kas en claims, de dividenden en de scenariogewichten blijven vast. |
| Rente, CAPM en historische alternatieven | Bronnen, valuta en peildatum uiterlijk op de analysepeildatum. Vóór kosten en belasting. Vaste risicovrije rente in beleggersvaluta voor H. Brede index met aaneengesloten jaarlijkse totaalrendementen, H-jaarsvensters en p10/p90 vanaf 30 niet-overlappende vensters. Bij valutaverschil dient de reeks uitsluitend als context. |
| Percentielband historische alternatieven | Bewaar het aantal niet-overlappende vensters ⌊jaren/H⌋. Vanaf 30 daarvan p10 en p90 over alle rollende H-jaarsvensters met de bestaande interpolatie; daaronder beide leeg met het aantal in de beperking. Min, max, gemiddelde en verliesfrequentie blijven op de rollende reeks. |
| Gewicht verliesscenario’s | Som van de genormaliseerde gewichten van scenario’s met negatieve IRR. De historische verliesfrequentie is het aandeel H-jaarsvensters met negatief rendement. |

De historische marge bevat ook eventuele eenmalige posten. Onderbouw een schatting van de onderliggende marge afzonderlijk.

Per boekjaar: historische operationele marge, omzetgroei tegen het direct voorafgaande boekjaar en
nettoschuld/EBITDA op balansdatum; per analyse: kasrendement J1 (FCFE van Basis in jaar 1 op
P0 × openingsaandelen). Ontbrekende invoer, geen voorgaand jaar, EBITDA ≤ 0 of een
niet-positieve noemer geeft status ‘niet van toepassing’ met reden.

**Rekenkundige aansluiting bewijst alleen consistentie.** Een sluitende horizonidentiteit, een ingevulde rationale of een geslaagde test bewijst geen plausibel herstel, beschikbare financiering of realiseerbare eindmultiple. Economische onderbouwing en numerieke controles krijgen afzonderlijke beoordelingen.
