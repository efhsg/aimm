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

## Acceptatietest eigenaar

Herhaal met de genoemde naam en een langere naam op een telefoon.
Het keuzeveld en de knoppen passen zonder horizontaal schuiven. Ik kan
berekeningen onderscheiden, openen en bewaren. Controleer dit ook op desktop.
