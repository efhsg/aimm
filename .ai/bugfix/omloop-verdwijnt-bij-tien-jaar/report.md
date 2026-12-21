# Bij 10 jaar verdwijnen bekende reeksen uit de rendementskaart

## Symptoom

Open **Verdienkracht** voor Shell en wissel van **5 jaar** naar **10 jaar**.
Sinds [stap 09g](../../features/.archive/09g-bedrijfsresultaat/implementation/report.md)
toont de vijfjaarsgrafiek rendement, operationele marge en omloop. Bij tien jaar
blijft alleen de marge over. De legenda noemt nog alle drie. De belegger kan
daardoor moeilijker zien hoe marge en omloop samen het rendement bepalen.

Na Loop #71 op `main` (`a0ea38c`) zijn de analyse-uitkomsten van tien reguliere
ondernemingen uit de bronselectie `loop-65` opnieuw berekend en is de weergavecode
gecontroleerd. Bij **5 jaar** hebben alle tien drie lijnen. De tabel toont wat
bij **10 jaar** overblijft.

| Ondernemingen | Zichtbare lijnen |
|---|---|
| Shell, Ahold Delhaize, Heineken, ASML | Alleen marge |
| TotalEnergies, Airbus | Geen |
| Apple, Alphabet, Nike, Genuine Parts | Alle drie |

## Oorzaak

[Analyse](../../../backend/aimm/analyse/kerncijfers.py#L139) maakt alleen een
index als de waarde in het eerste getoonde jaar positief is.
[Rapportage](../../../frontend/app/verdienkracht/rendement.tsx#L173) tekent
alleen geïndexeerde reeksen, terwijl de legenda alle maten noemt.
Bij Shell ontbreekt het gemiddeld aangewend kapitaal in 2019 en 2020.
Bij Airbus en TotalEnergies is bovendien de marge in het eerste jaar negatief.

## Gewenst gedrag

- Houd alle bekende waarden zichtbaar, ook nul en verlies. Laat ontbrekende
  jaren leeg en onderbreek de lijn. Toon de waarden zelf of vermeld voor
  onderling vergeleken indexlijnen één gemeenschappelijk basisjaar.
- Laat kaartkop, formule en legenda aansluiten bij de getoonde gegevens.
  Beperk de legenda tot de getekende reeksen met hun werkelijke begin- en
  eindjaar. Leg dezelfde beperking één keer uit. Gebruik bij één lijn met
  vaststaande waarden een doorgetrokken lijnstijl.
- Behoud de jaarcijfers en de bestaande voorwaarden voor de bijdrage van marge
  en omloop. Een ander basisjaar voor de grafiek verschuift het begin van de
  gekozen periode niet.

De eerdere Shell-proef met alleen omzet op de kaart **Jaarcijfers** is na 09g
vervallen. Die kaart blijft buiten deze reparatie.

## Acceptatie

Wissel in **Verdienkracht** van **5 jaar** naar **10 jaar** en terug.
Bij **5 jaar** blijven de bestaande lijnen en waarden behouden. Bij **10 jaar**
kan de belegger het volgende aflezen.

1. **Shell** — De marge blijft zichtbaar vanaf 2019, inclusief −14,1% in 2020.
   Alleen rendement en omloop ontbreken in 2019–2020. Over 2021–2025 zijn
   beide reeksen afleesbaar, met rendement van 7,3% naar 9,5% en netto-omzet
   per 100 aangewend kapitaal van 85,1 naar 91,9. Er staat geen verdeling van
   de rendementsverandering over 2019–2025.
2. **Ahold Delhaize** — De marge begint in 2020, rendement en omloop in 2021.
3. **Airbus** — De marge loopt van −1,3% in 2020 tot 7,8% in 2025.
   Rendement en omloop zijn alleen zichtbaar voor 2021 en 2022. De legenda
   noemt die jaren in plaats van twee lege eindpunten.
