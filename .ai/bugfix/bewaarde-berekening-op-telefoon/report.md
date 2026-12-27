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
