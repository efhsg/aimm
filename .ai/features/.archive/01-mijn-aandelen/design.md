# Mijn aandelen

Concept bij de [geaccepteerde spec](spec.md). De schermen hieronder tonen
voorbeeldgegevens. De [huisstijl](../../../../frontend/app/globals.css) en het
[paginakader](../../../../frontend/app/layout.tsx) blijven in gebruik.

## De lijst is de startpagina

Erwin ziet direct welk aandeel hij heeft geregistreerd en op welke beurs.
De naam en ISIN staan bij elkaar. De notering kan veranderen terwijl het
aandeel hetzelfde blijft.

```text
Mijn aandelen                                          [ + Aandeel toevoegen ]

Aandeel                  Ticker   Beurs   Valuta
──────────────────────────────────────────────────────────────────────────────
Ahold Delhaize           AD       AS      EUR    [Beursnotering wijzigen] [Verwijderen]
NL0011794037
──────────────────────────────────────────────────────────────────────────────
Apple                    AAPL     US      USD    [Beursnotering wijzigen] [Verwijderen]
US0378331005
```

De toegankelijke naam van elke actie vermeldt ook het aandeel. Op een telefoon
staan ticker, beurs en valuta met hun labels onder de ISIN en de acties daaronder.
Bij een lege lijst vervangt “Je hebt nog geen aandelen toegevoegd” de tabel.
De knop **Aandeel toevoegen** blijft op dezelfde plek.

## Eén keuzevenster voor toevoegen en wijzigen

**Aandeel toevoegen** opent het venster met de cursor in het zoekveld.
Na **Zoeken** of Enter verschijnen de resultaten. Onderstaande noteringen
zijn fictief.

```text
Aandeel toevoegen

Naam, ticker of ISIN
[ Voorbeeld                                      ] [ Zoeken ]

Voorbeeld NV · NL0000000001
   Ticker     Beurs     Valuta
○  VBD        AS        EUR       Primair
○  0VBD       LSE       GBX

                                    [ Annuleren ] [ Toevoegen ]
```

Elke groep heeft een eigen naam en ISIN. Eén keuzerondje selecteert de
volledige notering. **Toevoegen** wordt actief na een keuze. Een nieuwe
zoekopdracht wist de vorige selectie. Een onvolledige treffer toont bijvoorbeeld
“Valuta ontbreekt” in plaats van een keuzerondje.

**Beursnotering wijzigen** opent hetzelfde venster. De huidige registratie
vervangt het zoekveld. AIMM zoekt direct op de opgeslagen ISIN.

```text
Beursnotering wijzigen

Voorbeeld NV · NL0000000001
Huidig     VBD        AS        EUR

Andere notering
○          0VBD       LSE       GBX

                                      [ Annuleren ] [ Opslaan ]
```

De huidige notering blijft zichtbaar, ook als EODHD haar niet meer teruggeeft.
Alleen een gekozen alternatief kan haar vervangen. Na opslaan sluit het venster
en toont de lijst de registratie die de server teruggaf.

## Verwijderen

```text
Ahold Delhaize verwijderen uit Mijn aandelen?
AD · AS · EUR

                                  [ Annuleren ] [ Verwijderen ]
```

De focus begint op **Annuleren**. In elk venster heeft Escape hetzelfde
effect als annuleren. Na sluiten keert de focus terug naar de gebruikte knop
of, als de rij is verwijderd, naar **Aandeel toevoegen**.

## Wat Erwin ziet als iets niet lukt

| Situatie | Reactie |
|---|---|
| Geen treffers | “Geen aandelen gevonden. Probeer een andere naam, ticker of ISIN.” |
| Geen andere bruikbare notering | “Geen andere notering beschikbaar voor dit aandeel.” |
| EODHD onbereikbaar | “Zoeken lukt nu niet. Probeer het later opnieuw.” De lijst blijft bruikbaar. |
| ISIN al geregistreerd | Toon de bestaande rij met “Dit aandeel staat al in Mijn aandelen.” |
| Opslaan of verwijderen mislukt | Houd het venster open en toon de fout bij de actie. |

## Van zoekresultaat naar registratie

De applicatie verbindt de eerste drie stappen uit [CLAUDE.md](../../../../CLAUDE.md#architectuur).

1. De bestaande [EODHD-koppeling](../../../../backend/aimm/koppelingen/eodhd.py)
   levert het zoekantwoord. Alleen zoeken heeft de leverancier nodig.
2. Normalisatie verwerkt dat antwoord zelfstandig. Ze groepeert op ISIN,
   onderscheidt noteringen op volledige broncode en levert de volgorde en
   eventuele ontbrekende velden aan het keuzevenster. Toevoegen en wijzigen
   gebruiken dezelfde uitkomst.
3. De opslag bewaart de gekozen notering in één PostgreSQL-tabel met een
   lokale sleutel, unieke ISIN, naam, ticker, beurs, noteringsvaluta en broncode.
   De lijst leest via de publieke interface van de opslag.

Bij gelijktijdig toevoegen beslist de unieke ISIN in PostgreSQL welke invoer
slaagt. Bij een conflict leest AIMM de bestaande registratie terug zonder
haar te overschrijven. Een beurswisseling werkt de noteringsgegevens in één
bewerking bij voor de bestaande lokale sleutel en dezelfde ISIN. Verwijderen
gebruikt de lokale sleutel.

De [bewijsvoering](spec.md#bewijs) en [eigenaarsproef](spec.md#acceptatietest-eigenaar) staan in de spec.
