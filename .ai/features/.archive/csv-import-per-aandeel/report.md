# Verslag CSV-import per aandeel

## Resultaat

**Controleren** en **Bevestigen** tonen bij DEGIRO en ING dezelfde compacte lijst: per aandeel één keer de naam, de notering en de eindstand op deze rekening en peildatum.
Ontbreekt de stand, dan staat erbij welke keuze, welk bewijs of welke beginstand nodig is. Notering, beginpositie en aandeelklasse zijn daar te kiezen.
De bronregels staan achter **Transacties tonen** en **Details openen**.

## Keuzes

- **Analyse levert de lijst** (`aandelen` en `punten` in [bronimport.py](../../../../backend/aimm/analyse/bronimport.py)): elk aandeel dat de bronregels noemen, ook als alles al is verwerkt. Het scherm rekent niets uit.
- **Geen onterechte nul.** [`stand_op_dag`](../../../../backend/aimm/analyse/bezit.py) geeft nu ook de reden als een stand ontbreekt. Zijn er tot en met de peildatum wel geldbedragen maar geen stukken of beginpositie, dan ontbreekt de beginstand. Dat geldt ook voor een geldregel die nog openstaat of waarvan de boeking is verwijderd.
- **Een naam zonder ISIN** heeft een eigen rij tot de belegger per regel een aandeel kiest.
- **Een voorgestelde notering** wijst de applicatie aan: de primaire, en anders de eerste bevestigde. Zij telt pas na “Notering gebruiken”. Het scherm zoekt hoogstens vier noteringen tegelijk.
- **Vervallen op de standaardroute:** stand vóór import, gezamenlijk bezit van nu, aantallen per status en losse boekingen. Het effect en wat de import per boeking doet, staan bij de regel in Transacties.
- Opslag, verwerking en bevestigingsvoorwaarden zijn niet gewijzigd. [design.md](../../../../docs/ontwerp/design.md) is bijgewerkt.

## Bewijs

De eerste bouw had backendversie `ff531d0d43264569`, het herstel hieronder `c2ac89b8b74c7b9f`: `cd backend; sha256sum aimm/analyse/{bezit,bronimport}.py | sha256sum`.

### Echte exports, door de monitor

Op de eerste bouw, in een eigen testdatabase via `controleer_import` en `bevestig_import`, teruggedraaid. Dit betreft de gegevens van het overzicht, niet de browser.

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

## Herstel van R1-F1 tot en met R1-F4

De gedeelde aanname: **het scherm kan uit een lijst zelf afleiden wat het voorstel is, wat nog aandacht vraagt en wat een datum betekent.** Wat Analyse of de applicatie niet uitdrukkelijk meegaf, viel daardoor weg of kreeg een verkeerde betekenis.

| Plek waar die aanname besliste | Wat er nu beslist |
|---|---|
| **F1.** Het scherm verhief de eerste optie met bewijs tot voorstel; de kandidatenzoeker had dezelfde regel nog eens | `_voorgesteld` in [app.py](../../../../backend/aimm/app.py) wijst één optie aan, voor beide. De uitleg erbij staat onder R2-F1. “Andere notering kiezen” toont meteen alle opties |
| **F2.** `ietsOpen` in het scherm telde alleen open punten en ontbrekende standen, in de balk en de terugmelding | Analyse geeft `waarschuwingen` per aandeel en zonder aandeel, en één `status`: iets open, alleen een waarschuwing, of geen open vragen. “Niets meer te controleren” bestaat niet meer |
| **F2, verwante gevallen.** Ook een verwijderde of gewijzigde boeking, een gewijzigde bronregel, een onverklaard deel van eigen invoer en een inhouding zonder aanwijsbaar dividend stonden alleen in de regeldetails | Dezelfde `waarschuwingen` |
| **F3.** De dag van de eerste boeking in stukken heette “de eerste regel in de export”, bij het aantal en bij het vinkje | Beide noemen de eerste boeking in stukken. Staat er eerder al een geldbedrag bij het aandeel, ook uit een eerdere import, dan waarschuwt Analyse |
| **F4.** Het scherm besliste per broker of “Dekking onbekend” na Bestanden nog telde | Analyse geeft `dekking_onbekend` en de vaststaande `perioden` voor elke broker. Een periode die zichzelf of het bestand tegenspreekt, telt niet als bekend |

De berekening van standen, de keuzes en de voorwaarden voor bevestiging zijn gelijk; alleen de tekst bij het vinkje over de historie is anders.

| Proef, in de browser met fictieve boekingen zonder Transacties te openen | In Controleren en Bevestigen |
|---|---|
| DEGIRO, twee bestanden: dividend TotalEnergies op 2 januari, aankoop van 3 op 6 januari | 3 stuks; aanname vóór 6 januari, “de eerste boeking in stukken”; waarschuwing over 2 januari; dekking onbekend van beide bestanden |
| Notering bij dat aandeel | Voorstel TTE.PA in EUR; vijf opties na één klik |
| ING op 390 px: aankoop met € 2 kosten zonder valuta | 1 stuk; “Zonder kosten overgenomen. De valuta ontbreekt.”; “Geen open vragen, wel een waarschuwing”, ook na opslag. Niets schuift zijwaarts |

Via de applicatie: bij Shell (`GB00BP6MXD84`) noemt EODHD SHEL.LSE in GBX primair; dat verklaart het voorstel in de browserproef van de eigenaar. Bij twee bevestigde, niet-primaire noteringen in nagebootste invoer wijst de applicatie er precies één aan. De verwante gevallen bij F2 zijn evenmin apart beproefd.
`test_bronimport.py`, `test_bezit.py` en `test_aandelen.py` slagen (15), net als de typecontrole en de architectuurcontrole. De bestaande nieuwe test dekt nu ook het eerdere dividend en de onbekende dekking.

De monitor herhaalde daarna alle controles met de echte DEGIRO- en ING-exports op dit herstel (`757d592752ceabf2`: `cd backend; sha256sum aimm/analyse/{bezit,bronimport}.py aimm/app.py | sha256sum`), met dezelfde goede uitkomsten, ook bij herimport.
In een eigen browser gaven de drie DEGIRO-bestanden op 1366 en 390 px twee voorstellen, zonder regelfilters of horizontale overloop, en pas na “Transacties tonen” alle 91 bronregels.

## Herstel van R2-F1 en R2-F2

| Aanname | Waar zij besliste | Wat er nu geldt |
|---|---|---|
| **F1. Uit aantal en vlaggen van de opties volgt wat over beurzen vaststaat.** Twee opties kunnen ook één beurs in twee valuta's zijn | Het voorbehoud bij het voorstel, en de keuzelijst die een enige optie zelf aanvinkte | Eén vaste zin bij elk voorstel: je kiest de notering om te volgen, en zij zegt niet waar je order is uitgevoerd. De keuzelijst vinkt de bestaande keuze aan, en anders het voorstel van de applicatie. Toepassen blijft een eigen klik |
| **F2. De reden bij een regel is ook geschikt als waarschuwing in het overzicht.** Daarmee kwamen datum, aantal en prijs per boeking mee | Een gewijzigde of verwijderde boeking, een gewijzigde bronregel, een onverklaard deel van eigen invoer en een inhouding zonder aanwijsbaar dividend | Analyse geeft per soort één algemene zin zonder feiten van de boeking, met het aantal regels. De reden met de feiten staat in de details |

Proef in de browser op 390 px, met twee aankopen Shell die na de import via de API van 31 naar 32 euro zijn gecorrigeerd. Herimport toont in beide stappen één keer “Je boeking wijkt af van de bron en blijft staan. Dit geldt voor 2 regels.”, 5 stukken en geen nieuwe gegevens.
“Details openen” noemt datum, aantal en € 31,00. Bij Unilever staan de vaste zin en het voorstel, met negen opties na één klik.
`test_bronimport.py` en `test_bezit.py` slagen (12), net als de typecontrole en de architectuurcontrole. De standen zijn niet gewijzigd. De andere soorten waarschuwing onder F2 zijn niet apart beproefd.

De monitor herhaalde ook op dit herstel (`d05fff5525755a2d`, zelfde opdracht als hierboven) alle controles met de echte exports, met dezelfde goede uitkomsten.

## Herstel van R3-F1

De aanname was dezelfde als bij R2-F2: **de reden bij een regel is ook geschikt als tekst in het overzicht.** Het vorige herstel nam haar alleen weg bij de waarschuwingen. Zij besliste nog op vier andere plekken, alle in Analyse:

| Plek | Wat er nu geldt |
|---|---|
| Open punten (`_punten`), waaronder een gewijzigde bronregel en bestanden die elkaar tegenspreken | Elke soort open regel heeft naast de volledige reden een korte vraag. Het overzicht toont alleen die vraag. Ontbreekt zij, dan staat er een algemene zin en nooit de volledige reden |
| De reden bij “Stand onbekend” (`stand_op_dag`) | Een korte reden zonder datum en aantal |
| Waarschuwing over een eerder geldbedrag | Zonder datum. Dit vervangt de tekst in de proef bij R1 |
| Waarschuwing over niet overgenomen kosten | Eén algemene zin. De oorzaak uit de bronlezing staat in de details. Ook dit vervangt de tekst in de proef bij R1 |

De regels voor standen, onzekerheid, keuzes en bevestiging zijn niet gewijzigd. De volledige vergelijking en de keuzes staan bij de regel achter “Details openen”.

Proef in de browser op 390 px, versie `6d081b7af087a310`, met fictieve boekingen van Ahold Delhaize (`NL0011794037`, AD.AS in EUR):

| Invoer | Controleren en Bevestigen, vóór en na “Details openen” | In de details |
|---|---|---|
| Herimport van 3 stuks, € 31 gecorrigeerd naar € 32 | Stand onbekend. “Een eerdere bronregel staat nu anders in de export. Is het dezelfde boeking of een andere?” Geen bedrag of prijs | “Daar stond +3 × 31,00 EUR, hier +3 × 32,00 EUR.” Keuzes “Dezelfde boeking, nu gewijzigd” en “Een andere boeking”. Na de eerste keuze staat er 3 stuks |
| Twee gekozen bestanden, € 31 en € 32 | Stand onbekend. “De gekozen bestanden spreken elkaar tegen. Is het dezelfde boeking of zijn het er meer? Dit geldt voor 2 regels.” Geen bedrag of prijs | Beide bestanden met hun aantal en prijs. Keuze “Een andere boeking” |

`test_bronimport.py`, `test_bezit.py` en `test_aandelen.py` slagen (15), net als de architectuurcontrole. In één test is de verwachte tekst aangepast.
Alleen deze twee gevallen zijn in de browser bekeken. Een ontbrekende historie en ING zonder ISIN zijn in Analyse nagerekend; de overige korte vragen zijn niet apart beproefd. De echte exports zijn op deze versie niet opnieuw gedraaid.

## Open

- **Primaire notering van EODHD.** Zij kan op een andere beurs en in een andere valuta staan dan de aankoop, zoals Londen bij Shell. De belegger kiest.

- **Na de import** met alleen dividend op deze rekening en bezit op een andere telt Mijn aandelen alleen dat andere bezit, zonder melding over de ontbrekende beginstand. Dat volgt uit de code en is niet in de browser bekeken. Opslag en portefeuille vielen buiten deze opdracht.
- **Kosten met een onbekende omschrijving** blijven een open punt bij het aandeel, zoals voorheen.
- Een import met tientallen nieuwe aandelen tegelijk is niet in de browser beproefd.
