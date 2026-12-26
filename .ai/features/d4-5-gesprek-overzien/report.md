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
- Een lopende beurt of een beurt met een open tegenvraag kan ik zelf sluiten. De rij toont dan *Bezig* of *Wacht op jou*. Komt er een tegenvraag
  binnen, dan gaat de beurt weer open.
- Een label telt niet mee als het op een eigen regel staat of door een dubbele punt of streep wordt gevolgd.
- Na afkortingen als *N.V.* en *ca.* eindigt de zin niet. Citeren volgt dezelfde regel en geeft die zinnen nu ook heel.
- Een zin langer dan drie regels wordt in de rij afgekapt, behalve als er *niet te controleren* in staat. De vraag krijgt twee regels.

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
| `**Ziet**` met één regeleinde | de zin erna |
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
| 5 · tegenvraag | beurt open met *Wacht op jou*, ook na herladen |
| 6 · modelinvoer | vijf verstuurde vragen, vijf verzoeken; openen, sluiten en herladen gaven er geen |
| Lezing hangt of mislukt | “getallen controleren…” en “cijfers niet te lezen” in plaats van een aantal |
| Tien rijen | de laatste vraag in beeld; op 900 × 500 begint het paneel bij die vraag |
| Weergave | openen met Enter; vergroten laat open en dicht staan |

## Open

- Het echte Shell-gesprek staat niet in deze testomgeving. De aantallen 8, 6 en 4 en de acceptatietest zijn daar te controleren op poort 8504.
- Een vet label dat op een punt eindigt en waar de zin direct op volgt, zoals `**Kort antwoord.** De winst …`, is niet van een zin te onderscheiden. De rij toont dan dat label.
- Er is geen automatische test toegevoegd.
- In de testdatabase staan twee nagebootste gesprekken, *Groei van omzet tot winst* en *Vormen*; de testdienst staat nog aan.
