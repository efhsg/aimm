# Nederlandse ING-exports voor Mijn aandelen

## Wat is vastgesteld

Voor [stap 4](../../.ai/features/.archive/mijn-aandelen-ing-csv/spec.md) zijn zes exports van één
opgegeven rekening lokaal vergeleken. Beleggingstransacties en Geldtransacties bestrijken
telkens hetzelfde tijdvak, de kalenderjaren 2025 en 2026 en de overlap van 1 juli 2025 tot
en met 30 juni 2026. Zowel de geldmutaties als de aantallen op de aandelenregels van
de drie onafhankelijke portefeuilleoverzichten sluiten aan.

De kopieën hebben vaste fictieve rekening- en transactienummers. De rekening komt voor in
de bestandsnamen en in enkele kostenomschrijvingen. Een bestandsnaam is wijzigbaar.
Geen van beide indelingen heeft een vaste kolom voor het eigen rekeningnummer of een ISIN.
Tegenrekening is leeg. Bevestig de rekening per bestand en controleer de aandelenklasse
afzonderlijk. Houd de bestanden en de sleutel buiten Git, logboeken, broncache en Duiding.

## Waargenomen indeling

UTF-16LE met puntkomma’s, decimale komma en datums in dag-maand-jaar met vier jaarcijfers.
De volgorde telt omdat een kolomkop tweemaal kan voorkomen.

**Beleggingstransacties 2025** heeft 31 kolommen.

```text
Datum;Naam;Aantal;Type;Waarde valuta;Waarde;Gerealiseerd rendement valuta;Gerealiseerd rendement;Koers valuta;Koers;Wisselkoers;Nummer;Via;Transactiedatum;Valutadatum;Boekdatum;Afwikkelingsdatum;Orderbedrag valuta;Orderbedrag;ING kosten valuta;ING kosten;Belasting valuta;Belasting;Belasting valuta;Bronbelasting;Notabedrag valuta;Notabedrag;Rente methode;Rentedagen;Opgelopen rente valuta;Opgelopen rente
```

In 2026 heet kolom 25 **Bronbelasting American**. De overlappende export heeft 29 kolommen.
Kolommen 24 en 25 ontbreken daarin. Ze zijn in de overeenkomstige jaarregels beide leeg.

**Geldtransacties** heeft in alle drie de bestanden dezelfde 12 kolommen.

```text
Datum;Omschrijving;Rekeningtype;Valuta;Bedrag;Tegenrekening;Transactienummer;Waarderingsdatum;ING kosten valuta;ING kosten;Belasting valuta;Belasting
```

## Controles op de zes kopieën

1. Selecteer in de jaarbestanden op Datum het overlappende tijdvak. Vergelijk alle
   gemeenschappelijke velden met behoud van het aantal voorkomens per regel. Beide
   vergelijkingen geven nul verschillen.
2. Nummer bij Beleggingen en Transactienummer bij Geld zijn elk uniek binnen elk
   aangeleverd bestand. Vergelijk binnen de rekening. Elke **Effecten koop**,
   **Effecten verkoop** en **Uitkeren** heeft precies één bijpassende geldmutatie en
   omgekeerd voor de omschrijvingen van die drie soorten. Type en naam zijn herkenbaar
   in de omschrijving. Na de naam volgen een decimaal getal met punt en EUR of USD, bij
   uitkeringen ook ‘CA: Toekennen/Uitkeren Coupon/ Dividenden’. Boekdatum sluit aan op Datum bij Geld, Valutadatum op Waarderingsdatum.
   Deze proef bewijst geen algemene uniciteit tussen rekeningen.
3. Waarde is exact Bedrag met hetzelfde teken en dezelfde valuta. De absolute waarde
   is Notabedrag. ING kosten en Belasting sluiten elk aan inclusief valuta. Bij de
   gekoppelde jaarregels herhaalt het tweede belastingpaar de eerste belasting
   wanneer die is ingevuld. Tel die inhouding en de kosten elk eenmaal.
   De buitenlandse Koers en Koers valuta blijven apart van de euroafrekening.
   De getoonde wisselkoers alleen verklaart niet alle afrekeningen.
4. Gebruik bij koop en verkoop het getekende Aantal. De geldkant levert geen extra
   stukken. **Toekennen uitkering** en **Uitkeren** hebben ook aantallen. Die bewijzen
   geen koop of verkoop. **Deponering effecten** en **Overboeking effecten buiten ING**
   hebben geen corresponderende geldmutatie in deze proef. Controleer hun effect op
   de stukken afzonderlijk.

## Controle met de historische portefeuilleoverzichten

De drie historische CSV’s vermelden dezelfde rekening als de oorspronkelijke bestandsnamen
van de transacties. De kolom Aantal noemt telkens 31 december van het betreffende jaar.
Bij de transactieproef dienden deze bestanden als vergelijkingsmateriaal.
Sinds [AIMM #366](../../.ai/features/.archive/beginposities-uit-portefeuille/report.md)
kan elk overzicht zelf de beginposities leveren. De datum komt uit de tabelkop.
Op de importcode van `029390a9` zijn de drie overzichten met gemaskeerde kopgegevens
afzonderlijk ingelezen in een eigen testdatabase met proefnoteringen voor de echte ISIN’s.
Alle aantallen klopten voor en na bevestiging. Herimport gaf geen nieuwe boekingen.
Ook met de beginstand van eind 2024 en alle zes exports samen klopten de bewezen standen
eind 2025 en 2026 bij expliciet gekozen aandelenklassen. Onbewezen overboekingen bleven open.

1. Neem de beginstand op 31 december 2024. Lees voor Type **Aandelen** het ISIN en Aantal.
   In deze overzichten groepeert de punt duizendtallen. Alle ISIN’s van de aandelenregels
   voldoen aan de vorm- en controlecijfertoets. Per naam op deze regels is in de drie
   overzichten één ISIN te vinden. Gebruik deze relatie voor de vergelijking. Een naam
   alleen bewijst de aandelenklasse bij import niet.
2. Tel per effect de getekende aantallen van **Effecten koop**, **Effecten verkoop**,
   **Deponering effecten** en **Overboeking effecten buiten ING** op bij de beginstand.
   Controleer bij overboekingen de andere kant afzonderlijk. Een afboeking bewijst geen
   verkoop. Vergelijk alle ISIN’s inclusief verdwenen en nieuwe posities. De verschillen
   zijn nul voor eind 2025 en vanuit die stand opnieuw nul voor eind 2026.
3. Herhaal vanaf 2024 met beide jaren en de overlappende export, na controle van de
   gemeenschappelijke velden eenmaal per Nummer binnen deze rekening. Dezelfde eindstand
   volgt, zonder negatieve tussenstanden op boekdatum. Namen die op geen enkele peildatum
   bij een aandelenregel staan, hebben per jaar netto nul stuks. De klasse van die
   tussentijdse posities is daarmee niet bewezen. Laat de belegger die afzonderlijk bevestigen.
4. Vergelijk **Toekennen uitkering** en **Uitkeren** als afzonderlijke reeks per naam.
   Het saldo sluit aan op de overige regels van de overzichten. Eind 2026 staat naast een
   aandelenregel een gelijknamige regel met een streep bij ISIN en Type. Het aantal op
   die regel sluit precies aan op de open uitkering. De aard van dat recht blijft onbewezen.
   Het aantal bij de aandelen optellen zou de stand ten onrechte verdubbelen.
   Ook een gelijknamige regel met Type **Dividenden en coupons** en een streep bij ISIN is geen stuk.

## Controle van de import in AIMM

### Tegenboekingen zonder ISIN

Voor [AIMM #381](../../.ai/features/.archive/tegenboekingen-zonder-isin/report.md)
zijn de zes gepseudonimiseerde exports met vier historische peildata opnieuw
beproefd in een afzonderlijke database. Geen geldpaar in de jaarbestanden heeft
dezelfde omschrijving, boekdag, valutadag en munt met precies tegengestelde
bedragen. De import verklaarde geen vals paar. Met dezelfde proefnoteringen en
keuzes als vóór de wijziging sloten alle standen aan. Herimport gaf nul nieuwe boekingen.

Het positieve geval is een gedragsproef met fictieve waarden in de waargenomen
kolommen. Een volledig paar gaf vier verklaarde bronregels zonder boeking.
Bij strijdige aandelenklasse, afwijkend nummer of een extra mogelijke partner
bleven de regels open. De proef bewijst geen specifieke ING-correctiecode.
Bij oude geldregels die nog geen afzonderlijk type en naam bewaren, kunnen de
beide exports samen opnieuw nodig zijn.

### Eerste importproef

Op 1 januari 2027 is de import uit [AIMM #362](../../.ai/features/.archive/mijn-aandelen-ing-csv/report.md)
afzonderlijk beproefd met de zes gepseudonimiseerde exports en de drie historische overzichten.
De proef draaide in een eigen database met de backend van de uitgeleverde versie `1b45f7c6`.
De positie eind 2024 was de beginstand. De proef gebruikte expliciete aandeelkeuzes op basis
van de ISIN’s uit de overzichten. Hoe vaak zoeken op de exportnaam meteen de juiste klasse
oplevert, is daarmee niet gemeten.

Zowel bij gezamenlijke import als per jaar klopten de bevestigde aantallen per ISIN eind 2025
en eind 2026 in het voorstel en na opslag. Onbewezen overboekingen bleven zichtbaar als
onzekerheid. Een open uitkering voegde geen aandelen toe. De bevestigde aankopen, verkopen,
kosten, dividenden en inhoudingen sloten aan op de bronregels. Annuleren liet de boekingen
intact. Herimport met overlap, in omgekeerde volgorde en met deelbestanden leverde geen
nieuwe boekingen op. Ook de [DEGIRO-proef](degiro-csv-bronproef.md) gaf op dezelfde versie
de verwachte eindstanden voor beide jaren.

## Aanvullende proef met de ISIN-wissel

Bij [AIMM #373](../../.ai/features/.archive/administratieve-isin-wissel/report.md) kwam het
historische overzicht van 31 mei 2025 erbij. Het toont de opvolger na de
[door Eurex gemelde wissel](https://www.eurex.com/resource/blob/4431906/0a6118f9ea66747008aa72a8036e52f5/data/Info_001_GLDF_en.pdf)
van 9 mei en vóór de verkoop. Het gelijknamige uitkeringsrecht telt niet mee als aandeel.
De twee mutaties zonder ISIN kregen in de proef geen handmatige koppeling.
De import herkende één wissel. Na opslag sloten de vier afzonderlijke controles aan,
ook die van eind 2024 met het oude ISIN. Herimport in omgekeerde volgorde gaf nul nieuwe boekingen.

De proef gebruikte een aparte database en vooraf gekozen proefnoteringen. Voor twee
tussentijdse posities zonder aandelenregel op de peildata bewijst de proef alleen
dat het netto aantal nul is. De belegger moet de aandelenklasse nog bevestigen.
