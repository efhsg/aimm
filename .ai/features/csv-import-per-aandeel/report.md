# Verslag CSV-import per aandeel

## Resultaat

**Controleren** en **Bevestigen** tonen bij DEGIRO en ING dezelfde compacte lijst: per aandeel één keer de naam, de notering en de eindstand op deze rekening en peildatum.
Ontbreekt de stand, dan staat erbij welke keuze, welk bewijs of welke beginstand nodig is. Notering, beginpositie en aandeelklasse zijn daar te kiezen.
De bronregels staan achter **Transacties tonen** en **Details openen**.

## Keuzes

- **Analyse levert de lijst** (`aandelen` en `punten` in [bronimport.py](../../../backend/aimm/analyse/bronimport.py)): elk aandeel dat de bronregels noemen, ook als alles al is verwerkt. Het scherm rekent niets uit.
- **Geen onterechte nul.** [`stand_op_dag`](../../../backend/aimm/analyse/bezit.py) geeft nu ook de reden als een stand ontbreekt. Zijn er tot en met de peildatum wel geldbedragen maar geen stukken of beginpositie, dan ontbreekt de beginstand. Dat geldt ook voor een geldregel die nog openstaat of waarvan de boeking is verwijderd.
- **Een naam zonder ISIN** heeft een eigen rij tot de belegger per regel een aandeel kiest.
- **Een voorgestelde notering** is de eerste die te kiezen is, in de volgorde van de zoekfunctie. Zij telt pas na “Notering gebruiken”. Het scherm zoekt hoogstens vier noteringen tegelijk.
- **Vervallen op de standaardroute:** stand vóór import, gezamenlijk bezit van nu, aantallen per status en losse boekingen. Het effect en wat de import per boeking doet, staan bij de regel in Transacties.
- Opslag, verwerking en bevestigingsvoorwaarden zijn niet gewijzigd. [design.md](../../../docs/ontwerp/design.md) is bijgewerkt.

## Bewijs

Backendversie `ff531d0d43264569`: `cd backend; sha256sum aimm/analyse/{bezit,bronimport}.py | sha256sum`.

### Echte exports, door de monitor

Op deze versie, in een eigen testdatabase via `controleer_import` en `bevestig_import`, teruggedraaid. Dit betreft de gegevens van het overzicht, niet de browser.

| Proef | Uitkomst volgens de monitor |
|---|---|
| De drie DEGIRO-bestanden uit de bronproef, zonder keuzes | 91 bronregels, precies twee aandelen |
| DEGIRO met beginstand eind 2024 en proefnoteringen | Eindstanden 2025 en 2026 exact, in overzicht en opslag |
| Herimport in omgekeerde volgorde | Twee aandelen met de juiste aantallen, nul nieuwe boekingen |
| Zes ING-exports, samen en per jaar, met bevestigde koppelingen | Sluiten aan op de bewezen standen per ISIN en de geldmutaties |

### Browser, fictieve boekingen

Chromium op de eigen testomgeving, 1 januari 2027, met de echte zoekfunctie.

| Proef | Uitkomst |
|---|---|
| Acceptatie 1: ASML met beginpositie 2 en verkoop 2, Shell met aankoop 3, een storting en kosten bij Shell | 0 en 3 stuks in beide stappen, bij Shell de aanname. De storting staat alleen in Transacties. Terug blijven keuzes en standen gelijk |
| Zelfde bestanden opnieuw | Weer 0 en 3, “Geen nieuwe gegevens om op te slaan” |
| Ahold gekocht bij ING, bij DEGIRO alleen dividend | In beide stappen “Stand onbekend”, de beginstand ontbreekt. Na beginpositie 4: 4 stuks |
| Acceptatie 2: Alphabet zonder ISIN op 390 px | Vijf kandidaten met klasse, code en ISIN. Na klasse C en de notering 1 stuk, ook na opslag. Geen transactielijst, niets schuift zijwaarts |
| Twee regels Alphabet, één gekozen | Klasse C en de bronnaam apart; C blijft onbekend met de reden |
| Alleen een storting, of kosten zonder ISIN | “In deze selectie staat geen aandeel”; open punt en dekking zichtbaar, details te openen |
| Controle hervatten en de correctie vanuit Transacties (adres met `herzien`) | Hervatten opent de aandelen, de correctie meteen de bronregels |

Acceptatie 1 is opgeslagen vóór een herstel van alleen de opmaak. Daarna is zij op een nieuwe rekening herhaald tot en met Bevestigen, niet opnieuw opgeslagen.
`test_bronimport.py` en `test_bezit.py` slagen (12), net als de typecontrole en de architectuurcontrole. De volledige testreeks is niet gedraaid.
Eén test kwam erbij: dividend zonder stukken is geen bewezen nul. Die fout geeft stil een verkeerd aantal.

## Open

- **Na de import** met alleen dividend op deze rekening en bezit op een andere telt Mijn aandelen alleen dat andere bezit, zonder melding over de ontbrekende beginstand. Dat volgt uit de code en is niet in de browser bekeken. Opslag en portefeuille vielen buiten deze opdracht.
- **Kosten met een onbekende omschrijving** blijven een open punt bij het aandeel, zoals voorheen.
- Een import met tientallen nieuwe aandelen tegelijk is niet in de browser beproefd.
