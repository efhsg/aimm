# De winststroom telt door afronding niet zichtbaar op en verbergt een post van nul

## Symptoom en bronproef

Twee bevindingen uit de review van [De winst als stroom](../../features/.archive/winststroom/spec.md),
AIMM #277 op 28 december 2026 (R1-F1 en R1-F2). Beide zijn door de reviewer gemeld op de
leveringen uit de gedeelde broncache; ze zijn niet opnieuw nagerekend.

1. **Afronding.** Bij ASML 2025 toont de stroom in miljoenen EUR 12.054 + 440 − 2.162 − 118.
   Dat is 10.214, terwijl de getoonde groepswinst 10.213 is. Elk bedrag is apart afgerond. De
   tabel onder *Bekijk bedragen* rekent met volledige precisie en sluit wel.
2. **Een post van nul.** Sligro meldt over 2023 een winstbelasting van nul. De stroom toont
   alleen positieve en negatieve bijdragen, dus de post verdwijnt zonder uitleg. Pas de tabel
   laat zien dat het bedrag vaststaat.

De belegger kan de stroom daardoor niet in het beeld narekenen, en leest een ontbrekende
stroom als een ontbrekend gegeven.

## Gewenst gedrag

De bedragen bij de stroom tellen zichtbaar op tot de getoonde groepswinst, of de kaart zegt
dat het verschil afronding is. Een gerapporteerde post van nul blijft zichtbaar als bedrag,
zonder band, zodat duidelijk is dat zij vaststaat en niet ontbreekt.

## Acceptatie

1. Open ASML op **Verdienkracht**, 5 jaar, kies 2025. De bedragen bij de stroom tellen op tot
   de getoonde groepswinst, of de kaart noemt het afrondingsverschil.
2. Open Sligro, kies 2023. De winstbelasting staat erbij met het bedrag nul.
3. Shell 2021–2025 blijft gelijk aan de bronproef van de spec.
