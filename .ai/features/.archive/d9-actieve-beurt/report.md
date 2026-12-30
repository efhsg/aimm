# D9 — Bouwverslag

## Resultaat

Wie aan zet is, staat bovenaan. Na *Verstuur* verschijnt meteen het actieve vlak met rol, stippen, klok en een nog gesloten *Stop*, met de vraag
één keer als eerste regel van **Vraag en antwoord**. Het antwoord komt in hetzelfde vlak. De editor opent erboven, met het antwoord leesbaar eronder.

- **Rapportage.** [index.tsx](../../../../frontend/app/dialoog/index.tsx) beslist volgorde, focus en voorlopige verzending.
  [beurt.tsx](../../../../frontend/app/dialoog/beurt.tsx) toont elke beurt als één paar. Het laatste antwoord staat in het actieve vlak of in zijn
  geopende rij, nooit op beide plekken. Actief vlak, editor en lijst delen één schuifvak.
- **Aanvaarding.** Een verzending is aangenomen zodra haar kenmerk in het gesprek staat. Die ene regel geldt na een gewone bevestiging, een
  weggevallen antwoord en herladen. Alleen een weigering van AIMM bewijst het tegendeel. AIMM verstuurt nooit zelf opnieuw.
- **Duiding en Opslag.** De mededelingen van Codex (`commentary`) staan in een eigen kolom `mededeling` naast de beurt, alleen de nieuwste.
  Codex krijgt de vraag om een inhoudelijke mededeling apart. Claude geeft mededelingen niet herkenbaar apart en houdt de stille weergave.
  `dialoog.md` vraagt om korte antwoorden per deelvraag, met feit, verklaring en aanname uit elkaar en met het bewijs dat bij een vergelijking ontbreekt.
- **Klok.** Zij begint bij de klik, ook na herladen in hetzelfde venster. In een ander venster telt `gemaakt_op`, omgerekend met de servertijd `nu`.
  Van een onderbroken beurt is het einde niet bekend; daar blijft de duur weg.
- **Verplaatst.** *Wat stuur ik mee?* staat bij de editor. Model, denktijd, verbruik en gespreksgeheugen staan achter de dienst.

## Herstel na de eerste review

De vier bevindingen rustten op één aanname: wat een lezing niet oplevert, bestaat niet of geldt niet meer. Zij besliste op vier plaatsen.

| Bevinding | Waar de aanname besliste | Nu |
|---|---|---|
| R1-F1 | Zonder de oorspronkelijke beurt gold mijn concept als de vraag | De verzending bewaart haar hele verzoek. Bij een nieuwe poging komt de vraag uit de oorspronkelijke beurt; tot die is gelezen, blijft de regel weg |
| R1-F2 | Drie lezingen zonder de beurt golden als niet ontvangen | De ontvangst blijft onbekend tot de beurt in het gesprek staat of AIMM weigert. AIMM leest intussen elke vijf seconden |
| R1-F3 | Een nieuwe beurt gold als onbekende cijfers | De beurt neemt de al geladen cijfers over als hun kenmerk gelijk is aan dat van de opgeslagen beurt |
| R1-F4 | Zonder gesprekslezing gold de beurt als lopend | De eindstatus telt meteen. Een aparte markering zegt dat de rest nog niet is gelezen. AIMM probeert dat elke twee seconden |

- **Opnieuw versturen** is nieuw bij een onbekende ontvangst. Anders zou een vraag die nooit aankwam het gesprek blijvend blokkeren. De knop stuurt hetzelfde
  verzoek met hetzelfde kenmerk, zodat de server er hooguit één beurt van maakt. Een 503 op die herhaling laat de ontvangst onbekend, want zij zegt niets over het eerste verzoek.
- Tot het einde is gelezen, staat er geen duur, keurt AIMM geen getal goed of af en wacht *Verstuur*: een tegenvraag kan nog onbekend zijn.
- Een late lezing van vóór het einde zet een afgelopen beurt niet terug op bezig.

## Herstel na de tweede review

Gedeelde aanname: wat dit venster nog weet, geldt ook voor de beurt. Wat bij de beurt hoort, volgt nu uit de verzending of uit Opslag.

| Bevinding | Waar de aanname besliste | Nu |
|---|---|---|
| R2-F1 | Een nieuw gesprek opende altijd met de editor, ook als de vraag al onderweg was | Met een verzending onderweg begint de editor dicht, zoals direct na *Verstuur*. Zo kan er geen invoer verloren gaan |
| R2-F2 | Hetzelfde beurt-ID gold als bewijs voor dezelfde cijfers | Opslag levert per beurt het `basiskenmerk` (SHA-256). Alleen bij gelijkheid gebruikt Rapportage de geladen cijfers; anders blijft de koppeling open en leest zij de opgeslagen cijfers |
| R2-F3 | Zonder gelezen einde bleef al het bewijs verborgen | *Onderzoek* blijft staan tot *Cijfers en bronnen* het overneemt. De bronactiviteit is bij het einde al volledig ontvangen |

Dezelfde aanname gold voor de dienst. Zolang een verzending onderweg is, zijn de dienstkeuze en *Nieuw gesprek met…* niet te bedienen.
Eerst negeerde AIMM die keuze, of verdween de verzending uit beeld.

## Bewijs

Shell PLC, SHELL.AS, 2021–2025, uit de gedeelde broncache zonder bronvraag. De echte Codex-software draaide met een nagebootste modeldienst,
in Chromium op 1400 px, 800 × 420 px en 375 px.

| Proef | Uitkomst |
|---|---|
| Bevestiging 1,2 s vertraagd, dubbelklik en daarna Ctrl+Enter | Eén verzoek en één regel, klok op 0:00, *Stop* dicht, vraag één keer in beeld |
| Weigering (422), vertraagd en direct, en opnieuw versturen | Regel weg, editor open met tekst, cursor en oorzaak; bij opnieuw versturen staat de tekst niet ook als concept in de editorregel |
| Bevestiging valt weg na aanvaarding | Eén hervatte beurt, geen melding |
| Ook lezen mislukt | *Het is nog onbekend of je vraag is aangekomen*, met *Opnieuw controleren*; daarna dezelfde beurt |
| Herladen tijdens *Opnieuw proberen*, zonder en met ander concept | Eén regel met de oorspronkelijke vraag, geen paginafout, het andere concept blijft staan; na *Opnieuw versturen* één nieuw paar |
| Verbinding valt weg, server krijgt het verzoek pas na 9 seconden | Geen melding dat de vraag niet is ontvangen; daarna vanzelf één paar uit één verzoek |
| Onbekende ontvangst, dan 503 en daarna 422 op de herhaling (nagebootst) | Na 503 nog onbekend; na 422 regel weg en tekst, cursor en oorzaak terug; daarna één beurt |
| Lezing van de cijfers mislukt na bevestiging | Boekjaren 2021–2025 en *Toon cijfers* blijven staan |
| Gesprekslezing mislukt na het einde | Klok, stippen en *Stop* weg, boekjaren en cijfers blijven, bewijs van vraag één opent; na herstel duur en vervolgvragen |
| Vijf zoekopdrachten zonder geopende pagina | Alleen op verzoek zichtbaar: *Nog geen* geopende pagina, vijf zoekopdrachten |
| Stoppen met een ander concept, daarna opnieuw proberen | Eigen paar *Nieuwe poging bij vraag 2*; het andere concept blijft staan |
| Schrijven terwijl het antwoord binnenkomt | Na afloop staat de editor boven, met tekst, selectie en focus; wie verderop leest, houdt dezelfde regel in beeld |
| Bijwerken mislukt tijdens vraag twee | −11.637 en `ifrs-full:IncomeTaxExpenseContinuingOperations` blijven open bij vraag één, het concept blijft staan |
| Twee paren tegelijk open | Elk met eigen vraag en antwoord |
| Kasbetaling | Cijferlink −11.638 miljoen USD, *Income taxes paid, classified as operating activities*, kaart *Brug van winst naar kas* |
| Herladen tijdens de eerste verzending | Editor dicht, vraag één keer in beeld, Alt + R opent niets; na weigering is de tekst terug en te bewerken, na aanvaarding één beurt |
| Zelfde beurt-ID, gelijk pakket, aanvullende lezing mislukt | Boekjaren en *Toon cijfers* blijven staan |
| Zelfde beurt-ID, ander opgeslagen pakket (andere waarschuwing, dus ander kenmerk) | De vervolgvraag gaat met het kenmerk van de opgeslagen cijfers, niet met het lokale |
| Hetzelfde, en de lezing mislukt | Geen boekjaren of *Toon cijfers*; wel *Laden mislukt* met *Opnieuw laden* |
| Claude leest vier bronnen, eindlezing mislukt | *Onderzoek* toont twee geopende pagina's met *alleen een uittreksel* en *bladzijde 1-10*, twee niet gelezen adressen en de zoekopdracht; na herstel staat dit onder *Cijfers en bronnen* |
| 375 px met lang antwoord | De drie standen in volgorde, zonder horizontaal schuiven |

Herhalen: volg [De dialoog naspelen](../../../../README.md#de-dialoog-naspelen). Een vraag met “onderzoek” geeft twee mededelingen en vijf zoekopdrachten.

De proeven van beide reviews zijn op deze versie samen herhaald, met de vertraagde, weggevallen, late en geweigerde bevestiging.

## Grenzen

- Na herladen en een weigering staat de cursor aan het begin van de tekst; zonder herladen blijft hij op zijn plaats.

- De proef gebruikt vaste antwoorden. Hoe goed het echte model de twee Shell-vragen beantwoordt en hoe vaak Codex een mededeling geeft, blijkt pas in een echte beurt.
- Tussen de klik en de bevestiging, hier 1 à 2 seconden, is de editor gesloten, zoals in de klikproef.
- `check.sh` en `architectuur.sh` zijn niet door de bouwer gedraaid. De webbouw met typecontrole slaagde. Er is geen regressietest toegevoegd.
- Niet beproefd: een schermlezer, Firefox en Safari, en een echte beurt met Claude.
