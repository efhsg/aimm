# Een onzekere kasopgave blokkeert Verdienkracht

## Symptoom

Bij Samsung Electronics Co Ltd (SSNLF.US) toont Verdienkracht op 5026b2ed
‘Jaarcijfers laden mislukt’ en een lege kaart Jaarcijfers. Opnieuw openen
loopt op dezelfde fout. Registerlevering 2bf83ef798d2 voor LEI 9884007ER46L6N7EI764
levert in Normalisatie zes jaarregels (2020–2025) op. In elk jaar is de
operationele kasstroom open en ook de omzet onzeker, inclusief 2025.

## Oorzaak

Gereproduceerd met Broncache.levering op die registervermelding en
normalisatie.normaliseer(levering, ()). In ondernemingen/kasstroom.py geeft
kasopgave bij een onduidelijke periode, valuta of grondslag alleen een reden.
Ook bij verschillende activiteiten bestaat die vorm. herkomst.vul_aan behandelt
elke gevulde kasopgave als een opgave met periode. _kas leest start ook als
er geen posten zijn. KeyError('start') breekt werk_bij af voordat de reeks
en analyse bewaard zijn. Dit is ook de fout in het API-log voor deze LEI.

De onzekerheid heeft hier een tweede oorzaak. De ESEF-bestanden bevatten
dezelfde perioden in KRW en USD. De omzet over 2021 is in de verslagen
2021 en 2022 telkens 279.604.799 miljoen KRW, maar respectievelijk
244.388.604 en 216.555.107 duizend USD. Ook voor 2022 blijft de omzet in KRW
gelijk en verandert het USD-bedrag in het volgende verslag. In dezelfde
levering noemt EODHD voor balans, kasstromen en resultatenrekening KRW.
De keuze tussen valuta valt buiten dit herstel en krijgt een eigen specificatie.

## Gewenst gedrag

Normalisatie behoudt een kasopgave met alleen een reden zonder er bedragen,
periode of bronposten bij te verzinnen. De analyse kan worden bewaard en
Verdienkracht laat zien waarom de kasstromen open blijven. De selectie van
bedragen en de herkomst van onderbouwde kasstromen blijven intact.

## Acceptatie

Open Samsung met bovenstaande levering in de testomgeving en open opnieuw
zonder verversen. Controleer dat de analyse bewaard is, de verwerkingsfout
wegblijft en dat bij een onbesliste kasopgave de reden zichtbaar blijft.
Controleer daarnaast bij een eenduidige
kasopgave uit de broncache dat bedrag, periode en bron van de operationele
kasstroom gelijk blijven aan de startversie.

## Reparatie

**Oorzaak.** `kasopgave` kent twee vormen: een opgave met periode, bedragen en bronposten, of alleen een
reden. `_kas` in `backend/aimm/normalisatie/herkomst.py` legde voor beide herkomst vast en las altijd de periode.

**Herstel.** `_kas` laat een opgave zonder periode ongemoeid, want daar valt geen bedrag te herleiden. Dat geldt
voor beide redenen die `kasopgave` zo teruggeeft: geen eenduidige periode, valuta of grondslag, en verschillende
activiteiten. De andere lezers in Normalisatie en Analyse konden de vorm al aan. `werk_bij` is de
gedeelde route voor ophalen, verversen en openen, dus het herstel geldt voor alle drie.

**Bewijs.** Alles uit de gedeelde broncache, zonder bronvraag.

| Invoer | Startversie d2cb3d87 | Herstel |
|---|---|---|
| Samsung, register 2bf83ef798d2 | `KeyError('start')` in `_kas` | Zes jaren (2020–2025), elk met alleen de reden |
| adidas, register 0ac036038b3a, ESEF | 6.989 miljoen EUR, 2024-12-30 t/m 2025-12-28, verslag 724500C9GNBV20UYRX36-2025-12-28-ESEF-NL-0 | Gelijk |
| Nike, register a04585180bdd, SEC | 2.868 miljoen USD, 2025-06-01 t/m 2026-05-31, verslag 0000320187-26-000088 | Gelijk |

Bij adidas en Nike is ook de controlesom van de hele reeks en van de hele analyse gelijk aan de startversie.

In de testomgeving is Samsung met dezelfde stappen als `klaarzetten.sh` bewaard, maar uit het register,
omdat de levering niet in de standaardlijst staat. Verdienkracht opent zonder verwerkingsfout. Opnieuw openen
zonder verversen toont dezelfde tekst en laat de bewaarde uitkomst ongewijzigd. De reden met het verslag
staat per jaar bij de kerncijfers, op de kaarten, in ‘Bekijk bedragen’ en in het cijferpakket. De openingsvraag bij
‘Van winst naar kas’ noemt de verhouding open. Prijs en Beslissing openen ook. Op 360 pixels breed loopt de pagina niet over.
`scripts/check.sh` (532 tests) en `scripts/architectuur.sh` zijn groen.

**Geen nieuwe test.** `scripts/opslagcontrole.sh` verwerkt ook de registerleveringen, waaronder deze, en wordt
rood als deze fout terugkomt. De volledige opslagcontrole is in deze stap niet gedraaid.

**Open.**
- De keuze tussen KRW en USD. Tot die er is, blijven omzet, bedrijfsresultaat en kasstromen van Samsung open.
- De vorm ‘verschillende activiteiten’ is uit de code beoordeeld en niet met een echte levering beproefd.
- Onder ‘Wat blijft over na investeringen?’ staat alleen dat de bedragen ontbreken. De reden staat direct daaronder
  per jaar; die bestaande zin is niet gewijzigd.

<!-- promptmanager-loop-run-trace run=950 -->
### Runspoor AIMM #355

Dit runspoor vat het opgeslagen bewijs van AIMM #355 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #355
- Keten: `Bugfix`
- Branch: `delivery/run-950-kasopgave-zonder-periode` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `815ed5d8d7b2`, spec `dc4f279071b9`

#### Release

- Automatisch geaccepteerd op 2026-12-31 15:03:24 na een positieve acceptatieproef (item #16490).
- Releasecommit: `707c505a84c9`
- Mergecommit: `8e55041353fd`
- Gedeployde commit: `8e55041353fd`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `815ed5d8d7b2`, spec `dc4f279071b9`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `815ed5d8d7b2`, spec `dc4f279071b9`
- Opdracht `sh scripts/opslagcontrole.sh --bij-wijziging`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `815ed5d8d7b2`, spec `dc4f279071b9`
- Eerdere controlerondes: 0

#### Hoofdbranch

- Hoofdbranch `0ed825f8934b` samengevoegd vóór de review: merge `707c505a84c9`
- Controles op het samengevoegde resultaat (item #16481): uitkomst green

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `815ed5d8d7b2`, spec `dc4f279071b9`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #16481): controles green in 659 s, review in 23 s

#### Acceptatieproeven

- Versie `707c505a84c9`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
