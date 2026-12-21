# De rendementskaart belooft rendement dat ze niet toont

## Symptoom

Bij Shell ontbreekt het bedrijfsresultaat voor 2021–2025. De melding boven de
kerncijfers zegt dat één keer. Toch houden twee kaarten een opzet aan die bij
een volledige reeks hoort:

**Kaart "Rendement op aangewend kapitaal vóór belasting"**

- De kop en de formule "ROCE = bedrijfsresultaat / gemiddeld aangewend
  kapitaal × 100%" kondigen rendement aan. De grafiek toont alleen de omloop.
- De legenda noemt twee lijnen die niet getekend zijn: "Rendement op aangewend
  kapitaal 2021 — → 2025 — · geen index: 2021 ontbreekt (zie hieronder)" en
  dezelfde regel voor de operationele marge. Daaronder staat de reden nog twee
  keer.
- De enige lijn is gestreept. Zonder doorgetrokken lijn ernaast leest de
  streep als onzeker of geprojecteerd, terwijl de omloop het enige vaste
  cijfer van de kaart is.

**Kaart "Jaarcijfers"**

- De omzet is de enige grafiek en is 36 pixels hoog. De piek van 381.314 in
  2022 steekt nauwelijks boven 261.504 in 2021 uit.
- Onder de omzet staat "2021–2025: Bedrijfsresultaat niet vast te stellen",
  zonder te zeggen welke maat ontbreekt. De omzet zelf is volledig.

Gezien op 21 december 2026 op `main` (`a7072e3`) via
http://aimm-dev.localhost:8504/?verdienkracht=28, opgehaald op 20 december 2026.

## Oorzaak

De reparatie [ontbrekend-overal-herhaald](../.archive/ontbrekend-overal-herhaald/report.md)
paste de grafiektitels aan, niet de kaart eromheen.

- De kaartkop en de toelichting staan vast
  ([rendement.tsx](../../../frontend/app/verdienkracht/rendement.tsx#L99)),
  ook als geen enkel jaar een rendement heeft.
- De legenda loopt over alle drie de maten
  ([rendement.tsx](../../../frontend/app/verdienkracht/rendement.tsx#L210)),
  ook over maten zonder lijn.
- Het streeppatroon hoort bij de maat en dient om drie lijnen zonder kleur te
  onderscheiden ([rendement.tsx](../../../frontend/app/verdienkracht/rendement.tsx#L124)).
  Bij één lijn valt dat doel weg.
- De omzetgrafiek heeft de hoogte van een strook onder de verdeling van de
  omzet ([rapport.tsx](../../../frontend/app/verdienkracht/rapport.tsx#L36)).
  Vervalt de verdeling, dan blijft de strook de hoofdgrafiek.

## Gewenst gedrag

Een kaart toont wat ze belooft en niets wat ze niet kan tekenen.

1. Kop en toelichting van de rendementskaart passen bij wat overblijft. Zonder
   rendement noemt de kaart de omloop, zonder ROCE-formule.
2. De legenda noemt alleen getekende lijnen. Wat ontbreekt staat één keer, met
   de verwijzing naar de melding bovenaan.
3. Een enkele lijn met vaste waarden is doorgetrokken.
4. De omzet krijgt als enige grafiek van de kaart de hoogte van een
   hoofdgrafiek.
5. De regel onder de omzet noemt de maat die ontbreekt, of vervalt.

Verander geen uitkomsten.

## Acceptatie

Open **Verdienkracht** voor Shell met **5 jaar**.

1. De rendementskaart noemt in kop en toelichting alleen de omloop.
2. Onder de grafiek staat geen regel met "— → —".
3. De omlooplijn is doorgetrokken en eindigt bij 91,9 voor 2025.
4. In de omzetgrafiek is het verschil tussen 2021 en 2022 op het oog duidelijk.
5. Bij Ahold Delhaize verandert niets aan de pagina.
