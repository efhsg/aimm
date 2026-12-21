# Een ontbrekend bedrag herhaalt zijn technische reden op elke plek

## Symptoom

Bij Shell ontbreekt het bedrijfsresultaat voor 2021–2025. **Verdienkracht** toont
daarom geen marge en geen rendement op kapitaal. Dat is op zichzelf juist.
Maar de pagina van 1.135 woorden toont dezelfde reden 21 keer:

- vier keer in de kerncijfers voor marge en rendement, ook bij "Vergelijking niet vast te stellen";
- één keer onder **Waar blijft elke 100 USD omzet?**;
- tien keer in **Bekijk bedragen**, dat bij een ontbrekende marge vanzelf opengaat;
- zes keer onder **Rendement op aangewend kapitaal**.

De reden is geschreven voor de bouwer, niet voor de belegger: "De post
shel:InterestAndOtherIncome omvat volgens de ESEF-verankering baten binnen én
buiten de bedrijfsvoering … (in 2 versies van het jaarverslag over 2025)".
De belegger moet zoeken naar wat wél vaststaat. Dat zijn de omzet, de omloop
en de kasstromen. Twee grafieken blijven half leeg. **Waar blijft elke 100 USD
omzet?** toont alleen omzet. **Welke factor draagt het rendement?** toont alleen
de omloop, tot index 142.

Gezien op 20 december 2026 op `main` (`65032b2`) via
http://aimm-dev.localhost:8504/?verdienkracht=26, opgehaald op dezelfde dag.

## Oorzaak

- Normalisatie legt per bedrag één technische reden vast. Die is bedoeld voor
  **Herkomst**. Analyse geeft die reden ongewijzigd door aan elke afgeleide maat
  en elk jaar.
- Rapportage toont elke ontvangen reden ter plekke:
  [kerncijfers.tsx](../../../../frontend/app/verdienkracht/kerncijfers.tsx#L14),
  [rendement.tsx](../../../../frontend/app/verdienkracht/rendement.tsx#L105),
  [rapport.tsx](../../../../frontend/app/verdienkracht/rapport.tsx#L16) en
  de tabel, die bij een ontbrekende marge vanzelf opengaat
  ([rapport.tsx](../../../../frontend/app/verdienkracht/rapport.tsx#L43)).
- Niemand beslist welke ontbrekende gegevens één gezamenlijke oorzaak hebben.
  Niemand vertaalt die oorzaak naar wat de belegger ermee moet.

[Conceptspec 09g](../../../features/.archive/09g-bedrijfsresultaat/spec.md) lost de oorzaak
bij Shell zelf op. Het herhalingspatroon blijft dan bestaan voor elke onderneming
waarvan een bedrag open blijft, zoals volgens 09g ExxonMobil.

## Gewenst gedrag

**Eén melding per oorzaak, in beleggerstaal.**

1. Analyse groepeert ontbrekende maten naar hun gemeenschappelijke oorzaak.
   Per oorzaak levert ze één korte zin: wat ontbreekt, waarom in gewone woorden,
   en welke maten en jaren erdoor wegvallen.
   Voorbeeld: "Shell vermeldt geen bedrijfsresultaat. Daardoor ontbreken marge
   en rendement op kapitaal voor 2021–2025. Omzet, omloop en kas staan vast."
2. Rapportage toont die zin één keer, bij het eerste onderdeel dat erdoor
   wegvalt. Elk ander leeg getal toont **Ontbreekt** met een korte verwijzing.
   Status en periode blijven zonder kleur leesbaar.
3. De technische reden met begrip, publicatie en versies blijft in **Herkomst**.
4. Een grafiek toont alleen wat haar vraag beantwoordt. Ontbreekt de kern,
   dan vervalt de grafiek of krijgt ze een titel die past bij wat overblijft.
   De bouwer kiest welke van de twee.
5. **Bekijk bedragen** opent niet vanzelf om ontbrekende waarden te tonen.

Verander geen uitkomsten. Wat vaststaat, blijft staan.

## Acceptatie

Open **Verdienkracht** voor een onderneming waarvan het bedrijfsresultaat open
blijft: Shell zolang 09g niet is uitgevoerd, anders ExxonMobil.

1. De oorzaak staat één keer in gewone taal op het scherm. Er staan geen
   XBRL-begrippen of versie-aantallen buiten **Herkomst**.
2. Marge en rendement tonen **Ontbreekt** met een verwijzing, in kerncijfers,
   grafieken en tabel.
3. Omzet, omloop en kasstromen staan ongewijzigd. Bij Shell 2025 is dat
   266.886 omzet, 91,9 omloop en 42.863 − 18.947 = 23.916 kas na investeringen.
4. Geen grafiek stelt een vraag die ze niet beantwoordt.
5. Bij Ahold Delhaize verandert niets aan de pagina.

## Reparatie

**Oorzaak.** Analyse gaf de technische reden uit de normalisatie (`onzeker.resultaat`,
bedoeld voor **Herkomst**) ongewijzigd door aan elke afgeleide maat en elk jaar
(`rendement._bereken`, `ondernemingen._marge`, `kerncijfers._waarde`). Rapportage toonde elke
ontvangen reden ter plekke en opende **Bekijk bedragen** bij een ontbrekende marge. Niemand
groepeerde de open invoer tot één oorzaak.

**Herstel, op één plek per beslissing.**

- Analyse: nieuwe module `analyse/ontbrekend.py` beslist welke invoer van een jaar met
  jaarverslag open is (bedrijfsresultaat of netto-omzet) en welke maten daardoor wegvallen.
  Per open invoer levert `meldingen()` één zin in beleggerstaal, met jaren en wat in die jaren
  wél vaststaat. Kerncijfers geven de meldingen per periode mee (`ontbrekend`). Marge,
  rendement, kerncijfers en ontleding krijgen alleen de korte verwijzing
  "Bedrijfsresultaat niet vast te stellen". Een vergelijking zonder eigen waarde herhaalt geen
  reden. De technische reden blijft in de herkomst van het bedrag. `ANALYSEVERSIE` 12 → 13,
  zodat opgeslagen uitkomsten bij openen opnieuw worden berekend.
- Rapportage toont de melding één keer boven de kerncijfers. Elders staat **Ontbreekt** met de
  korte verwijzing. De rendementstabel verwijst met "reden hierboven" naar de lijst onder de
  grafiek. De bronpost van een open bedrijfsresultaat toont alleen **Herkomst**.
  **Bekijk bedragen** opent niet meer vanzelf. Zonder marge heet de eerste kaart
  **Jaarcijfers** in plaats van "Waar blijft elke 100 USD omzet?". De indexgrafiek stelt haar
  vraag alleen als rendement, marge en omloop alle drie een index hebben. Anders noemt de titel
  wat overblijft, en zonder lijnen vervalt de grafiek.

**Bewijs** (worktree-omgeving, Shell en Ahold Delhaize op 20 december 2026 opnieuw opgehaald
via `verzamel`):

- Shell, 5 jaar: één melding: "De jaarverslagen over 2021–2025 vermelden geen eenduidig
  bedrijfsresultaat. Daardoor ontbreken operationele marge en rendement op aangewend kapitaal
  voor die jaren. Omzet, omloop en kasstromen staan vast." De pagina telt 404 woorden.
  Buiten **Herkomst** staat geen `InterestAndOtherIncome` en geen versie-aantal, ook niet met
  alle tabellen open. Geen enkel uitklapblok staat vanzelf open. Kerncijfers, rendementstabel
  en tabel tonen **Ontbreekt** met verwijzing. Koppen: **Jaarcijfers** en
  **Netto-omzet per 100 aangewend kapitaal**, index 2021 = 100.
- Shell 2025 ongewijzigd: omzet 266.886, omloop 91,95, kas 42.863 − 18.947 = 23.916.
- Uitkomstvergelijking oude tegen nieuwe analyse op dezelfde opgeslagen jaarcijfers:
  bij Shell verschillen alleen redenteksten (94 velden). Er verandert geen waarde. Bij Ahold
  verschillen alleen de analyseversie en een lege lijst `ontbrekend`.
- Ahold, 5 jaar: dezelfde koppen, inclusief "Waar blijft elke 100 EUR omzet?" en
  "Welke factor draagt het rendement?". Geen **Ontbreekt**, geen melding.
- `sh scripts/check.sh`: 52 backendtests geslaagd, TypeScript zonder fouten.

**Onzeker of open.**

- Ahold, 10 jaar (reeks 2020–2025): rendement en omloop hebben geen index, omdat de beginbalans
  van 2020 niet bevestigd is. De grafiek toonde alleen de marge onder "Welke factor draagt het
  rendement?". Volgens punt 4 heet ze nu **Operationele marge**, index 2020 = 100. Dat wijkt
  af van acceptatiepunt 5 voor deze periodekeuze. De standaardweergave van 5 jaar is
  ongewijzigd.
- Shell, 10 jaar: de omloop van 2019 en 2020 ontbreekt om een andere reden, de balans. Onder de
  indexgrafiek staat die reden nog in technische taal, met versie-aantallen. Dat was al zo.
  Deze reparatie groepeert alleen open bedrijfsresultaat en netto-omzet.
- Banken en verzekeraars krijgen voor een open teller of open baten nu ook de korte verwijzing
  in plaats van de reden uit `onzeker`. Dit is niet met een echte publicatie beproefd.

### Herstel R1-F1: balans als eigen oorzaak

**Oorzaak.** `ontbrekend.py` kende alleen open bedrijfsresultaat en open netto-omzet als oorzaak.
Ontbrak het gemiddeld aangewend kapitaal omdat een begin- of eindbalans niet vaststond, dan viel
`kerncijfers._waarde` terug op de technische reden uit de rendementsberekening, met jaarverslag
en versie-aantallen. Die kwam per maat en jaar onder de indexgrafiek en in de vergelijking van de
kerncijfers terecht. Dezelfde aanname, dat alleen resultaat en omzet open kunnen zijn, beperkte
de groepering.

**Herstel.** `ontbrekend.py` herkent nu ook "kapitaal" als open invoer: een jaar met jaarverslag
zonder gemiddeld aangewend kapitaal. Voor de omloop telt een eigen omloopbasis als die er is.
Elke oorzaak legt naast haar zin vast welke maten ze kan raken en hoe je ziet dat ze open is.
Een melding noemt alleen de maten die in die jaren werkelijk wegvallen. De zinnen beginnen nu
met de jaren ("Voor 2019–2020 …"), zodat elke oorzaak hetzelfde patroon volgt. `kerncijfers`,
`rendement` en de rapportage zijn niet gewijzigd: ze vragen de verwijzing al via `ontbrekend`
op. De technische balansreden blijft in **Herkomst** van het gemiddelde. De test voor een hiaat
verwacht nu voor de omloop de korte verwijzing en twee meldingen: resultaat en kapitaal.

**Bewijs** (dezelfde opgehaalde Shell- en Ahold-gegevens; de oude cache van analyseversie 13 is in
deze omgeving gewist, zodat de pagina opnieuw rekent):

- Shell, 10 jaar: twee meldingen. "Voor 2019–2025 vermelden de jaarverslagen geen eenduidig
  bedrijfsresultaat. …" en "Voor 2019–2020 staan de begin- of eindbalansen niet eenduidig vast,
  en daarmee het gemiddeld aangewend kapitaal. Daardoor ontbreken rendement op aangewend kapitaal
  en omloop voor die jaren. Omzet en kasstromen staan vast."
  Onder de grafiek staat "Netto-omzet per 100 aangewend kapitaal · 2019–2020 · Gemiddeld
  aangewend kapitaal niet vast te stellen". Met alle tabellen open staan buiten **Herkomst** nul
  keer "versies", "InterestAnd", "Beginstand:" en "beginbalans van". Voorheen stonden er drie
  versie-aantallen.
- Shell, 5 jaar: ongewijzigd ten opzichte van de vorige ronde. Er is één melding, geen
  technische tekst en de pagina telt 404 woorden.
- Oude tegen nieuwe analyse op dezelfde opgeslagen jaarcijfers: bij Shell en Ahold verschillen
  alleen redenteksten, meldingen en de analyseversie, geen enkele waarde.
- Ahold, 5 jaar: dezelfde koppen, geen melding, geen **Ontbreekt**.
- `sh scripts/check.sh`: 52 backendtests geslaagd, TypeScript zonder fouten.

**Gevolg voor Ahold, 10 jaar.** De open beginbalans van 2020 geeft daar nu ook één melding.
De vergelijking in de kerncijfers en de lijst onder de grafiek tonen de korte verwijzing in
plaats van "De beginbalans van 2020 is niet bevestigd in het jaarverslag over 2021." Daarmee
verandert deze periodekeuze bij Ahold meer dan alleen de grafiektitel. Ook dat volgt gewenst
gedrag 1–4 en wijkt af van acceptatiepunt 5 (R1-F6).

**Niet in deze stap.** R1-F4 is niet aangepakt: de indexgrafiek beoordeelt alleen de indices in
het basisjaar. Andere oorzaken lopen nog via de reden met jaarverslag: een balansconflict, een
niet-positief gemiddelde of een ontbrekend boekjaar. Ze kwamen bij Shell en Ahold niet voor.

<!-- promptmanager-loop-run-trace run=658 -->
### Runspoor AIMM #63

Dit runspoor vat het opgeslagen bewijs van AIMM #63 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #63
- Keten: `Bugfix`
- Branch: `delivery/run-658-ontbrekend-overal-herhaald` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `813fd05a1c87`, spec `1ed40acc030a`

#### Release

- Releasecommit: `3bb4c24f7682`
- Mergecommit: `f57f6245c177`
- Gedeployde commit: `f57f6245c177`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `813fd05a1c87`, spec `1ed40acc030a`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `813fd05a1c87`, spec `1ed40acc030a`
- Eerdere controlerondes: 1

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `e7af35f5ca5b`, spec `1ed40acc030a`, bevindingen: 6
  - hoog: De groepering behandelt uitsluitend bedrijfsresultaat en omzet, waardoor bij Shell na de keuze voor tien jaar de balansproblemen van 2019 en 2020 nog steeds afzonderlijke technische verklaringen met versie-aantallen onder de grafiek opleveren en de belegger zelf moet uitzoeken waarom de omloop ontb…
  - hoog: Bij Shell 2025 bevat de opgeslagen herkomst van het bedrijfsresultaat alleen de technische reden en een lege feitenlijst, waardoor de verwijzing naar de twee versies van het jaarverslag met de verkorte redenteksten uit Herkomst verdwijnt en de belegger de onzekerheid daar niet volledig kan herleide…
  - middel: Ook bij Shell over vijf jaar toont de geopende bedragentabel het opgeslagen XBRL-begrip ifrs-full:Revenue rechtstreeks naast de omzet buiten Herkomst, in strijd met acceptatiepunt 1.
  - middel: De grafiek bepaalt uitsluitend aan de hand van de beschikbare basisjaarindices of zij de rendementsvraag kan beantwoorden en toont ontbrekende eindwaarden als een streepje, waardoor bij een ontbrekend recent bedrijfsresultaat de vraag kan blijven staan zonder berekenbare bijdrage en zonder de gevra…
  - middel: De gedeelde rendementsberekening vervangt ook bij banken en verzekeraars de specifieke onzekerheidsreden door een korte verwijzing, terwijl alleen de ondernemingsanalyse de bijbehorende gezamenlijke melding levert, zodat bij die modellen de belegger uitleg verliest zonder dat de herhaling wordt opg…
  - laag: Bij Ahold Delhaize over tien jaar vereist de ontbrekende beginbalans een aangepaste grafiektitel volgens punt 4 terwijl acceptatiepunt 5 iedere paginawijziging uitsluit, zodat de bouwer beide eisen voor deze periode niet tegelijk kan naleven.
  - Tegelijk met de controles (item #11353): controles green in 23 s, review in 62 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 7, gecontroleerde versie inhoud `813fd05a1c87`, spec `1ed40acc030a`, bevindingen: 3
  - middel: Bij een beschikbaar basisjaar en een ontbrekend bedrijfsresultaat in het eindjaar blijven alle drie de indexreeksen bestaan, waardoor de grafiek nog steeds vraagt welke factor het rendement draagt terwijl de analyse geen bijdrage kan berekenen en de legenda ontbrekende eindwaarden zonder verwijzing…
  - middel: De nieuwe balansgroepering combineert alle getroffen jaren met alle getroffen maten, waardoor bij een afzonderlijke omloopbasis de melding ten onrechte kan zeggen dat ook het rendement ontbreekt in een jaar waarvoor de belegger wel een betrouwbaar rendement heeft.
  - laag: De opgeslagen tienjaarsanalyse van Ahold Delhaize bevestigt een ontbrekende beginbalans in 2020, waardoor de vereiste gezamenlijke melding en passende grafiektitel botsen met de eis dat de pagina ongewijzigd blijft en een bedrijfsspecifieke uitzondering strijdig zou zijn met CLAUDE.md.
  - Tegelijk met de controles (item #11360): controles green in 24 s, review in 52 s

#### Acceptatieproeven

- Versie `3bb4c24f7682`: AFKEUREN

#### Eigenaarsbesluiten

- 2026-12-20 21:00:44: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
