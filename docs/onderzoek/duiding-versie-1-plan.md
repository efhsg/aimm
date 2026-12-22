# Duiding, versie 1 — globaal implementatieplan

Uitwerking van de [beslissingen van 22 december 2026](verhaalmodus.md#beslissingen).
Dit is een plan op hoofdlijnen, geen spec. Elke stap krijgt een eigen spec met bronproef
voordat er gebouwd wordt. De volgorde staat ook in de [roadmap](../roadmap.md#duiding-in-gesprek-met-een-specialist).

## Wat versie 1 is

De belegger opent een aandeel, kiest een specialist en krijgt een kant-en-klare opdracht
om een gesprek mee te beginnen. De opdracht bevat de rol, de regels en de cijfers van
modus 1. Het gesprek zelf loopt in een AI-sessie buiten AIMM.

Wij gebruiken hetzelfde als werktuig: wat de specialisten vinden en missen, verbetert modus 1.

| Wel in versie 1 | Niet in versie 1 |
|---|---|
| Cijferpakket uit de opgeslagen analyse | Een model of modelsleutel in AIMM |
| Rollen en één sjabloon, als bestanden in AIMM | De module duiding en de wijziging van de architectuur |
| Een opdracht om te kopiëren | Het gesprek in AIMM zelf, en gesprekken bewaren |
| Een vaste manier om te oogsten | De synthese, de nalezer en een poort |
| | Slimme voorkeuzes van specialisten |

## De drie onderdelen

**Cijferpakket.** De cijfers van modus 1 voor één aandeel als leesbare tekst: per reeks de
jaren, de eenheid en de status (gerapporteerd, afgeleid, `≈`, open met reden). Het is een
tweede weergave van dezelfde opgeslagen uitkomst die het scherm toont. Het bevat wat
modus 1 op dat moment heeft, en groeit dus mee met elke stap in modus 1.

**Rollen.** Eén bestand per specialist, in de opbouw die in PromptManager is bewezen:
rol, focus, hoe je denkt, principes, zonder bijdrage. De eerste vijf komen uit de proeven:
fundamentele belegger, geopolitiek duider, sectorkenner, forensisch accountant en tegenstem.

**Sjabloon.** Eén opdracht met velden: de rol, het bedrijf, de peildatum, het cijferpakket
en de vraag van de belegger. Zonder eigen vraag geldt een vaste openingsvraag die om een
stuk in het vaste format vraagt. In het sjabloon staan de drie regels:

- geen getal over het bedrijf dat niet in het pakket staat;
- een feit over de wereld heeft een geopende en gelezen bron met naam, datum en link;
- geen advies over kopen of verkopen.

En twee oogstregels aan het eind van elk stuk: "de vergelijking die mijn lezing draagt" en
"wat ik miste".

## Waar het in de code hoort

Versie 1 past binnen de vijf modules. De bouwer beslist de precieze vorm; dit is het uitgangspunt.

| Onderdeel | Plek | Waarom |
|---|---|---|
| Cijferpakket | Rapportage, op de opgeslagen analyse-uitkomst | Het is een weergave. Betekenis, eenheden en status komen uit de analyse; de rapportage rekent niet |
| Rollen en sjabloon | Tekstbestanden op één plek in de repo, onder versiebeheer | Het is inhoud, geen code. De latere module duiding leest dezelfde bestanden |
| Opdracht samenstellen | Rapportage: velden invullen in het sjabloon | Er wordt niets beslist of berekend |

Er komt geen netwerk, geen model en geen nieuwe tabel bij. Vraagt het pakket een uitkomst
die de analyse nog niet levert, dan valt dat buiten de stap.

Uit te zoeken in de eerste spec:

- Verdienkracht en Prijs hebben elk een eigen opgeslagen uitkomst en een eigen tabblad. Het pakket heeft beide nodig.
- Banken en verzekeraars hebben andere maatstaven. Het pakket volgt wat hun pagina toont.
- Of de architectuurcontrole de map met rollen en sjabloon moet kennen.

## Stappen

Elke stap levert één zichtbaar, controleerbaar resultaat.

| Stap | Resultaat voor de belegger | Proef | Omvang |
|---|---|---|---|
| D1 · Cijferpakket | Op de pagina van een aandeel kan ik de cijfers van modus 1 als tekst bekijken en kopiëren | Het pakket van Shell en Ahold Delhaize toont dezelfde bedragen en statussen als het scherm, en dezelfde jaarcijfers als de pakketten van de proeven. Bij Sligro staan de open bedragen er met hun reden | Klein tot middel |
| D2 · Rollen en opdracht | Ik kies een specialist, stel eventueel een vraag en kopieer een opdracht waarmee ik een gesprek begin | Met de opdracht voor de forensisch accountant bij Shell levert een AI-sessie een stuk in het vaste format, met de twee oogstregels en zonder getal buiten het pakket | Klein |
| D3 · Oogst | Wat de specialisten vonden, staat in één tabel: regel of lezing, en wat zij misten | Voor de aandelen in Mijn aandelen staat de oogst in `docs/onderzoek`. De eerste kandidaat voor modus 1, de margebrug, heeft een conceptspec | Geen software |

**D1** is de enige stap met werk van betekenis. De pakketten van de proeven zijn met de
hand overgetypt; dat handwerk verdwijnt hier.

**D2** bouwt op D1. De vijf rollen bestaan als losse opdrachten in de
[bijlagen van de proeven](verhaalmodus.md#eerste-proef-shell); ze worden in de vaste opbouw gezet.

**D3** is een werkwijze. Na een ronde loopt iemand de vondsten langs met één vraag: is dit
een vergelijking van cijfers uit het pakket? Zo ja, dan is het een kandidaat voor modus 1.
Komt hij bij een tweede bedrijf terug, dan wordt het een spec.

## Volgorde ten opzichte van modus 1

1. **D1 en D2:** het werktuig.
2. **D3, doorlopend:** oogsten, met de margebrug als eerste kandidaat.
3. **Modus 1:** 07a en 07b (beide geaccepteerd), daarna 10 en 11. Elke stap vult het pakket
   met wat de specialisten in de proeven misten: prijs in perspectief, schuld en uitkeringen.
4. **Na versie 1:** de outlook in modus 1, het gesprek in AIMM zelf met de module duiding,
   en als laatste de synthese.

## Risico's

- **Een vrij gesprek oogst minder dan een vast stuk.** De vaste openingsvraag en de twee oogstregels vangen dat op.
- **Het pakket wordt lang.** Vijf of tien jaar, twee tabbladen en elke status: de opdracht moet leesbaar blijven voor een mens die haar plakt.
- **De belegger leest gezag in een rol.** De opdracht en het scherm noemen het een gesprek met een AI-rol.
- **Buiten AIMM is niets te controleren.** Wat de specialist antwoordt, ziet AIMM niet. De drie regels staan in de opdracht, maar niemand dwingt ze af.

## Open, en aan Erwin

- **Waar de opdracht staat op het scherm:** een eigen tabblad, of een knop op Verdienkracht en Prijs.
- **Eén sjabloon of één per rol.** Het plan gaat uit van één.
- **De outlook in het pakket.** De proeven hadden de verwachtingen van analisten en het bedrijf erbij, met de hand. In versie 1 ontbreken ze tot de outlook in modus 1 staat.
- **Analisten als betrouwbare bron** voor modus 1; zie de [open punten](verhaalmodus.md#open-en-aan-erwin).
