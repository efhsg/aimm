# Een vervallen dividend vóór de eerste koers blokkeert Prijs

## Symptoom

Op `daa05eba` blijft de verandering met dividend voor SLIGR.AS in alle vijf
perioden open. De koers van 30 december 2026 staat op € 9,44. Normalisatie
weigert de verversing wegens een ontbrekende betaling op 28 april 1994.

## Oorzaak

EODHD levert 41 in plaats van 45 betalingen. De vier verdwenen ex-datums
liggen vóór de eerste geleverde slotkoers van 19 juli 1994. De controle in
`normalisatie/prijs.py` vraagt ook voor die betalingen bewijs uit de koers.
Dat ontbreekt per definitie. De oude levering blijft staan en loopt achter
op de koers. De vergelijkbare grafiek begint door een onderbreking pas op
24 juli 2018.

Voor de proef volstaan de EODHD-bestanden tot 30 december 2026. Vul voor de
vorige levering de vier oude regels aan in EUR per aandeel.

| Ex-datum | value | unadjustedValue |
|---|---:|---:|
| 1990-05-23 | 0.00907 | 0.03628 |
| 1992-05-01 | 0.01195 | 0.0478 |
| 1993-05-03 | 0.01992 | 0.07968 |
| 1994-04-28 | 0.02479 | 0.09916 |

## Gewenst gedrag

Bij elke notering laat Normalisatie verdwenen betalingen van vóór de eerste
geleverde slotkoers buiten de controle op verlies van dividend. Behoud de
bestaande bescherming binnen de koershistorie en bij ontbrekende koersen.

## Acceptatie

Speel de verversing van SLIGR.AS in de testomgeving na. Prijs toont zonder
dividendfout over één jaar € 0,40 dividend en −2,57% inclusief dividend,
en vanaf 24 juli 2018 € 4,85 en −60,63%. Laat in dezelfde nieuwe levering
ook de betaling van 25 september 2026 weg. Dan blijft de oude reeks beschermd.

## Reparatie

**Oorzaak.** `_onbevestigd_weg` in `normalisatie/prijs.py` eiste voor elke verdwenen betaling bewijs uit de
koers, ook voor ex-datums waarvoor EODHD geen koers levert.

**Herstel.** Dezelfde functie laat verdwenen ex-datums van vóór de eerste geleverde slotkoers nu eerst weg.
Voor de overige geldt de bestaande toets ongewijzigd. Zonder koersbestand valt er niets weg en blijft elk
verlies geweigerd. De grens is de eerste slotkoers uit het bestand, niet het latere begin van de vergelijkbare
grafiek: een verlies tussen beide blijft dus beschermd.

**Bereik.** De regel geldt voor elke notering. Prijs openen en Mijn aandelen bijwerken gebruiken dezelfde
ophaalfunctie en controle. Kaart, tabel, cijferlijst, gekopieerd pakket en openingsvraag lezen de uitkomst
die daaruit volgt; daar is niets gewijzigd.

**Bewijs.** Invoer: de op `main` bewaarde EODHD-koers en splitsingen en FIRDS-bestanden van SLIGR.AS, en een op
31 december 2026 opgehaalde dividendlevering, koers en dividend begrensd tot en met 30 december 2026. De nieuwe
levering telt 41 betalingen. De vorige is dezelfde reeks met de vier regels uit de tabel, samen 45. De
verversing liep via `open_prijs` in de eigen testomgeving, met deze bestanden als bronantwoord.

| Code | Nieuwe levering | Uitkomst |
|---|---|---|
| Vóór herstel | 41 betalingen | Geweigerd op 1994-04-28, dividend open in alle vijf perioden |
| Na herstel | 41 betalingen | Bewaard zonder fout, dividend in alle vijf perioden |
| Na herstel | Ook zonder 2026-09-25 | Geweigerd op 2026-09-25, vorige 45 betalingen bewaard |

Na herstel is het dividend over één jaar € 0,40 en de verandering daarmee −2,57%. Vanaf 24 juli 2018 is dat
€ 4,85 en −60,63%. De verandering zonder dividend is in alle drie de gevallen gelijk.

Regressie: twee gevallen toegevoegd aan
`test_alleen_de_koers_bewijst_dat_een_verdwenen_dividend_een_correctie_is`: alleen verlies vóór de eerste koers,
en dat samen met verlies erna. De backendtests (527), de typecontrole en de architectuurcontrole slagen.
De opslagcontrole sloeg zichzelf over, omdat de verwerking van jaarleveringen niet is geraakt.

**Grenzen en open punten.**

- De proef liep zonder jaarcijfers van Sligro en het scherm is niet in een browser bekeken. De bedragen
  komen uit de opgeslagen gegevens en de kaartuitkomst van de API.
- Na een terechte weigering is de bewaarde reeks ouder dan de koers. De verandering met dividend blijft dan open
  tot een bruikbare levering volgt. Dat is de bestaande bescherming.
- Een verdwenen betaling op de dag van de eerste slotkoers zelf blijft beschermd, zoals het rapport vraagt.

### Herstel van R1-F1: een oude betaling eiste een vervanging op

**Oorzaak.** De uitsluiting stond in `_onbevestigd_weg`, na het koppelen van verdwenen aan nieuwe ex-datums.
Een betaling van vóór de eerste koers kon daardoor nog de vervanger van een latere betaling opeisen.
Die latere betaling leek dan verloren en de levering werd geweigerd.

**Herstel.** `_weggevallen` slaat betalingen van vóór de eerste slotkoers nu over vóór het koppelen, met de
bestaande `koersbegin`. De uitsluiting in `_onbevestigd_weg` is vervallen. De regel staat zo op één plek.
De eerste koersdag zelf blijft in de toets. Bereik en grenzen hierboven gelden ongewijzigd.

**Afgewogen (stuurbericht #253).** De Loopmonitor stelde voor de ondergrens op beide leveringen toe te passen.
Dat verhelpt R1-F1 ook, maar weigert een betaling die van de eerste koersdag naar een dag ervoor schuift. De
versie vóór deze wijziging aanvaardt die. Een ex-datum die al in de vorige levering stond, geldt ook in de
gekozen vorm niet als nieuwe vervanger.

**Bewijs.** Nagebootste koers vanaf 5 januari 2026, waarin € 2 dividend op 12 januari is verwerkt.

| Vorige reeks | Nieuwe levering | Vóór | Nu | Voorstel #253 |
|---|---|---|---|---|
| € 0,50 op 2 januari, € 2 op 5 januari (R1-F1) | € 2 op 12 januari | Geweigerd | Aanvaard | Aanvaard |
| € 0,50 op 5 januari, € 2 op 12 januari | € 0,50 op 2 januari, € 2 op 12 januari | Aanvaard | Aanvaard | Geweigerd |
| € 2 op 12 januari | € 2 op 2 januari | Geweigerd | Geweigerd | Geweigerd |
| € 2 op 2 en 12 januari | € 2 op 2 januari | Geweigerd | Geweigerd | Geweigerd |

De Sligro-proef is met dezelfde invoer en route herhaald: 41 betalingen bewaard zonder fout, € 0,40 en −2,57%
over één jaar, € 4,85 en −60,63% vanaf 24 juli 2018. Zonder 25 september 2026 is de levering geweigerd en
blijven de 45 oude betalingen staan.

In de regressietest vervangt het geval van R1-F1 het eerdere geval met alleen verlies vóór de eerste koers. Het
geval met ook verlies erna blijft. De backendtests (527) en de architectuurcontrole slagen. Daarna is alleen
nog de toelichting bij `_weggevallen` herschreven. De frontend is niet gewijzigd en niet opnieuw gecontroleerd.
