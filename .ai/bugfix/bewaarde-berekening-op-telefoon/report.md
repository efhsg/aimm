# Keuzeveld voor bewaarde berekeningen steekt uit op een telefoon

## Symptoom

Bij de [schermproef van stap 16](../../features/.archive/16-positiegrootte/report.md)
op 375 px stak het veld ‘Bewaarde berekening’ van stap 14 met de naam
‘Proef AD.AS’ 7 px uit. De kaart voor positiegrootte zelf past.

## Reproductie en mogelijke oorzaak

Open Ahold Delhaize op Prijs en bewaar een berekening als ‘Proef AD.AS’.
Heropen haar op 375 CSS-pixels breed. Meet het keuzeveld in de kop van
‘Is de koers verdedigbaar?’ ten opzichte van de kaart en de pagina.
Het veld bevat datum en naam. Controleer de beschikbare breedte van de
knoppengroep en het veld samen in `frontend/app/waardering/index.tsx` en
`waardering.module.css`. De precieze oorzaak is nog niet vastgesteld.

## Gewenst gedrag

Herhaal met de genoemde naam en een langere naam op een telefoon.
Het keuzeveld en de knoppen passen zonder horizontaal schuiven. Ik kan
berekeningen onderscheiden, openen en bewaren. Controleer dit ook op desktop.

## Acceptatie

1. Herhaal de proef op 375 CSS-pixels met ‘Proef AD.AS’ en een langere naam.
   Controleer na openen en wisselen dat veld en knoppen binnen de kaart blijven
   en de pagina niet horizontaal schuift.
2. Bewaar en heropen twee berekeningen met een lang gelijk begin en een verschillend
   einde. Controleer dat ik de bedoelde berekening kan herkennen en kiezen.
3. Controleer dezelfde handelingen op desktop.

## Reparatie

**Oorzaak.** Het keuzeveld had al een maximum van 100% van de knoppengroep, maar de groep
zelf mocht als flexonderdeel van de kaartkop niet smaller worden dan haar inhoud. Een keuzelijst
is zo breed als haar langste optie. Eén lange naam maakte het veld dus te breed bij elke
geopende berekening, ook bij een korte naam.

**Herstel**, alleen in `frontend/app/waardering/waardering.module.css`:

- `.knoppen` mag krimpen (`min-width: 0`). Het bestaande maximum van het veld werkt nu.
- Alinea's in `.kaart` breken een lang woord af. Een naam zonder spaties liet anders ook
  Beslissing horizontaal schuiven.

**Proef** in Chromium met Ahold Delhaize uit de broncache. Vier bewaarde berekeningen: ‘Proef AD.AS’,
twee namen van ruim 90 tekens die alleen in het laatste woord verschillen, en 100 tekens zonder spatie.
Elke berekening is op elke breedte via het veld geopend.

| Route | Breedte | Voor | Na |
|---|---|---|---|
| Prijs, keuzeveld, na openen en wisselen | 375 px | 770 px buiten de kopruimte, pagina schuift 725 px | precies passend, pagina schuift niet |
| Idem | 320 px | 825 px en 780 px; ook ‘Bewaar’ steekt uit | past, pagina schuift niet |
| Prijs, met een niet-bewaarde wijziging | 320 en 375 px | gelijk aan hierboven | past |
| Prijs, bewaren op de telefoon | 375 px | niet gemeten | bewaard, gekozen in het veld, pagina schuift niet |
| Beslissing, berekening kiezen, naam zonder spaties | 320 en 375 px | pagina schuift 537 en 482 px | schuift niet |
| Beslissing, vastgelegd besluit met die naam | 375 px | niet gemeten | schuift niet |
| Prijs en Beslissing | 1280 px | past | dezelfde maten |

De knoppen van de kaarten voor rendement en positiegrootte gebruiken dezelfde groep en passen op alle drie de breedten.

**Herkennen.** Het gesloten veld kapt op een telefoon een lange naam af. Direct onder de kop staat
de volledige naam van de geopende berekening; bij de twee bijna gelijke namen is het verschil daar te lezen.

**Grens van het bewijs.** De uitgeklapte lijst tekent het besturingssysteem van de telefoon. Haar opties bevatten
datum, tijd en de volledige naam, maar hoe iOS of Android een zeer lange optie toont, is hier niet geproefd.
De 7 px uit de melding is niet apart nagemeten met alleen ‘Proef AD.AS’ in de lijst; de proef had langere namen erbij.
Er is geen automatische test toegevoegd: de fout is op het scherm direct zichtbaar.

### Herstel van R1-F1 en stuurbericht #154

**Aanname die niet klopte.** De volledige naam na het openen zou genoeg zijn om een berekening te herkennen.
Een native keuzelijst laat de telefoon bepalen hoeveel van een optie leesbaar is. Datum en gelijk begin
staan vooraan, dus juist het verschil viel weg. Beslissing koos een berekening met net zo'n lijst.

**Herstel.** `Berekeningkeuze` in `frontend/app/waardering/bewaard.tsx` vervangt beide lijsten. De knop
klapt een lijst uit waarin elke naam voluit staat en afbreekt over meer regels. Daaronder staan bewaarmoment,
koers en horizon, met dezelfde `kenmerken` die Beslissing al gebruikte. Een vinkje en `aria-current` wijzen
de huidige keuze aan. De knop op Prijs noemt het aantal; de naam van de geopende berekening staat eronder in de kaart.
De regels voor het oude keuzeveld, met `min-width: 0` op `.knoppen`, zijn vervallen: de fout van de 7 px
kan zonder dat veld niet terugkomen. Het afbreken van lange namen in alinea's blijft.

**Proef** in Chromium met de eerdere bewaarde Ahold-berekeningen, aangevuld met twee namen van 85 A's plus B of C,
bewaard op 375 px. Gemeten op 375, 320 en 1280 px, op elke breedte met dezelfde uitkomst:

| Handeling | Uitkomst |
|---|---|
| Lijst openen op Prijs en op Beslissing | elke keuze binnen de kaart, niets afgekapt, pagina schuift niet |
| ‘voorzichtig’, ‘optimistisch’, A's plus B, A's plus C en ‘Proef AD.AS’ op Prijs kiezen | steeds de bedoelde geopend, lijst dicht, focus terug op de knop, pagina schuift niet |
| Met het toetsenbord kiezen bij niet-bewaarde invoer | de waarschuwing verschijnt eenmaal, daarna opent de gekozen berekening |
| Op Beslissing A's plus B, ‘voorzichtig’ en geen berekening kiezen | de bedoelde gekoppeld, of geen |

Na de proef zijn alleen twee ongebruikte imports verwijderd; de build met typecontrole en de architectuurcontrole slagen.

**Open.** Twee berekeningen met dezelfde naam, minuut, koers en horizon zien er in de lijst gelijk uit; de nieuwste staat boven.
Alleen een andere naam onderscheidt ze. De proef liep in Chromium, niet op een echte telefoon. De lijst is gewone
paginatekst, dus haar leesbaarheid hangt niet meer af van de keuzelijst van iOS of Android.
