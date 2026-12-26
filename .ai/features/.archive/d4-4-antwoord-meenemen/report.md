# Bouwverslag D4.4 · Antwoord meenemen

## Resultaat

Onder elk antwoord staat **Kopieer antwoord**. De belegger plakt daarmee een Markdown-tekst met de herkomst van die beurt, de vraag, het antwoord met de
toevoegingen van AIMM, de gebruikte cijfers en de waarschuwing. Zolang het antwoord binnenkomt, ontbreekt de knop.

## Waar de beslissingen staan

| Beslissing | Plaats |
|---|---|
| Wat AIMM achter een link zet, voor scherm en kopie | `toevoeging` in `frontend/app/dialoog/antwoord.tsx` |
| Het antwoord als Markdown | `alsMarkdown` in hetzelfde bestand: de opgeslagen tekst blijft staan, alleen links en beelden wijken |
| Geen intern adres, in de hele kopie | `zonderAdres` in `frontend/app/dialoog/kopie.ts` |
| Volgorde, herkomst, lijst en waarschuwing | `frontend/app/dialoog/kopie.ts` |
| Kopiëren met melding, ook voor het cijferpakket | `frontend/app/kopieren.tsx` |
| Of een getal klopt | ongewijzigd in `uitspraak.ts` en `beurt.tsx` |

- De vraag is de tekst die Opslag bij het versturen bewaarde. De API geeft dat bestaande veld `vraag` nu mee.
- De vastgelegde cijfers worden nu ook gelezen bij een antwoord zonder cijferverwijzing, want ook daar hoort herkomst bij. Is er geen verbinding,
  dan meldt het scherm dat met **Opnieuw**.
- Een kaartlink met andere woorden dan de kaartnaam krijgt in de kopie die naam erachter; op het scherm is de kaart te openen.
- Een afgebroken codeblok wordt in de kopie gesloten, anders verdwijnen de cijfers en de waarschuwing erin.

## Overname op de huidige main

Dit is een ongewijzigde overname van `54838cf` (AIMM #213, branch `bewaar/d4-4-aanbod-213`) op main `1d0ef87`. Code en README zijn gelijk aan die
commit. Alleen `docs/roadmap.md` is samengevoegd: de regel van main over de herstelde controle blijft, de rij van D4.4 staat op Gebouwd.
In dit verslag zijn deze paragraaf, de kop eronder en de regel over het Shell-gesprek onder Open aangepast.

Op deze versie herhaald, op 26 december 2026 met AD.AS en de testdienst:

- De TypeScript-controle slaagt.
- Eén kopie in Chromium van een antwoord met “foute links”: *Gekopieerd.* verschijnt. De vijf toevoegingen van het scherm staan in de kopie, elk direct
  achter haar getal. De twee cijfers uit de lijst op het scherm staan onder *Gebruikte cijfers*. Herkomst en waarschuwing zijn aanwezig, `aimm:` ontbreekt.

Alle andere proeven hieronder zijn op `54838cf` of eerder gemeten, dus op dezelfde code, en hier niet herhaald.

## Eerdere overname in AIMM #213

De bouw `d1bf2d0` is daar overgenomen, met herstel van één fout. De aanname was dat alleen het antwoord een intern adres
kan bevatten. Mijn vraag en een tegenvraag gingen daardoor ongefilterd mee. De regel geldt nu eenmaal, over de hele kopie. Een link als tekst,
zoals `[+2,1%](aimm:423f-2)`, wordt `+2,1%`; een los adres wordt *interne verwijzing*.

## Herstel

**R1-F1 · minteken weg.** De aanname was dat tekst hetzelfde blijft betekenen als alleen haar linkhaken verdwijnen. Vooraan een regel leest Markdown
`- 103` dan als opsomming; hetzelfde geldt voor `+`, `>`, `#` en `2025.`. De aanname besliste op twee plaatsen: bij de links in het antwoord en bij
`zonderAdres`, dus ook in mijn vraag. Beide gebruiken nu `vervang` in `antwoord.tsx`. Ontstaat door een vervanging een markering, dan krijgt die een
`\`. Wat de specialist zelf als lijst, kop of citaat schreef, blijft gelijk. In een kale teksteditor is die `\` zichtbaar; het teken blijft staan.

**R2-F1 · minteken weg bij witruimte.** Het herstel van R1-F1 nam aan dat de linktekst met het teken zelf begint. Bij `[ - 103 miljoen EUR ](…)` staat er
een spatie voor; die verborg het teken voor de controle, terwijl Markdown haar negeert. Dit besliste alleen in `vervang`, voor antwoord én vraag. Staat vóór
de link op de regel alleen witruimte, een citaatteken of een lijstteken, dan vervalt de witruimte vooraan de linktekst eerst. Daarna geldt de
bestaande regel. Bij cijfers komt de `\` vóór de punt (`2025\.`), want vóór een cijfer is hij in Markdown gewone tekst. Overwogen en verworpen: elke regel
opnieuw door de Markdown-lezer laten beoordelen; dat vraagt meer code en rekentijd zonder winst voor de gemeten waarden.

**R1-F2 · melding weg.** De aanname was dat een melding vervalt zodra de kopietekst verandert. Dat klopt voor het cijferpakket, waar ik de tekst zelf
wijzig, maar niet voor een antwoord waarvan de herkomst vanzelf binnenkomt. Bij een antwoord blijft de uitslag, met de tekst van die poging, nu staan tot
ik opnieuw kopieer. Dat geldt ook voor *Gekopieerd.* Opnieuw kopiëren geeft de volledige herkomst.

## Bewijs

Gemeten in de testomgeving op 26 december 2026 met AD.AS uit de gedeelde cache, de testdienst en het klembord van Chromium.

| Proef | Uitkomst |
|---|---|
| 1 · gewone vraag | drie waarden als op het scherm, drie regels in de lijst; de waarschuwing noemt getallen zonder verwijzing |
| 2 · foute links | vijf toevoegingen op het scherm, dezelfde vijf in de kopie direct achter hun getal; twee cijfers in de lijst |
| 3 · ondanks | geen knop tijdens het wachten; na Stop "Gestopt · Dit antwoord is niet volledig." |
| 4 · zonder links | herkomst aanwezig; "AIMM kon geen getal in dit antwoord bevestigen." |
| 4 · basis beschadigd; lezing hangt of geen verbinding (`d1bf2d0`) | kopiëren lukt; de kopie noemt wat ontbreekt en de reden, zonder bedrijf of peildata van het scherm |
| 5 · tegenvraag | de vraag staat bij het eerste antwoord en bij "Vijf jaar" in de tweede kopie |
| 6 · modelinvoer | zes beurten gaven zes verzoeken; na het kopiëren bij heropening nog steeds zes, en de opgeslagen beurten zijn gelijk |
| Intern adres in de vraag | “Klopt [+2,1%](aimm:423f-2) en aimm:groei hier?” geeft “Klopt +2,1% en interne verwijzing hier?”; geen `aimm:` in de kopie |
| Intern adres in een tegenvraag | vervangen in de kopie van het eerste antwoord en in die van “Vijf jaar” |
| R1-F1 · `[- 103 miljoen EUR](aimm:397b-145)` | vooraan een alinea, lijstpunt en citaat, en vet: de opnieuw weergegeven kopie toont overal `- 103 miljoen EUR`, zoals het scherm |
| R2-F1 · tien vormen, elk vooraan een alinea, lijstpunt, citaat en tabelcel, en één in een geneste lijst | `[- 103 miljoen EUR]`, `[ - 103 miljoen EUR ]`, `[+ 5%]`, `[-3.591 miljoen USD]`, `[−12,2%]`, zes spaties vóór het teken, `-[ 105]`, `[ 2025. …]`, `[ > 5%]` en `[ gewoon]`: alle 56 tekstdelen van de opnieuw weergegeven kopie zijn gelijk aan het scherm. `-3.591` en `−12,2%` blijven ongewijzigd |
| R2-F1 · in mijn vraag | `[ - 5 miljoen ](aimm:397b-141)` houdt zijn minteken; geen `aimm:` in de kopie |
| R1-F1 · verwante gevallen | `+ 7`, `> 5%`, een afgebroken link en een link in mijn vraag houden hun teken; midden in een zin en in een kop komt geen `\` |
| R1-F2 · klembord geweigerd, basis 6 s vertraagd | vóór en na binnenkomst van de herkomst: melding zichtbaar, tekst geheel geselecteerd; een nieuwe poging bevat de herkomst |
| Cijferpakket na het herstel | geweigerd klembord selecteert de tekst; na een andere rol vervalt de melding, zoals voorheen |
| Koersdatum en valuta | zie onder de tabel |
| Vorm van het Shell-gesprek (`d1bf2d0`) | citaatblok met vette labels en geneste opsomming, `##`- en `###`-koppen, tabel met `\|---\|---:\|`, kaartlink en vet bedrag blijven regel voor regel gelijk; alleen de links zijn vervangen |
| Randgevallen | afgebroken link: geen `aimm:`; losse adresregel, link in codeblok en open codeblok ook (`d1bf2d0`) |
| Verslagpassages (`d1bf2d0`) | vindplaats en "geen meegegeven passage" gelijk aan het scherm; de passage opent |
| Klembord geweigerd | melding, tekst zichtbaar en geheel geselecteerd |
| Weergave | naast de cijfers, 390 × 844 zonder overloop en met Enter; vergroot en met Tab (`d1bf2d0`) |

De proeven 1 tot en met 6 zijn vóór het herstel van R1-F1 en R1-F2 gedraaid; de R1-regels bij dat herstel en de R2-regels op de huidige versie. Wat met `d1bf2d0` is gemerkt, is alleen bij de overgenomen bouw gemeten; de code erachter is gelijk,
op `vervang` en de adresregel na. De TypeScript-controle slaagt.

**Hoe vaak dit speelt.** De monitor telde in het echte Shell-pakket 470 vastgelegde waarden: 37 beginnen met `−` (U+2212), 5 met een streepje en 53 met een
plus, steeds direct vóór het cijfer. Geen waarde heeft een spatie na het teken. Neemt de specialist de link precies over, dan leest Markdown geen van
die vormen als opsomming. Het verlies treedt alleen op als de specialist zelf witruimte toevoegt.

**Koersregel.** AD.AS heeft in de testomgeving geen koers en toont *geen prijsgegevens*. De monitor las bij het echte Shell-gesprek op poort 8504
(basis 17, 5 jaar) onder *Wat stuur ik mee?*: “Periode: 5 jaar · boekjaren 2021–2025” en “Peildata: jaarcijfers opgehaald op 24 december 2026 om
16:49 · koers van 23 december 2026 in EUR”. Die tekst komt uit `bestek` in `frontend/app/dialoog/basis.ts`, hier ongewijzigd; `kopie.ts` neemt
beide delen letterlijk over.

De vorm van het Shell-gesprek is
nagebootst door een antwoord met die opmaak in de testdatabase te zetten, naar de beschrijving van de monitor.

## Open

- Het echte Shell-gesprek staat niet in deze testomgeving. De eigenaar of monitor voert die proef uit op poort 8504, ook de zin uit beurt 1.
- Er is geen automatische test toegevoegd.
