# Bouwverslag 09f1 · Eén interface voor de normalisatie van het bedrijfsresultaat

Startcommit `4240ea2` (spec SHA-256 `5b3f928d…`), vóór 09g. Werkmap `delivery/run-660-09f1-strategieen-bedrijfsresultaat`.
Dit verslag beschrijft alleen wat deze bouwstap deed en mat. Alle bewijs hieronder komt van dezelfde versie van de werkmap.

## Uitkomst in het kort

- `sh scripts/check.sh` is geslaagd: 53 backendtests met PostgreSQL en de frontend-typecontrole.
- `sh scripts/architectuur.sh` geeft A1–A5 = 0 en "geen schendingen", zowel voor de productiecode
  als voor `scripts/architectuur/voorbeelden/schoon`. Beide hebben exitstatus 0.
- `sh scripts/vergelijk.sh 4240ea2` geeft voor alle 20 ondernemingen **gelijk** op alle 7 onderdelen
  (140 keer). Het resultaat is "alles gelijk" met 0 overige verschillen en exitstatus 0.
- Er zijn geen versieverhogingen. De opgeslagen statussen, velden, toelichtingen en bronverwijzingen blijven gelijk.

## Wijziging

**Strategieën** staan in `backend/aimm/normalisatie/ondernemingen/strategieen/`. Elke module heeft
één ingang met de naam van de module en hetzelfde argument (`invoer`):

| Volgorde | Module · ingang | Was |
|---:|---|---|
| 1 | `gerapporteerd` | `_gerapporteerd` en de `direct`-tak |
| 2 | `lasten_met_rente` | `_vermengd` |
| 3 | `gescheiden_lasten` | `_gescheiden`, `_uitsplitsing`, `_indeling` |
| 4 | `ifrs_uitsplitsing` | `_ifrs_indeling`, `_voor_financiering`, `_netto_omzet`, `_gemengde_posten` |
| 5 | `us_gaap_uitsplitsing` | `_jaarposten` |

Elke strategie kiest zelf haar passende rollen en geeft één van drie beslissingen terug.
De beslissingen staan in `ondernemingen/resultatenrekening.py`.

- `NietVanToepassing(groepsrekening)`: de aanroeper probeert de volgende strategie. De vlag
  vertelt de slotreden of er een kandidaat-groepsrekening was. Dat vervangt de oude lijsten `ifrs` en `uitsplitsingen`.
- `Vastgesteld(bedrag, onderbouwing, herkomst, omzet)`: de strategie levert zelf de termen, tekens
  en tegenproef (`herkomst`). Ze levert ook het bewijs voor de omzetkeuze (`omzet`): goederenomzet
  bij een sluitende brutowinststaat en contractomzet bij een dubbele berekening. `_berekening`, dat
  de termen achteraf uit `methode` reconstrueerde, en de controles van `goederen` en `contract` in `_jaar` zijn vervallen.
- `Onzeker(reden)`: het bedrag blijft open en de aanroeper stopt.

**De aanroeper** blijft `bedrijfsresultaat._bedrijfsresultaat`. Die bepaalt per rekenrol eenmaal de
groepsrelaties (`_invoer`: `_winstketen` en `_groepsrelaties`, ongewijzigd). Daarna roept die
`_STRATEGIEEN` in de bestaande volgorde aan via dezelfde ingang `strategie(invoer)` en stopt bij de eerste
beslissing die geen `NietVanToepassing` is. Past geen strategie, dan volgt de bestaande slotreden in dezelfde volgorde.
De aanroeper bevat geen rekenformules. Omzet (`_omzet`), `_jaar` en `_kosten` zijn inhoudelijk ongewijzigd.

**Gedeelde code** staat in `resultatenrekening.py` en bevat geen modelkeuze tussen de strategieën:
begrippen uit de koppeltabellen, `Invoer`, `Rol`, de beslissingen, `_verankerd`, `_raakt_buiten`,
`_presentatieregels`, `_met_bedrag` en `_dubbele_berekening`. De strategieën importeren alleen deze module
en niet elkaar of de aanroeper. A2 controleert dat met de bestaande onafhankelijkheidsregel.
`herzieningen.py` en `ondernemingen/__init__.py` importeren hun begrippen nu daaruit.

Er is één bewuste vereenvoudiging. `gescheiden_lasten` sluit rollen met rente in de lasten niet
meer zelf uit. Zulke rollen laten `lasten_met_rente`, die eerder in de volgorde staat, altijd stoppen.
De uitkomst is daardoor gelijk, zoals de vergelijking bevestigt.

**Architectuurcontrole A2.** Alleen de twee aangewezen beschermde bestanden zijn gewijzigd.

- `regels.toml` heeft een nieuwe sectie `[strategieen]` met `verplicht = ["normalisatie/ondernemingen/strategieen"]`
  en `minimaal = 2`.
- `controle.py` heeft `_verplichte_strategieen`, aangeroepen binnen `a2_modellen`. De controle meldt
  een ontbrekende map of minder dan twee strategiemodules. Ze meldt per module een ontbrekende ingang
  (een functie met de modulenaam) en een ingang waarvan de parameters afwijken van de meerderheid.
  Zonder meerderheid meldt ze elke ingang. De controle leest alleen de AST en voert geen code uit.
  Het bestaande hulpmiddel `_strategiemodules` wordt gedeeld met de bestaande importcontrole.
- Een bijeffect: het beschermde voorbeeld `schending` meldt nu ook "ingang functie ontbreekt",
  naast zijn bestaande A2-meldingen. De voorbeelden zelf zijn niet gewijzigd.

**Vergelijking** (`scripts/vergelijk.py`). Elke levering wordt in een eigen transactie gelezen (zie R1-F1). Een uitzondering bij het lezen of verwerken van een levering wordt
niet meer als uitkomst vergeleken. De versie legt die vast onder `verwerkingsfout`. Per onderneming
toont `main` dan `verwerkingsfout · <onderneming> · levering <n> · <versie>: <fout>`, voor elke getroffen versie.
Het resultaat is "ongeldig door verwerkingsfouten" met exitstatus 1. **ontbreekt** blijft ongewijzigd.
Een opengelaten bedrag met reden is geen fout en wordt gewoon vergeleken.

## Bewijs

### Architectuur: foutproeven op tijdelijke kopieën

| Kopie | Melding A2 | Exit |
|---|---|---:|
| productie zonder `strategieen/` | `…/ondernemingen/strategieen:1  strategiemap ontbreekt` | 1 |
| productie, `gescheiden_lasten(invoer, rol)` | `…/strategieen/gescheiden_lasten.py:51  ingang gescheiden_lasten wijkt af` | 1 |
| schoon voorbeeld zonder `strategieen/` | `…/ondernemingen/strategieen:1  strategiemap ontbreekt` | 1 |
| schoon voorbeeld, `functie(posten, tag, extra)` | `functie.py:1` en `kostensoort.py:1  ingang … wijkt af` (twee modules, geen meerderheid) | 1 |

Na de proeven is `git status` voor `scripts/architectuur/voorbeelden` en `.ai/loop.json` leeg.

### Vergelijking met twee identieke fouten

Deze proef roept `main` aan met beide versies gestubd (`_versie`). Bij Shell geeft levering 7 in
beide versies dezelfde `KeyError('ifrs-full:Revenue')`. De andere 19 ondernemingen zijn gelijk.

```
Shell
  verwerkingsfout  Shell · levering 7 · referentie: KeyError('ifrs-full:Revenue')
  verwerkingsfout  Shell · levering 7 · huidig: KeyError('ifrs-full:Revenue')
…
Resultaat: ongeldig door verwerkingsfouten
exitstatus 1
```

### Herstel R1-F1: leesfout in de database

Oorzaak: `reken` las alle leveringen binnen één gedeelde PostgreSQL-transactie. Een SQL-fout in
`opslag.levering(id)` liet die transactie afgebroken achter. De volgende onderneming faalde dan
met `InFailedSqlTransaction`, het hele rekenproces stopte en de melding **verwerkingsfout** ging verloren.
Herstel in `scripts/vergelijk.py`: de verbinding draait met `autocommit=True` en elke levering
wordt gelezen in een eigen `db.transaction()`. Een leesfout rolt alleen die levering terug en wordt
als verwerkingsfout vastgelegd. Volgende leveringen en ondernemingen worden gewoon gelezen.

Leesproef: zoals `vergelijk.sh`, maar met een `sitecustomize.py` in beide versies die bij levering 1
eerst `SELECT 1/0` uitvoert in dezelfde verbinding. Levering 1 is Shell.

| Versie van `vergelijk.py` | Uitkomst | Exit |
|---|---|---:|
| vóór herstel | `referentie: … psycopg.errors.InFailedSqlTransaction` bij de volgende onderneming; geen vergelijking | 1 |
| na herstel | `verwerkingsfout  Shell · levering 1 · referentie` en `· huidig: DivisionByZero('division by zero')`; de andere 19 ondernemingen elk 7× gelijk (133); "ongeldig door verwerkingsfouten" | 1 |

Daarna gaf `sh scripts/vergelijk.sh 4240ea2` zonder ingreep opnieuw 140× **gelijk**, "alles gelijk", exitstatus 0.

### Vergelijking op echte leveringen

De database van de worktree is via AIMM zelf gevuld met de 20 ondernemingen uit de proefset
(zoeken → toevoegen → Verdienkracht openen). Daarna gaf `sh scripts/vergelijk.sh 4240ea2`
**gelijk** op alle onderdelen. Er waren geen verwerkingsfouten, niets ontbrak en de exitstatus was 0.

### Bewijs per route

| Route | Uit de vergelijking | Bestaande of nieuwe test |
|---|---|---|
| 1 Gerapporteerd | Ahold Delhaize 2025: 3.542.000.000 EUR, feit `f-13`, status gerapporteerd | `test_toelichting_met_omzet_en_winst_bewijst_geen_groepsresultaat` |
| 2 Lasten met rente | Shell 2019–2025: **Onzeker**, "De post shel:InterestAndOtherIncome omvat … binnen én buiten de bedrijfsvoering" | nieuw: vastgesteld 20 met tegenproef 20, zonder verankering onzeker |
| 3 Gescheiden lasten | Genuine Parts 2025: 8.940.698 − 7.980.047 = 960.651 (duizenden USD), tegenproef 52.168 − (−908.483) = 960.651 | `test_afleiding_vereist_gelijktijdige_aansluiting_van_subtotalen` |
| 4 IFRS-uitsplitsing | TotalEnergies en Airbus, elk 6 jaar afgeleid (`uitsplitsing`) | nieuw: vastgesteld 29 met tegenproef; **twee passende staten → open** |
| 5 US-GAAP-uitsplitsing | Nike, 17 jaar afgeleid. Nike 2009 eindigt op de slotreden "De groepsrekening scheidt …" | `test_groepslasten_en_niet_operationele_baten_blijven_gescheiden`; nieuw: **twee passende staten → open** |

De nieuwe test `test_strategieen_stoppen_bij_onzeker_en_leiden_niet_af_uit_meerdere_staten` staat
in `backend/tests/test_operationele_posten.py`. Hij dekt ook de stopvoorwaarde: een tegenstrijdig
gerapporteerd `us-gaap:OperatingIncomeLoss` (50 en 51) laat het resultaat open met
"tegenstrijdig", hoewel de US-GAAP-uitsplitsing zonder dat feit 50 geeft.

De bestaande tests zijn alleen in hun aanroep aangepast (`.bedrag` en `.onderbouwing` in plaats van
de tuple, en imports uit de nieuwe modules). Hun financiële verwachtingen zijn ongewijzigd.

### Bronproeven over 2025 (genormaliseerd en geanalyseerd uit de opgeslagen leveringen)

- **Ahold Delhaize.** Resultaat 3.542.000.000 EUR, herkomst feit `f-13`
  (`ifrs-full:ProfitLossFromOperatingActivities`), marge 3,84 %.
- **Genuine Parts.** Resultaat 960.651.000 USD met strategie `brutowinst_min_bedrijfslasten`:
  GrossProfit 8.940.698.000 (+) en OperatingExpenses 7.980.047.000 (−). De tegenproef is
  52.168.000 (+) en NonoperatingIncomeExpense −908.483.000 (−), samen 960.651.000.
- **Shell.** Resultaat, marge en rendement zijn open met de reden over `shel:InterestAndOtherIncome`.
  Omzet 266.886.000.000 USD en kas na investeringen 23.916.000.000 USD zijn beschikbaar.

## Wat onzeker blijft

- Geen onderneming in de proefset zet de route "lasten met rente" op **Vastgesteld**. Die tak
  is alleen aangetoond met de nieuwe synthetische test en ongewijzigd overgenomen uit `_vermengd`.
- De browserproef (Verdienkracht → Bekijk bedragen → Herkomst) is niet in de browser gedaan.
  De getoonde gegevens zijn wel uit dezelfde opgeslagen uitkomsten vastgesteld (zie hierboven).

<!-- promptmanager-loop-run-trace run=660 -->
## Runspoor AIMM #65

Dit runspoor vat het opgeslagen bewijs van AIMM #65 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #65
- Keten: `Implementation`
- Branch: `delivery/run-660-09f1-strategieen-bedrijfsresultaat` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `01dabddedd0e`, spec `5b3f928d6596`

### Release

- Releasecommit: `1a4efa0fde7a`
- Mergecommit: `f3cad48b7ecf`
- Gedeployde commit: `f3cad48b7ecf`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `01dabddedd0e`, spec `5b3f928d6596`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `01dabddedd0e`, spec `5b3f928d6596`
- Eerdere controlerondes: 1

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `80c9f192a241`, spec `5b3f928d6596`, bevindingen: 1
  - middel: Een SQL-fout tijdens opslag.levering(id) laat de gedeelde PostgreSQL-transactie afgebroken achter, waardoor de volgende onderneming InFailedSqlTransaction veroorzaakt en de verplichte melding verwerkingsfout met onderneming, levering en getroffen versies verloren gaat, zoals bevestigd met een leesp…
  - Tegelijk met de controles (item #11373): controles green in 38 s, review in 70 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `01dabddedd0e`, spec `5b3f928d6596`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #11380): controles green in 45 s, review in 39 s

### Acceptatieproeven

- Versie `1a4efa0fde7a`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-20 23:46:55: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
