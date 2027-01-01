# Nederlandse ING-exports voor Mijn aandelen

## Wat is vastgesteld

Voor [stap 4](../../.ai/features/mijn-aandelen-ing-csv/spec.md) zijn zes exports van één
opgegeven rekening lokaal vergeleken. Beleggingstransacties en Geldtransacties bestrijken
telkens hetzelfde tijdvak, de kalenderjaren 2025 en 2026 en de overlap van 1 juli 2025 tot
en met 30 juni 2026. De geldmutaties sluiten aan. De aantallen per ISIN zijn nog onbewezen.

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
   in de omschrijving. Boekdatum sluit aan op Datum bij Geld, Valutadatum op Waarderingsdatum.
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

## Nog nodig vóór de bouw

Vanaf nul ontstaan bij telling per naam negatieve standen. Vergelijk de beginstand op
31 december 2024 en de eindstanden op 31 december 2025 en 2026 per rekening en ISIN
met onafhankelijke portefeuilleoverzichten. Controleer de identiteit van de effecten
en de betekenis van uitkeringen, inhoudingen en overboekingen. Houd onbewezen
koppelingen open. De controle op de bestanden bewijst nog geen import in AIMM.
