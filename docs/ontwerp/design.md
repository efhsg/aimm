# Zo ziet AIMM eruit

Voor wie een nieuw scherm ontwerpt of bouwt. Dit document legt de keuzes uit.
De waarden staan alleen in [globals.css](../../frontend/app/globals.css).
Het beschrijft de app van december 2026: **Mijn aandelen**, per aandeel **Verdienkracht**, **Prijs** en **Beslissing**, en de [vergelijking](#vergelijking) van twee aandelen.
Spreekt een ouder ontwerp de code tegen, dan geldt de code.
De spec van een nieuw scherm verwijst hiernaar.

## 1. Karakter

AIMM is een rustig werkblad, geen handelsscherm. Witte kaarten liggen op een
lichtgrijsgroene pagina. Er is één merkkleur, diep blauwgroen. Er zijn geen
verlopen, foto's of versierende pictogrammen. Beweging is er alleen bij het laden.

Op **Verdienkracht** ziet de belegger van boven naar beneden:

1. **Waar ben ik?** De [kop met tabbladen](#kop-en-tabbladen), gelijk op elk tabblad van het aandeel.
2. **Welke periode, en hoe vers?** Eén rij: 5 of 10 jaar, de getoonde jaren, de ophaaldatum, de uiterste maand voor het
   volgende jaarverslag en de knop **Opnieuw ophalen**. Lopen de cijfers achter, dan volgt een melding. Een kaart over het
   ophalen verschijnt alleen als er iets te melden is: het loopt, het is net klaar of er is geen verbinding.
3. **Wat is het antwoord?** Tegels met kerncijfers. Dit valt als eerste op.
4. **Wat vindt een specialist?** Bij een reguliere onderneming volgt één regel **Kwaliteitsoordeel** met twee knoppen:
   **Bespreek de kerncijfers** zet de kaarten achter de tegels in een gesprek, **Vraag een kwaliteitsoordeel** ook de vraag en de rol.
   AIMM toont zelf geen oordeel, want dat komt van Duiding. Een bank of verzekeraar heeft deze regel niet.
5. **Hoe kwam dat zo?** Per vraag een kaart met een grafiek.
   “Klant en concurrentie” volgt op de jaarcijfers: de kostprijs per 100 omzet en de ingang naar het gesprek. Zonder kostprijs blijft de kaart staan.
6. **Klopt het?** Onderaan elke kaart **Bekijk bedragen**, en per bedrag **Herkomst**.

Een kaart met een grafiek heeft liefst een beleggersvraag als titel:
“Hoeveel blijft over van elke 100 USD omzet?” Beantwoordt de grafiek de vraag niet,
dan staat er een gewone naam, zoals “Jaarcijfers”.

Beeld gaat voor tekst. Tekst vult aan wat het beeld openlaat.

## 2. Kleur, letters en ruimte

### Kleur

| Token | Waarvoor |
|---|---|
| `--page` | Achtergrond van de pagina. Ook het vlak achter het nieuwste jaar in een grafiek. |
| `--surface` | Kaart, tegel, venster, veld en gewone knop. Ook het randje rond een lijn die over een staaf loopt. |
| `--elevated` | Tabelkop en voetnoot (`.card-note`). In Mijn aandelen de rij onder de muis en het gemarkeerde aandeel dat Enter opent. |
| `--muted` | Knop onder de muis, vlak voor ontbrekende jaren, lichte staaf voor de operationele kasstroom. |
| `--text` | Tekst en cijfers. Ook vergelijkingslijnen, zoals het gemiddelde en de groepswinst. |
| `--text-2` | Naam, periode, status, aslabel en definitie. |
| `--brand` | De belangrijkste knop, de gekozen periode en de hoofdreeks of het nieuwste jaar in een grafiek. |
| `--on-brand` | Tekst op `--brand` en op de rode knop. |
| `--logo-accent` | Lichte vulling van de band tussen twee lijnen. Verder alleen in het logo. |
| `--border` | Rand van kaart, tegel en venster. |
| `--border-subtle` | Lijnen binnen een kaart, tabelregels en rasterlijnen. |
| `--border-strong` | Rand van knop en veld, nullijn, tweede reeks en stippelrand van iets dat ontbreekt. |
| `--err`, `--err-bg` | Foutmelding, verwijderknop, uitgaande investeringen en negatieve kas. |
| `--warn`, `--warn-bg` | Beperkt vergelijkbare jaren, een splitsing die niet aansluit en leasebetalingen. In Mijn aandelen de kop van het kaartje bij een rendement dat niet zonder meer te vergelijken is, een signaal en een beslissing buiten de eigen grens. |
| `--ok`, `--ok-bg` | Alleen een ontvangst die in de kasopbouw wordt opgeteld. Geen oordeel “goed”. |
| `--info-bg` | Gekozen regel in een lijst. |
| `--link`, `--focus` | Links en de rand om het element met toetsenbordfocus. |

Een stijging is niet groen en een daling niet rood. Het teken en de woorden geven
de richting. Een kleur draagt nooit alleen de betekenis; er is altijd ook een
patroon, vorm, teken of woord.

### Letters

Inter is de letter voor alles; [layout.tsx](../../frontend/app/layout.tsx) laadt haar. IBM Plex Mono is er voor codes, zoals een ISIN of
XBRL-begrip, en voor cijfers in cellen met `.num`. Cijfers zijn overal even breed.

| Token | Waarvoor |
|---|---|
| `--fs-6` | Paginatitel en het getal in een tegel. |
| `--fs-5` | Kaarttitel. Op een smal scherm ook de paginatitel. |
| `--fs-4` | Tussenkop in een kaart en het woord “Ontbreekt” op de plek van een getal. |
| `--fs-3` | Gewone tekst en knoppen. |
| `--fs-2` | Tegelnaam, status, legenda en tabelkop. |
| `--fs-1` | Aslabels, herkomst en broncodes. |

Vet is voor getallen die het antwoord zijn, voor het nieuwste jaar en voor koppen.

### Ruimte en vorm

`--s1` tot en met `--s8` zijn de tussenruimtes. `--s1` en `--s2` horen binnen
een onderdeel, `--s3` tussen tegels, `--s5` binnen een kaart en `--s6` tussen
kaarten. `--radius-card` is voor kaart, tegel en venster, `--radius` voor knop, veld
en melding. `--shadow` hoort alleen bij de kaart.

## 3. Onderdelen

Klassen uit `globals.css` werken overal. De andere horen bij één scherm en staan in
[aandeel.module.css](../../frontend/app/aandeel.module.css),
[verdienkracht.module.css](../../frontend/app/verdienkracht.module.css) of
[aandelen.module.css](../../frontend/app/aandelen.module.css).

Wel en niet beschrijven hoe de app het onderdeel nu gebruikt.

| Onderdeel | Wel | Niet | Waar |
|---|---|---|---|
| **Kaart** `.card` | Eén vraag met haar grafiek, uitleg en bedragen. Kop in `.card-h`, inhoud in `.card-b`. | Voor één losse zin of melding. Een kaart staat niet in een kaart. Het kwaliteitsoordeel is geen kaart met uitleg, maar één regel met twee knoppen. | `globals.css`, gebruik in [rapport.tsx](../../frontend/app/verdienkracht/rapport.tsx) |
| **Tegel** | Eén kerncijfer met zijn vergelijking. | Voor een getal zonder periode of een reeks jaren. | `Tegel` in [kerncijfers.tsx](../../frontend/app/verdienkracht/kerncijfers.tsx) |
| **Tabel** `.table` | Exacte bedragen, de herkomst per aandeel en de lijst van Mijn aandelen. | Als eerste beeld wanneer een grafiek hetzelfde laat zien. | `Bedragen` in [bronverantwoording.tsx](../../frontend/app/verdienkracht/bronverantwoording.tsx), herkomst in [page.tsx](../../frontend/app/page.tsx) |
| **Knop** `button` | Een handeling. Kaal is de gewone vorm. `.btn-primary` wijst de volgende stap of de gekozen periode aan. `.btn-danger` bevestigt verwijderen. | Om naar een andere plek te gaan; dat is een link. | `globals.css` |
| **Melding** | Een uitkomst: een fout, of informatie. Vette kop met punt, dan één zin en zo nodig een knop. | Voor uitleg bij een cijfer; die staat in de kaart. | [melding.tsx](../../frontend/app/melding.tsx) |
| **Uitklapbaar bedrag** | **Bekijk bedragen** per kaart en **Herkomst** onder een bedrag: berekening, feit, publicatie en link. | Voor iets wat het oordeel verandert; dat staat open in beeld. | `Herkomst` in [herkomst.tsx](../../frontend/app/verdienkracht/herkomst.tsx) |
| **Gesprekspaneel** | De dialoog bij een aandeel: vanaf 1200 px naast de kaarten, smaller of vergroot over de hele pagina. | Voor uitleg van AIMM zelf; die staat op de kaart. | `Dialoog` in [dialoog/index.tsx](../../frontend/app/dialoog/index.tsx) |
| **Actief vlak** | Bovenaan een gesprek: de AI-rol met stippen, een klok en Stop zolang zij werkt, daarna haar antwoord op dezelfde plaats. Schrijf ik na het antwoord, dan staat de editor erboven. | Voor verzonnen fases, tellingen of een verwachte eindtijd. | `Beurt` in [dialoog/beurt.tsx](../../frontend/app/dialoog/beurt.tsx), volgorde in [dialoog/index.tsx](../../frontend/app/dialoog/index.tsx) |
| **Rij per beurt** | Boven elke beurt in een gesprek: begin van de vraag, eerste zin van het antwoord, AI-rol, aantal gebruikte cijfers, aantal niet te controleren vermeldingen en de stand. Een klik opent of sluit de beurt; de pijl wijst omlaag als zij openstaat. Bij het openen en na elke verzending zijn alle rijen dicht. | Als samenvatting door AIMM; de zin is van de specialist. | `Beurt` in [dialoog/beurt.tsx](../../frontend/app/dialoog/beurt.tsx) |
| **Teken “niet te controleren”** | Een omrand vraagteken direct achter een vermelding in een antwoord waarvan AIMM de verwijzing niet bevestigt. Een klik toont de reden en het gegeven waar de specialist naar wees; het gekozen teken is gevuld. In de rij is het alleen beeld. De lijst achter het aantal toont dezelfde vorm; een onderstreept getal is bevestigd. | Bij een getal zonder verwijzing, of als oordeel dat het getal fout is. | `Verwijzing` en `Teken` in [dialoog/antwoord.tsx](../../frontend/app/dialoog/antwoord.tsx), `Reden` in [dialoog/onderbouwing.tsx](../../frontend/app/dialoog/onderbouwing.tsx) |
| **Kaarten bij de vraag** | Boven het schrijfveld per kaart een label dat haar toont of weghaalt. Bij meer dan drie kaarten staan de labels in een uitklapdeel: open tot de eerste verzending, daarna dicht, zodat het antwoord de ruimte krijgt. | Als bewijs bij een antwoord; dat staat onder **Gebruikte cijfers**. | `Gespreksvlak` in [dialoog/index.tsx](../../frontend/app/dialoog/index.tsx) |
| **Model en denktijd** | Achter de naam van de dienst bovenaan het gesprek, voor de vraag die ik verstuur. Eronder één zin als AIMM de denktijd vervangt, het model niet meer in de lijst staat of de lijst ontbreekt. Bij het antwoord staat wat AIMM vroeg als *aangevraagd*. | Als advies welk model past, of als bevestiging door de dienst. | `Modelkeuze` en `uitvoering` in [dialoog/modelkeuze.tsx](../../frontend/app/dialoog/modelkeuze.tsx) |
| **Verslagtekst** | Letterlijke passages uit het jaarverslag, alleen in een gesprek waar de kaart “Klant en concurrentie” bij hoort, ook bij een kwaliteitsoordeel. Per passage een uitklapregel met plaats, onderwerp en kop. Wat meegaat staat naast een streep, de tekst eromheen in `--text-2`. Boven het schrijfveld staat hoeveel er meegaat of dat er niets is. Een antwoord noemt de plaats als link. | Als bron voor een getal, berekening of oordeel van AIMM. Een kaart toont haar niet. | `Verslagpassages` in [dialoog/verslagtekst.tsx](../../frontend/app/dialoog/verslagtekst.tsx) |
| **Geopende webpagina's** | Onder een antwoord: per pagina die de specialist opende eerst in woorden van wie zij is, dan de titel als link naar buiten met ↗, zonder streep, het domein en het tijdstip. Waarop zij zocht staat ingeklapt. Zonder geopende pagina staat dat er ook. | Als bevestiging door AIMM; een getal van het web krijgt geen streep. | `Bronnen` in [dialoog/raadpleging.tsx](../../frontend/app/dialoog/raadpleging.tsx) |
| **Venster** `dialog` | Toevoegen, wijzigen en verwijderen. | Voor cijfers of uitleg. | `Venster` in [page.tsx](../../frontend/app/page.tsx) |

Een melding met een kader is altijd een fout. Informatie heeft alleen een rondje met een i.

### Mijn aandelen

Eén overzicht met drie weergaven, **Per sector**, **Per groep** en **Lijst**, van dezelfde opgeslagen uitkomsten. [overzicht.ts](../../frontend/app/overzicht.ts) bepaalt welke aandelen
er staan en in welke volgorde, [aandelenlijst.tsx](../../frontend/app/aandelenlijst.tsx) toont de bovenrand en de weergaven, en
[aandelenstand.tsx](../../frontend/app/aandelenstand.tsx) de velden van één aandeel.
Zonder eigen keuze opent het in de lijst, op naam oplopend. De browser bewaart weergave en sortering pas als de belegger er een kiest.

- **Bovenrand.** Vanaf 1220 px op één regel: titel, zoekveld, de filters voor lijst, positie en sector of industrie, de drie weergaven en “+ Aandeel” met de links “Portefeuille bijwerken” en “CSV importeren” eronder. De teller staat onder de titel, met “Filters wissen” ernaast
  zodra een filter geldt. Bij nul treffers staat die knop in de melding. De gekozen weergave is gevuld en vet. Smaller loopt de bovenrand over meer regels.
- **Filters** ([kiesknop.tsx](../../frontend/app/kiesknop.tsx)). De knop toont de keuze van nu. Een actieve keuze staat vet in `--brand` op `--info-bg`, en in het menu ook met een vinkje. Onderaan het lijstfilter staat “Lijsten beheren”.
  Lijst, positie, sector of industrie en zoekterm gelden samen, in elke weergave dezelfde. “Filters wissen” zet de drie filters terug en behoudt de zoekterm.
- **Positiefilter.** Standaard, In portefeuille met de brokers ingesprongen eronder, Niet in portefeuille en Eerder in portefeuille. Standaard verbergt een verkocht aandeel dat op geen lijst staat en niet wordt gevolgd.
  Is van een aandeel de positie onbekend, dan staat het nooit bij Niet of Eerder. Boven de lijst staat in `--warn` welk aandeel dat is; een zeker deel telt wel bij In portefeuille en zijn broker.
  Zijn de posities niet gelezen, dan heet het filter “Posities niet geladen”, staan alle aandelen er en noemt een melding dat.
- **Positie** ([bezit.tsx](../../frontend/app/bezit.tsx)) is een eigen kolom in de lijst en een eigen regel onder in het vlak: “25 st. DEGIRO + ING”, “Verkocht” met de dag, of “Positie onbekend” in `--warn`.
  Bij een gekozen broker staat er diens deel: “14 van 25 st.”. Zonder boekingen blijft de plek leeg, tenzij een open bronregel ook dit aandeel kan zijn: dan staat er “Positie onbekend”. Een klik opent de transacties.
- **Transacties** ([bezitvenster.tsx](../../frontend/app/bezitvenster.tsx)) is een venster van 720 px met bovenaan de gezamenlijke positie, een balk per broker, de stand per rekening en de bezitsperioden, en daaronder de boekingen
  met hun mutatie en de stand erna. Een broker met meer rekeningen krijgt ook een regel “samen”. Wat onbekend is, heet “Onbekend” met de reden in `--warn`; een zeker deel staat ernaast.
  Op de telefoon staat elke boeking onder elkaar in plaats van in kolommen.
- **Boeken** ([boekingformulier.tsx](../../frontend/app/boekingformulier.tsx)) toont vóór het opslaan de gevolgen: samen, per rekening en de bezitsperiode, met dezelfde onzekerheid als in de historie. Opslaan kan pas als die berekend zijn; een tekort of andere weigering staat er met de reden.
  Komt er geen antwoord, dan leest het venster de boekingen opnieuw en zegt het of er iets is gewijzigd. De invoer blijft staan als er niets is bewaard.
- **Herkomst van een boeking.** Uit een export staat onder de boeking “DEGIRO · CSV” of “ING · CSV”, de rekening, het soort overzicht, het bestand en de regel. Een gekoppelde eigen boeking houdt daarboven “Handmatig”.
  Wijkt een boeking door een eigen wijziging af van de bron, dan staat in `--warn` wat de bron noemt. Een negatief geldbedrag heet “tegenboeking”.
  Koos de belegger het aandeel zelf, dan opent “Ander aandeel kiezen” de import met de verwerkte regels van dat aandeel.
- **ISIN-wissel in Transacties.** Na een verwerkte administratieve wissel staat boven de boekingen van beide aandelen een blok met een rand links in `--border-strong`: de dag, het oude en het nieuwe ISIN, de rekening, de twee bronregels en “Beursbericht van Eurex openen”.
  Bij de opvolger staat “Je bezit liep door.” met bij “Eerdere analyse” een link naar het oude aandeel, zijn beslissing en zijn lijsten. Bij het oude aandeel staat de link naar de opvolger. De boekingen zelf staan bij de opvolger, zonder extra verkoop of aankoop.
- **Portefeuille bijwerken** ([bijwerken.tsx](../../frontend/app/bijwerken.tsx)) verwerkt de exports van DEGIRO en ING samen, op een eigen pagina met twee stappen: Bestanden, en Controleren en bevestigen.
  Bestanden: per broker een kaart met de drie verwachte CSV’s, waarvoor zij dienen en een merk: “– Nog niet gekozen”, “✓ Ontvangen”, “! Ontbreekt”, “! Dubbel” of “– Optioneel”. Onder het merk staan de bestandsnaam, de boekingsdatums of “Dit bestand bevat geen boekingen”, en een kruis. Een onbekend bestand staat bovenaan in `--err` en houdt de volgende stap tegen.
  Daaronder staan de rekening, de exportperiode en de standdag, met op `--info-bg` dat de voorgestelde periode een aanname is. Eén vinkje per broker noemt de rekening, alle bestandsnamen, de periode en de standdag. Het vervalt zodra een daarvan wijzigt. Wat eerst te herstellen is, staat in `--warn` op de kaart.
  Controleren en bevestigen: per broker de eindcontrole, of in `--warn` “De eindstand is niet getoetst.”, en de aandelen met een wijziging, open vraag, nieuwe waarschuwing of een boeking die nu van de bron afwijkt. Nieuwe boekingen staan per soort samen (“Nieuw · 1 × koop”, 2 stuks) en een gewijzigde stand als “3 → 5 st.”. Verhuist of koppelt een bestaande boeking, dan staat dat in `--info-bg`, ook als de stand gelijk blijft. Eerdere waarschuwingen bij zo’n aandeel staan ingeklapt met hun aantal. De rest is ingeklapt, met het aantal waarbij een eerdere waarschuwing staat.
  Keuzes, details en “Transacties tonen” zijn die van CSV importeren. Onderaan staan de vinkjes van alle brokers bij elkaar en één knop “Alles bevestigen”. Zonder wijzigingen heet die “Mijn aandelen”.
- **CSV importeren** ([csvimport.tsx](../../frontend/app/csvimport.tsx)) is een eigen pagina met drie stappen: Bestanden, Controleren en Bevestigen. De balk onderaan noemt het aantal aandelen en of er nog iets openstaat, met links terug en rechts de volgende stap.
  Bestanden: per bestand het overzicht, de periode en een vinkje voor de rekening. Dat vervalt bij een andere rekening. Controleren en Bevestigen tonen dezelfde lijst: per aandeel één keer de naam, de notering en rechts de eindstand op deze rekening en peildatum, of “Stand onbekend” in `--warn` met wat ontbreekt.
  Bij elk portefeuilleoverzicht kiest de belegger bij Bestanden “Beginstand” of “Eindstand controleren”; er is niets vooraf gekozen. De dag staat erbij en bij DEGIRO vult de belegger haar in. Ontbreekt de keuze of de dag, ligt de dag in de toekomst, is er meer dan één beginstand, zijn er twee controles voor één dag, valt een controle niet na de beginstand of de beginstand na de peildatum, dan staat dat er en gaat de import nog niet verder.
  **Eindcontrole.** Elke controledag krijgt boven de aandelen een eigen kaart “Eindstand 31 dec 2025” met één zin: in `--ok` als alles aansluit, anders in `--warn` met het aantal verschillen en wat nog niet te controleren is. Alleen die posities staan open, met naam, ISIN, het aantal bij de broker, het aantal in AIMM en het verschil (AIMM min broker). Rechts staat “Ander aantal”, “Alleen bij DEGIRO”, “Alleen in AIMM” of “Nog niet te controleren”.
  Wat ontbreekt heet “Niet in overzicht”, “Niet geboekt” of “Onbekend”, nooit nul. Aansluitende posities zijn uit te klappen en vragen geen akkoord. In de lijst eronder zijn aandelen zonder verschil, vraag, aanname, waarschuwing of nieuwe ISIN-wissel dan ingeklapt. Zonder nieuwe gegevens eindigt de controle met “Mijn aandelen” en wordt niets opgeslagen.
  Hetzelfde portefeuilleoverzicht mag voor meer dagen dienen. Staat een export met boekingen er twee keer, dan noemt het tweede bestand het eerste en tellen de regels eenmaal.
  Bij een beginstand staat in de lijst per aandeel “Beginpositie: 5 st. op 31 dec 2024.” of dat de stand aansluit op de boekingen. Een andere stand staat er in `--warn` met beide aantallen; de boekingen blijven staan. Bevestigen vraagt een vinkje voor wat niet uit het overzicht wordt overgenomen.
  Ook een aandeel dat al is verwerkt of op nul uitkomt, staat erin. Een nieuw aandeel krijgt een voorstel om te volgen met “Notering gebruiken”. Een vaste zin zegt dat dit de notering is om het aandeel te volgen en niet waar de order is uitgevoerd; “Andere notering kiezen” toont ze alle. De aanname dat er vooraf geen stukken waren, staat bij het aantal, met “Beginpositie opgeven”.
  **ISIN-wissel.** Een bewezen wissel staat bij de opvolger in `--ok`: “Administratieve ISIN-wissel op 9 mei 2025”, oud → nieuw, “Je bezit loopt door”, met “Beursbericht van Eurex openen” en “Bronregels bekijken”. Een aandeel met een nieuwe wissel is nooit ingeklapt. Heeft de opvolger nog geen notering, dan staat het blok in `--warn` en vraagt het eerst die keuze.
  De twee bronregels heten “ISIN-wissel”. Hun detail noemt apart het ISIN in de export (“Niet genoemd” als het ontbreekt), het gekoppelde ISIN op die dag als dat afwijkt, en het ISIN na de wissel. Alle bedragen bij een mutatie in stukken staan er met hun naam in de export bij. Een geldbeweging die het aandeel van een al verwerkte wissel noemt, staat op “Te controleren” en noemt die wissel; andere algemene geldbewegingen blijven “Buiten de selectie”. Een controledag van vóór de wissel noemt het oude ISIN met “nu” en het nieuwe erachter. Is de wissel niet bewezen, dan blijven beide regels “Te controleren” en noemt de reden welk bewijs ontbreekt.
  Wat nog te controleren is, staat als korte vraag één keer per soort bij het aandeel, met “Details openen”. Ook een waarschuwing bij een overgenomen regel staat er, zoals ontbrekende kosten: per soort één keer met het aantal regels. Datum, aantal en bedrag van een bronregel, en de vergelijking tussen regels, staan alleen in de details. De balk onderaan herhaalt het oordeel van Analyse: iets open, alleen een waarschuwing of geen open vragen. Open punten zonder aandeel en de dekking van de exports staan eronder. Bevestigen heeft rechts de vinkjes.
- **Transacties tonen** opent op verzoek de bronregels: links de regels met een filter per uitkomst, rechts de gekozen regel met de reden, de vergelijking, de keuzes en wat de import per boeking doet. “Terug naar aandelen” behoudt de keuzes.
  Wie vanuit Transacties een ander aandeel kiest, komt hier meteen. De kosten bij een transactie krijgen een eigen vraag als de belegger rond die dag zelf kosten boekte, ook als hij de transactie apart opneemt.
  Bij ING vult de belegger per bestand de periode van de export in; zonder die grenzen, en bij DEGIRO altijd, staat er in elke stap “Dekking onbekend”, en een gat ertussen staat in `--warn`.
  Perioden van eerdere imports tellen mee. Een export zonder regels is ook te bevestigen: zij dekt haar periode.
  Tot 940 px opent de gekozen regel als venster.
- **Welk aandeel is dit?** staat bij een bronregel zonder ISIN. In de lijst heet zo'n regel naar de naam in de export, met “Aandeel kiezen”. Elke kandidaat is een kaart met naam, ticker, beurs, valuta en ISIN; een gevolgd aandeel staat er met de eigen notering. Een eerdere keuze staat vooraan en is aangevinkt, maar telt pas na “Keuze toepassen”.
  De keuze geldt voor deze regel; andere regels met dezelfde omschrijving vinkt de belegger zelf aan. Vindt het zoeken niets of mislukt het, dan staat dat er, met een zoekveld voor ISIN of naam. Een nieuw aandeel krijgt daarna de gewone noteringkeuze.
  Ook wat de belegger met een eigen zoekterm vindt, telt als kandidaat zolang de regel openstaat. Een ander aandeel stelt de vraag over eigen invoer opnieuw.
  Kiest de belegger bij een koop of verkoop een ander aandeel dan bij de afrekening, dan blijven beide open en noemt elke regel de andere.
- **Uitkomst van een bronregel** is een merk met teken en tekst: “! Te controleren” in `--warn`, “+ Nieuw” in `--ok`, “✓ Al verwerkt” en “– Buiten de selectie” in `--text-2`.
- **Open bronregels** staan per rekening als melding boven de lijst, met “Controle hervatten”. De melding noemt de rekening onvolledig als een regel nog aan geen aandeel is toe te wijzen,
  met per omschrijving de aandelen die het kunnen zijn en of de zoekactie is voltooid.
  In Transacties staat dan “Onbekend”, met de laatst bevestigde stand bij de rekening. Is een gekoppelde splitsing of overboeking verwijderd of spreekt zij haar bronregels tegen, dan ontbreekt die stand en staat de reden er.
- **Ontbrekende periode.** Zit er een gat tussen de bevestigde exports van een rekening, dan staat dat boven de lijst, per overzicht met de dagen en met “Export toevoegen”.
- **Lijsten beheren** ([lijstvenster.tsx](../../frontend/app/lijstvenster.tsx)) maakt, hernoemt en verwijdert lijsten. Achter ⋮ → “Lijsten” staan de vinkjes per aandeel. Weigert de server een wijziging, dan blijft het venster open met de reden en de invoer.
  Komt er geen antwoord, dan staat er “Nog niet bevestigd.” en worden de lijsten opnieuw gelezen; bij een naam staan zij in de melding. Zijn de lijsten niet gelezen of gelden zij niet voor precies de getoonde aandelen, dan heet het filter “Lijsten niet geladen”, staan alle aandelen er en noemt een melding dat; zij heten nooit “Zonder lijst”.
- **Zoeken** filtert bij elke toets op naam en ticker. De toetshint staat in het veld: “/” als het leeg is en er niets gemarkeerd is, “Enter” zodra er een markering is en niets zonder treffer. Op een aanraakscherm
  en in de telefoonweergave ontbreekt de hint. De markering is een vlak in `--elevated` met links een streep van 3 px in `--brand`, die geen ruimte vraagt. Zij staat op de bovenste treffer; ↓ en ↑ verplaatsen haar
  in de volgorde van het scherm, ook zonder zoekterm, en de pagina schuift mee. Enter opent het gemarkeerde aandeel en Esc wist zoekterm en markering. Een andere term, keuze, weergave of sortering wist de keuze met de pijltjes. Staat een aandeel in Per groep twee keer, dan is één vlak gemarkeerd. Voor een schermlezer zegt
  het veld welk aandeel Enter opent.
- **Geen treffer** is een kaart met de actieve keuzes en knoppen om de filters of de term te wissen. Komt de term nergens in Mijn aandelen voor, dan is er ook een knop om hem te zoeken en toe te voegen.
- **Lijst.** Eén regel van 44 px per aandeel, en 58 px met een signaal onder de naam. Naam en industrie breken in hun cel. Een lichte pijl ↕ in de kop betekent sorteerbaar, een donkere pijl
  is de richting van nu. De koers staat niet in de lijst en niet in het vlak, maar achter ⋮. Bij sorteren op rendement staat elke andere maat onder haar eigen tussenkop, in de indeling van Analyse, daarna wat nog niet is gelezen en als laatste “Zonder rendement”.
- **Koers / winst** staat in de lijst naast het rendement, in hetzelfde gewicht, met één decimaal en het boekjaar van de winst ernaast. Het is het getal van Prijs op de laatste jaarwinst.
  Zonder getal staat er één tekst in `--text-2`: “bezig met bijwerken” zolang de uitkomst nog wordt aangevuld, daarna “nog geen koers”, “niet zinvol” of “staat niet vast”, met de reden
  achter ⋮. Sorteren begint laag; wat geen getal heeft, staat altijd onderaan. Kleur of rangorde zegt niets over goedkoop of duur. Het vlak toont hetzelfde getal en dezelfde status.
- **Staafjes** staan alleen in de lijst op een breed scherm, rechts van het boekjaar van koers / winst: de jaren en bedragen van de tegel
  [winst per jaar](#de-tegel-winst-per-jaar-per-aandeel-van-het-laatste-boekjaar), oud naar nieuw, het laatste in `--text` en de eerdere in `--border-strong`. Elk aandeel heeft zijn eigen
  schaal vanaf nul; een nullijn staat er alleen bij verlies. Een bedrag dat niet nul is, blijft minstens 1 px hoog; een jaar dat niet meetelt laat zijn plek open. Zonder reeks of zonder getal
  van koers / winst zijn er geen staafjes. Aanwijzen geeft de naam van de tegel met de bedragen; een klik opent Verdienkracht, zoals de rest van de rij. Er is geen drempel, kleur of waarschuwing.
- **Beslissing in de lijst** is de keuze met haar stand in een paar woorden; zonder nieuw jaarverslag alleen de keuze.
- **Telefoonweergave** geldt onder 1120 px, waar de kolommen niet passen. De lijst bestaat dan uit de vlakken van Per sector, met de industrie erbij en met een keuzelijst voor de
  sortering in de bovenrand. Op de telefoon staan de drie filters naast elkaar onder het zoekveld, met de weergaven eronder.

In **Per sector** is elke sector een blok met haar naam in `--fs-2` erboven, op alfabet en met “Sector nog onbekend” onderaan. Daarbinnen staan de aandelen op naam. De blokken staan
in drie kolommen, smaller in twee of één, en breken niet. De namen blijven zoals de bron ze geeft.

**Per groep** gebruikt dezelfde blokken en vlakken per persoonlijke lijst, in de volgorde van aanmaken, met het aantal treffers naast de naam en “Zonder lijst” onderaan. Een aandeel op twee lijsten
staat er twee keer; de teller en de koersregel tellen het één keer. Lege blokken vervallen. Vóór de lijsten staat een automatisch blok **In portefeuille**, met de keuze Eerder in portefeuille een blok met die naam.
AIMM vult het uit de boekingen; het staat niet bij Lijsten beheren.

- **Vlak.** Eén link naar Verdienkracht. Regel één: naam en rendement. Regel twee: ticker en koers / winst met het boekjaar, “GOOGL · 27,1 × winst 2025”, met rechts de boekjaren van het rendement; passen die er niet naast, dan staan zij op een eigen regel. Alleen de beslissing heeft een eigen link.
- **Koers / winst in het vlak** heeft een vet getal in `--text`; de rest van de regel staat in `--text-2`. Zonder getal staat er de status uit de lijst, waarbij “bijwerken…” de korte vorm is van
  “bezig met bijwerken”. Getal en status krijgen dezelfde vaste breedte. Zo bepaalt alleen de breedte van het vlak of de boekjaren ernaast passen, en verandert de hoogte niet tijdens het bijwerken.
  Een getal vanaf 100 staat iets dichter op elkaar.
- **Laden in het vlak** heeft al de hoogte van straks: “Laden…” staat op de plaats van het rendement en “Koers laden…” op die van koers / winst, met dezelfde regelhoogte en ruimte.
  Alleen wat pas na het lezen bekend is, vraagt een extra regel: boekjaren die niet ernaast passen, een signaal, een beslissing of een foutmelding.
- **Rendement** is het gemiddelde van de bekende jaren in de laatste vijf boekjaren volgens het eigen model, zonder kleur, score of rangorde. Boven elk blok staat
  “Gem. rendement”. Eronder staan de boekjaren waarop het rust: “2021–2025”, “2021–2022 en 2024” of “alleen 2025”. Het getal is vet in `--text`, of [licht](#licht-rendement) als er een opmerking bij hoort. Zonder bekend jaar staat er een streep, met eronder kort waarom:
  “2025 · staat niet vast” of “geen jaarcijfers”.
- **Stand per veld.** “Laden…”, “Niet geladen”, “Niet te lezen” en “nog geen koers” zijn verschillende dingen. Elk veld staat op zichzelf.
- **Koersen bijwerken** begint vanzelf bij het openen en na een andere beursnotering ([koersen.ts](../../frontend/app/koersen.ts)). De opgeslagen koers staat er meteen en
  verandert ter plaatse, zonder dat een rij of vlak verspringt. De **koersregel** staat direct onder de lijst: de dagen van de slotkoersen en het oudste ophaalmoment van de getoonde aandelen,
  of tijdens het bijwerken de telling “Koersen bijwerken: 5 van 12.” Lukt een koers niet, dan blijft de oude staan met een signaal onder de naam, eindigt de koersregel met
  “1 koers niet bijgewerkt.” in `--warn` en staat de reden achter ⋮.
- **Onder de lijst** staan de koersregel en twee ingeklapte regels: “Uitleg van de kolommen”, met de maten, koers / winst, de staafjes en een licht rendement, en de indeling met de herkomst.
- **Extra regel in het vlak** alleen als iets aandacht vraagt: ophalen, een koers die niet is bijgewerkt, achterstand, een nieuwste boekjaar dat niet vaststaat, een onzekere indeling of een beslissing. Signalen staan in `--warn`, een lopende opvraag in `--text-2`.
- **Beslissing** staat er alleen als zij er is. Een grens die is overschreden heeft een rand in `--warn`, een vlak in `--warn-bg` en vette tekst.
- **Rendement met deelnemingen achter ⋮.** Staat het vast, dan staan onder de voorbehouden het tweede gemiddelde, waarom het geen zuivere ROCE vóór belasting is, en een tabel met per meegeteld
  boekjaar het rendement zonder en met deelnemingen en het gemiddelde van beide. Dat blijft zo als een waarschuwing voorgaat in de lijst.
- **Details en beheer** staan bij elk aandeel achter de knop ⋮ ([aandeelmenu.tsx](../../frontend/app/aandeelmenu.tsx)), rechts in het vlak en altijd zichtbaar: ISIN, beurs, valuta, industrie,
  de slotkoers met haar dag, koers / winst op de laatste en de gemiddelde winst, de winst per jaar in de staven van de tegel op Prijs zonder streeplijn, met de zin over het verschil met het gemiddelde,
  het gemiddelde naast het laatste boekjaar, redenen voluit met hun jaren, transacties, lijsten, notering wijzigen en verwijderen. Een aandeel met boekingen is niet te verwijderen; is het verkocht, dan staat daar “Stoppen met volgen”. Een verwijzing erheen luidt “zie details”. Het vlak opent boven de knop als het eronder niet past.
- **Herkomst per aandeel** staat onderaan ingeklapt: sector, industrie, ophaaldatum en koersdatum. Op de telefoon staan die onder elkaar.

#### Licht rendement

Hoort er een opmerking bij het gemiddelde, dan staat het percentage in `--text-2` en niet vet. Zo blijft de lijst rustig, elke rij even hoog en de status ook zonder kleur zichtbaar.
Waar het apparaat kan aanwijzen, staat er een stippellijn onder. Zonder reden is het getal vet in `--text`. Analyse levert de regel, de voorrang, het gewicht en de uitleg:

| Voorrang | Regel | Kop |
|---|---|---|
| 1 | De korte naam van een andere maat, zoals “Rendement op eigen vermogen” | `--warn` |
| 2 | “Met voorbehoud”: elk ander voorbehoud dan afleiding of deelnemingen | `--warn` |
| 3 | “Met deelnemingen 12,4%” | `--text` |
| 4 | “Deels zonder deelnemingen” of “Zonder deelnemingen” | `--text` |
| 5 | “Afgeleid volgens AIMM” of “Deels afgeleid volgens AIMM” | `--text` |

- **Kaartje.** Aanwijzen toont bij het getal een kaartje van 320 px: de regel als kop, de uitleg in `--text-2` en “Meer achter ⋮.” De uitleg is elke reden die de regel bepaalt, elk op een eigen
  regel en met de jaren ervoor als zij niet voor alle jaren geldt. Het staat onder het getal, of erboven als het daar niet past, altijd binnen het venster. Is het venster te laag,
  dan wordt het breder en de tekst 12 px; wat dan nog niet past, schuift met het muiswiel. Het verdwijnt bij verlaten en met Esc.
- **Zonder muis.** Op een aanraakscherm en bij de pijltjestoetsen is er geen kaartje, en het getal is geen extra stop voor Tab. Achter ⋮ staat dezelfde uitleg: de voorbehouden, en bij een andere maat
  of een afleiding een aanvulling van Analyse. Een schermlezer leest de kop na het percentage.
- **Klikken** op het getal opent Verdienkracht, zoals de rest van de rij of het vlak.

Welke maat de andere is, volgt uit de hele lijst: de meest voorkomende is de gewone, bij gelijke aantallen die van het eerste aandeel op naam. Regel, tussenkop en uitleg volgen dezelfde indeling;
filteren en sorteren veranderen die niet.

### Kop en tabbladen

Elke pagina van een aandeel begint met dezelfde kop: kruimelpad, naam van het aandeel als
paginatitel en één regel met de notering in `--text-2`. Rechts daarnaast staan **Dialoog**, **Cijferpakket bekijken** en
**Vergelijk met…**; bij te weinig breedte staan ze eronder. Daaronder staan de tabbladen.
Zie [aandeel.tsx](../../frontend/app/aandeel.tsx) en [aandeel.module.css](../../frontend/app/aandeel.module.css).

- Een tabblad is één vraag van de belegger. Het is een link met een eigen adres, geen knop.
- De rij heeft onderaan een lijn in `--border`, met `--s2` tussen de tabbladen.
- Een tabblad is minstens 44 px hoog, met `--s3` links en rechts, en is niet onderstreept.
- Het actieve tabblad is halfvet in `--text`, met een lijn van 3 px in `--text` eronder en
  `aria-current="page"`. De andere staan in `--text-2`.
- Op een telefoon blijft het één rij. Past die niet, dan schuift alleen de rij opzij.
- Een pagina heeft hooguit één periodekeuze. Die staat in haar kaart of, op Verdienkracht, onder de tabbladen in één rij met de herkomst en **Opnieuw ophalen**.

### Prijs

[Prijs](../../frontend/app/prijs.tsx) begint met de kaart
[“Volgde de koers de winst?”](#de-kaart-volgde-de-koers-de-winst): koers, jaarwinst per aandeel en koers / winst onder elkaar op één tijdas.
De keuze geldt alleen voor deze kaart. Daaronder staan vijf tegels in twee rijen: koers / winst (de
[brede tegel](#de-brede-tegel-koers--winst)) en verwaterde winst per aandeel, dan beurswaarde, kasrendement en
[uitkeringsrendement](#uitkeringsrendement-en-de-kaart-draagt-de-kas-de-uitkering). Dan volgen de kaarten “Draagt de kas de uitkering?”,
[“Welke groei vraagt de koers?”](#de-kaart-welke-groei-vraagt-de-koers), [“Bleef er winst over voor die groei?”](#de-kaart-bleef-er-winst-over-voor-die-groei),
[“Is de koers verdedigbaar?”](#de-kaart-is-de-koers-verdedigbaar), [“Welk rendement geeft deze koers mij?”](#de-kaart-welk-rendement-geeft-deze-koers-mij) en “Is deze prijs hoog voor dit bedrijf?”
([prijshistorie.tsx](../../frontend/app/prijshistorie.tsx)) met per boekjaar koers / winst op twee winsten: open op die van het jaar ervoor, dicht op die van
het jaar zelf, met een pijl ertussen. Rechts staat de laatste koers / winst op de jaarwinst als open punt en op de laatste twaalf maanden als gestreept punt met `≈`,
met een gestreepte pijl ertussen. Eronder staan de datum van haar slotkoers, beide winsten met hun leeftijd en het einde van de twaalf maanden.
Eronder staat één zin met laagste, middelste en hoogste van beide reeksen, zonder een reeks te kiezen, en per ontbrekend punt de reden.
Onderaan staat **Bekijk bedragen** van de tegels, één tabel in de volgorde van de berekening met **Herkomst** per bedrag. AIMM geeft geen oordeel; alleen de belegger legt er zelf een vast.
Alleen als opnieuw ophalen een ontbrekende twaalfmaandswinst kan aanvullen, heeft de tegel koers / winst een link naar Verdienkracht. Een uitkomst zonder betekenis, zoals koers / winst bij verlies, heet “Niet zinvol” in dezelfde vorm als “Ontbreekt”. In een grafiek, tabel en tekst staat “niet zinvol” op de plaats van het getal, met in de reden het bedrag waardoor gedeeld zou zijn; “open” is alleen voor wat onbekend is.
Na **Opnieuw ophalen** staat bij het resultaat op Verdienkracht of de bron een nieuw of gewijzigd jaarverslag heeft, of waarom dat niet vaststaat.
Dat is een andere vraag dan of uitkomsten wijzigden; beide zinnen staan onder elkaar.
De waarschuwing dat jaarcijfers achterlopen is op beide tabbladen dezelfde ([verslagmelding.tsx](../../frontend/app/verslagmelding.tsx)).

Bij een bank of verzekeraar staan onder dezelfde koerskaart drie gewone tegels naast elkaar: koers / boekwaarde, rendement op boekwaarde en
koers / winst ([boekwaarde.tsx](../../frontend/app/boekwaarde.tsx)). Een grens staat klein vóór het getal: “minstens 1,5”. Een bedrag uit een
toelichting heet in Bekijk bedragen “tabelbedrag”; Herkomst noemt dan regel, kolom, verklaring en aansluiting. De statusregel noemt
het bedrag met de grens en de reden één keer. Alleen als de levering de XBRL-bijlagen van het laatste 10-K mist, hebben de eerste twee een
link naar Verdienkracht. De kaarten “Draagt de kas de uitkering?”, “Welke groei vraagt de koers?”, “Bleef er winst over voor die groei?”, “Is de koers verdedigbaar?”, “Welk rendement geeft deze koers mij?” en “Is deze prijs hoog voor dit bedrijf?” ontbreken.

#### De kaart Volgde de koers de winst

De kaart staat in [koersgrafiek.tsx](../../frontend/app/koersgrafiek.tsx), de drie delen in [koerswinst.tsx](../../frontend/app/koerswinst.tsx).

- **Kop.** De laatste slotkoers. Daaronder de periodekeuze met ernaast de leeszin, of de reden waarom die open is.
- **Drie delen op één tijdas.** Links de getallen, rechts de grafiek. Het percentage van de koers staat in `--fs-6`, de andere twee in `--fs-5`.
  Een dichte driehoek omhoog of een open driehoek omlaag geeft de richting, naast het teken. Er is geen kleur voor goed of slecht.
- **Strook met jaarwinsten.** Eén vak per jaarwinst, afwisselend `--muted` en `--elevated`, vanaf de dag dat haar verslag bekend was. De tekst kort in van
  “winst 2025 · 5,78 USD · 11 maanden oud” naar jaar en bedrag, dan naar twee regels, dan rechtop in een hogere strook. Een vak smaller dan 14 px heeft geen
  tekst; **Bekijk bedragen** noemt het. Een winst onder 0,005 krijgt meer decimalen, zodat zij niet als nul leest. Een gestippelde rand is een winst die niet telt, met de reden onder de grafieken. Toont de tegel koers / winst
  ook twaalf maanden, dan heeft het laatste jaar een `*` en verwijst de regel eronder naar de tegel.
- **Stippellijn.** Loopt door de drie delen op de dag dat een nieuwe jaarwinst begon te tellen. Bovenaan staat in de kleine astekst de dag, “12 mrt 2026”,
  rechts van de lijn en alleen als daar geen plek is links. Het boekjaar staat in het winstvak eronder. Past de dag niet bij elke lijn, dan staat er niets
  en noemt **Bekijk bedragen** de dagen.
- **Grijze strook.** `--muted`, van de laagste tot de hoogste koers / winst aan de laatste vijf jaareinden. Links staan een vlakje met het aantal en de grenzen,
  en of koers / winst nu hoger of lager is of ertussen ligt. De lijn stopt op dagen zonder uitkomst.
- **Eronder** staan de leeftijd van de laatste winst, wat niet meetelt, “in het register sinds” als de publicatiedag onzeker is, en altijd dat de kaart geen
  oordeel geeft over de hoogte van de prijs. De woorden “duur” en “goedkoop” staan er nergens.
- **Nieuwe ISIN.** Loopt de lijn over een ISIN-wissel door, dan noemt één alinea onder de grafieken beide jaarverslagen, de winst per aandeel, de omruil en de
  eerdere ISIN's. Dat geldt voor elke periode met die dag erin. Loopt zij niet door, dan staat daar de reden. **Bekijk bedragen** verwijst bij Herkomst naar beide publicaties.
- **Aanwijzer.** Staat naast de lijn, aan de kant met de meeste ruimte. Past de tekst daar niet, dan schuift zij tot de rand van de grafiek.
- **Telefoon.** Tot 800 px staan de getallen van een deel boven zijn eigen grafiek. Op een smalle grafiek staat het eindgetal boven het lijneinde en heeft
  ook de koers een tijdas.

#### Uitkeringsrendement en de kaart Draagt de kas de uitkering

Beide staan in [uitkering.tsx](../../frontend/app/uitkering.tsx).

- **Tegel.** Onder het getal staat een balk vanaf nul: dividend donker, inkoop licht. Twee streeplijnen op dezelfde schaal zijn het
  kasrendement van het jaar en dat met de gemiddelde kas. Past een naam niet in haar deel, dan staat zij alleen in de vergelijking eronder.
  Is het rendement open, dan blijven de bedragen en hun deel van de kas staan.
- **Kaart.** Eén staaf per boekjaar: kas min uitkering. Een overschot loopt omhoog, een tekort ligt gearceerd onder de nullijn. Het verschil
  staat bij de staaf, kas en uitkering staan onder het jaar. Is een staaf smaller dan haar tekst, dan ligt de grafiek: één regel per jaar.
- **Grens.** Staat alleen een grens vast, dan heeft de staaf een gestreepte rand en staat `≤` of `≥` voor het getal. De analyse bepaalt wat de
  grens bewijst: een bewezen overschot is donker, een bewezen tekort gearceerd. Staat geen van beide vast, dan is de staaf licht.
- **Open.** Een jaar zonder grens is een grijs vlak. Geldt dat voor elk jaar, dan staat er “Open” met per jaar wat bekend is, zonder lege grafiek.

#### De kaart Welke groei vraagt de koers

De kaart staat in [vereistegroei.tsx](../../frontend/app/vereistegroei.tsx).

- **Tabel.** Twee regels, op de kas van het laatste jaar en op de gemiddelde kas, met alle vier de rendementseisen zonder voorkeur.
  Elk voorbehoud staat onder de naam van zijn regel. Een open regel noemt de reden.
- **Tegenover de rente.** Een status staat in woorden onder het percentage waarvoor zij geldt: “Meer dan de rente”, “Overschrijding onzeker” of
  “Overschrijding van de rente niet uitgesloten”. Geldt zij voor alle vier, dan staat zij één keer onder de naam van de regel. Er is geen kleur.
- **Ernaast** staat de eigen groei met haar jaren. **Eronder** staan de grens met rente, valuta en datum, het rekenvoorbeeld,
  de aanname en de bronnen met hun datum. Niets daarvan is ingeklapt. **Bekijk bedragen** geeft de invoer en de percentages met twee decimalen.
- **Telefoon.** De naam van een regel staat boven zijn vier percentages, zodat alle kolommen zonder schuiven passen. De eigen groei staat onder de tabel.

#### De kaart Bleef er winst over voor die groei

De kaart staat in [winstover.tsx](../../frontend/app/winstover.tsx).

- **Keuzes.** Rendement en kasbedrag, als knoppen van 44 px. Het scherm wisselt tussen uitkomsten die de analyse al gaf.
- **Drie tegels.** Wat gemiddeld overbleef, wat de groei vraagt en het verschil met de telling en het scenario waarvoor het geldt.
  Is een van de bedragen kleiner dan 100 miljoen, dan krijgen alle drie een decimaal. Een schatting heeft `≈` bij bedrag, verschil en oordeel.
- **Grafiek.** Een staaf per boekjaar en een zesde op een grijs vlak voor het gemiddelde. Jaar, bedrag en oordeel staan onder de staaf.
  De streeplijn is wat de groei vraagt; haar bedrag staat boven de staven, met een streepje naar de lijn. Een tekort ligt gearceerd onder de nullijn.
- **Grens.** Een licht vak met gestreepte rand loopt van de onder- naar de bovengrens. Zonder ondergrens is de hele staaf zo'n vak, onder de nullijn gearceerd.
- **Andere valuta.** Een boekjaar in een andere valuta heeft geen staaf maar een grijs vlak. Eronder staat het bedrag met zijn eigen valuta.
- **Open.** Is de vereiste groei of het kapitaal open, dan vervallen de lijn, de oordelen en de derde tegel, en noemt de tweede de reden.
- **Eronder** staan de aanname, het kapitaal per 100 omzet en elk voorbehoud, niet ingeklapt.
- **Telefoon.** Elke tegel is een regel, een grens staat als `≥` of `≤` en het oordeel als “ja”, “nee” of “open”. Past een bedrag niet onder zijn
  staaf, dan staat de grafiek in miljarden of biljoenen en zegt de legenda dat.

#### De kaart Is de koers verdedigbaar

De kaart staat in [waardering/](../../frontend/app/waardering/index.tsx) en is met de twee kaarten eronder en het tabblad [Beslissing](#beslissing) de enige plek waar de belegger zelf invult. Zij gaat niet mee in het cijferpakket of een gesprek.

- **Antwoord eerst.** Boven de invoer staan de marge die de koers vraagt naast de eigen boekjaren, de waarde in vier paden, de financiering per pad,
  minder concurrentievoordeel en een andere schuld. Het oordeel van de belegger volgt daaronder. De invoer en de jaren per pad zijn ingeklapt;
  alleen in een nieuwe berekening staat de invoer open.
- **Feit of aanname.** Een gerapporteerd jaar is een dichte balk. Een aanname of modeluitkomst is een lichte balk met gestreepte rand. De streeplijn
  is het vergelijkingspunt: de vereiste marge of de toetskoers. In een tabel staat “aanname” in de kolomkop. Een geschat bronbedrag houdt `≈` en zijn vaststelling, met eronder wat het voor de aanname betekent. Een toekomstig jaar heet “Jaar 1”, nooit een jaartal.
- **Status in woorden.** Onder de titel staat of het een rekenproef is en of de berekening is bewaard. Een waarde die niet kan, heet “Open” met de reden bij het pad;
  wat elk pad mist, staat er één keer. De andere paden blijven staan.
  De financiering heet pas “Buffer gehaald” als elk jaareinde volledig is getoetst; anders “Nog open” met het laatste volledig getoetste jaar. Een bewezen tekort gaat voor.
  Volgt het tekort na een onvolledig jaar uit een grens, dan staat “hoogstens” bij kas en ruimte en “minstens” bij het tekort.
  De uitkomst noemt de momenten waarvan alleen die ondergrens vaststaat; zo’n moment heet niet “niet getoetst”.
- **Grondslag.** Zijn koers of jaarcijfers veranderd, dan noemt een melding per gegeven oud en nieuw. Pas de knop rekent met de nieuwe cijfers.
- **Oordeel.** Geldt alleen bij de berekening waarbij het is bevestigd. Na een wijziging staat er “Nog te bevestigen”.
- **Velden.** Elk veld heeft zijn naam erboven en eenheid of uitleg eronder. Een leeg pad toont lichtgrijs wat het overneemt van “Alle paden”.
  Een getal dat niet eenduidig te lezen is, zoals 3.8, krijgt een rand en een melding en wordt niet gebruikt.
- **Telefoon.** Naam en getal staan boven de balk. In de tabellen staat elke waarde met haar eigen naam onder elkaar; alleen de tabellen per jaar schuiven opzij.

#### De kaart Welk rendement geeft deze koers mij

De kaart staat in [prijsgrenzen.tsx](../../frontend/app/waardering/prijsgrenzen.tsx), direct onder “Is de koers verdedigbaar?”. Zij deelt daarmee één berekening en
één **Bewaar**, maar verandert de economische waarde en het prijsoordeel niet. Ook deze kaart gaat niet mee in het cijferpakket of een gesprek.

- **Antwoord eerst.** Koop- en houdgrens zijn gestreepte balken met de toetskoers als streeplijn. Ernaast staan de modelzone, het rendement per jaar en wat nog openstaat.
  Daarna volgen de bijdrage per pad, de ontvangsten per jaar en de invloed van de verkoopprijs. De invoer is ingeklapt zodra er gewichten zijn.
- **Modelzone in woorden.** KOPEN, HOUDEN of VERKOPEN staat er alleen als alles is getoetst, zonder kleur. Anders staat er “voorwaardelijk”, “geblokkeerd”, “onbekend” of
  “niet van toepassing”, met de reden per pad. Bij een blokkade staat er geen grens; het rendement heet dan technisch en niet bruikbaar.
- **Terug te rekenen.** De tabel met ontvangsten eindigt in beide grenzen. Eronder staan ze onafgerond, zodat de belegger ze zelf als toetskoers kan invullen.
- **Opnieuw onderbouwen.** Hoort een aanname bij een andere horizon of een eerdere versie van de paden, dan staat zij in een lijst met een knop om haar te bevestigen.
  Een bewerking bevestigt haar niet; alleen de knop doet dat, en alleen voor de
  gekozen wijze. Elke wijze in hetzelfde vak houdt haar eigen bedragen en onderbouwing. Een eigen verkoopprijs voor een ander jaar en een oude krediettoets tellen tot dan niet mee. Een vastgelegde schending blijft wel staan.
- **Per pad afwijken.** Eerst de keuze voor alle paden; een afwijking per pad staat ingeklapt tot zij er is.

#### De kaart Hoe groot mag mijn belang zijn als het tegenzit

De kaart staat in [positie.tsx](../../frontend/app/waardering/positie.tsx), onder “Welk rendement geeft deze koers mij?”. Zij deelt daarmee de berekening en **Bewaar**
en verandert de prijsgrenzen niet. Ook deze kaart gaat niet mee in het cijferpakket of een gesprek.

- **Antwoord eerst.** Eén beeld met het huidige belang als dichte balk, beide grenzen als gestreepte balken en de maximale positie als streeplijn.
  Bij de grens die beslist staat “bepaalt je maximum”, bij gelijkheid bij allebei. Ernaast staan de ruimte of het teveel in woorden en het verlies op de portefeuille.
- **Geen stresspad vooraf.** De belegger kiest het. De invoer staat open tot er een keuze is.
- **Kleine verschillen.** Een verschil onder 0,01 heet “minder dan 0,01”, met de richting. Ligt een getoonde limiet of ruimte door afronding boven het echte getal, dan staat dat afgekapt op zes decimalen erbij.
- **Status in woorden.** “Voorwaardelijk”, “geblokkeerd” of “open”, met de reden. Een overschreden concentratiegrens staat er ook zonder stressverlies.
  Bij een blokkade is er geen limiet en heet een berekend verlies technisch en niet bruikbaar.
- **Terug te rekenen.** De uitkeringen per jaar, de verkoop, de toetskoers en het verlies staan onder elkaar, met links naar het pad en de verkoopkeuze.
- **Herbeoordelen.** Na een ander pad, een andere horizon of een andere verkoop staat er per gewijzigde aanname wat zij was en wat zij is, ook als de uitkeringen gelijk blijven. Alleen de knop bevestigt de keuze opnieuw.

#### De brede tegel koers / winst

Uitzondering op de vaste opbouw van een tegel: er is geen groot getal, want dat gaf de oudste winst de meeste nadruk.
Zie [winstschaal.tsx](../../frontend/app/winstschaal.tsx).

- Onder de naam staat de dag van de gebruikte koers. Is dat een eerdere dag, dan noemt de statusregel de reden.
- De schaal begint bij nul, loopt door tot het verste punt en wordt niet onderbroken. Zij draagt per reeks van de eigen historie
  een rij met een band (`--muted`) en een streeplijn voor het midden: op de winst van het jaar zelf en op die van het jaar ervoor. Beide rijen
  zien er hetzelfde uit en elk punt staat in beide op dezelfde plek, op een breed scherm verbonden door een stippellijn.
- Links van elke rij staan de reeks, haar jaren, het laagste en hoogste getal en het midden; op een telefoon staan die erboven. Eén zin zegt hoe
  oud de winst in elke reeks was. AIMM kiest geen reeks.
- Een dicht punt is de jaarwinst: de waarde erboven, eronder welke winst het is en hoeveel maanden oud.
- Een open, gestreept punt met `≈` is de winst over de laatste twaalf maanden. De statusregel noemt de dag waarop de SEC is doorzocht. Zonder dit punt noemt zij één reden.
- Een licht gevuld punt is de gemiddelde winst over de vergelijkbare boekjaren van de laatste vijf, per aandeel van het laatste boekjaar, met die
  jaren eronder. `≈` staat er als een winst of het aantal aandelen op een schatting rust, of als afronding de verhouding meer dan 1% kan
  veranderen; bij zo’n afronding vervalt vanaf 100 de decimaal. “Minstens” of “hoogstens” staat er alleen als elke onzekere winst het getal
  dezelfde kant op duwt. Is het gemiddelde nul of negatief, dan zegt de statusregel “Niet zinvol” met het gemiddelde.
- Eén zin onder de schaal zegt hoeveel procent de winst van het laatste boekjaar boven of onder het gemiddelde ligt. Vanaf 100% vervalt de decimaal.
  Bij verlies in dat jaar staat er geen percentage. Onder 0,05% heet de winst “vrijwel gelijk”. Bij een grens blijft “minstens” of “hoogstens” altijd staan, en laat
  zij een kant open, dan staat dat erbij: “en kan ook eronder liggen”. Analyse beslist dit; Mijn aandelen toont dezelfde zin.
- De naam telt de punten: “Koers / winst, op drie winsten”, bij één punt “Koers / winst”. De statusregel legt elke `≈` uit met de waarde ervoor.
- Waarden boven punten die dicht bijeen liggen, wijken opzij uit. Raken de namen eronder elkaar, dan zakt een naam tot hij vrij staat.
- Bij verlies of een ontbrekend gegeven vervalt het punt en blijft de band staan. Een reeks met minder dan drie berekende
  boekjaren heeft geen rij; staat de andere er wel, dan noemt de statusregel de reden.
- De tegel is twee derde van de rij breed, onder 800 px de hele rij. Op een telefoon staan waarde en naam per punt in een regel onder de schaal.

#### De tegel winst per jaar, per aandeel van het laatste boekjaar

Uitzondering op de vaste opbouw van een tegel: staven in plaats van een groot getal. Eén staaf per boekjaar toont de winst voor gewone
aandeelhouders, gedeeld door het aantal aandelen van het laatste boekjaar, het laatste jaar donker. De tegelnaam noemt dat jaar. De streeplijn is
het gemiddelde; de regel erboven noemt het met zijn jaren. Een schatting krijgt `≈` in de staaf, een grens `≤` of `≥`. Een waarde die de streeplijn zou
raken, staat in de staaf. Telt een jaar niet mee, dan blijft het jaartal staan met “open” in plaats van een staaf. De statusregel noemt de reden met
de gemelde winst per aandeel, een afgeleid aantal aandelen en een verliesjaar. Is het aantal aandelen open, dan heet de tegel “Verwaterde winst per
aandeel” en toont zij de gemelde bedragen zonder streeplijn. Zie [gemiddeldewinst.tsx](../../frontend/app/gemiddeldewinst.tsx).

Ernaast, op een smalle tegel eronder, staan in een eigen vlak op `--page` twee staven: dezelfde periode een jaar eerder (licht) en het
lopende boekjaar tot en met het laatste bericht (donker). Een deel van een jaar staat zo niet naast een heel boekjaar. Het vlak noemt de periode,
de statusregel beide bedragen en “niet op jaarbasis”. Een verlies ligt gearceerd onder de nullijn. Zonder bericht ontbreekt het vlak.
Zie [twaalfmaanden.tsx](../../frontend/app/twaalfmaanden.tsx).

### Beslissing

Het tabblad staat in [beslissing/](../../frontend/app/beslissing/index.tsx) en gebruikt de velden en balken van de kaarten op Prijs. Een kaart per vraag:

1. **Geldt mijn reden nog?** Bovenaan de stand als grote tekst, met daaronder het laatste boekjaar en de ophaaldatum. Dan keuze, reden en
   per jaarcijfer een balk per boekjaar met de eigen grens als streeplijn. Naast elke balk staat “binnen je grens” of “buiten je grens”, dus kleur draagt niets.
   Onder het jaartal staat of het ter vergelijking, het vertrekjaar of na het besluit is. Een herziening staat bij haar jaar, met de eerdere waarde.
2. **Wat besluit ik?** Het formulier zonder voorgevulde keuze, richting of grens. De laatste vijf boekjaren verschijnen zodra een cijfer is gekozen.
   Bestaat er al een besluit, dan opent een knop het formulier.
3. **Wat besloot ik eerder?** Per vervangen besluit een uitklapregel met de stand bij vervanging.

De standteksten staan alleen in [stand.tsx](../../frontend/app/beslissing/stand.tsx). [Mijn aandelen](#mijn-aandelen) toont de keuze met dezelfde stand als link.
Dit tabblad vraagt geen bron op, ook niet als er nog geen jaarcijfers zijn; dan verwijst het naar Verdienkracht.

### Vergelijking

**Vergelijk met…** in de kop van een aandeel klapt een lijst met links uit. De gekozen vergelijking heeft een eigen adres.
Zie [vergelijking.tsx](../../frontend/app/vergelijking.tsx).

- Eén tabel met links de maatstaf en per bedrijf een kolom. De kolomkop noemt wat voor het hele bedrijf geldt: einde van het laatste
  boekjaar, grondslag, valuta, koersdatum en elke melding van de eigen pagina. De groepen zijn Kwaliteit, Groei en Prijs.
- Een cel bevat dezelfde inhoud als de tegel of kaart op de eigen pagina, zonder beeld: het getal met zijn periode, de vergelijking in woorden en
  de status met een gestreepte streep links. Er is geen kaart eronder, dus elke reden staat er voluit, één per regel.
- Het getal is `--fs-5`. De hele cel is één link naar de kaart met de herkomst, ook het gemiddelde en de bedragen in een voorbehoud.
  **Bekijk bedragen** staat daar dan open.
- Er is geen kleur, rangorde of berekend verschil tussen de bedrijven. Bij verschillende financiële modellen staat er een melding in plaats van de tabel.
- Tot 800 px staan beide cellen per maatstaf onder elkaar, elk met de naam van het bedrijf.

### Opbouw van een tegel

De regels staan in een vaste volgorde onder elkaar:

1. Naam links en periode rechts, in `--fs-2` en `--text-2`.
2. Het getal, in `--fs-6` en vet. Een percentage staat er direct achter. Bij een
   bedrag volgt de eenheid klein en niet vet: **21.768** miljoen USD.
3. Een [minigrafiek](../../frontend/app/verdienkracht/minigrafiek.tsx) over de gekozen periode, met het
   vergelijkingspunt erin. Het beeld kan ook bestaan uit twee staven vanuit één nullijn, zoals bedrijf en aandeel, of
   uit een staaf per beschikbaar jaar; die laatste volgt de keuze voor 5 of 10 jaar niet. Bij minder dan twee waarden valt zij weg. Een jaar zonder lijn naar een buurjaar krijgt een punt.
4. Eén vergelijking in woorden, in gewone tekst: “… ten opzichte van 2024”. Ontbreekt
   het getal of de vergelijking, dan staat hier de reden. Staat het oordeel over kas en winst vast, dan sluit het hier af.
   Zegt een los jaar iets anders dan het totaal, dan volgt “Per jaar:” met de jaren per oordeel.
   Bij **Operationele marge** volgt op een eigen regel “Grootste verandering:” met de twee opeenvolgende boekjaren binnen de
   periode, beide marges, de omzet en het bedrijfsresultaat. Het is gewone tekst, geen status. Zonder zo’n overgang valt zij weg.
5. Eén statusregel in `--fs-2` en `--text-2`, met een gestreepte streep links en zonder punt aan het eind.
   Daarin staat alleen wat het getal, de vergelijking of het oordeel begrenst, elk feit één keer: hoe het getal
   is vastgesteld, welke jaren ontbreken, welke betaling nog niet is afgetrokken of waarom een conclusie open is.
6. Een halfvette link in `--fs-2` naar de kaart met het verloop, met `›` erachter.

Bij een brede tegel, drie op een rij in de volle breedte, staat het verloop naast het getal, de periode onder het getal
en de link naast de naam. Dat kan pas als het verloop
naast het volledige getal past; anders geldt de volgorde hierboven, zoals naast een gesprek.

Een regel zonder inhoud valt weg, ook de link. De tegel noemt geen bron; die staat in
de kaart waar de link heen gaat. Bedrijf en beurs staan in de regel onder de paginatitel.

`.card` alleen is nog geen tegel. De tegel zet de ondermarge van `.card` op nul en
krijgt `--s3` boven en onder, `--s4` opzij en `--s1` tussen de regels. De naam is
gewone tekst, geen kop. Tegels zijn minstens 11rem breed en vullen samen de rij. Op
Verdienkracht is dat 15rem, zodat een getal met zijn eenheid past; op een telefoon staan ze onder elkaar. Ze
zijn even hoog. Staan de regels onder elkaar, dan staan de links onderaan op één lijn. Zie `.kerncijfers` in
[verdienkracht.module.css](../../frontend/app/verdienkracht.module.css).

## 4. Grafieken

| Vraag | Vorm | Voorbeeld |
|---|---|---|
| Hoeveel per jaar? | Staven vanaf nul | Marge en omzet in [rapport.tsx](../../frontend/app/verdienkracht/rapport.tsx) |
| Welk deel van 100 gaat eraan op, per jaar? | Staaf vanaf nul in een kader van 100, met de waarde erboven | Kostprijs per 100 omzet in [klant.tsx](../../frontend/app/verdienkracht/klant.tsx) |
| Hoe ontwikkelt een verhouding zich? | Lijn met een punt per jaar | Rendement, marge en omloop in [rendement.tsx](../../frontend/app/verdienkracht/rendement.tsx) |
| Hoe verloopt de afstand tussen twee bedragen? | Twee lijnen met de ruimte ertussen als band. Het verschil staat vet in de band, de bedragen lichter bij de punten. Een feit is een doorgetrokken lijn met dichte punten, een schatting een stippellijn met open punten. | Groei en herinvestering in [verschilgrafiek.tsx](../../frontend/app/verdienkracht/verschilgrafiek.tsx) |
| Groeien bedragen even hard? | Per bedrag één liggende staaf vanaf nul, alle op één schaal, met de groei van de omzet als streeplijn. Een daling ligt gearceerd links van de nullijn. Zonder percentage staat er “open” of wat er gebeurde, zoals “van verlies naar winst”. Daaronder het verloop per jaar met het beginjaar op 100 | [groei.tsx](../../frontend/app/verdienkracht/groei.tsx) |
| Hoe komt het ene bedrag uit op het andere? | Eén stroom van het gekozen jaar. Links komt binnen, rechts gaat eruit; de breedte volgt het bedrag en beide kanten zijn samen even breed. Begin- en eindbedrag hebben de merkkleur en lopen bovenaan op één lijn door. Wat erbij komt is grijs met een plus, wat eraf gaat gearceerd met een min. Naam en bedrag staan naast hun band en krijgen altijd eigen ruimte. Elk jaar vult het beeld op eigen schaal; de regel eronder zegt dat. Een knop per jaar draagt het kerngetal, zodat de jaren zonder tweede beeld te vergelijken zijn. Een vastgesteld bedrag van nul staat erbij zonder band. Bij een verlies staan de bedragen als tekst | [winstbrug.tsx](../../frontend/app/verdienkracht/winstbrug.tsx) |
| Waar komt de groei per aandeel vandaan? | Keten van drie liggende staven op een verhoudingsschaal, met de percentages als label: de tweede stap begint waar de eerste eindigt en eindigt waar de uitkomst eindigt. Daaronder per jaar mijn deel per aandeel als staaf vanaf nul, op minstens vijftien procentpunt, en de inkoop met de winst als streeplijn op 100%. De afrondingsmarge is een streep over een gestippelde staaf. Zijn de kolommen te smal, dan één regel per boekjaar | [kapitaalallocatie.tsx](../../frontend/app/verdienkracht/kapitaalallocatie.tsx) |
| Hoe verloopt een kerncijfer, in één oogopslag? | Minigrafiek vanaf nul: een lijn met het gemiddelde als streeplijn, per jaar een punt voor de kas en een streep voor de winst, twee staven vanuit één nullijn, of een staaf per jaar. Een verlies of daling ligt gearceerd onder de nullijn, een grens heeft een gestreepte rand | De tegels in [kerncijfers.tsx](../../frontend/app/verdienkracht/kerncijfers.tsx) |
| Volgde de koers de winst? | Drie delen op één tijdas: een dunne lijn per handelsdag voor de koers, een strook met één vak per jaarwinst, en een lijn per dag voor koers / winst met een grijze strook voor eerdere jaareinden. De assen hoeven niet op nul te beginnen. Aanwijzen, aanraken of de pijltjes tonen datum, koers en koers / winst; wat het beeld betekent, staat in de leeszin en bij de getallen | [koerswinst.tsx](../../frontend/app/koerswinst.tsx) |
| Was er genoeg voor wat de groei vraagt? | Per jaar en voor het gemiddelde één staaf vanaf de nullijn, met één streeplijn voor het gevraagde bedrag; tussen twee grenzen een licht vak met gestreepte rand | [winstover.tsx](../../frontend/app/winstover.tsx) |
| Droeg de kas de uitkering? | Per jaar één staaf met het verschil vanaf de nullijn; op een telefoon liggend, één regel per jaar | [uitkering.tsx](../../frontend/app/uitkering.tsx) |
| Hoe verhoudt een aanname zich tot wat er was? | Liggende balken vanaf nul op één schaal: dicht is gerapporteerd, licht met gestreepte rand is aangenomen of berekend, met één streeplijn als vergelijkingspunt | [uitkomst.tsx](../../frontend/app/waardering/uitkomst.tsx) |
| Hoeveel keer is het gedekt? | Per jaar één staaf vanaf nul, in twee rijen op dezelfde jaarkolommen, elk met een eigen schaal. Grijs is nodig en gedekt, de merkkleur blijft over, gearceerd is een bewezen tekort of verlies. Een licht vak met gestreepte rand loopt van de onder- naar de bovengrens; ligt de kas daarin, dan staat er een streep. Is de kas alleen een maximum, dan staat er “hoogstens” en is ook het deel tot de kas een licht vak. De verhouding staat erboven, de bedragen eronder. Rechts, achter een streeplijn, één berekende kolom “stel” in lichtere tint. Deze kaart volgt de keuze voor 5 of 10 jaar niet. In smalle kolommen één regel per jaar | [weerbaarheid.tsx](../../frontend/app/verdienkracht/weerbaarheid.tsx) |
| Hoe verhoudt nu zich tot eerdere jaren? | Per jaar twee verbonden punten vanaf nul, open voor wat toen bekend was en dicht voor het jaar zelf, met een pijl als daar ruimte voor is. Onder elk jaartal beide winsten per aandeel, welk punt ontbreekt en zo nodig de splitsing. Zonder punten is het jaar een grijs vlak met “open” of “verlies” | [prijshistorie.tsx](../../frontend/app/prijshistorie.tsx) |
| Hoe komt een bedrag tot stand? | Liggende waterval van het nieuwste jaar, elke naam op één regel | Van winst naar kas in [winstkwaliteit.tsx](../../frontend/app/verdienkracht/winstkwaliteit.tsx) |
| Waardoor verschillen twee bedragen? | Beide bedragen vanaf nul met het verschil ertussen als eigen staaf en groot getal. Daaronder een liggende waterval vanaf het eerste bedrag: de vijf grootste posten en de rest als één regel, met per regel het verloop per jaar op één schaal. Dan per jaar één kolom met plus omhoog en min gearceerd omlaag; een streep is wat overblijft. Zonder uitsplitsing is het verschil een gestreept vak | [kasbrug.tsx](../../frontend/app/verdienkracht/kasbrug.tsx) |
| Hoeveel droeg elke factor bij? | Per factor één liggende staaf vanaf nul in procentpunt, met teken, en de verandering als som eronder. Een min is gearceerd. Dezelfde vorm als factoren elkaar tegenwerken | Marge en omloop in [rendement.tsx](../../frontend/app/verdienkracht/rendement.tsx) |
| Welk deel gaat waarheen? | Eén liggende balk van 100 | “Waar ging de operationele kasstroom heen?” in hetzelfde bestand |

- **Nullijn.** Staven beginnen altijd op nul. Positief gaat omhoog, negatief omlaag
  vanaf dezelfde lijn. De nullijn is `--border-strong`, het raster `--border-subtle`.
  Alleen de omloop heeft een as rond 100 in plaats van nul; daar staat elke waarde bij het punt.
  Twee lijnen met een band mogen hoger dan nul beginnen; de beginwaarde staat dan bij de schaal.
- **Vergelijkingspunt.** Eén per grafiek, als lijn door de staven: het gemiddelde
  gestreept, de groepswinst doorgetrokken, 100 dun gestreept. Waarde en periode
  staan in de legenda of direct eronder.
- **Labels.** Behalve in de twee daglijnen van de koerskaart draagt elke staaf en elk punt zijn waarde. De belegger hoeft niets van
  een as af te lezen of aan te wijzen met de muis. Past de tekst niet in de staaf, dan staat ze ernaast.
  Een minigrafiek heeft geen waarden bij de punten of jaarstaven; die staan in de kaart en in het `aria-label`. Alleen bij twee staven staat de waarde erbij.
- **Labels in een lijngrafiek** raken elkaar, een punt of een lijn niet:
  - Per jaar staat de hoogste waarde boven haar punt en de laagste eronder. Gelijke waarden krijgen één label.
  - Het nieuwste jaar staat alleen in het eindlabel; op een smal scherm in de regel onder de grafiek.
  - Het eerste punt houdt afstand tot de as.
  - Een verschil staat alleen in de band waar de hele tekst past, met “minstens” erbij. Anders gaat de grafiek liggen
    en staat het daar onder zijn jaartal.
- **Zekerheid.** Een doorgetrokken lijn, dicht punt of dicht vak is gerapporteerd. Een stippellijn of open punt is
  geschat of open; de tegel of legenda zegt welke van de twee. Bij de historie van koers / winst is open de laatst bekende winst op dat moment. Een lijn draagt geen `≈` bij elk punt.
- **Nieuwste jaar.** Altijd rechts, met een vlak in `--page` en vette cijfers.
  Bij de marge en omzet is ook de staaf donker; eerdere jaren zijn licht.
- **Legenda.** Boven de grafiek, met alleen de soorten die er echt in staan.
- **Zelfde kolommen.** Grafieken die onder elkaar horen, delen hun jaarkolommen.
- **Schaal.** Een andere valuta komt niet op dezelfde schaal. Het bedrag staat dan in tekst.
- **5 en 10 jaar.** De start is 5 jaar. De knoppen staan van lang naar kort, zoals op Prijs: 10 jaar, 5 jaar. De keuze geldt voor het hele scherm, ook
  voor gemiddelden en sommen. Alleen “Kan het bedrijf een klap aan?” toont altijd alle jaren tot tien en zegt dat. Zijn er minder jaren, dan blijven ze staan met
  “Geen eerdere boekjaren beschikbaar”. In smalle kolommen staan bedragen
  verticaal of worden jaartallen ingekort.

## 5. Cijfers en taal

- **Eenheid.** Bedragen zijn in miljoenen, met de valuta erbij: “miljoen USD” bij één
  bedrag, “miljoenen USD” bij een kop of tabel. Jaarcijfers staan in de
  valuta van het jaarverslag. De beursvaluta hoort bij de notering
  en staat in **Mijn aandelen** en in de kop van het aandeel: “noteert in EUR”.
- **Periode.** Elk cijfer heeft een jaar of reeks: “2025”, “2021–2025”. Een gat blijft
  zichtbaar: “2017–2019 en 2021”.
- **Afronding.** Alleen bij het tonen. In beeld heeft een percentage één decimaal, in de
  tabel twee. Bedragen vanaf 100 miljoen hebben in beeld geen decimalen, kleinere
  hooguit één. De tabel toont het volledige bedrag. De functies staan in
  [notatie.ts](../../frontend/app/verdienkracht/notatie.ts).
  Staan afgeronde getallen samen met hun som of verschil in één beeld, lijst of zin en tellen zij zo niet op, dan zegt
  de kaart dat één keer, met het grootste verschil. Geen bedrag verandert daarvoor. Sluiten de onafgeronde getallen
  zelf niet, dan heet het een verschil in de bron. Alleen [optelsom.tsx](../../frontend/app/verdienkracht/optelsom.tsx)
  bepaalt dit en schrijft de zin.
- **Notatie.** Nederlands: 21.768 en 10,3%. Een verandering krijgt een teken: +45,8% of
  −6,1%. Een verschil tussen percentages heet “procentpunt”.
- **Per aandeel.** Koers en winst per aandeel hebben in beeld twee decimalen, met de valutacode erachter: 44,62 EUR.
  De tabel toont alle decimalen van de bron. Pence staan in beeld als pond (37,23 GBP), in de tabel ook als 3.722,5 GBX.
  Winst per aandeel blijft in de valuta van het jaarverslag. Alleen de vergelijking bij koers / winst rekent haar om.
  Een datum staat voluit: 21 december 2026. Koers / winst heeft één decimaal en geen eenheid.
- **Herkomst.** Ook onder **Herkomst** op Prijs is de notatie Nederlands: 3,00 USD over 1 januari t/m 31 december 2025. Alleen de technische
  naam van een begrip, het nummer van een publicatie en een letterlijk citaat blijven zoals de bron ze geeft.
- **Soorten kas.** “Meer kas dan winst” gaat over kas na leases en rente. Vóór investeringen, leases en rente heet het
  “Meer operationele kas dan winst”.
- **Scheiding.** Korte feiten op één regel staan los met ` · `.
- **Toon.** Korte, gewone zinnen in de tegenwoordige tijd. AIMM meldt wat het ziet en
  geeft geen advies: “0,8 procentpunt onder het gemiddelde van 11,1% over 2021–2025”.
  Een knop zegt wat hij doet: “Opnieuw ophalen”.
- **Grenzen van de uitleg.** AIMM zegt erbij wat een cijfer niet bewijst: “Dit verklaart
  de cijfers, niet de oorzaken.” Een voorbehoud begint met een vet “Let op”.

## 6. Onzekerheid

Ontbrekend is nooit nul. Wat wel vaststaat, blijft staan.

| Situatie | In een tegel of tekst | In een grafiek |
|---|---|---|
| **Ontbreekt** | “Ontbreekt” in `--fs-4`, kleiner dan een cijfer, met de reden eronder. | Geen staaf, wel het woord “Ontbreekt”. Een lijn stopt; een grijs vlak met schuine tekst noemt wat ontbreekt. In de waterval een gestippeld vak zonder hoogte. |
| **Afgeleid** | “afgeleid volgens AIMM”, één keer per tegel of kaart, en in de tabel bij het bedrag. De berekening staat onder **Herkomst**. Komt het bedrag uit tabeltekst, dan staat er “afgeleid uit tabel”; uit de toelichting op leases “afgeleid uit toelichting”. | Ziet eruit als elk ander cijfer. |
| **Geschat** | `≈` vóór het getal en vóór elke uitkomst die erop rust, ook een verhouding of verandering. Elke tegel of kaart met `≈` legt één keer uit wat het daar betekent. `≈` zegt niet waar een bedrag vandaan komt; “afgeleid uit …” blijft in woorden staan. Het woord “geschat” blijft in die uitleg, in **Bekijk bedragen**, in het `aria-label` en in de naam van de vervangingsbehoefte. | Dezelfde staaf met `≈` vóór het bedrag. In een lijn een stippellijn en een open punt. |
| **Grens** | “minstens” of “hoogstens” vóór het bedrag, met de reden. Onder **Herkomst** staat welke post niet meetelt. | “minstens” of “hoogstens” onder de naam. In een smalle kolom “≤” met uitleg in de legenda en een gestreepte rand om een lichtere staaf. |
| **Voorbehoud** | “Voorbehoud” met de jaren en de reden, open in beeld bij het bedrag en elke uitkomst die erop rust. | Dezelfde staaf, met het voorbehoud onder de grafiek. |
| **Open conclusie** | “Conclusie open:” met de reden: het getal is er, maar wat het betekent staat niet vast. | Een open punt in de tegel, “open” onder het jaartal en één regel per reden onder de grafiek. |
| **Beperkt vergelijkbaar** | De jaren en de uitleg, met een gestreepte streep links. | Gestreepte lijn tussen de twee jaren, in `--warn`. |

In tabellen en bij jaarwaarden staat `—` voor een ontbrekend bedrag. Verlies en
negatieve kas zijn gearceerd en liggen onder de nullijn, zodat ze ook zonder kleur opvallen.
Ook een band met een tekort is gearceerd. Een negatieve ondergrens niet, want die bewijst geen tekort.

## 7. Smal scherm, donker en toegankelijkheid

**Smal scherm.** Er verdwijnt geen cijfer. Tegels komen onder elkaar. Tot 800 px wordt de
tabel met jaarcijfers een lijst met de kolomnaam voor elk bedrag; de kastabel schuift
opzij en houdt haar eerste kolom vast. In smalle jaarkolommen staan bedragen en oordelen verticaal. Twee lijnen met een band gaan liggen, met een regel per jaar, zodra een bedrag een ander
zou raken. Ook de historie van koers / winst gaat liggen, met beide punten van een jaar op één regel. Assen vallen weg, want de waarden staan al bij de staven en punten.

**Donker.** Volgt het systeem; er is geen schakelaar. De tokens wisselen, de opmaak niet.
`--brand` wordt dan licht met donkere tekst erop. Gebruik je alleen tokens, dan werkt donker vanzelf.

**Toegankelijkheid.**

- Knoppen, velden en keuzeregels zijn minstens 44 px hoog.
- Focus is zichtbaar met een dikke rand in `--focus`.
- Een getekende grafiek (SVG) heeft een `aria-label` met alle jaren en waarden. Andere
  grafieken zijn een lijst met leesbare tekst.
- Een knop die vaker voorkomt, noemt verborgen waar hij over gaat: “Verwijderen van Shell PLC”.
- Een fout is een `alert`, andere uitkomsten zijn een `status`.
- Wie minder beweging wil, krijgt geen animatie.

## Open punten

Gevonden, niet opgelost. Paden zonder map staan in `frontend/app/verdienkracht/`;
`module.css` is `frontend/app/verdienkracht.module.css`.

### Gaten voor het prijsscherm

1. **Waardering niet in het gesprek.** De kaarten “Is de koers verdedigbaar?”, “Welk rendement geeft deze koers mij?” en “Hoe groot mag mijn belang zijn als het tegenzit?” staan niet in het cijferpakket en zijn niet te bespreken.
2. **Besluit niet in het gesprek.** Het tabblad [Beslissing](#beslissing) staat niet in het cijferpakket en is niet te bespreken.
3. **Geen grafiek voor twee bedrijven.** De [vergelijking](#vergelijking) toont getallen in een tabel, zonder verloop per jaar.
4. **Ongebruikte vulling.** Van de klassen `price-*` in `globals.css` gebruikt de koersgrafiek `price-area` en `price-line` niet.

### Tegenstrijdig in de code

5. **Kostensplitsing leunt op tint.** Kostprijs en overige kosten verschillen alleen in licht en donker
   grijs (`module.css:172-178`). De twee cijfers eronder hebben geen eigen naam.
6. **Twee mintekens.** Grafieken gebruiken `−` (`notatie.ts:53`), de tabellen een koppelteken (`notatie.ts:11`).
7. **Lettergroottes buiten de tokens.** `globals.css:73` staat alleen `--fs-1` tot `--fs-6` toe;
   `module.css:374`, `:410` en `:638` gebruiken losse pixels, tot 10 px.
8. **Operationele kasstroom ziet er twee keer anders uit** binnen één kaart: donker in de waterval
   (`module.css:541`), licht met een rand per jaar (`module.css:656`).
9. **Verlies heeft twee kleuren:** arcering in `--brand` bij de marge (`module.css:168`), in `--err` bij kas (`module.css:665`).
10. **Twee soorten bedragentabel.** Marge en rendement: jaren als rijen, nieuwste boven, Inter
    (`bronverantwoording.tsx:97`). Kas: jaren als kolommen, nieuwste rechts, Plex Mono (`winstkwaliteit.tsx:55`).
11. **Groei met en zonder decimaal:** nul in de tegel (`kerncijfers.tsx:133`), één in de grafiek (`rapport.tsx:176`).
12. **“Let op” met punt of dubbele punt:** `rendement.tsx:287` tegenover `rendement.tsx:105` en `index.tsx:91`.
13. **De voetnoot staat los op de pagina** (`index.tsx:87`), terwijl `.card-note` als onderrand van een
    kaart is gemaakt (`globals.css:325`).

### Zichtbaar bij Shell

14. **10 jaar op 375 px breekt de margegrafiek** in rijen van vijf (`module.css:241`). De lijn- en kasgrafiek blijven één rij.
15. **Technische codes overheersen de tabel.** Onder **Bekijk bedragen** staan begrippen en
    dossiernummers al open, ook als **Herkomst** dicht is (`bronverantwoording.tsx:36`).

### Toegankelijkheid en restanten

16. **Kleine raakvlakken.** Tegellinks zijn 24 px hoog (`module.css:361`).
    **Herkomst** heeft een minimum van 24 px (`module.css:870`).
17. **Lichte staven hebben weinig contrast** met de kaart: 1,6 op 1 in licht, 1,8 in donker (`module.css:707`). De waarde staat er wel bij.
18. **Ongebruikt in `globals.css`:** `--brand-dark` (`:9`), `--warn-line` (`:24`), `--err-line` (`:25`), `--info` (`:32`), `.btn` (`:342`) en `.btn-secondary` (`:393`).
19. **Klasse zonder stijl:** `field-label` (`frontend/app/toegang.tsx:117`).

Niet in de app bekeken, alleen in de code: banken, foutmeldingen, vensters,
kostensplitsing, negatieve kas en jaren in een andere valuta.
