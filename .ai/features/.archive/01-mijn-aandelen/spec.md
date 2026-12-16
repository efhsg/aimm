# Stap 1: mijn aandelen

**Status:** accepted

## Resultaat

Erwin beheert zijn persoonlijke lijst **Mijn aandelen**. Hij kan aandelen
toevoegen, de beursnotering wijzigen en een aandeel na bevestiging verwijderen.
Per ISIN bewaart AIMM één beursnotering, ook bij gelijktijdig toevoegen.

Bij het openen van AIMM ziet hij **Mijn aandelen** met per aandeel de naam,
ISIN, ticker, beurs en noteringsvaluta. De lijst blijft beschikbaar als EODHD
onbereikbaar is. Is de lijst leeg, dan kan hij meteen **Aandeel toevoegen**.

## Zoeken en toevoegen

1. Erwin kiest **Aandeel toevoegen** en zoekt op naam, ticker of ISIN.
   Pas bij **Zoeken** of Enter vraagt AIMM de resultaten op bij EODHD.
2. AIMM groepeert aandelen per ISIN. Bij elke notering staan ticker, beurs en
   noteringsvaluta. De primaire notering staat vooraan als de bron die aanwijst.
   Er is niets voorgeselecteerd.
3. Erwin kiest één notering en klikt op **Toevoegen**. Hij ziet de gekozen
   notering terug in **Mijn aandelen**. Annuleren bewaart niets.

Bij opnieuw toevoegen, ook via een andere beurs, toont AIMM de bestaande
registratie en laat die ongewijzigd.

Maak onderscheid tussen geen treffers en een mislukte zoekopdracht. Ontbreken
gegevens om een notering te herkennen of te bewaren, vermeld dan wat ontbreekt.
Erwin kan andere, volledige treffers blijven kiezen.

## Beursnotering wijzigen

Erwin kiest **Beursnotering wijzigen** bij een aandeel. AIMM zoekt op de
bewaarde ISIN en toont naast de huidige notering de beschikbare alternatieven.
Erwin kan alleen een andere volledige notering met dezelfde ISIN kiezen.
Na **Opslaan** heeft hetzelfde aandeel de gekozen beursnotering.

Bij annuleren blijft de huidige notering staan. Dat geldt ook als de
zoekopdracht mislukt of geen bruikbaar alternatief oplevert.
AIMM meldt in die laatste twee gevallen wat er aan de hand is.

## Aandeel verwijderen

Erwin kiest **Verwijderen** bij een aandeel. AIMM toont de naam en de
beursnotering en vraagt om bevestiging. Na bevestiging verwijdert AIMM
direct alleen dit aandeel uit de lijst. Bij annuleren blijft de lijst intact.

## Hoe het werkt

- **Gegevens halen.** Gebruik de bestaande [EODHD-zoekfunctie](../../../../backend/aimm/koppelingen/eodhd.py).
- **Normaliseren.** Verwerk zoekantwoorden voor toevoegen en wijzigen op dezelfde manier.
  Toon dezelfde broncode per ISIN één keer. Behoud de noteringsvaluta zoals
  geleverd, ook bij bijvoorbeeld GBX. Laat de UI de uitkomst tonen.
- **Lokaal opslaan.** Bewaar de getoonde gegevens en de volledige EODHD-code
  (bijvoorbeeld `AD.AS`) in PostgreSQL. Vervang alle noteringsgegevens samen.
  Opslaan, verwijderen en opnieuw openen vragen geen brongegevens op.

## Wat nog niet

Handmatige invoer, archivering, wijzigingsgeschiedenis, sorteren en filteren
van de lijst vallen buiten deze stap. Dat geldt ook voor een apart
ondernemingenregister, portefeuillebeheer, koersen, jaarcijfers en analyses.

## Bewijs

Toon aan hoe de opslaggarantie en de conflictafhandeling bij gelijktijdig
toevoegen van dezelfde ISIN via twee beurzen zorgen dat één toevoeging de
registratie aanmaakt en de andere diezelfde registratie ongewijzigd terugmeldt.

Begin de enige automatische proef met een vast EODHD-zoekantwoord met twee
volledige noteringen van dezelfde ISIN op verschillende beurzen in verschillende
valuta. Controleer dat beide na normalisatie beschikbaar blijven. Wissel van
de ene naar de andere en controleer dat de lokale identiteit behouden blijft
en dat de opgeslagen EODHD-code en valuta samen bij de gekozen notering horen.

## Acceptatietest eigenaar

1. Zoek op **Ahold Delhaize**, kies `AD.AS` en voeg toe. Controleer in de lijst
   de ticker `AD`, beurs `AS` en valuta `EUR`.
2. Zoek Apple op ticker `AAPL` en voeg de Amerikaanse notering toe.
   Controleer dat beide aandelen zichtbaar zijn.
3. Zoek opnieuw op de getoonde ISIN van Ahold Delhaize. Probeer het aandeel
   nogmaals toe te voegen. Controleer dat de oorspronkelijke notering één keer
   in de lijst staat.
4. Open AIMM opnieuw. Controleer dat beide gekozen noteringen bewaard zijn.
5. Kies **Beursnotering wijzigen** bij Ahold Delhaize of Apple.
   Probeer bij gebrek aan alternatieven ook het andere aandeel.
   Biedt geen van beide een alternatief, meld dan dat de beurswisseling niet
   handmatig is getoetst en ga door met stap 7.
   Kies anders een andere beurs en annuleer. Controleer dat de oorspronkelijke notering blijft staan.
6. Herhaal de wijziging en kies **Opslaan**. Open AIMM opnieuw.
   Controleer dat dezelfde ISIN één keer voorkomt.
   Vergelijk ticker, beurs en noteringsvaluta met de gekozen notering.
7. Kies **Verwijderen** bij een van beide aandelen. Annuleer en controleer dat beide aandelen blijven staan.
   Herhaal de actie en bevestig. Open AIMM opnieuw en controleer dat alleen het gekozen aandeel is verdwenen.
