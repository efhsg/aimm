# Een juiste cijferlink krijgt de waarschuwing ‘ander begrip’

**Vervangen op 31 december 2026** door [Naam bij de cijferlink](../../naam-bij-cijferlink/report.md). AIMM-lus #337 stopte op
besluit van Erwin na negen afgekeurde reviews. Er is niets van uitgebracht.

## Symptoom

Live na [D9](../../../features/.archive/d9-actieve-beurt/spec.md), AIMM #336, 30 december 2026.
Shell PLC, SHELL.AS, Euronext Amsterdam, 2021–2025. De Sectorkenner via Codex bespreekt
*Van bedrijfsresultaat naar groepswinst*. Bij vraag één kan ik de belastinglast controleren.
Bij vraag twee wijst AIMM dezelfde post af. Bij beide vragen wijst het ook de operationele betaling af.
De reden luidt telkens ‘hier staat een ander begrip’, terwijl de geopende verwijzing het bijpassende
bedrag, jaar en begrip toont.

Uit de opgeslagen antwoorden, met de oorspronkelijke verwijzingen. De sleutels horen bij deze levering.
Gebruik bij naspelen de bijbehorende sleutels van het eigen pakket.

```md
Shells winstbelasting daalde van [−13.401 miljoen USD](aimm:31c8-39) in 2024 naar [−11.637 miljoen USD](aimm:31c8-40) in 2025.

De daadwerkelijk betaalde operationele winstbelasting bedroeg [−11.638 miljoen USD](aimm:31c8-285) in 2025, tegenover 6.589 miljoen bij BP en 9.622 miljoen bij TotalEnergies.

| Daadwerkelijk betaald in 2025 | Bedrag |
|---|---|
| Winstbelasting op operationele activiteiten | [−11.638 miljoen USD](aimm:31c8-285) |

Op de kaart [Van bedrijfsresultaat naar groepswinst](aimm:winstbrug) staat voor 2025 een geboekte winstbelasting van [−11.637 miljoen USD](aimm:31c8-40).
```

In Shells ESEF 2025 is f-40 de belastinglast, f-402 het operationele deel van de betaling.
De [bronproef van D9](../../../features/.archive/d9-actieve-beurt/spec.md#bronproef) onderbouwt ook
waarom de totale betaling van 11.884 miljoen USD buiten die twee links valt.

## Oorzaak

Rapportage vergelijkt de tekst rond een cijfer met begrippen uit het pakket.
`anderBegrip` en `weerlegd` in `frontend/app/dialoog/uitspraak.ts` behandelen een herkende naam
in de omgeving als tegenspraak, ook als die naam bij de kaart hoort of slechts een deel van de
volledige omschrijving is. Zonder de kaartnaam slaagt de controle van de geboekte last.
Bij de betaling herkent AIMM ‘winstbelasting’ als de last en mist het de kwalificatie die past bij
*Income taxes paid, classified as operating activities*. Dit gebeurt in de zin en in de rijkop.
Het probleem is met de opgeslagen teksten gereproduceerd op `e8457afb`.

## Gewenst gedrag

Rapportage beoordeelt het begrip dat bij het gelinkte bedrag hoort in de zin of tabel.
Een verwijzing naar de kaart en een passende Nederlandse omschrijving van een Engelse bronpost
laten een juiste cijferlink bruikbaar. De belegger kan vanuit elk antwoord de bijbehorende post
openen. Een werkelijke tegenspraak blijft zichtbaar, ook als het bedrag gelijk is.
Behoud de controle op jaar, waarde, teken, eenheid en status. Wijzig de opgeslagen antwoorden,
de jaarcijfers en de berekeningen niet. De oplossing geldt onafhankelijk van onderneming en bedrag.

## Acceptatie

Speel de fragmenten hierboven met de Shell-cijfers uit de gedeelde levering in de testomgeving na.
De last van −11.637 miljoen USD opent in beide zinnen *Winstbelasting 2025* op de winstbrug.
De betaling van −11.638 miljoen USD opent in zin en tabel de operationele belastingbetaling
op *Brug van winst naar kas*. Deze vermeldingen geven geen waarschuwing.

Houd de waarde en link naar f-402 gelijk en verander de rijkop in *Totale winstbelasting* of
*Winstbelasting op investeringsactiviteiten*. Beide blijven herkenbaar onbevestigd.
Noem in de zin met de kaartlink de −11.637 miljoen USD de groepswinst in plaats van de
geboekte winstbelasting. Ook dan blijft de waarschuwing bij het bedrag staan.
