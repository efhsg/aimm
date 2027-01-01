# Verslag: administratieve ISIN-wissel

## Wat de belegger krijgt

Bij CSV importeren herkent AIMM een administratieve ISIN-wissel zonder tegenboeking. Het overzicht toont dag, oud en nieuw
ISIN, het beursbericht en de twee bronregels. Na de bevestiging staat het bezit met de oorspronkelijke aankoop bij de
opvolger en loopt de bezitsperiode door. Vandaar leidt een link naar het oude aandeel, zijn beslissing en zijn lijsten.

## Hoe het werkt

- **Bron.** Per dag met een stukmutatie zonder order leest AIMM de openbare Eurex-index en elk bericht van die dag. De opvraag
  noemt alleen de kalenderdag. Opslag bewaart de pagina's; zij gelden een dag. Lukt ophalen niet, dan geldt het vorige
  bestand. Het bericht van 9 mei 2025 ligt als terugval bij de app. Het is op 1 januari 2027 opgehaald.
- **Administratief.** Een bericht telt alleen als zijn hele tekst uit bekende administratieve zinnen bestaat en de tabel één oud
  en één nieuw ISIN van het onderliggende aandeel noemt. Elke andere zin houdt de wissel open.
- **Bewijs in de rekening.** Nodig zijn één afboeking, één even grote bijboeking, een overzicht van ervoor en een van erna. De
  import wordt proefgerekend alsof de wissel geldt. Alle overzichten moeten dan aansluiten en geen andere regel mag nog twijfel geven.
- **Opslag.** Er komt geen boeking bij. De bestaande boekingen van alleen deze rekening verhuizen met hetzelfde nummer.
- **Geen uitzonderingen.** Geen bedrijfsnaam, ticker of ISIN staat in de verwerking. Eén regel geldt voor ING en DEGIRO.

## Bewijs

| Proef | Invoer en route | Uitkomst |
|---|---|---|
| ING, acceptatietest 1 | Nagemaakte exports via controle en bevestiging, met database en echt bericht | Beginstand 10, wissel, verkoop in augustus. Eén periode van 31-12-2024 tot 12-8-2025. Herhaling wijzigt niets. Het overzicht van eind 2024 sluit later los nog aan bij het oude ISIN |
| ING, acceptatietest 2 | Aankoop uit 2023 bij het oude aandeel, 3 stuks op een tweede rekening | 10 bij de opvolger met dezelfde boeking, 3 blijven staan. Zonder bijboeking, met 9 stuks of zonder een van de overzichten blijft alles open |
| DEGIRO, acceptatietest 3 | Volledige historie, wissel zonder Order ID | Eén positie van 10. Zonder het eerste of het laatste overzicht open. Met DE000A3CQWS0 als bijboeking blijven beide regels open |
| Scherm | Draaiende app, echte Eurex-opvraag en noteringkeuze, 1200 en 360 px | Wissel, bronregels, bevestiging en link naar oude analyse, beslissing en lijst werken. Geen horizontale overloop in het importoverzicht |
| Lezer | 28 echte berichten | Barrick, Douglas, Exxon Mobil, Fresenius en Sysco administratief. Splitsingen, overnames en kapitaalwijzigingen niet |
| Onafhankelijk (monitor) | Zes gemaskeerde echte ING-exports en vier historische overzichten, backendversie 8eff8779c9f93147 | Eén juiste wissel, alle controles sluiten aan, ook los na bewaren. Herhaling geeft nul nieuwe boekingen |

Na ontvangst van de uitslag van de monitor wijzigde de bouwer in de backend alleen of een nieuwe wissel in de lijst is uitgeklapt, en een test.
In de proef van de monitor kregen twee andere namen zonder ISIN een testnotering; hun identiteit is daarmee niet bewezen.

Ook los beproefd, niet als test bewaard: alle volgorden van de bestanden, open regels van een eerdere import die later bewijs krijgen,
een opvolger zonder notering, een splitsing op twee rekeningen, een opvolger met eigen oudere historie (blijft open), een open
verkoop onder de oude naam (blijft open) en een onbereikbare bron (blijft open).

## Grenzen

- Alleen wissels die Eurex meldt, zijn te herkennen. Andere blijven ter beoordeling.
- Noemt een verder administratief bericht ook iets anders, zoals een wijziging in een mandje (Schaeffler), dan blijft de wissel open.
- Is bij het oude aandeel een overboeking tussen rekeningen geboekt, of heeft het nieuwe ISIN al eigen historie van vóór de wissel, dan
  voegt AIMM niets samen en zegt het waarom.
- Staat een aankoop onder de oude naam nog zonder aandeel open, dan kiest de belegger eerst dat aandeel. Het oude ISIN staat dan als
  kandidaat klaar, ook zonder notering.
- De teksten van de adviezen S5 en S6 waren voor de bouwer niet te vinden. Verwerkt is wat de aanwijzing noemt: ontbrekend bewijs
  wordt benoemd en een peildatum vóór de wissel klopt ook na opslag.
