# D4.1 — Meer ruimte voor de dialoog: bouwrapport

## Resultaat

Ik lees een antwoord naast de kaart die ik bespreek, zie aan de kaart dat zij bij mijn volgende vraag hoort en voeg een
openingsvraag in die haar cijfers en de focus van de rol gebruikt. Berekeningen, routes, opslag en modelinvoer zijn ongewijzigd.

## Waar elke beslissing staat

| Beslissing | Plaats |
|---|---|
| Tekst van de openingsvraag bij een kaart, met bekende en met open cijfers | `duiding/kaartvraag.md`, gekeurd bij de build |
| Welke cijfers van een kaart in de vraag staan, met hun status | `frontend/app/dialoog/kaartcijfers.ts` |
| Welke kaarten bij de volgende vraag horen en of dat voor dit scherm klopt | `Gespreksvlak` in `frontend/app/dialoog/index.tsx`, met `afwijking` uit D4 |
| Verdeling van de hoogte | `frontend/app/dialoog/dialoog.module.css` |

- De vink volgt dezelfde regel als het toevoegen van een kaart in D4. Een andere versie, schermperiode of koerskeuze geeft
  dus geen vink. Is het paneel dicht of staat de gesprekkenlijst open, dan is er geen actief gesprek en geen vink.
- De openingsvraag is één gedeelde tekst voor alle rollen en kaarten, zoals de spec toestaat. De rollen verschillen door hun
  focuspunten. De voorbeeldzinnen uit de spec staan er dus niet letterlijk.
- Bij een open cijfer vraagt de tekst wat nog te beoordelen is. De vraag leest de vastgelegde gespreksbasis, niet het scherm.
- Op de telefoon staan lezen en schrijven nu samen in beeld. Alleen op een scherm van hooguit 600 px hoog schuift het paneel als geheel.

## Gemeten hoogte

AD.AS uit `loop-65` nr. 2, testdienst, venster 1366 × 768, 100% zoom. Hervat gesprek met twee antwoorden, alleen de
groeikaart, rol gekozen, lege editor, details dicht. Hoogte van **Verloop van het gesprek** tegenover de binnenhoogte.

| Stand | Schermperiode gelijk | Scherm 10 jaar, gesprek 5 jaar |
|---|---:|---:|
| Naast de cijfers | 398 van 692 px (58%) | 360 van 692 px (52%) |
| Vergroot | 481 van 768 px (63%) | 443 van 768 px (58%) |

Een eerdere versie haalde naast de cijfers met periodeverschil 48%. De aanname was dat het minimum van het schrijfvlak
naast elke melding paste. Het lege schrijfvlak is nu lager en de opmaak borgt de helft zolang de editor leeg is. Met de melding
over andere cijfers is het 355 px (51%). In deze standen bleven rol, selectie, editor en **Verstuur** in beeld.
Bij een lange vraag houdt het gesprek 35% en schuift de vraag in haar eigen vlak.

## Gezien in de browser

| Stap | Uitkomst |
|---|---|
| 1 | Zonder rol heet de knop **Openingsvraag: kies eerst een rol** en brengt zij mij naar de rolkeuze. Daarna staan +15,2% en +0,8% in de vraag, gelijk aan de kaart. Een wissel naar Tegenstem liet de tekst staan; opnieuw invoegen gaf de focuspunten van de tegenstem. |
| 2 | De samenvatting noemt rol, vraag, kaarten, cijferpakket, periode, peildata, dienst en eerdere context, ook zonder kaart. De volledige opdracht klapt eronder uit. Weghalen werkte vanaf de kaart en vanuit de editor, telkens op beide plekken. **Prijs door de jaren** gaf 14,6 tegenover middelste waarden van 13,8 en 16,2. |
| 3 | Bij tien jaar verdween de vink. De kaartnaam bracht mij terug naar vijf jaar, met vink. De koersgrafiek op een andere periode had geen vink. |
| 4 | Op 390 × 844 bleven tekst en rol staan na **Toon cijfers** en terug. De knoppen zijn met Tab te bereiken en tonen focus. Geen van deze handelingen verstuurde een beurt. |

De vraag is voor de tegenstem ingevoegd bij elke beschikbare kaart van Ahold Delhaize, Bank of America, Nike (vijf jaar),
Shell en Bank of America (tien jaar). Schattingen, grenzen, afgeleide en open cijfers staan met hun status in de vraag. Zo is
het kasrendement van Ahold Delhaize open, net als op de tegel. Een proefrol als los tekstbestand werd gelezen; een
`kaartvraag.md` zonder `{{cijfers}}` werd afgekeurd met de reden.

## Herhalen

    sh scripts/klaarzetten.sh AD.AS
    sh scripts/proef_dialoog.sh aan

Volg daarna de acceptatietest van de eigenaar. De proefscripts staan niet in Git en er is geen automatische test toegevoegd.

## Grenzen

- Beproefd met de testdienst in Chromium. Hoe Codex op de nieuwe openingsvraag antwoordt en hoe het schermtoetsenbord van een
  echte telefoon uitpakt, is niet gezien.
- De volledige opdracht is na deze wijziging niet opnieuw letterlijk met de bewaarde modelinvoer vergeleken. Die route is ongewijzigd uit D4.
- Het openen van **Prijs** werkt zoals voorheen de koers bij. Begon het gesprek daarvóór, dan vraagt een prijskaart eerst om
  overstappen, volgens de regels van D4.
