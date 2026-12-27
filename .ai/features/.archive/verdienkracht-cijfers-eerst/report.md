# Verslag: Verdienkracht, cijfers eerst

## Resultaat

Op **Verdienkracht** ziet de belegger bij Shell (1280 × 900) zonder schuiven zes tegels en de
regel voor het kwaliteitsoordeel. De 10,3% eindigt op 396 px, de laatste tegel op 819 px.

- **Kop.** De drie knoppen staan rechts naast naam en notering, en eronder als het niet past.
  Dit geldt ook voor **Prijs** en **Beslissing**. De lijst van **Vergelijk met…** ligt over de pagina.
- **Rij onder de tabbladen.** Periode, jaren, herkomst en **Opnieuw ophalen**. De ophaalkaart
  verschijnt alleen als er iets te melden is.
- **Twee nieuwe tegels.** *Winst per aandeel* en *Resultaat tegenover rente*. Zin, reden en
  getal komen uit dezelfde functies als de kaart waar de link heen gaat.
- **Kwaliteitsoordeel.** Eén regel. **Bespreek de kerncijfers** zet drie kaarten boven het
  schrijfveld. Past de periode niet bij het gesprek, dan noemt de melding alle drie de kaarten.

Alleen `frontend/app` en [design.md](../../../../docs/ontwerp/design.md) zijn gewijzigd. Er is geen
berekening aangepast en geen nieuwe analyse-uitkomst nodig. Er is geen automatische test toegevoegd.

## Bewijs

Gemeten in de testomgeving van deze worktree, op de leveringen in de gedeelde broncache.

| Proef | Uitkomst |
|---|---|
| Oude en nieuwe app, 8 aandelen, 5 jaar | De tekst van de vier bestaande tegels en van de overige kaarten is gelijk. |
| Shell | +16,7%, bedrijf −11,3%, aandelen ≈ −24,0%; 5,9× met zeven jaren en 2020 als verlies. Bij tien jaar blijft de rentetegel gelijk. |
| Ahold Delhaize | +15,2%, bedrijf +0,8%; 4,3× |
| Nike | −44,0%, bedrijf −48,6%; rente "Ontbreekt" met de reden één keer, zonder beeld en jarenreeks |
| TotalEnergies | Bovengrens van het aantal aandelen in zin en status; verlies in 2020, 2021–2024 open |
| Sligro | 2021 → 2024; minstens 2,4×, 2023 minstens 0,9; status noemt de totale financieringslasten |
| Disney | +227,3%; status noemt 52 en 53 weken |
| Bank of America | Nieuwe kop en rij, geen tegels en geen kwaliteitsregel |
| Telefoon (375 px), donker, naast een gesprek | Elke tegel toont al haar regels |
| Gesprek | Drie kaarten erbij en weer weg, aanvullen, weigeren bij een andere periode. Er is niets verstuurd. |
| Nagebootste antwoorden | Ophalen bezig, klaar en mislukt; geen verbinding; geen jaren; uitgesloten verslag; ontbrekende kaarten |

### Plaats per tegel (R1-F1)

**Verkeerde aanname:** een vaste breedte van het hele vak zou zeggen of getal en verloop in een tegel passen.
Zij besliste op twee plaatsen in `verdienkracht.module.css`: het aantal kolommen (minstens 11rem per
tegel) en de overgang naar het verloop naast het getal (vak van 60rem, verloop altijd 10,5rem).

**Nu:** een tegel is minstens 15rem breed, genoeg voor een getal met zijn eenheid. Het verloop staat
pas naast het getal vanaf 23,5rem per tegel. Het getal krijgt eerst zijn breedte, het verloop de rest.
Een grens met een eenheid ("hoogstens 71.278 miljoen USD") laat ook dan te weinig over; die tegel
houdt de regels onder elkaar.

| Proef in de browser | Uitkomst |
|---|---|
| Shell, 414 en 430 px | Eén kolom, regels onder elkaar, geen afgebroken woord |
| Disney, 1020 px | Drie kolommen, regels onder elkaar, +227,3% op één regel |
| Shell, 1280 × 900 | Twee rijen van drie, verloop naast het getal; 10,3% eindigt op 396 px, de laatste tegel op 819 px |
| Elf aandelen met tegels, 13 breedtes van 320 tot 1600 px | Geen woord of percentage breekt af, niets overlapt of loopt uit een tegel |

De typecontrole en de webbuild slagen.

## Keuzes

- **Cijferpakket.** De nieuwe tegels staan alleen op het scherm. Hun kaarten staan al volledig
  in het pakket; anders stond elk getal er twee keer in.
- **Trillend gesprekspaneel.** De knop **Wat stuur ik mee?** kromp onder de muis, waardoor het
  paneel per beeld 8,5 px versprong. De oorzaak was een bestaande stijlregel. Die is hersteld,
  omdat de knoppen op de kaartlabels daardoor niet betrouwbaar te bedienen waren.
- **Tonen vanuit het gesprek.** Een kaartlabel schuift nu naar de tegels zelf. Dat geldt ook voor
  de prijsmaatstaven, waar het eerst naar de knop schoof.

## Resterende punten

- **Echt opnieuw ophalen is niet uitgevoerd** (acceptatietest 6). De stappen zijn met nagebootste
  antwoorden bekeken, zodat de proef geen bron opvroeg.
- **Meldingen gaan voor.** Bij Sligro staan twee meldingen boven de tegels. Het eerste getal
  eindigt daar op 482 px.
- **Afronding.** De tegel volgt de kaart en toont vanaf 100 keer hele getallen (175×), waar de
  bronproef 175,3 noemt. De spec laat het scherm voorgaan.
- **Veel jaren in een brede tegel.** Bij Disney (tien jaren) staan alleen het eerste en laatste
  jaartal onder de staven. Alle jaren staan in het `aria-label` en in de kaart.
- **Heel lange getallen.** "hoogstens 71.278 miljoen USD" loopt in een smalle tegel tussen twee
  woorden door naar een tweede regel. Een bedrag van zeven cijfers zet zijn eenheid op een breed
  scherm op een tweede regel; zo'n bedrag zat niet in de proef.
- **Sligro op 320 px.** De tabel *Verloop per jaar* in de groeikaart is breder dan het scherm. Die
  kaart valt buiten deze stap.
