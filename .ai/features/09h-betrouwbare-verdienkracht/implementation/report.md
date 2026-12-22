# 09h — Betrouwbare jaarcijfers in Verdienkracht: bouwverslag

## Resultaat

**§1 Eén jaarreeks na verversen.** Bevestigt een opvraag dat een CIK en een LEI bij dezelfde
onderneming horen, dan legt Opslag die overgang vast (`ondernemingen.opvolger`, met de bevestigende
levering). In dezelfde transactie als de nieuwe levering volgen alle aandelen van de CIK de LEI. De
leveringen onder de CIK blijven deel van de gegevensbasis van de LEI. Een nieuwe levering zonder
bruikbare jaarcijfers verdringt de vorige bruikbare reeks dus niet. Bedragen worden nooit
samengevoegd, want `gegevensbasis` kiest één levering.

- **Alleen de CIK.** Levert een notering alleen die bevestigde CIK op, dan neemt de levering de
  identificatiebestanden van de bevestiging over (`Koppeling EODHD/GLEIF/FIRDS`). Normalisatie toetst
  die opnieuw (zelfde CIK, één LEI). Daarna volgt dezelfde publicatiekeuze als via de LEI.
- **Strijdig of onzeker.** Een andere LEI bij een vastgelegde CIK stopt de opvraag (`huidige_onderneming`),
  net als een andere CIK bij een LEI met een vastgelegde CIK (`controleer_voorgangers`, ook onder
  vergrendeling bij opslaan). Een onleesbare bevestiging stopt de opvraag eveneens. Zonder bevestiging
  blijven de reeksen gescheiden.

**§2 De publicatie bewijst de grondslag.** Normalisatie vraagt eerst het ESEF-register van de LEI op.
Noemt dat register geen verslag en is er een bevestigde CIK, dan volgt SEC Companyfacts. De
grondslag volgt uit de taxonomie van de XBRL-feiten, op één plek voor alle modellen
(`normalisatie/grondslag.py`):

- bij SEC uit het nieuwste jaarverslag (10-K, 20-F of 40-F) in Companyfacts;
- verder uit de gebruikte bronposten.

`grondslag` is nu voor ondernemingen, banken en verzekeraars `IFRS` of `US GAAP`. Het verslag staat
apart in `verslag`. Een SEC-jaarverslag dat AIMM niet verwerkt (alles behalve us-gaap 10-K) geeft
een reeks met bewezen grondslag, het bewijs (verslag, indiening, boekjaar, taxonomie) en een reden.
De analyse noemt welke uitkomsten daardoor ontbreken. Strijdig of ontbrekend bewijs laat de
grondslag open, met de reden. Het scherm toont verslag, grondslag en bewijs onder Verdienkracht.

**§3 Bekend bedrag buiten de vergelijking.** **Kas en groepswinst per jaar** volgt nu de valuta van de
vergelijking van de analyse. Een jaar in een andere valuta staat apart met jaar, valuta, bedragen en
reden van uitsluiting. Grafiek, tekst voor schermlezers en uitleg onderscheiden:

- een bekend maar uitgesloten bedrag (`buiten de schaal`, of `groepswinst …, niet in de vergelijking`);
- een ontbrekende post (`ontbreekt`);
- nul.

## Bewijs

Proeven in de eigen testomgeving, gewone route `verzamel` en `open_verdienkracht` met PostgreSQL en de
broncache `loop-65`. B en de bronproef van §1 gebruiken nagebootste identificatie, zoals in 09f3.
Ahold's ESEF-publicatie staat daarbij voor de LEI.

| Proef | Uitkomst |
|---|---|
| Beginstand A (GPC.US) en B | Beide CIK:40987, SEC, US GAAP, 2016–2025, marge 2025 3,95 %, opgehaald 2026-12-20 21:57 |
| Ververs B met CIK 40987 en LEI | Beide LEI, ESEF, IFRS, 2020–2025, marge 2025 3,84 %, dezelfde nieuwe ophaaltijd; na herstart van de API zonder bronvraag gelijk |
| Daarna A met alleen de CIK | Opgevraagd: EODHD, ESEF-register, ESEF (geen GLEIF-LEI); A en B dezelfde ESEF-reeks met nieuwe ophaaltijd |
| B met strijdige CIK (beginstand) | Stopt na identificatie; A en B houden SEC-reeks, marge en ophaaltijd; B: "De bron bevestigt de eerder vastgestelde onderneming niet." |
| B bevestigd, ESEF-pakketten onbereikbaar (beginstand) | A en B op LEI, tonen de oude SEC-reeks met oorspronkelijke bron en ophaaltijd; B: "Noodzakelijk ESEF-verslag voor 2025-12-28 ontbreekt. De eerdere cijfers blijven staan." |
| Monitor: na de overgang B opnieuw met dezelfde LEI en CIK 320193; C = Apple | Stopt na identificatie met "De LEI is eerder bevestigd met een andere CIK…"; Apple blijft SEC 2017–2026. Daarna B met CIK 40987 en A met alleen de CIK slagen weer |
| Novartis NVSEF.US live (CH-ISIN, LEI, CIK, geen ESEF-verslag) | SEC, SEC 20-F `0001114448-26-000004`, boekjaar 2025, `ifrs-full`, IFRS; "AIMM verwerkt IFRS-jaarcijfers uit een SEC 20-F nog niet. Daardoor ontbreekt: operationele marge, ROCE en kas tegenover groepswinst." (5 s) |
| Shell SEC-proef (echte EODHD van SHEL.US met ISIN aangevuld, SEC live) | SEC 20-F `0001628280-26-017024`, boekjaar 2025, IFRS, beperking zichtbaar; geen omzet getoond |
| Apple en Ahold uit de cache | Bedrijfsresultaat 2025: 133.050 miljoen USD `us-gaap:OperatingIncomeLoss` (US GAAP) en 3.542 miljoen EUR `ifrs-full:ProfitLossFromOperatingActivities` (IFRS) |
| Fictieve valutareeks (Ahold-structuur, bedragen uit de spec) | Analyse 2023–2024 EUR: 220 operationele kasstroom en 170 groepswinst; 2025 uitgesloten. Browser: schaal "miljoenen EUR", kolom 2025 "USD", regel "2025 · Buiten de schaal, andere valuta dan EUR · operationele kasstroom 130 miljoen USD, …, groepswinst ontbreekt · Niet in de vergelijking · …"; periodeblok "Twee jaar opgeteld 2023–2024" |
| 20 leveringen `loop-65`, oude en nieuwe code | Alle jaarbedragen en analyse-uitkomsten gelijk. Alleen `grondslag` en `verslag` verschillen (bijvoorbeeld `10-K en 8-K · US GAAP` → `US GAAP` + `SEC 10-K en 8-K`). Tryg (leeg ESEF-register): bron `EODHD (alleen identificatie)`, grondslag open |

Verder: pytest 67 geslaagd met PostgreSQL, `architectuur.sh` zonder schendingen, `opslagcontrole.sh`
groen (20 van 20), `tsc` zonder fouten. De regressietest `tests/test_overgang.py` dekt drie dingen:

- beide aandelen volgen de overgang;
- een onbruikbare nieuwe levering verdringt niets;
- een tweede LEI of CIK is strijdig.

## Klaargezet voor de acceptatietest

In de testomgeving van deze worktree:

| Aandeel | Proef |
|---|---|
| 1 Genuine Parts (proef A) en 2 Proefaandeel B | §1, eindstand na A met alleen de CIK |
| 3 Novartis AG (NVSEF.US) | §2 |
| 6 Shell PLC ADR (SEC-proef) | §2 |
| 7 Fictieve reeks 09h (valuta) | §3 |

B heeft een nagebootste notering. **Opnieuw ophalen** bij B haalt echte bronnen op en mislukt dus. De
verversingen van §1 zijn alleen met de proefscripts na te spelen; die staan buiten Git.

## Onzeker en beperkingen

- **Extra boekjaar.** Het extra ESEF-boekjaar uit de bronproef is met de beschikbare bronnen niet
  letterlijk na te spelen. Zichtbaar is de wissel van SEC 2016–2025 naar ESEF 2020–2025, met de
  andere marge, bij beide aandelen.
- **SEC-opvraag bij een LEI.** Een LEI met CIK en een leeg ESEF-register vraagt nu SEC op. Faalt
  die opvraag, bijvoorbeeld met HTTP 404, dan mislukt het ophalen. Eerder volgde een levering
  zonder cijfers.
- **ESEF-register.** Het register wordt per opvraag twee keer opgehaald: eerst voor de keuze, daarna
  met de pakketten. De levering bewaart de laatste versie.
- **Overstap naar IFRS.** Bij een onderneming die van us-gaap 10-K naar een IFRS 20-F is
  overgestapt, beslist het nieuwste jaarverslag. Oudere US GAAP-jaren verschijnen dan niet meer.
- **ESEF zonder jaren.** Een ESEF-reeks zonder jaren heeft een open grondslag, met de reden.
- **Broncache.** De beheeropdracht voor de broncache (`scripts/broncache.py`) kent geen
  `bevestiging`. Verversen van een notering met alleen een CIK waarvan de lijst een overgang naar
  een LEI kent, stopt daar dus nog, zoals voorheen. De strijdigheidstoets van de voorgangers geldt
  er wel.
