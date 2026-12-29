# D7 — Claude als tweede dienst

## Resultaat

Naast model en denktijd kies je nu ook de dienst: Codex of Claude. Elke dienst brengt haar eigen modellen en denktijden mee en AIMM onthoudt per dienst je laatste keuze.

- **Wisselen.** Kies je in een lopend gesprek de andere dienst, dan zegt AIMM vóór het versturen dat een nieuw gesprek begint. Je bericht met ingevoegde cijfers, je rol,
  de kaarten en de vastgelegde cijfers en periode gaan mee. Een citaat houdt de wissel tegen tot je het verwijdert.
  Wisselen kan pas als de vastgelegde cijfers van het gesprek zijn geladen. Het oude gesprek blijft staan.
- **Bronnen.** Bij een webpagina die Claude via een samenvatting las, staat *alleen een uittreksel*. Bij een pdf staan de bladzijden die Claude werkelijk kreeg.
  Wat is opgevraagd en niet gelezen, staat er zichtbaar onder, ook als het om een deel van een geopende pdf gaat. De kopie noemt hetzelfde.
- **Geen antwoord.** Ontbrekende of verlopen aanmelding, bereikte limiet, weigering, onbekend model en verdwenen sessie krijgen elk een eigen melding met wat je kunt doen.
  Tekst van vóór een weigering blijft staan als onvolledig.

## Waar elke beslissing staat

| Beslissing | Plek |
|---|---|
| Wat voor elke dienst geldt: teken van leven, tijdslimiet, stoppen, tegenvraag en herkomst | [programma.py](../../../../backend/aimm/duiding/programma.py) |
| De berichten, fouten en het gereedschap van één dienst | [codex.py](../../../../backend/aimm/duiding/codex.py) en [claude.py](../../../../backend/aimm/duiding/claude.py) |
| Welke diensten er zijn | `DIENSTEN` in [de publieke API van Duiding](../../../../backend/aimm/duiding/__init__.py) |
| Wat als geopend, uittreksel of niet gelezen telt | [raadpleging.py](../../../../backend/aimm/duiding/raadpleging.py) |
| Keuze van dienst, model en denktijd | [modelkeuze.tsx](../../../../frontend/app/dialoog/modelkeuze.tsx) |
| Vaste versie (Claude Code 2.1.358) en het lezen van bladzijden (`poppler-utils`) | [Dockerfile](../../../../backend/Dockerfile) |

Scherm, opslag en opdracht noemen geen dienst bij naam. De README beschrijft de aanmelding en het token.

## Keuzes die je kunt merken

- Meldt Claude een API-sleutel of gebruik buiten het abonnement, dan stopt AIMM de beurt.
- Een vraag die Claude niet aanneemt, zoals bij een bereikte limiet, haalt AIMM uit Claudes sessie. Anders beantwoordt Claude haar later alsnog.
- Alles wat Claude schrijft, blijft in het antwoord. Een enkele keer staat er dus "ik zoek even" boven. AIMM kan zo'n aankondiging niet van een voorbehoud onderscheiden.
- Na een weigering schrijft Claude Code uit zichzelf verder. AIMM breekt dan af.

## Herstel na review

| Aanname die niet klopte | Waar zij besliste | Nu |
|---|---|---|
| R1-F1: als ik kan wisselen, zijn de cijfers van het gesprek er | De knop en de overdracht in [index.tsx](../../../../frontend/app/dialoog/index.tsx). Zonder kenmerk legde het nieuwe gesprek het scherm vast. | Beide eisen de geladen basis en het scherm zegt waarom het nog niet kan. Is de basis onleesbaar, dan kan het pas na een eigen overstap op de schermcijfers. |
| R1-F2: Claude leest een pdf in de beurt waarin zij hem ophaalde | De koppeling van kopie naar webadres in `claude.py` | Bij een vervolg bouwt AIMM de koppeling op uit Claudes eigen sessiebestand. Er is geen eigen opslag bij gekomen. |
| R1-F3: een geopend document heeft geen gemiste delen | `miste` in `raadpleging.py`; een mislukte `Read` werd nergens gemeld | Gelezen en gemiste bladzijden staan los van elkaar, in elke volgorde. |
| R2-F1: een gemist bereik is als geheel gelezen of ongelezen | `_ongelezen` in `raadpleging.py`, en zo ook scherm en kopie | Duiding rekent met bladzijden: zij voegt gelezen en gemiste bereiken samen en trekt ze van elkaar af. Alleen de rest heet ongelezen. Wat geen bladzijdebereik is, blijft letterlijk staan. |
| R1-F3: korte tekst vóór een zoekstap is een aankondiging | De grens van 400 tekens in `claude.py` | De grens is weg; alle tekst blijft. |

## Bewijs

In deze worktree draaide de echte software van Claude en Codex tegen een [nagebootste modeldienst](../../../../scripts/proef_dialoog.py), met de opgeslagen cijfers van Ahold Delhaize.
De webpagina's en pdf's in de proef zijn echt opgehaald. De antwoorden zijn verzonnen en zeggen niets over de kwaliteit van Claude.

| Proef | Uitkomst |
|---|---|
| 1. Zonder token | Al vóór het versturen en bij de vraag staat dat de aanmelding ontbreekt, met verwijzing naar de README. Een gesprek met Codex werkte gewoon. |
| 4. Wisselen, scherm 10 jaar en gesprek 5 jaar | Van Codex naar Claude: de wissel was dicht tot het citaat weg was. Daarna stonden vraag, cijfer, rol en 5 jaar in het nieuwe gesprek en antwoordde Claude. Zonder gekozen kaart. |
| 5. Stoppen | De tekst bleef staan als *Gestopt · niet volledig*. De volgende vraag in hetzelfde gesprek werd aangenomen. |
| 6. Kopie | Noemt Claude, `claude-sonnet-5-6`, `high`, het uittreksel, de bladzijden en de niet gelezen adressen. |
| Pagina met 404 | Niet bij de geopende pagina's, wel bij *Opgevraagd, maar niet gelezen*. Status 403 volgt dezelfde regel en is niet apart beproefd. |
| Pdf van 31 bladzijden, zonder keuze van bladzijden | Claude krijgt alleen de eerste tien; AIMM legt `1-10` vast. Eerst stond hier het hele document; dat is hersteld. |
| Pdf van 144 bladzijden | Vraag om 140–150 geeft `140-144`. Buiten het document of in één keer: niet gelezen. |
| R1-F1, scherm met vervangen levering (groepswinst 2025 2.444 in plaats van 2.264) | Heropend gesprek met vertraagde basis: knop dicht. Daarna ging de vraag met het oorspronkelijke kenmerk en 5 jaar naar Codex. Met onleesbare basis bleef de knop dicht tot *Overstappen*. |
| R1-F2, vraag 2 leest bladzijde 7 van de pdf uit vraag 1 | De pdf staat bij vraag 2 met *bladzijde 7*, op het scherm (390 px) en in de kopie. |
| R1-F3, in dezelfde beurt mislukt 900-901 en volgt een andere bron | De waarschuwing blijft in het antwoord. Scherm en kopie noemen *niet gelezen: bladzijde 900-901* naast de geopende bronnen. |
| R2-F1, pdf van Ahold: 1-30 mislukt, daarna lukt 7 | Scherm (390 px) en kopie: gelezen *bladzijde 7*, niet gelezen *bladzijde 1-6, 8-30*. De waarschuwing van Claude blijft staan. |
| R2-F1, dezelfde pdf: 1-30 mislukt, daarna lukt 1-20 | Scherm en kopie: gelezen *1-20*, niet gelezen *21-30*. Los in Duiding nagerekend: na 1-20 en 21-30 blijft niets over, en omgekeerde volgorde of overlappende bereiken geven dezelfde uitkomst. |
| Limiet, op 320 px | Zegt vanaf wanneer het weer kan. Met *Vraag overnemen* ging de vraag naar een nieuw gesprek met Codex, dat antwoordde. |
| Weigering na de eerste regels | *Mislukt · Dit antwoord is niet volledig*, met de reden. |
| Drie niet aangenomen vragen achter elkaar | De volgende beurt kende alleen de eerste, geslaagde vraag. |
| Sessie na een nieuwe container | Claude kende de eerdere beurt nog. |
| Geheimen | Het proeftoken stond niet in database, log of sessies en niet in de omgeving van de andere containers. |
| Codex | Antwoord, stoppen, geweigerd model, tegenvraag, vervolg en verdwenen sessie werken nog. |

De schermproeven liepen op 1440, 390 en 320 px.

**Van de monitor, buiten deze werkmap.** Met een eerdere stand van deze code en een echt abonnement las Claude de pdf van Ahold over het derde kwartaal van 2026 en noemde 4,3% tegen
4,6% (bladzijde 7). Van het jaarverslag 2025 las zij een los deel. Het bestand `/etc/hostname` bleef dicht. In een latere proef las
zij bladzijde 7 bij een vervolgvraag zonder de pdf opnieuw op te halen; daaruit volgde R1-F2. Proef 2 en 3 staan hieronder.

## Proef 2 en 3 met echte beurten

Uitgevoerd op 29 december 2026 in de live AIMM, met het token van Erwin. Erwin sloot D7 daarna als geslaagd af. Vragen, antwoorden en geopende pagina's staan in [echte-beurten.md](echte-beurten.md).

| Proef | Uitkomst |
|---|---|
| 2. Ketens vergelijken | Walmart, Ahold Delhaize, Kroger en Albertsons staan op vergelijkbare omzet, ook zonder de medicijnprijswet. Dat kwartalen, winstmaatstaven en boekhoudregels verschillen, staat erbij. Een klik op 3,84% opende het cijfer met berekening en herkomst. |
| 3. Amerikaanse marge | 4,3% tegen 4,6%, bladzijde 7. Beide staan zo in de pdf. |
| 3. Passage achterin | Het volledige jaarverslag was te groot en staat bij *Opgevraagd, maar niet gelezen*. Claude las een los deel en vond het personeelsverloop: 51% tegen 53%, gedrukte bladzijde 312. Beide staan zo in de pdf. |

**Leesbewijs.** De sessie van Claude bevat een geslaagde `Read` van bladzijde 1-14 van het kwartaalverslag, met 14 paginabeelden, en van bladzijde 102-109 van het losse deel, met 8.

**Nagelezen bij de bronnen.** Van proef 2 kloppen de vergelijkbare omzet van Walmart, Ahold en Albertsons, het bedrijfsresultaat van Walmart, Ahold, Kroger en Albertsons, en de marktaandelen van Albert Heijn, Jumbo (2026) en Colruyt.

**Kanttekeningen**

- Claude telt bij Walmart 0,7 procentpunt op en komt op ≈ +3,6%. Walmart noemt "~70 bps net headwind to comp sales in health & wellness". Of dat voor de hele omzet geldt, staat er niet eenduidig. AIMM toont het getal als eigen som.
- Bij de margevraag staat *Geopende webpagina's: Geen*. Claude had de pdf bij vraag 1 al gelezen en opende haar niet opnieuw. Het antwoord noemt dat zelf en linkt naar de pdf; bij vraag 1 staat zij met *bladzijde 1-14*.
- Met dit abonnement is `claude-sonnet-5-6` het standaardmodel. Opus 5.6 kies je zelf.

## Open

- Gebruik buiten het abonnement en een verbinding die tijdens het antwoord wegvalt, zijn met de uiteindelijke code niet nagespeeld.
- Een mislukte vervolglezing is alleen nagebootst; met echt Claude liet zij zich niet uitlokken.

## Bekende grenzen

- Claude haalt een pdf boven 10 MB niet op, zoals het volledige jaarverslag 2025 van Ahold. Dan moet zij een los deel vinden of melden dat het niet lukte.
- Je eerder gekozen Codex-model en denktijd in de browser vervallen eenmalig; je begint weer met de standaard.
- AIMM voert beurten van beide diensten na elkaar uit. Een vraag aan Claude wacht dus op een lopend antwoord van Codex.
- Model en denktijd staan net als bij Codex als aangevraagd, tenzij de dienst een ander model meldt.
