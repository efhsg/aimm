# Bouwverslag D4.5 · Het gesprek overzien

## Resultaat

Elke beurt heeft een rij met het begin van mijn vraag, de eerste zin van het antwoord, de AI-rol, het aantal gebruikte cijfers en zo nodig de stand.
Bij het openen staat alleen de laatste beurt open. Een klik opent of sluit een beurt. De kop noemt het onderwerp met het bedrijf erbij.
Alleen Rapportage is gewijzigd; opslag, opdracht en controle zijn gelijk gebleven.

## Waar de beslissingen staan

| Beslissing | Plaats |
|---|---|
| Wat een zin is, voor de rij en voor citeren, en wat een label is | `frontend/app/dialoog/zin.ts` |
| Wat AIMM achter een link zet; in de rij zonder reden en zonder webadres | `toevoeging` in `antwoord.tsx` |
| Het begin van mijn vraag | `berichtregel` in `editor.tsx` |
| Aantal, stand en de rij zelf | `beurt.tsx`; het aantal is dat van de knop |
| Welke beurt openstaat en waar het gesprek begint | `Gespreksvlak` in `index.tsx` |

- Een ingeklapte beurt blijft in de pagina staan en is alleen verborgen. Citeren werkt daardoor zonder nieuwe code.
- Een beurt die er na het openen bij komt, begint open. De eerdere blijven zoals ze staan.
- Een lopende beurt en een beurt met een open tegenvraag blijven open zolang dat duurt; de rij toont *Bezig* of *Wacht op jou*. Elke andere beurt is vrij inklapbaar.
- Een vette opening is alleen een label als zij de hele alinea is, of als er een dubbele punt of streep op volgt. Bevat een kop of vette
  opening een cijfer of link, dan is zij inhoud en geen label. Zij staat dan in de rij, zo nodig op een eigen regel boven de eerste zin.
- De rij houdt doorhalingen, opmerkingen van AIMM en het opschrift *Mijn aanname*.
- Na afkortingen als *N.V.* en *ca.* eindigt de zin niet. Citeren volgt dezelfde regel en geeft die zinnen nu ook heel.
- Een zin langer dan drie regels wordt in de rij afgekapt, behalve als er *niet te controleren* in staat. De vraag krijgt twee regels.

## Herstel na review 1

Gedeelde aanname: wat de rij van opmaak en opschriften weglaat, verandert de betekenis niet. Zij besliste op drie plaatsen in de rij: bij het label en bij
het platmaken van de zin in `zin.ts`, en bij `berichtregel` in `editor.tsx`. Daarnaast nam het inklappen aan dat mijn klik altijd voorgaat.

| Bevinding | Herstel | Proef op de herstelde versie |
|---|---|---|
| R1-F1 | labelregel versmald zoals hierboven; een regeleinde binnen een alinea beëindigt geen zin | “Bij +16,2% (niet te controleren) jaarlijkse winstgroei is de koers verdedigbaar.” Ook met dubbele punt, als hele alinea, met “16%” zonder link vóór een streep, en met een afgedwongen regeleinde blijft de voorwaarde staan |
| R1-F2 | een doorhaling gaat mee tot in de rij | “De koers is ~~niet~~ verdedigbaar.” met *niet* zichtbaar doorgestreept; ook binnen een link, met de opmerking erachter |
| R1-F3 | het bestaande opschrift staat vóór de aanname | “Mijn aanname: De winst groeit jaarlijks met 12%.” Een lege aanname geeft geen opschrift |
| R1-F4 | open volgt uit de toestand van de beurt, niet uit een eenmalige wijziging | klik en Enter laten een lopende beurt met *Stop* en een open tegenvraag open, ook als die tegenvraag na herladen niet meer de laatste beurt is. Na Stop of een voltooid antwoord is de beurt vrij inklapbaar |

Op dezelfde versie zijn de beginvormen hieronder opnieuw afgelezen, met openen, sluiten, herladen en het aanwijzen en loslaten van een getal op de kaart.
De overige metingen onder Bewijs zijn van vóór dit herstel; indeling en afmetingen van de rij zijn niet gewijzigd.

## Herstel na review 2

**R2-F1.** Aanname: aan de vorm is te zien of een kop of vette opening inhoudloos is. Zij besliste bij de alinea die alleen vette tekst is, bij de dubbele
punt of streep, en ook bij gewone koppen; de eerdere bescherming gold niet overal. Nu beslist `draagtInhoud` in `zin.ts` vóór elk van die drie: een cijfer of link maakt
er inhoud van. De opening en het oordeel erna staan samen in de rij. Een kop met een cijfer, zoals `## Bij 12% groei`, blijft dus ook staan. Dat is ruimer
dan de spec, die koppen overslaat, maar volgt *toon bij twijfel meer*.

**R2-F2.** Aanname: het laatste stuk van een link blijft altijd over. Nu draagt elk stuk de link en volgt de opmerking op het laatste zichtbare stuk.

| Begin van het antwoord, op de herstelde versie | In de rij |
|---|---|
| `**Bij 12% groei**`, lege regel, oordeel (R2-F1); ook als `##`-kop, na `**Ziet**` en met een lijst erna | “Bij 12% groei”, daaronder “De koers is verdedigbaar.” |
| `**Bij 12% groei:** De koers …` | Bij 12% groei: De koers is verdedigbaar. |
| `**Bij [+16,2%](…) groei**`, lege regel, oordeel | “Bij +16,2% (niet te controleren) groei”, daaronder het oordeel |
| `De groei is [**16%** ](…)`, met en zonder vervolg (R2-F2) | De groei is 16% (niet te controleren) |
| Zin die midden in een link eindigt; doorhaling en vet binnen één link | de opmerking blijft, eenmaal |
| `**Bij [+16,2%](…) jaarlijkse winstgroei**` met één regeleinde (R1-F1) | voorwaarde, opmerking en oordeel samen |
| `**Staat vast** — …`, `**De vergelijking die mijn lezing draagt**` | de zin erna |

In dezelfde run zijn de Shell-vormen, de testdienstvorm en de overige beginvormen hieronder ongewijzigd afgelezen.

## Bewijs

Gemeten op 26 december 2026 in de testomgeving met AD.AS, de testdienst en Chromium. De TypeScript-controle in de build slaagt.

**Beginvormen.** Antwoorden met deze vormen zijn in de testdatabase gezet en in de rij afgelezen. De drie Shell-vormen volgen de spec en de aanwijzing van
de eigenaar.

| Begin van het antwoord | In de rij |
|---|---|
| `**Ziet**`, lege regel, `De **groepswinst is …**.` (Shell 1) | De groepswinst is de nettowinst van Shell als geheel. |
| `Ja, juist het verschil …` (Shell 2) | Ja, juist het verschil tussen bedrijfsresultaat en groepswinst vind ik interessant. |
| Zin, daarna `## Onderzoeksprompt` (Shell 3) | Ik zou de volgende prompt gebruiken voor een diepgaand onderzoek met toegang tot de originele jaarverslagen. |
| `**Ziet** — Proefantwoord …` (testdienst) | Proefantwoord van de forensisch accountant op … |
| `**Conclusie** — …` en `**Conclusie**` met lege regel | de zin erna |
| `**Ziet**` met één regeleinde | label en zin samen: *Ziet De marge daalde in 2025.* |
| `20.630 miljoen USD in 2021 naar 18.119 miljoen USD in 2025. Tegelijk …` | tot en met *in 2025.* |
| `## Kop`, `**Let op:** … Shell N.V. Nederland daalde t.o.v. Q1 met ca. 5%.` | de hele zin zonder kop en label |
| `**De winst daalt.** Dat …` en `**Shell** – een oliebedrijf – verdient meer.` | blijven zin, geen label |
| Lijst | de tekst van het eerste punt |
| Tabel | geen zin; vraag, rol en aantal blijven |
| Onjuiste link en verzonnen link | “+16,2% (niet te controleren)” en “31,40 EUR (geen meegegeven kaart of cijfer)” |

**Vragen.** Shell 3 met vette zin, regelovergang en vervolg begint met “Shell verdient operationeel meer, terwijl er onderaan de streep minder
overblijft.” Een citaat vooraan wordt overgeslagen; alleen een citaat geeft het citaat.

| Proef uit de spec | Uitkomst |
|---|---|
| 1 · 1366 × 768 | na herladen rij 1, 2 en 3 en de vraag zonder schuiven in beeld, alleen 3 open; alles dicht past in het leesvak van 414 px |
| 1 · 390 × 844, Shell-vormen | de drie rijen eindigen op 371 px in een leesvak van 479 px, alleen 3 open; alles dicht past; geen overloop opzij en geen afgekapte zin |
| 2 · controleren | getal kiezen, ander cijfer op de kaart kiezen, beurt sluiten: aanwijzing en onderbouwing weg, focus blijft op de rij |
| 3 · citeren uit een ingeklapte beurt | citaat in de vraag; een klik erop opent de beurt bovenaan het leesvak |
| 4 · overstap en “ondanks” | nieuwe beurt open met *Bezig*; na Stop en inklappen eigen vraag en *Gestopt*, de regel over de andere basis blijft |
| 5 · tegenvraag | beurt blijft open met *Wacht op jou*, ook na herladen |
| 6 · modelinvoer | vijf verstuurde vragen, vijf verzoeken; openen, sluiten en herladen gaven er geen |
| Lezing hangt of mislukt | “getallen controleren…” en “cijfers niet te lezen” in plaats van een aantal |
| Tien rijen | de laatste vraag in beeld; op 900 × 500 begint het paneel bij die vraag |
| Weergave | openen met Enter; vergroten laat open en dicht staan |

## Open

- Het echte Shell-gesprek staat niet in deze testomgeving. De aantallen 8, 6 en 4 en de acceptatietest zijn daar te controleren op poort 8504.
- Een vet label dat op een punt eindigt en waar de zin direct op volgt, zoals `**Kort antwoord.** De winst …`, is niet van een zin te onderscheiden. De rij toont dan dat label.
- Een kop of vette opening zonder cijfer of link die toch een voorwaarde draagt, zoals `**Onder voorbehoud**`, `**Bij twaalf procent groei**` of
  `**Bij aanhoudende groei:** …`, is niet van een label te onderscheiden zonder woorden te herkennen. De belegger ziet in de rij dan alleen de zin erna,
  bijvoorbeeld “De koers is verdedigbaar.” De open beurt toont de voorwaarde wel. Of dit in echte antwoorden voorkomt, is niet vastgesteld.
- Citeren laat een doorhaling weg, zoals vóór deze stap: “De koers is ~~niet~~ verdedigbaar” wordt in een citaat “niet verdedigbaar”. De servercontrole leest het
  antwoord ook zo. Herstel raakt beide kanten en valt buiten deze weergavestap.
- Er is geen automatische test toegevoegd.
- In de testdatabase staan nagebootste gesprekken: *Groei van omzet tot winst*, *Vormen*, *Herstel* en *Tweede ronde*; de testdienst staat nog aan.
