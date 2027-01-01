# Verslag eindstanden controleren

## Resultaat

Bij **CSV importeren** kiest de belegger per portefeuilleoverzicht **Beginstand** of **Eindstand controleren**. Controleren en Bevestigen tonen per controledag de verschillen en wat nog niet te controleren is.
Wat aansluit is uit te klappen. Dit werkt met en zonder andere bestanden. Een eindcontrole boekt en bewaart niets.

## Keuzes

- **Eén standberekening.** `stand_op` in `importvoorstel` ([bronimport.py](../../../../backend/aimm/analyse/bronimport.py)) geeft de stand op de peildatum en op elke controledag, na het voorstel en met dezelfde open bronregels. Zij gebruikt de bestaande `stand_op_dag`.
- **Welke aandelen.** `_eindcontrole` vergelijkt elk ISIN uit het overzicht en elk aandeel met een boeking of bronregel op deze rekening. Ongewijzigde posities doen dus mee.
- **Onzekerheid.** Een onleesbare of dubbele positie, een open stukmutatie, een latere beginpositie en een beginstand die op een notering wacht, heten “Nog niet te controleren”. Een bronregel zonder aandeel staat er apart bij; zo'n dag geldt nooit als kloppend.
  Noemt een regel in het overzicht geen leesbaar ISIN, dan kan zij elk aandeel zijn dat verder ontbreekt. Ook dat blijft open.
- **Geen getal waar het niet bekend is.** Ontbreekt een positie in het overzicht of in AIMM, dan staat dat er in woorden en zonder verschil. Bewijzen de boekingen nul stuks terwijl de broker er wel noemt, dan staat het verschil er wel.
- **Doel en dag.** `standvragen` in Analyse controleert ze. Het scherm kiest niets vooraf. Of een positie leesbaar is, beslist `_niet_te_lezen` voor beginstand en controle samen.

## Bewijs van de eerste bouw

Backendversie: `cd backend; sha256sum aimm/analyse/{__init__,bezit,bronimport}.py aimm/app.py | sha256sum`.
De proeven zijn op `4327aabd2bfedb52`. Daarna is alleen de zin “Alle 2 posities sluiten aan” ingekort tot “2 posities sluiten aan” (`f0442c69fc4c8409`).

**Echte overzichten, door de monitor** via `controleer_import` en `bevestig_import`, teruggedraaid. Per broker het begin van eind 2024, de drie DEGIRO- of zes ING-exports en controles voor eind 2025 en 2026 in één voorstel, in beide volgordes.
Alle aantallen van de brokers klopten per dag. DEGIRO sloot beide dagen aan. Bij ING bleven alleen onzekerheden over, voor bekende ISIN's precies de onbewezen overboekingen.
Er kwamen evenveel boekingen als zonder controles. Na opslag gaf een losse controle dezelfde uitkomst zonder wijzigingen. Dit is geen browserproef.

**Browser, fictieve aantallen**, op de eigen testomgeving:

| Proef | Uitkomst |
|---|---|
| Acceptatie 1, DEGIRO: bestanden door elkaar gekozen | 2025: ASML 7 tegenover 6, verschil +1. 2026 sluit aan. Ahold staat er op verzoek |
| Zonder doel, controle op de begindag, in de toekomst, of twee op één dag | De melding noemt het bestand; verder kan niet |
| Na bevestigen alleen de twee controles | Dezelfde vergelijking, dus ASML staat op 4. “Geen nieuwe gegevens om op te slaan” |
| Acceptatie 2, ING op 390 px, alleen een controle | Shell alleen bij ING, Heineken alleen in AIMM. Apple met een gelijknamig recht telt eenmaal. Geen transacties open, niets schuift zijwaarts |
| Aankoop “Alphabet” zonder ISIN erbij | Alphabet klasse A en de losse aankoop heten “Nog niet te controleren”. Na de keuze sluit klasse A aan met 3 |

**In Analyse nagerekend:** een volledige verkoop die in het overzicht ontbreekt sluit aan, een positie met bewezen nul geeft het volle verschil, en een beginstand die op een notering wacht of na de controledag begint blijft onbekend.
`test_bronimport.py` en `test_bezit.py` slagen (15), net als de typecontrole en de architectuurcontrole. Eén test is nieuw: een controle boekt niets en noemt een verschil of onzekerheid nooit akkoord. De volledige testreeks is niet gedraaid.

## Herstel van R1-F1 tot en met R1-F3

| Aanname | Waar zij besliste | Wat er nu geldt |
|---|---|---|
| **F1.** Nul uit de standberekening is een bewezen stand | In `_eindcontrole` keek alleen de tak voor een leesbare, afwijkende positie of er geboekt was. Een onleesbare of dubbele positie gaf “0 stuks” door | De bestaande toets `_bewijst` geldt direct na de standberekening, dus voor elke tak. Zonder boeking is het aantal onbekend, met de reden erbij |
| **F2.** Een controledag dekt ook de periode van het voorstel | De voorwaarde voor “Dekking onbekend” in `importvoorstel` | Controles tellen daar niet mee. De melding staat er dus ook bij een losse controle |
| **F3.** Gelijke inhoud is hetzelfde overzicht | Het scherm weigerde elk bestand met gelijke inhoud | Het scherm beslist dit niet meer. `standvragen` beoordeelt de dag. Gelijke transacties telt Analyse al eenmaal; `herhaald` meldt dat bij het tweede bestand |

Bewijs op backendversie `12205646d976216d`, zelfde opdracht als hierboven, in de browser met fictieve aantallen:

| Proef | Uitkomst |
|---|---|
| F1, DEGIRO zonder boekingen: ASML zonder aantal, Ahold twee keer genoemd | Beide “AIMM: Onbekend”, met “niets in stukken geboekt” |
| F1, Ahold volledig verkocht, daarna een overzicht zonder aantal | “AIMM: 0 stuks”, want dat is bewezen |
| F2, begin eind 2024, peildatum eind 2026, zonder en met aansluitende controle eind 2025 | “Dekking onbekend” staat er beide keren |
| F3, driemaal hetzelfde overzicht: begin eind 2024, controles op 30 en 31 december 2025 | Elk met een eigen dag; beide dagen sluiten aan. Twee keer 30 december wordt geweigerd |
| F3, hetzelfde transactiebestand twee keer | De melding noemt het eerste bestand. De eindstand is 4, zonder dubbele boekingen |
| Acceptatie 1, en daarna alleen de controles | 2025 verschil +1, 2026 sluit aan. Zonder nieuwe gegevens, geen opslag |
| Acceptatie 2, ING op 390 px, alleen een controle | Shell alleen bij ING, Heineken alleen in AIMM, Apple telt eenmaal. Niets schuift zijwaarts |

F1 staat in de bestaande test voor de eindcontrole, met en zonder bewezen verkoop. `test_bronimport.py` en `test_bezit.py` slagen (15), net als de webbouw met typecontrole en de architectuurcontrole.
De monitor herhaalde op deze versie de volledige bronproef met alle zes echte overzichten, met dezelfde uitkomst als bij de eerste bouw: DEGIRO sluit beide dagen aan, ING houdt alleen onzekerheden, en een losse controle boekt niets.
De browserproef met de keuze van een aandeel bij een aankoop zonder ISIN is op deze versie niet herhaald.

## Herstel van R2-F1 en R2-F2

| Aanname | Waar zij besliste | Wat er nu geldt |
|---|---|---|
| **F1.** Een bestand met dezelfde boekingen voegt niets toe | Het advies bij Bestanden om het tweede bestand weg te halen. De boekingen zeggen niets over de periode, die Analyse apart beoordeelt | Het advies is vervallen. De melding zegt alleen dat dezelfde boekingen ook in het andere bestand staan en eenmaal tellen. Elk bestand houdt zijn periode |
| **F2.** Bij ING heeft elk bestand een periode | De instructie achter “Dekking onbekend” | De instructie staat er alleen als er een export met periodevelden is. De melding zelf blijft |

Alleen [csvimport.tsx](../../../../frontend/app/csvimport.tsx) is gewijzigd; de backend is nog `12205646d976216d`. In de browser, met één fictieve aankoop:

| Proef | Uitkomst |
|---|---|
| ING, alleen een eindcontrole | “Dekking onbekend”, zonder instructie over perioden |
| Daarbij twee exports met dezelfde aankoop, zonder periode | De instructie verschijnt. Het tweede bestand krijgt geen advies om het weg te halen |
| Perioden januari en januari tot en met maart ingevuld | Beide perioden staan bij de dekking en de melding “Dekking onbekend” verdwijnt |

De webbouw met typecontrole slaagt.

## Open

- Een ander type dan Aandelen bij ING blijft “Nog niet te controleren”, zoals bij de beginstand.
- In de testomgeving staan fictieve rekeningen met de naam “Proef” of “Herstel” en een nummer.
