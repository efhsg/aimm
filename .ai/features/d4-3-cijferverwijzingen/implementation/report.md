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
| Of het getal in de tekst het cijfer toont | `frontend/app/dialoog/uitspraak.ts` |
| Of link, vastgelegde uitkomst en tekst samen kloppen | `controleer` in `frontend/app/dialoog/beurt.tsx` |
| Huidige of vastgelegde kaart | `frontend/app/aandeel.tsx` |
| Aanwijzen op de kaart en het bewijsblok | `frontend/app/dialoog/onderbouwing.tsx` |

Een link bestaat uit een kenmerk van de lijst en een volgnummer. Een link uit een andere lijst wijst daardoor niets aan.

## Bewijs

Chromium tegen de testomgeving van deze worktree, met echte Codex-software, de testdienst en leveringen uit de gedeelde cache
(AD.AS uit `loop-65` nr. 2). De cache is alleen gelezen.

| Punt | Uitkomst |
|---|---|
| 1 | **Niet bewezen met AIMM-Codex**, zie Open. |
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

## Open

- **Een echt antwoord van AIMM-Codex.** Het Codex-volume van deze worktree heeft geen aanmelding, en ik heb die van productie niet
  gebruikt. Als vervanging beantwoordde een Claude-model de letterlijke modelinvoer eenmaal: alle dertien links klopten, met de
  drie gevraagde erbij. Dat zegt niets zekers over Codex. Zo is het te proeven: `sh scripts/compose.sh exec duiding codex login
  --device-auth`, dan de vraag uit punt 1.
- **Langere modelinvoer.** De lijst met links beslaat bij Ahold ongeveer 20.000 van de 42.500 tekens.
- **Strenge jaarcontrole.** Noemt een zin een ander jaar dan het cijfer, dan blijft het getal onbevestigd, ook als de lezer de
  bedoeling begrijpt.

## Afwijking

Bij tabelrijen hoger dan een half scherm staat het bewijs boven de rij in plaats van eronder. Anders zijn waarde en bewijs niet
samen te zien.
