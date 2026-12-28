# Afgeronde bedragen tellen op het scherm niet op tot hun som

## Symptoom en bronproef

AIMM rondt elk bedrag apart af voor weergave. Een som van afgeronde bedragen is dan niet altijd het
afgeronde totaal. De belegger telt de getoonde getallen op en komt 1 of 2 in het laatste cijfer anders
uit dan de som die ernaast staat. De opgeslagen bedragen sluiten wel; de tabellen onder *Bekijk
bedragen* tonen ze volledig.

Twee kaarten melden het verschil al, elk met eigen code: de rendementskaart en, sinds AIMM #282, de
[winststroom](../.archive/winststroom-afronding-en-nulpost/report.md). Dat zijn herstellingen per
kaart. De oorzaak zit op één plek: elke kaart rondt zelf af en telt zelf op.

**Gemeten op 28 december 2026** in de live app, op de twaalf aandelen, met dezelfde afronding als
het scherm.

| Kaart | Optelsom | Sluit niet | Van |
|---|---|---:|---:|
| Waardoor verschilt de kas van de winst? | groepswinst + verschil = operationele kasstroom | 0 | 21 perioden |
| | de genummerde posten = operationele kas min winst | 4 | 19 perioden |
| | per jaar: plussen + minnen = saldo | 9 | 114 jaarkolommen |
| | nieuwste jaar: posten naast de kolom = saldo | 8 | 19 perioden |
| Wat blijft over? | kasstroom − investeringen = vrije kasstroom | 4 | 58 jaren |
| Waar ging de operationele kasstroom heen? | de delen samen 100% | 4 | 11 perioden |
| Waardoor verschilt de groepswinst van het bedrijfsresultaat? | de stroom, door de bouwer geteld | 20 | 153 jaren |

Echte gevallen:

- ASML, 5 jaar, kasbrug: +13.592 − 6.904 + 5.419 − 3.080 + 2.004 + 3.522 is 14.553. Eronder staat
  *Operationele kas min winst +14.552*. Op het scherm bekeken.
- Shell, 5 jaar, *Waar ging de operationele kasstroom heen?*: 47%, 39%, 10% en 5% is samen 101.
  Op het scherm gezien.
- Netflix 2025, kasbrug: de posten naast de kolom wijken 2 miljoen af van het saldo.
- Bij de kasbrug speelt het bij Ahold Delhaize, Netflix, ASML en Genuine Parts. Shell, Alphabet,
  Nike, Disney, Micron en TotalEnergies sluiten daar overal.

De balk van 100 is nagebouwd uit de opgeslagen totalen. Bij Shell geeft dat de getallen van het
scherm; Disney en Alphabet komen in die telling op 99 en zijn niet op het scherm bekeken.

**Inventaris van de code**, door lezen en zonder de app te draaien: 32 plaatsen tonen apart
afgeronde getallen samen met hun som of verschil, naast de twee die het al melden. Negentien staan op
**Verdienkracht**, vijf op **Prijs** en acht in de waardering. Geen daarvan meldt een
afrondingsverschil. De functie `afrondingsverschil` in
[notatie.ts](../../../frontend/app/verdienkracht/notatie.ts) rekent alleen in tienden en past dus
niet bij getallen met twee of meer decimalen.

Een tweede oorzaak is mogelijk bij de kasbrug. De bronstaat mag daar zelf binnen de afrondmarge van
het verslag afwijken ([kasbrug.py](../../../backend/aimm/normalisatie/ondernemingen/kasbrug.py)).
Dan sluiten ook de onafgeronde bedragen niet precies. Dat is geen afronding van AIMM en is niet
gemeten.

## Gewenst gedrag

Eén regel en één gedeelde oplossing, in plaats van een herstel per kaart.

- **De regel.** Staan apart afgeronde getallen samen met hun som of verschil in één beeld, lijst of
  zin, en tellen de getoonde getallen niet op tot het getoonde totaal, dan zegt de kaart dat en
  noemt zij het verschil. De regel staat één keer in [design.md](../../../docs/ontwerp/design.md),
  bij *Afronding*, en niet meer per vorm.
- **Eén plek die het bepaalt.** Eén gedeelde functie vergelijkt de getoonde getallen met het
  getoonde totaal, in de precisie waarin zij op het scherm staan. Zij werkt voor bedragen,
  percentages en procentpunten.
- **Hooguit één melding per kaart**, met het grootste verschil, in dezelfde zin op elke kaart.
  Geen melding per jaarkolom of per post.
- **Geen bedrag verandert** om een som te laten kloppen, en er komen geen decimalen bij. Hetzelfde
  bedrag blijft gelijk in beeld, tabel en cijferpakket.
- **De tekstvorm en het cijferpakket** krijgen dezelfde melding, zodat een specialist in de dialoog
  haar ook leest.
- **Alleen afronding heet afronding.** Sluiten de onafgeronde bedragen zelf niet aan, dan noemt de
  kaart dat een verschil in de bron en niet een afrondingsverschil.
- **De herstellingen per kaart verdwijnen.** De rendementskaart en de winststroom gebruiken de
  gedeelde oplossing en houden geen eigen berekening of eigen zin. Wat de belegger daar leest, blijft
  gelijk.

**Bereik.** De kaarten waar de getallen en hun som bij elkaar staan en hooguit één decimaal hebben:
de kasbrug, *Wat blijft over?*, *Waar ging de operationele kasstroom heen?*, de winststroom, de
rendementskaart, *Investeert het bedrijf meer dan vervanging vraagt?*, *Hoeveel blijft over van elke
100 omzet?* en op **Prijs** het uitkeringsrendement en *Draagt de kas de uitkering?* De bouwer
meldt per kaart wat hij vond.

**Buiten dit herstel**, met de reden:

- Tabellen in de waardering met twee tot zes decimalen. Het verschil is daar hooguit 0,0001 en de
  kaart toont de onafgeronde uitkomst al.
- Jaren die samen een periodetotaal vormen dat elders op de kaart staat.
- Een gemiddelde en een vermenigvuldiging, zoals rendement = marge × omloop.
- De tegels bovenaan met een verschil in procentpunt. Een melding past daar niet; de kaart eronder
  draagt haar.

Er komt geen automatische controle bij die een nieuwe kaart dwingt. De regel in `design.md` en de
gedeelde functie moeten het doen. Dat is een bekende grens.

## Acceptatie

1. Open ASML op **Verdienkracht**, 5 jaar, bij *Waardoor verschilt de kas van de winst?* Onder de
   posten staat één melding met het verschil van 1 miljoen EUR. De bedragen zijn ongewijzigd.
2. Open Shell, 5 jaar. De kasbrug heeft geen melding. Bij *Waar ging de operationele kasstroom
   heen?* staat dat de delen door afronding samen 101 zijn.
3. Open ASML, kies 2025 in de winststroom. De melding van 1 miljoen EUR staat er nog, in dezelfde
   zin als bij de kasbrug.
4. Open de rendementskaart van een onderneming waar zij nu een afrondingsverschil meldt. De
   melding en het verschil zijn gelijk gebleven.
5. Open *Cijferpakket bekijken* bij ASML. De melding van de kasbrug staat er ook.
6. De bouwer telt voor alle aandelen in de app en beide perioden per kaart hoeveel sommen niet
   sluiten en hoeveel meldingen er staan. Die aantallen zijn gelijk, en zij sluiten aan op de tabel
   hierboven of het verslag verklaart het verschil.
7. In de code staat geen eigen afrondingsberekening of eigen zin meer in `rendement.tsx` en
   `winstbrug.tsx`.
