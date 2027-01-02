# Nederlandse DEGIRO-exports voor Mijn aandelen

## Wat de bronproef aantoont

De aantallen per ISIN sluiten zonder verschillen aan op de onafhankelijke portefeuilleoverzichten van
31 december 2025 en 31 december 2026. Dezelfde uitkomst volgt bij verwerking van de overlappende
transactieoverzichten met behoud van het aantal uitvoeringen per bestand. Dit is een lokale controle
van de invoer voor [stap 3](../../.ai/features/.archive/mijn-aandelen-degiro-csv/spec.md). De onafhankelijke
[proef in AIMM](../../.ai/features/.archive/mijn-aandelen-degiro-csv/report.md) bevestigt die uitkomst.

## Proef op de geaccepteerde versie

In AIMM #352 is de import op `0b8a782c` afzonderlijk gecontroleerd met de vier exports en de
drie portefeuillebestanden. De monitor gebruikte de functies voor controle en bevestiging
in een eigen database en draaide de transacties na vergelijking terug. De ISIN’s waren
vooraf geregistreerd, met proefnoteringen waar de gedeelde cache geen notering leverde.
De browserproef voor het kiezen van een notering gebruikte fictieve invoer.

Het voorstel en de opgeslagen aantallen per ISIN klopten voor beide jaareinden, ook met
één vooraf handmatig geboekte en daarna gekoppelde uitvoering. Annuleren liet de historie
intact. Herimport in omgekeerde volgorde gaf nul nieuwe boekingen. Op een tweede rekening
was de overlap zichtbaar. Kosten inclusief AutoFX, dividend en de twee belastingmutaties
sloten aan op de bronregels. Alleen de betekenis van ‘Kapitaalsuitkering’ bleef open.

## Tegenboekingen bij een aandeel

Bij [AIMM #379](../../.ai/bugfix/.archive/tegenboekingen-herkennen/report.md) is de
overgang apart beproefd met de gepseudonimiseerde exports. Op `c26df395` bleven de
twee tegengestelde kapitaalsuitkeringen open. De op `e8d2c732` uitgeleverde analyse
verklaarde beide bij controle zonder bestanden. Na bevestiging waren beide bronregels
bewaard en alle boekingen ongewijzigd, inclusief het afzonderlijke bijzondere dividend.
Herimport in omgekeerde bestandsvolgorde gaf geen nieuwe boekingen of open vragen.
Beide jaarstanden sloten aan.

De herkenning vereist een ISIN uit de bron. Twee lege omschrijvingen kunnen bij
overeenkomstige overige kenmerken ook een paar vormen. Dit kwam alleen voor in
een nagebootste proef van de review.

## Beginposities uit het portefeuilleoverzicht

Sinds [AIMM #366](../../.ai/features/.archive/beginposities-uit-portefeuille/report.md)
kan één portefeuilleoverzicht samen met de exports of afzonderlijk worden ingelezen.
Vul bij **Stand aan het einde van** de datum van dat overzicht in. De controledatum
kan later liggen. Op de importcode van `029390a9` zijn de drie overzichten afzonderlijk
beproefd met proefnoteringen voor de echte ISIN’s in een eigen testdatabase. Alle
aantallen klopten voor en na bevestiging. Herimport leverde geen nieuwe boekingen op.
Ook de beginstand van eind 2024 samen met één transactieoverzicht en beide
rekeningoverzichten gaf de juiste standen eind 2025 en 2026.

## Invoer

De proef gebruikte twee Nederlandse transactieoverzichten en twee rekeningoverzichten van dezelfde
opgegeven rekening. Het ene paar bestrijkt 2026. Het andere bevat de eerdere historie vanaf 2025
en overlapt het eerste tot en met november 2026. De opgegeven peildagen horen bij de afzonderlijke
portefeuillebestanden. De CSV-koppen bevatten geen periode, peildatum of rekeningnummer. De eerste
en laatste regel bewijzen de grenzen niet. Bevestig de rekening per bestand.

De controle gebeurde buiten Git, broncache en Duiding. Dezelfde orderreferentie kreeg in alle
bestanden dezelfde fictieve UUID. De koppen, lege velden, volgorde en alle andere velden bleven
gelijk. De onderstaande gegevens beschrijven de indeling en de uitkomsten van de controle.

## Waargenomen indeling

UTF-8, komma als scheidingsteken, decimale komma in getallen, datum in dag-maand-jaar met vier
jaarcijfers en tijd in uren en minuten. Lees CSV met aanhalingstekens en behoud ook kolommen
zonder naam. De twee orderkolommen verschillen in hoofdlettergebruik.

| Overzicht | Kolomkoppen in volgorde, met lege koppen tussen de komma's |
|---|---|
| Transacties | `Datum,Tijd,Product,ISIN,Beurs,Uitvoeringsplaats,Aantal,Koers,,Lokale waarde,,Waarde EUR,Wisselkoers,AutoFX Kosten,Transactiekosten en/of kosten van derden EUR,Totaal EUR,Order ID` |
| Rekening | `Datum,Tijd,Valutadatum,Product,ISIN,Omschrijving,FX,Mutatie,,Saldo,,Order Id` |
| Portefeuille | `Product,Symbool/ISIN,Aantal,Slotkoers,Lokale waarde,,Waarde in EUR` |

Bij Koers en Lokale waarde staat de valuta rechts van het bedrag. Bij Mutatie en Saldo staat het
bedrag rechts van de valuta. Alleen de mutatie is een geldbeweging. Het portefeuilleoverzicht
dient uitsluitend als onafhankelijke stand voor de proef.

## Herhaalbare controles op de oorspronkelijke invoer

1. Neem de aantallen per ISIN op 31 december 2024. Tel de getekende aantallen uit het
   transactieoverzicht van 2025 erbij en vergelijk met 31 december 2025. Herhaal voor 2026 met
   de bevestigde stand van 2025. Vergelijk over de vereniging van de ISIN's. Beide controles
   geven nul verschillen. De regels zonder ISIN en zonder aantal leveren geen stukken.
2. Vergelijk in het overlappende tijdvak de volledige CSV-regels per soort overzicht, met hun
   multipliciteit. In beide overzichten komen de overlappende regels overeen. Neem per identieke
   regel de hoogste frequentie uit beide bestanden voor deze proef. Ook vanuit 2024 volgt dan
   exact de eindstand van 2026. Dit bewijst de aansluiting van deze bestanden. Voor gewijzigde
   regels of gelijke deeluitvoeringen is de ordercode alleen onvoldoende bewijs.
3. Vergelijk de ingevulde orderreferenties tussen handel en rekening. De verzamelingen komen
   overeen. Per order is het ISIN terug te vinden. De koopprijs maal het aantal is de lokale
   afschrijving vóór kosten. De som van Waarde EUR, AutoFX Kosten en de transactiekosten met
   hun eigen teken is Totaal EUR en is gelijk aan de eurobewegingen van de order. Dezelfde
   transactiekosten zijn ook als rekeningmutatie herkenbaar en tellen één keer. De geldkant
   levert geen extra stukken.
4. Controleer Dividend en Dividendbelasting op ISIN, boekingsdatum, tijd, valutadatum en valuta.
   Bij de inhouding is daarmee één positieve dividendregel te vinden. Er is ook een even grote
   tegengestelde belastingmutatie. Behoud beide bronregels en hun teken. De twee belastingmutaties
   heffen elkaar op. Een blijvende netto-inhouding is in dit geval niet aangetoond. Alleen datum,
   ISIN en valuta onderscheiden de dividendregels onvoldoende. Laat een onbewezen koppeling open.

## Aandachtspunten uit AIMM #348

- De [portefeuille van stap 2](../../.ai/features/.archive/mijn-aandelen-portefeuille-en-transacties/report.md)
  is live. Gebruik de bestaande registratie en positieregels. De import moet de herkomst,
  verwijzingen naar bronregels en herkenning van eerder verwijderde importboekingen toevoegen.
- Toon bij een bestand zonder rekeningkenmerk ook gedeeltelijke overlap met een andere rekening
  bij dezelfde broker. Geef de rekening en het aantal overeenkomsten. Alleen de gekozen rekening
  bepaalt welke boekingen al verwerkt zijn.
- Toets met fictieve orders in de gecontroleerde indeling dat een handmatige boeking van 100
  twee uitvoeringen van 50 kan verklaren, en een boeking van 50 slechts één. Controleer herimport
  en een andere regelvolgorde. Er is geen bewijs dat een ordernummer een uitvoering uniek maakt.
- Toets de mogelijke ISIN-wissel afzonderlijk met de Shell-proef uit de spec. Als een vervallen
  ISIN geen bevestigbare notering heeft, blijven de betrokken regels met reden open. Een bevestigde
  beginstand op het nieuwe ISIN vanaf de wissel kan die positie vanaf de peildag onderbouwen.
  De oude positie blijft onzeker en geldt niet als verkocht. Onbetwiste andere posities blijven staan.

De fictieve gedragsproeven zijn geen bewijs dat zulke gevallen in de aangeleverde exports voorkomen.
Gebruik bij de acceptatie ook de werkelijke bestanden in een afgeschermde omgeving en rapporteer
alleen de uitkomsten van de vergelijking.
