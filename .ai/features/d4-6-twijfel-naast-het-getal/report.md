# Bouwverslag D4.6 · Twijfel naast het getal

## Resultaat

Een vermelding die AIMM niet kan controleren blijft gewone tekst, met een omrand vraagteken erachter. Een klik toont de reden en het gegeven waar de
specialist naar wees, met naam, periode, waarde en status. Onder het antwoord en in de rij staat het aantal; het aantal onder het antwoord opent de lijst.
De uitleg zegt ook dat getallen zonder streep of teken niet zijn gecontroleerd. Alleen Rapportage is gewijzigd; de regels van de controle zijn gelijk.

## Waar de beslissingen staan

| Beslissing | Plaats |
|---|---|
| Wat een link aanwijst, of waarom AIMM haar niet bevestigt | `duid` in `frontend/app/dialoog/antwoord.tsx`, voor scherm, lijst en kopie |
| Welke vermeldingen het teken krijgen | `twijfels` in `beurt.tsx`; tekens, aantallen, lijst en rij komen uit deze ene lijst |
| Hoe de reden eruitziet | `Reden` in `onderbouwing.tsx` |
| Volgorde van alle verwijzingen, ook naar een kaart of passage | `verzamel` in `uitspraak.ts` |

- **Plaats van de reden.** Vergroot en op de telefoon staat zij onder de alinea. Naast de cijfers staat zij bovenaan de analysekolom en blijft zij in beeld
  bij het scrollen. De analyse blijft zichtbaar: de kaart van toen aanwijzen zou de vermelding op een bevestigd cijfer laten lijken.
- **Herkomst.** Naam, periode, waarde en status komen uit de verwijzingen die bij de beurt zijn vastgelegd, dus niet van het scherm en ook zonder gekozen
  kaart. Toont het scherm iets anders, dan staat dat erbij.
- **Citeren.** De vorm van het teken komt uit de stijl. Een selectie bevat dus geen extra teken.
- **Terugkeren.** De pagina herstelt haar plaats nu pas als het getoonde weg is. Anders schoof zij bij het sluiten zo ver op als de reden hoog was.

## Bewijs

Gemeten op 26 december 2026 in de testomgeving met AD.AS, de testdienst en Chromium, op 1440 × 900 en 390 × 844.

**Nagebootst geval van Ahold Delhaize.** In een gesprek zonder kaart is aan een antwoord dat Aantal aandelen 2025 al bevestigt de zin uit de bronproef
toegevoegd, onder *Let op* en met de eigen link van die beurt naar hetzelfde gegeven.

| Wat | Uitkomst |
|---|---|
| Zin | heel, met één teken na “≈ 905,6 miljoen aandelen” |
| Reden | de verwijzing gaat over 2025, hier staat een ander jaar of een andere periode |
| Gegeven | Aantal aandelen 2025 · ≈ 905,6 miljoen aandelen · afgeleid · geschat |
| Aantallen | *Gebruikte cijfers · 3*, met Aantal aandelen 2025 in de lijst, en *Niet te controleren · 1*; de rij toont beide |
| Andere cijfers op het scherm (`nieuwe-versie`) | zelfde reden, gegeven en aantallen, met de peildata van toen en van het scherm |
| Kopie | “… onder ≈ 905,6 miljoen aandelen (niet te controleren: de verwijzing gaat over 2025, …), dan blijft …” |

| Proef uit de spec | Uitkomst |
|---|---|
| 1 · foute links | twee onderstreepte getallen, vijf tekens, geen reden in een zin, aantal vijf in knop en rij |
| 2 · reden | bij alle vijf; bij drie met het gegeven, bij het onbekende doel en het niet meegegeven gegeven alleen de reden. Escape sluit en zet de focus terug op het teken |
| 3 · lijst | vijf regels met tekst en reden |
| 4 · kopie | vijf redenen als tekst direct achter hun getal |
| 5 · citaat | de hele zin en een deelselectie tot en met het teken: zonder teken en zonder reden |
| 6 · 390 × 844 en toetsenbord | openen met Enter, reden volledig in beeld onder de alinea, sluiten met Escape |
| 7 · verslagpassages | *jaarverslag, p. 999* telt eenmaal in antwoord, lijst en rij; de losse aantallen krijgen geen teken; geldige passages houden hun vindplaats |

Ook afgelezen: tekens in vette tekst, een lijst, een tabel en de eerste zin van de rij; wisselen tussen teken en gecontroleerd getal; de reden sluit bij een
ander tabblad en bij het inklappen. Tijdens het binnenkomen en zolang de controle hangt, staat er geen teken.

## Herstel na review 1

**R1-F1.** Aanname: de gewone linkstijl is neutraal en past bij alles wat te openen is. In een antwoord betekent de streep juist dat een getal klopt. Die
aanname besliste nog op één plaats: de lijst achter *Niet te controleren* in `beurt.tsx`. De tekens in het antwoord, de rij en de uitleg hadden haar al niet.
De streep staat verder alleen bij bevestigde cijfers, meegegeven kaarten en passages, en gewone handelingen.

De lijst toont nu dezelfde vorm als het antwoord: gewone tekst met het teken erachter. De hele vermelding blijft de knop en heet voor een schermlezer
bijvoorbeeld “+16,2% niet te controleren”. Een gekozen regel heeft een gevuld teken.

Proef “foute links”, op 1440 × 900 en 390 × 844: vijf regels, elk met één teken en zonder streep, ook onder de aanwijzer. Een bevestigd cijfer in het antwoord en in
*Gebruikte cijfers* houdt zijn streep. Elke regel opent met Enter haar eigen reden; Escape sluit die en zet de focus terug op de lijstknop.
De aantallen blijven 2 en 5.

## Open

- Het echte gesprek staat alleen op poort 8504. De acceptatietest daar, met tien gebruikte cijfers, is niet uitgevoerd.
- Zijn de vastgelegde cijfers door een storing niet te lezen, dan krijgen alleen kaarten en passages die niet zijn meegegeven het teken. De melding zegt dat de getallen
  nog niet te controleren zijn.
- Tekst die ik met de browser zelf kopieer, bevat teken noch reden. *Kopieer antwoord* houdt de reden wel.
- Er is geen automatische test toegevoegd.
- In de testdatabase staan drie nagebootste gesprekken bij de klaargezette cijfers van Ahold Delhaize; de testdienst staat nog aan.
