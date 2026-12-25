# D4.3 — Vanuit het antwoord naar het bewijs: bouwrapport

## Resultaat

Een getal in een antwoord dat AIMM kan bevestigen, is onderstreept. Klik erop en de kaart links wijst dezelfde waarde aan, met
eronder **Gebruikte cijfers · Vraag N**: beide jaarbedragen met de verandering, of bij een schatting de berekening, het bereik en
het voorbehoud. **Herkomst en voorbehoud** opent de bronposten. Op een telefoon en in het vergrote venster staat het blok onder de
alinea of tabel. Escape of **Sluiten** herstelt tabblad, kaart, leesplek en focus.

Staat er links iets anders dan bij de vraag hoorde, dan verschijnt tijdelijk de vastgelegde kaart als **Cijfers bij vraag N**.
Een getal dat niet klopt, blijft leesbaar met de reden erbij.

## Waar elke beslissing staat

| Beslissing | Plaats |
|---|---|
| Welke links de specialist krijgt | `backend/aimm/duiding/verwijzing.py`, bewaard per beurt door Opslag |
| Hoe de specialist ze gebruikt | `duiding/dialoog.md`, **Cijfers aanwijzen** |
| Of getal, begrip, periode en eenheid in de tekst het cijfer niet tegenspreken | `frontend/app/dialoog/uitspraak.ts` |
| Of link, vastgelegde uitkomst en tekst samen kloppen | `controleer` in `frontend/app/dialoog/beurt.tsx` |
| Huidige of vastgelegde kaart | `frontend/app/aandeel.tsx` |
| Aanwijzen op de kaart en het bewijsblok | `frontend/app/dialoog/onderbouwing.tsx` |

Een link bestaat uit een kenmerk van de lijst en een volgnummer. Een link uit een andere lijst wijst daardoor niets aan.

## Bewijs

Chromium tegen de testomgeving van deze worktree, met echte Codex-software, de testdienst en leveringen uit de gedeelde cache
(AD.AS uit `loop-65` nr. 2). De cache is alleen gelezen.

| Punt | Uitkomst |
|---|---|
| 1 | Bewezen door de monitor met echte AIMM-Codex, zie Monitorproef. |
| 2 | Bij 1366×768 staan zin, gemarkeerde rij en beide jaarbedragen samen in beeld, bij +15,2% en +0,8%, ook vanuit de tabel. Er is telkens één getal gemarkeerd. De andere rij is op de kaart te kiezen, ook met het toetsenbord. |
| 3 | ≈ 905,6 miljoen toont meteen 2.264 / 2,50, 903,6–907,6 miljoen, **Schatting** en de aanname over vergoedingen. Escape herstelt leesplek en focus. Het overzicht telt drie doelen in leesvolgorde. |
| 4 | Bij 390×844 en vergroot staat het blok onder alinea en tabel, zonder horizontaal schuiven. Concept en rol blijven staan. **Vraag de tegenstem** zet citaat en vraag in het concept, zonder nieuwe beurt. |
| 5 | Met 10 jaar op het scherm, na **Overstappen** en na `nieuwe-versie` met herladen toont de vastgelegde kaart 2,17 en 2,50 EUR. Na sluiten staat 10 jaar er weer, met 2,90 op de proefkaart. |
| 6 | Van vijf verwijzingen opent alleen de goede. Fout percentage, fout jaar, onbekend doel en inkoopprijs krijgen een reden. Een antwoord zonder verwijzingen houdt de bestaande route. |

- **Elke link.** Voor Ahold, Shell en Nike gaf een tijdelijke dienst alle links uit de opdracht terug: 357, 228 en 202. Alle 787
  zijn bevestigd. Bij Ahold en Nike openden de 45 tot 50 verspreid gekozen cijfers met markering en bewijs in beeld.
- **Prijs.** Een koers opent vanaf Verdienkracht het tabblad Prijs; Escape brengt mij terug naar dezelfde plek.
- **Stromen, stoppen, nieuwe poging.** Halve links blijven onzichtbaar. Na **Stop** zijn de complete links te controleren.
- Backendtests (314), typecontrole en architectuurcontrole slagen. Er zijn geen tests bijgekomen.

De proef legde vier fouten bloot, nu hersteld: een herhaald getal miste zijn markering op de kaart, waarden "per 100" werden
geweigerd, een dividend botste met de periode van de koersgrafiek en bij hoge tabelrijen viel het bewijs buiten beeld.

## Monitorproef met AIMM-Codex

Uitgevoerd en gemeld door de monitor in een aparte testomgeving, niet door de bouwer. Bron: AD.AS uit `loop-65` nr. 2, een nieuw
vijfjaarsgesprek zonder kaart, rol Fundamentele belegger, scherm 1366×768. Vraag: "Waarom groeide de winst per aandeel harder dan
de groepswinst? Geef beide groeipercentages en het geschatte aantal aandelen in 2025 met verwijzingen."

| Versie | Uitkomst |
|---|---|
| `ae39c21`, model gpt-6.3-astra | Eén antwoord met 15 links naar 10 unieke doelen, met alle drie de gevraagde. |
| Herstelbouw, met de gewijzigde instructie en controle | Een nieuwe beurt gaf 12 actieve links, met alle drie de gevraagde. Ook de drie links van de eerdere beurt werken nog. |

In beide proeven van de monitor opende +15,2% de bedragen 2,17 en 2,50 EUR, +0,8% 2.246 en 2.264 miljoen EUR, en ≈ 905,6 miljoen aandelen de
deling 2.264 / 2,50 met bereik 903,6–907,6 en voorbehoud, steeds met kaartmarkering naast het antwoord.

Op de versie na review 3 zijn beide bewaarde beurten heropend, als kopie in de testomgeving van deze worktree en zonder nieuwe
modelaanroep. Bij 1366×768 openen de drie doelen in beide antwoorden hetzelfde bewijs met markering. Actief zijn 15 van 15 en 12 van
13 links. De dertiende zet het aantal van 2025 in een zin over 2026 en blijft terecht onbevestigd.

## Herstel na review 3

**Gedeelde aanname, ook na de vorige twee rondes:** één passende vermelding volstaat. Die aanname besliste in
`frontend/app/dialoog/uitspraak.ts` op vier plekken: als de volgorde van namen en getallen niet werd herkend, bij een periode met een
extra jaar ernaast, bij een kop met meer eenheden en bij de eenheid direct na het getal.

**Nu geldt het omgekeerde.** Alles wat bij een getal hoort, moet er samen bij passen. Is dat niet eenduidig, dan blijft alleen die
verwijzing onbevestigd. De lijst met verbindingswoorden die de volgorde aan of uit zette, is vervallen.

| Bevinding | Nu |
|---|---|
| R3-F1 (eerder R2-F1, R1-F3) | Staan er evenveel begrippen als getallen op rij, dan geldt altijd de volgorde, welke woorden er ook tussen staan. Anders moeten alle begrippen vóór het getal passen. Een vergelijking ("harder dan de groepswinst") telt alleen niet mee als het getal er niet direct op volgt. |
| R3-F2 (eerder R2-F2, R1-F1) | Bij een groei moeten alle jaren in de zin rond dat getal het begin- of eindjaar zijn. Een ander jaar weerlegt de link, ook naast de volledige periode. Rij en kolom tellen altijd mee, ook als de cel zelf een periode noemt. |
| R3-F3 (eerder R2-F3, R1-F2) | Aaneengesloten munten vormen één eenheid en moeten allemaal kloppen, in tekst, rij, kolom en inleiding. "EUR-cent", "cent (EUR)", "EUR/USD" en een onbekend deel zoals "EUR-mille" worden geweigerd. |

In de browser, met de vastgelegde Ahold-cijfers in één antwoord:

| Uitspraak | Uitkomst |
|---|---|
| Groepswinst en winst per aandeel groeiden met respectievelijk +15,2% en slechts +0,8% | Beide geweigerd; andersom beide bruikbaar |
| 2021–2025, vanaf het piekjaar 2022 met +15,2% | Geweigerd; zonder het piekjaar bruikbaar |
| 2,50 EUR-cent, en 2,50 onder "2025 (EUR cent)" | Beide geweigerd; met EUR bruikbaar |

Los op de controle gaven 175 goede en foute uitspraken de verwachte uitkomst: de gevallen uit alle drie reviews met varianten. Eén
al bekende te strenge weigering is iets ruimer geworden: in "de winst per aandeel ligt boven de groepswinst (2.264 / 2,50)" zijn nu beide
bedragen onbevestigd in plaats van alleen 2.264. Alle 787 links uit de opdracht blijven bevestigd en van 101 verwijzingen in vier
antwoorden van een Claude-model blijven er 99 bruikbaar, gelijk aan de vorige versie. Backendtests (314) en typecontrole slagen.

## Herstel na review 1

De eerste oorzaak was dat een passend getal met een geldige link volstond. Sindsdien tellen ook begrip, periode en eenheid uit de
bijzin, de zin, de tabel en de inleiding. Begrippen komen uit de vastgelegde cijfers, niet uit een eigen woordenlijst. De huidige
regel staat hierboven.

| Bevinding | Nu |
|---|---|
| R1-F1 | Een periode moet begin- én eindjaar hebben. "2022–2025: +15,2%" wordt geweigerd, ook als "2022-25", in een zin of als kolomkop. |
| R1-F2 | "2,50 cent" en "2,50" onder "2025 (USD)" worden geweigerd, ook bij CHF, "in centen", "miljoen EUR" en een inleidende regel. |
| R1-F3 | "Groei groepswinst: +15,2%" wordt geweigerd, net als verwisselde groeicijfers in één zin of opsomming. |
| R1-F4 | Aanname: alleen naast het gesprek is een schermverschil van belang. Telefoon en vergroot venster vergelijken nu ook met het scherm, met dezelfde regels, in het ene bewijsblok. |
| R1-F5 | Zie Monitorproef. |

- In de browser, met de vastgelegde Ahold-cijfers, zijn de vier foutvoorbeelden geweigerd met een reden. In hetzelfde antwoord
  openden de drie juiste doelen.
- Na een vervangende levering met dezelfde datums tonen telefoon en vergroot venster 2,50 EUR met "een andere versie van de cijfers
  of waarschuwingen, met dezelfde datums". Er is één bewijsblok, ook met de kaart open.

## Open

- **Langere modelinvoer.** De lijst met links beslaat bij Ahold ongeveer 20.000 van de 42.500 tekens.
- **Soms te streng.** Bij twee begrippen vóór één getal, een extra jaar naast de periode ("met een piek in 2022"), een ongewone zinsbouw, een verkorte naam of een bedrag zonder eenheid blijft een juist getal onbevestigd. Dat
  trof 2 van de 101: een post met een Engelse bronnaam die in het Nederlands is beschreven, en "het effect ervan" als naam.
- **Taal blijft een grens.** De controle herkent begrippen, jaren en munten, geen zinsbetekenis. Vergelijkingswoorden en de volgorde bij
  "van … naar" blijven vaste vormen.
- **Grens van de controle.** Een omschrijving die geen begrip uit het pakket noemt, spreekt niets tegen. Een getal blijft dan
  bevestigd; het bewijsblok noemt altijd het werkelijke begrip, de periode en de eenheid.

## Afwijking

Bij tabelrijen hoger dan een half scherm staat het bewijs boven de rij in plaats van eronder. Anders zijn waarde en bewijs niet
samen te zien.
