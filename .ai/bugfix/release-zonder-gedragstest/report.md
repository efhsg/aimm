# De release zet een samengevoegde versie live zonder de gedragstest

## Symptoom en bronproef

[CLAUDE.md](../../../CLAUDE.md) legt bij **Eerst Opslag raadplegen** vast: "Een gedragstest bewaakt
de volgorde en de uitzonderingen." Die test staat in
[test_bronlevering.py](../../../backend/tests/test_bronlevering.py) en heeft dertien gevallen. Zij
heeft een database nodig en slaat zichzelf over als `AIMM_TEST_DATABASE_URL` ontbreekt.

Vastgesteld op 28 december 2026 op `main` (67a83c5):

- **De release kiest de route zonder database.** [release.sh](../../../scripts/release.sh) pakt de
  samengevoegde versie uit in `artifacts/.release.*` en draait daar
  [check.sh](../../../scripts/check.sh). Die kopie is geen worktree met een eigen testomgeving.
  `check.sh` draait de tests dan zonder netwerk en zonder database.
- **Overslaan telt als groen.** Dezelfde opdracht op de zes testbestanden met een databasetest gaf
  151 geslaagd en 18 overgeslagen, met status 0. Overgeslagen zijn alle dertien gevallen van de
  gedragstest en één test in elk van `test_aandelen`, `test_indeling`, `test_opruimen`,
  `test_overgang` en `test_prijs`.
- **Juist de ongeteste versie mist de test.** In een lus draait de suite wel met database, op de
  kandidaat. De release controleert alleen opnieuw als `main` intussen buiten Markdown is
  veranderd. Die samengevoegde versie heeft niemand met database getest. Bij een handmatige
  release, zoals 46c3232, is er geen eerdere run met database.

**Gevolg.** Een wijziging op `main` kan samen met de branch de volgorde breken: ophalen vóór
Opslag is geraadpleegd, of doorgaan na een leesfout. Die versie gaat live zonder dat iets rood
wordt. Er is geen geval bekend waarin dit is gebeurd.

**Oorzaak.** Of de databasetests draaien, hangt af van de map waarin `check.sh` staat, niet van
wie de uitkomst gebruikt. En een overgeslagen test is voor de release niet te onderscheiden van
een geslaagde.

## Gewenst gedrag

De release zet een versie alleen live als de gedragstest op precies die versie is geslaagd. De
andere databasetests draaien in dezelfde run mee. Bewijs van dezelfde versie mag worden
hergebruikt, zoals nu.

Kan de gedragstest niet draaien, dan weigert de release met de reden en zet zij `main` terug,
zoals bij een mislukte controle. Overgeslagen is niet geslaagd.

De test draait niet in de database van de belegger en wijzigt de gedeelde broncache niet. Na
afloop blijft er niets van achter.

De release werkt op beide plekken waar zij nu draait: in de runner van PromptManager, als
`appuser` en zonder mapkoppelingen, en handmatig op de host met de engine uit
[Starten](../../../README.md#starten). Een lus controleert haar kandidaat zoals nu. Meld in het
verslag hoeveel langer de release duurt.

**Buiten dit rapport.** De architectuurcontrole en de opslagcontrole draaien evenmin bij een
release. Dat blijft een open punt op de [roadmap](../../../docs/roadmap.md).

## Acceptatie

1. Pak de te leveren versie uit in een map onder `artifacts/`, zoals de release doet, en draai
   daar de controle die de release gebruikt. De uitvoer toont dertien geslaagde gevallen van de
   gedragstest en geen overgeslagen databasetest. De status is 0.
2. Wijzig in die kopie één verwachte uitkomst van de gedragstest. De controle eindigt met een
   foutstatus en noemt het geval.
3. Maak de database voor de test onbereikbaar. De controle eindigt met een foutstatus en noemt
   de reden. Zij wordt niet groen met overgeslagen tests.
4. Vergelijk de database van de draaiende omgeving vóór en na stap 1. Er is geen schema
   bijgekomen en het aantal aandelen is gelijk.
5. `sh scripts/check.sh` in de werkmap van de lus draait de suite met database, zoals vóór deze
   wijziging.
