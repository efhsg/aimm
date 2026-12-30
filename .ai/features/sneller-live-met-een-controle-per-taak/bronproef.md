# Meetbasis voor één nieuwe lus

**Bronnen** · PromptManager project 36, AI-runs 31717 (onderzoek op `730b973`), 31765 (richting)
en 31766 (proefopzet). De cijfers hieronder komen uit die opgeslagen analyses.
De nieuwe proef is nog niet uitgevoerd.

## Referentie voor de proef

[Schermbugfix #308](http://localhost:8503/template-chain-run/detail?id=903&p=36) had twee ronden.
De tabel geeft minuten en seconden. Binnen een ronde liepen controles en review parallel.

| Ronde | Backend en typen | Architectuur | Opslag | Review | Berekend verschil bij gelijke start |
|---|---:|---:|---:|---:|---:|
| 1 | 1:47 | 0:38 | 5:46 | 1:42 | 3:59 |
| 2 | 1:09 | 0:27 | 3:17 | — | 2:08 |

Bij gelijke start bepaalt de langste overblijvende taak wanneer de lus verder kan.
De berekening is (346 − 107) + (197 − 69) = 367 seconden, **6 minuten en 7 seconden** voor twee
ronden. Dit is een schatting onder gelijkblijvende omstandigheden. De feitelijke winst tot live is onbekend.
De 29 seconden van de eigen suite van de bouwer zijn niet opgeteld omdat werk kon overlappen.

Gebruik bij de proef de feitelijke begin- en eindtijden van de stappen. Meet vanaf inleveren van
de bouw tot de volgende stap die alle vereiste uitslagen afwacht. Vergelijk die wachttijd per ronde
met dezelfde tijdvakken uit #308. Bij een ander aantal ronden blijven de vergelijking per ronde
en de totale doorlooptijd apart. Noteer verschillen in bouwomvang, wachtrij, herstel en overlap.
Ontbreekt een tijdstip, dan is de duur van de langste taak hoogstens een hulpmiddel voor een schatting.

## Waarom juist deze controles?

- In de tien laatst onderzochte geslaagde **codelussen** duurde de opslagcontrole in 29 van 29
  serverronden het langst. De tien laatst afgeronde **lussen inclusief drie specreviews** vormden
  een andere selectie. Daarin waren 15 serverronden. [#302](http://localhost:8503/template-chain-run/detail?id=897&p=36)
  had één bewezen dubbele volledige controle van 104 seconden. Bij #306 en #308 was de overlap
  waarschijnlijk. Bron is AI-run 31717, met de inhoud van merge `a87a5e7` en de bewijsregistratie.
- Pytest zelf duurde bij #305 26,27 seconden, bij #302 57,84 en bij #314 28,24. De tijd van
  [check.sh](../../../scripts/check.sh) omvat ook bouwen en opstarten. De typecontrole loopt parallel.
  [Coverage.py](https://coverage.readthedocs.io/en/latest/contexts.html) kan uitvoering per test
  vastleggen. De gemeten wachttijd geeft nu geen reden om zo'n registratie te onderhouden.
- [Opslagcontrole](../../../scripts/opslagcontrole.py#L1) toetst lezen, verwerken, omzetting naar JSON
  en tegenstrijdige koppelingen. Zij schrijft niets in PostgreSQL en bewijst geen financiële juistheid.
  [AIMM #79](../.archive/06a-kas-na-leases/implementation/report.md#L68) toont het risico van later
  ontdekken. De [nieuwe proef](../.archive/betrouwbare-cijfers-bij-verwerkingsfouten/bronproef.md) toont waarom
  alleen het behouden van de opgeslagen uitkomst onvoldoende is.
- [Bewijs](../../../scripts/bewijs.sh#L7) omvat backend, frontend, compose.yaml en twee scripts.
  De release ruimt bewijs ouder dan een dag op. De [eerdere databasefout](../../bugfix/.archive/release-zonder-gedragstest/report.md)
  verklaart waarom de volledige databaseproeven blijven.
- In project 36 legt bouwopdracht #288 de standaardcontroles al bij PromptManager. Bugfixopdracht
  #313 verlangt reproductie op de geraakte routes en laat de taakverdeling open (gelezen 30 december).
  Bij #314 startte de bouwer ondanks de bestaande afspraak een eigen controle vóór zijn laatste
  schermwijziging (AI-run 31676, beschreven in 31717). De feitelijke opdrachten in de proef geven
  de doorslag. Zie ook het [eerdere onderzoek naar #69](../../../docs/onderzoek/loop-69-retro.md).
