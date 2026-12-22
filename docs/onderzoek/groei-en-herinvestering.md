# Praktijkproef Groei en herinvestering

Aanvulling op [stap 09](../../.ai/features/.archive/09-groei-en-herinvestering/spec.md).
Peildatum 19 december 2026 UTC. Gebruik de geconsolideerde SEC- en ESEF-jaarstukken.
Bedragen in miljoenen van de vermelde valuta. De controles over drie jaar hieronder
zijn deelberekeningen binnen de bestaande keuze voor vijf of tien jaar.

## Uitvoering

Controleer eerst Shell, Ahold Delhaize en Apple volgens de acceptatietest.
Open daarna de zeven ondernemingen hieronder. Vergelijk onder **Van winst naar kas**
de regel **Bruto investeringen** en de bronposten bij **Bekijk bedragen**.
Controleer voor stap 09 apart of de afschrijvingen op dezelfde activa, groep,
periode en valuta slaan. Beoordeel dit ook bij ontbrekende ROCE of vrije kasstroom.
Een bedrag in de toelichting kan een deelpost zijn. Alleen een volledig paar telt
mee voor het verschil en voor alle drie de gemiddelden.

| Onderneming | Valuta | 2023 | 2024 | 2025 | Wat de bedragen voorstellen |
|---|---|---:|---:|---:|---|
| Disney | USD | 4.969 | 5.412 | 8.024 | Bruto kasinvesteringen |
| Johnson & Johnson | USD | 4.543 | 4.424 | 4.832 | Materiële aankopen van de groep, volledig totaal onzeker |
| Sanofi | EUR | 2.906 | 3.195 | 3.538 | Brede aankooppost van de voortgezette activiteiten |
| Nike | USD | 969 | 812 | 430 | Bruto kasinvesteringen |
| Air Liquide | EUR | 3.393,4 | 3.525,1 | — | Bruto kasinvesteringen, levering eindigt in 2024 |
| TotalEnergies | USD | 17.722 | 14.909 | 16.953 | Bruto kasinvesteringen |
| Airbus | EUR | 3.051 | 3.669 | 3.964 | Gecombineerde aankoopregel, volledigheid onzeker |

Een latere herziene publicatie kan de bedragen veranderen. Controleer dan eerst
de bron, verslagperiode en consolidatiekring.

## Drie controles op de afbakening

### Disney — financiële leases

In SEC-indiening `0001744489-25-000155` geeft de XBRL-segmenttabel
`CapitalExpendituresDepreciationAndAmortizationBySegmentTableTextBlock`
voor 2025 in totaal 1.155 + 3 + 5.271 + 1.158 + 437 = 8.024. Controleer
dezelfde groepsbetaling in `PaymentsToAcquirePropertyPlantAndEquipment`.
De latere indiening `0001744489-26-000066` toont twee segmenten samen.
Tel een segment en zijn geografische uitsplitsing nooit allebei mee.
Sluit beleggingen en overnames uit. Voor 2022 vermeldt de geselecteerde
opgave de operationele kasstroom van voortgezette activiteiten en een
investeringssaldo voor de groep. Controleer de grondslag vóór aftrek.

De afschrijvingen in 2025 bedragen 3.859 op materiële activa en 1.467 op
immateriële activa, samen 5.326. De afschrijving op gebruiksrechten van 23 in
`FinanceLeaseRightOfUseAssetAmortization` verschilt van de aflossing van 46.
De leasenoot plaatst de gebruiksrechten onder overige activa. Zij bewijst op
zichzelf niet of de 23 in de 3.859 zit. Laat het verschil open zolang die
aansluiting ontbreekt. Houd ook afschrijving op filmrechten buiten een
vergelijking met alleen de parken, resorts en overige materiële activa.

### Johnson & Johnson — Kenvue

In SEC-indiening `0000200406-26-000016` bevestigt de segmenttabel de splitsing
van 2023. De groep meldt 4.543 materiële investeringen en 7.486 afschrijvingen.
Daarin zitten 162 en 383 voor beëindigde activiteiten
(`CapitalExpenditureDiscontinuedOperations` en
`DisposalGroupIncludingDiscontinuedOperationDepreciationAndAmortization`).
De resterende bedragen zijn 4.381 en 7.103. Dit is een controle op de
activiteiten. Het bedrag van 7.103 omvat ook immateriële afschrijvingen. Een aftrek van
7.103 van alleen 4.381 zou verschillende soorten activa vergelijken.
De kasstroomstaat vermeldt bovendien een afzonderlijke betaling van 470 voor
aangekocht lopend onderzoek. Stel eerst vast welk deel als actief is verwerkt.
Laat het volledige verschil open en behoud de afzonderlijke materiële aankoop.

### Sanofi — Opella

Gebruik ESEF `549300E9PC51EN656011-2025-12-31-ESEF-FR-0`, noten D.3,
D.4 en D.36 (f-922, f-923, f-924, f-974). De bedragen in de tabel staan
onder `CashFlowsFromUsedInInvestingActivitiesContinuingOperations`.
De regel voor de hele groep bevat ook beëindigde activiteiten en de verkoop.
Trek 3.538 dus niet af van de operationele groepskasstroom.
De mutatiestaten geven in 2025 977 afschrijvingen op materiële activa in
eigendom en 1.924 op immateriële activa. De gebruiksrechten staan apart.
Controleer de toerekening van beide bedragen aan de voortgezette activiteiten
vóór vergelijking. In de toelichting op software zijn in 2023 en 2024 ook
kosten van beëindigde activiteiten zichtbaar. Een groepsbedrag of een saldo
inclusief bijzondere waardeverminderingen volstaat niet.

## Vier aanvullende controles

- **Nike** — SEC `0000320187-25-000047`. De 775 in 2025 is een gecombineerd
  bedrag voor afschrijvingen en uitputting. De uitsplitsing naar segment
  bewijst geen uitsplitsing naar activasoort. Gebruik 775 niet automatisch
  als vervanging voor de materiële aankopen van 430.
- **Airbus** — ESEF `MINO79WLOO247M1IL051-2025-12-31-ESEF-NL-0`.
  Bewaar de aankoopregel. Een andere betaalregel verwijst ook naar overige
  langlopende activa. Controleer op aanvullende aankopen. De mutatiestaten
  in noten 19 en 20 (reg-ix-532) combineren afschrijvingen en bijzondere
  waardeverminderingen en bevatten gebruiksrechten. Laat de schatting open
  zonder sluitende uitsplitsing.
- **TotalEnergies** — ESEF `529900S21EQ1BO4ESM68-2025-12-31-ESEF-GB-0`
  en de Franse publicatie. Controleer de aankoop onder de uitgaande
  investeringskasstromen. Beleggingen, overnames en verstrekte leningen
  vallen erbuiten. De 13.312 in noot 5.3 bevat ook waardeverminderingen en
  minerale belangen. Deze post is geen zelfstandige vervangingsschatting.
- **Air Liquide** — ESEF `969500MMPQVHK671GT54`, Franse publicaties van 2023
  (f-364) en 2024 (f-360). Gebruik in noten 11.2 en 12.2 de kolom
  *Amortissements de la période*. De kolom voor waardeverminderingen valt
  erbuiten. Noot 12.1 sluit gebruiksrechten uit van de betaalde investeringen.
  Noot 4.5 verrekent ook vrijgevallen subsidies. De afschrijving vóór die
  verrekening past het best bij bruto kasinvesteringen. Een passende directe
  XBRL-post gaat voor. Spreekt de mutatiestaat haar tegen, dan blijft de schatting
  open. De tabel hieronder is een controlewaarde, geen verplichte uitkomst.

| Air Liquide, EUR | Investeringen | Materieel + immaterieel − gebruiksrechten | Geschatte vervanging | Verschil |
|---|---:|---|---:|---:|
| 2022 | 3.273,0 | 2.270,1 + 203,8 − 238,6 | 2.235,3 | 1.037,7 |
| 2023 | 3.393,4 | 2.286,3 + 204,4 − 239,3 | 2.251,4 | 1.142,0 |
| 2024 | 3.525,1 | 2.310,9 + 203,1 − 239,7 | 2.274,3 | 1.250,8 |
| Gemiddeld | 3.397,2 | | 2.253,7 | 1.143,5 |

Hetzelfde bedrag van 3.273 in 2022 heeft een Engelse en Franse XBRL-naam.
Controleer dat beide publicaties aantoonbaar dezelfde aankoop omvatten,
beide vindplaatsen zichtbaar blijven en het bedrag één keer meetelt.
Het positieve verschil is verenigbaar met uitbreiding én duurdere vervanging.
Het meet geen rendement op groei.
