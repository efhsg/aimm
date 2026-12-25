# Twee aandelen naast elkaar

**Status:** accepted

## Resultaat

**Is dit bedrijf beter of goedkoper dan het alternatief dat ik zelf kies?**

AIMM vergelijkt een aandeel nu alleen met zijn eigen verleden. Na deze stap zet ik
twee aandelen uit **Mijn aandelen** naast elkaar, met dezelfde maatstaven voor
kwaliteit en prijs. Bij elk getal zie ik de periode en het voorbehoud.

Ahold Delhaize en Walmart hebben bijna dezelfde marge: 3,8% en 4,2%. Walmart
verdient veel meer op zijn kapitaal: 17,5% tegenover 10,6%. Dat zie ik op geen
van beide eigen pagina's.

Alle cijfers komen uit de uitkomsten die AIMM al heeft opgeslagen. Er is geen
nieuwe bron en geen nieuwe berekening nodig.

Vóór deze stap herstelt Analyse afzonderlijk het voorbehoud bij rendement
wanneer deelnemingswinst buiten het afgeleide bedrijfsresultaat blijft maar
de deelnemingen wel in het aangewende kapitaal kunnen zitten. De rendementen
blijven gelijk.

## Wat ik zie

**Kiezen.** In de kop van een aandeel staat **Vergelijk met…**. Ik kies een ander
aandeel uit Mijn aandelen. De vergelijking heeft een eigen adres, zodat ik haar
kan bewaren en met de terugknop kan verlaten.

**Eén tabel met twee kolommen.** Boven elke kolom staan de naam, het einde van het
laatste boekjaar, de verslaggevingsgrondslag, de verslagvaluta en de koersdatum.

| Groep | Reguliere onderneming | Bank |
|---|---|---|
| Kwaliteit | Operationele marge en rendement op aangewend kapitaal: laatste jaar en gemiddelde. Kas na leases en rente / groepswinst | Kostenratio en rendement op eigen vermogen: laatste jaar |
| Groei | Omzet, bedrijfsresultaat, groepswinst en winst per aandeel | Geen |
| Prijs | Koers / winst op de jaarwinst en op de gemiddelde winst. Kasrendement | Koers / boekwaarde, rendement op boekwaarde, koers / winst |

Bij twee verzekeraars gelden de kerncijfers van hun eigen pagina's op dezelfde
manier.

- **Vijf boekjaren.** Elke kolom gebruikt de laatste vijf boekjaren van dat
  bedrijf, zoals op de eigen pagina. Er is geen periodekeuze. De einddatum telt,
  niet het jaartal: Walmarts boekjaar 2026 eindigt op 31 januari 2026, een maand
  na boekjaar 2025 van Ahold Delhaize.
- **Voorbehoud bij het getal.** Geschat, afgeleid, "minstens", "hoogstens",
  "vóór leasebetalingen" en een open conclusie staan direct bij het getal, met
  dezelfde woorden als op de eigen pagina. Verwijst een tegel naar een kaart,
  dan lees ik de reden voor het voorbehoud al in de vergelijking.
- **Ontbreekt een getal**, dan staat er waarom. De andere kolom blijft staan.
- **Doorklikken.** Elk getal leidt naar de kaart op de eigen pagina, met
  **Herkomst**.
- **Telefoon.** Per maatstaf staan beide getallen onder elkaar, met de naam van
  het bedrijf erbij. Er verdwijnt niets.

**IFRS naast US GAAP.** Bij twee reguliere ondernemingen met een verschillende
grondslag staat boven de tabel: "Onder US GAAP zit de rente op operationele leases
in de bedrijfslasten, onder IFRS niet. Marge en rendement van het bedrijf onder
IFRS vallen daardoor hoger uit dan bij gelijke regels."

**AIMM trekt geen conclusie.** Er is geen winnaar, score, rangorde, kleur of
berekend verschil. Ik kies zelf welk bedrijf vergelijkbaar is.

## Wanneer iets open blijft

| Situatie | Wat ik zie |
|---|---|
| Verschillende financiële modellen, zoals een bank en een winkelketen | Geen tabel, wel de reden en de keuze voor een ander aandeel |
| Nog geen jaarcijfers | "Open eerst Verdienkracht", met een link |
| Geen passende opgeslagen prijs | "Open eerst Prijs", met een link. De rijen voor kwaliteit en groei blijven staan |
| Verschillende koersdatums | Beide datums boven de kolommen |
| Een melding over verouderde of ontbrekende jaarcijfers | Dezelfde melding als op de eigen pagina, bij het juiste bedrijf |

## Uitgangspunt

De stap raakt alleen Rapportage. Zij leest per aandeel de opgeslagen uitkomst van
Verdienkracht en Prijs. Openen haalt niets op, rekent niets na en wijzigt geen
opgeslagen uitkomst. Er zijn geen regels per onderneming.
Volg het [ontwerp van AIMM](../../../docs/ontwerp/design.md); de bouwer werkt het bij.

## Bronproef

Op 25 december 2026 berekend uit de leveringen in de gedeelde broncache, over de
laatste vijf boekjaren.

| | Ahold Delhaize | Walmart | Shell | TotalEnergies |
|---|---|---|---|---|
| Einde laatste boekjaar | 28-12-2025 | 31-01-2026 | 31-12-2025 | 31-12-2025 |
| Grondslag | IFRS | US GAAP | IFRS | IFRS |
| Marge, laatste jaar | 3,8% | 4,2% | 10,3%, afgeleid | 11,7%, afgeleid |
| Marge, gemiddeld | 3,8% | 4,1% | 11,1% | 14,1% |
| Rendement, laatste jaar | 10,6% | 17,5% | 9,5%, afgeleid | 10,8%, afgeleid |
| Rendement, gemiddeld | 10,1% | 16,5% | 11,3% | 15,3% |
| Kas / groepswinst | 93% | 74% | 105%, geschat | 112%, conclusie open |
| Groei omzet | +22,2% | +24,5% | +2,1% | −1,2% |
| Groei bedrijfsresultaat | +6,7% | +15,0% | +23,8% | −10,1% |
| Groei groepswinst | +0,8% | +59,8% | −12,2% | −18,4% |
| Groei winst per aandeel | +15,2% | +68,2% | +16,7% | −2,4% |

- **TotalEnergies.** AIMM kan de leasebetalingen en de betaalde rente niet
  afzonderlijk vaststellen. Daardoor blijft de conclusie over kas tegenover winst open.
- **Shell en TotalEnergies.** Bij beide bedrijven blijft deelnemingswinst buiten
  het afgeleide bedrijfsresultaat. Het aangewende kapitaal kan die deelnemingen wel bevatten.
  Dat beperkt de vergelijking met een bedrijf dat dezelfde activiteiten zelf uitvoert.
  Voor TotalEnergies volgt dit uit de [bronproef van stap 09f1](../.archive/09f1-strategieen-bedrijfsresultaat/implementation/report.md)
  en de IFRS-uitsplitsing. Analyse meldt dit voorbehoud nu alleen bij Shell.
- **Banken, 2025.** ING heeft een kostenratio van 54,6% en een rendement op eigen
  vermogen vóór belasting van 17,9%. Bij ABN AMRO is dat 64,4% en 11,6%.
- **Codeversie.** De proef draaide op de aanwezige image `aimm-api:latest`. Of die
  gelijk is aan `main`, is niet gecontroleerd.
- **Niet beproefd.** De prijsrijen, want koersen staan niet in de broncache.
  Verzekeraars zijn ook niet beproefd.

## Acceptatietest eigenaar

Zet de zes aandelen in **Mijn aandelen** en open bij elk eenmaal **Prijs**.

1. **Ahold Delhaize en Walmart.** De getallen zijn gelijk aan de bronproef. Ik zie
   beide einddatums en de zin over IFRS en US GAAP.
2. **Shell en TotalEnergies.** Zonder door te klikken zie ik waarom 112% niet
   aantoonbaar beter is dan 105%. Bij beide rendementen (9,5% en 10,8%) lees ik
   waarom deelnemingen de vergelijkbaarheid beperken. Dezelfde uitleg staat op
   beide eigen pagina's onder **Verdienkracht**. Bij Shell zie ik een hogere
   winst per aandeel naast een lagere groepswinst.
3. **ING en ABN AMRO.** Ik zie de maatstaven voor banken en geen marge of
   kasrendement.
4. **Ahold Delhaize en ING.** Er is geen tabel. Ik lees waarom.
5. **Prijs.** De prijsrijen van Ahold Delhaize en Walmart zijn gelijk aan die op
   hun eigen tabblad Prijs, met dezelfde koersdatum.
6. Bekijk de eerste vergelijking op een telefoon. Alle getallen en voorbehouden
   zijn leesbaar.

Bij een nieuwer jaarverslag gelden de cijfers van de eigen pagina.

## Buiten deze stap

- Een sectorgemiddelde of een automatische keuze van concurrenten.
- Meer dan twee aandelen, een grafiek of een opgeslagen vergelijking.
- Koers / winst over de laatste twaalf maanden: die bestaat niet voor elk
  Europees aandeel.
- De vergelijking in het cijferpakket of in een gesprek.
- Rentedekking. Die staat al op de eigen pagina onder **Weerbaarheid**.
