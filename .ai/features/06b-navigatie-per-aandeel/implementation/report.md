# Stap 06b — Verslag van de bouw

## Resultaat

Elk aandeel heeft één kop met kruimelpad, naam, notering met beursvaluta en de tabbladen
**Verdienkracht** (`/?verdienkracht=<id>`) en **Prijs** (`/?prijs=<id>`). Prijs toont alleen
"Nog niet berekend. Koers en waarde per aandeel volgen in een latere stap." De tegel Prijs is weg.

- `frontend/app/aandeel.tsx` toont de kop en het gekozen tabblad en bewaart de periodekeuze.
- `frontend/app/verdienkracht/jaarcijfers.ts` bevat het bestaande openen en ophalen, inhoudelijk
  ongewijzigd. Het hoort nu bij de pagina van het aandeel. Daardoor loopt een ophaalbeurt door op
  Prijs en blijft de bestaande vergelijking werken, zonder extra opslag of verzoek.
- De melding na een update van AIMM tijdens **Opnieuw ophalen** blijft bewaard bij het wisselen.
- De links onder de tegels lopen via Next. Met een gewoon anker bleef Prijs in beeld als je na
  tegellink en Prijs op terug drukte; dat is in de browser nagegaan.
- `docs/ontwerp/design.md` beschrijft de gebouwde kop en de nieuwe regel over beursvaluta.
  Verschoven regelverwijzingen zijn bijgewerkt.

Alleen Rapportage is gewijzigd.

## Bewijs

Invoer: `sh scripts/klaarzetten.sh SHEL.LSE INGA.AS NN.AS` in de eigen testomgeving. De proeven liepen
via `metBrowser` op de gebouwde versie.

| Proef | Uitkomst |
|---|---|
| Alle tekst onder de kop, ook ingeklapt, vóór en na, bij 5 en 10 jaar | Gelijk bij Shell, ING en NN. Alleen de tegel Prijs verdween bij Shell. |
| Nulmeting Shell, 5 jaar | 10,3%, 9,5%, 126,6% en 21.768 miljoen USD. Herinvestering 2.029 en gemiddeld 3.252, afgeleid uit tabel. |
| Kop | "SHEL · Londen · noteert in GBX · boekjaar loopt tot eind december". Bij ING en NN is het einde van het boekjaar niet bekend en valt dat deel weg. Gelijk op beide tabbladen, ook na herladen. |
| Wisselen, terug, vooruit en herladen | Het tabblad blijft staan, 10 jaar blijft gekozen en wisselen geeft geen enkel POST-verzoek. |
| 320, 375 en 1280 pixels breed | Geen overloop van de pagina. Tabbladen zijn minstens 44 pixels hoog. |

**Opnieuw ophalen met gecontroleerde antwoorden.** Bij Shell 2025 veranderden de marge
(10,33% → 12,35%) en de geschatte vervangingsbehoefte (16.918 → 20.000 miljoen USD).
De melding was gelijk in drie gevallen: op Verdienkracht gebleven, afgerond op Prijs, en afgerond
op Prijs na herladen. Terug tijdens het ophalen was de voortgang zichtbaar.
Per geval ging er precies één verversingsverzoek uit.

## Grenzen

- Er is niet live opgehaald bij de bronnen. De ophaalbeurt is alleen met gecontroleerde antwoorden bekeken.
- De Amsterdamse notering van Shell uit de acceptatietest staat niet in `loop-65`; Londen is gebruikt.
- De periodekeuze begint na herladen weer bij 5 jaar, zoals voorheen.
- Wie het adres van Prijs rechtstreeks opent bij een aandeel zonder jaarcijfers, start de eerste
  ophaalbeurt, net als bij het openen van Verdienkracht. De kop gebruikt dezelfde gegevens.
- Er is geen blijvende test toegevoegd. `check.sh` en `architectuur.sh` zijn niet gedraaid;
  de productiebouw met typecontrole slaagde.
