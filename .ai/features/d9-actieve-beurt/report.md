# D9 — Bouwverslag

## Resultaat

Wie aan zet is, staat bovenaan. Na *Verstuur* verschijnt meteen het actieve vlak met rol, stippen, klok en een nog gesloten *Stop*, met de vraag
één keer als eerste regel van **Vraag en antwoord**. Het antwoord komt in hetzelfde vlak. De editor opent erboven, met het antwoord leesbaar eronder.

- **Rapportage.** [index.tsx](../../../frontend/app/dialoog/index.tsx) beslist volgorde, focus en voorlopige verzending.
  [beurt.tsx](../../../frontend/app/dialoog/beurt.tsx) toont elke beurt als één paar. Het laatste antwoord staat in het actieve vlak of in zijn
  geopende rij, nooit op beide plekken. Actief vlak, editor en lijst delen één schuifvak.
- **Aanvaarding.** Een verzending is aangenomen zodra haar kenmerk in het gesprek staat. Die ene regel geldt na een gewone bevestiging, een
  weggevallen antwoord en herladen. AIMM leest na een weggevallen antwoord het gesprek hooguit drie keer in zes seconden en verstuurt nooit zelf opnieuw.
- **Duiding en Opslag.** De mededelingen van Codex (`commentary`) staan in een eigen kolom `mededeling` naast de beurt, alleen de nieuwste.
  Codex krijgt de vraag om een inhoudelijke mededeling apart. Claude geeft mededelingen niet herkenbaar apart en houdt de stille weergave.
  `dialoog.md` vraagt om korte antwoorden per deelvraag, met feit, verklaring en aanname uit elkaar en met het bewijs dat bij een vergelijking ontbreekt.
- **Klok.** Zij begint bij de klik, ook na herladen in hetzelfde venster. In een ander venster telt `gemaakt_op`, omgerekend met de servertijd `nu`.
  Van een onderbroken beurt is het einde niet bekend; daar blijft de duur weg.
- **Verplaatst.** *Wat stuur ik mee?* staat bij de editor. Model, denktijd, verbruik en gespreksgeheugen staan achter de dienst.

## Bewijs

Shell PLC, SHELL.AS, 2021–2025, uit de gedeelde broncache zonder bronvraag. De echte Codex-software draaide met een nagebootste modeldienst,
in Chromium op 1400 px, 800 × 420 px en 375 px.

| Proef | Uitkomst |
|---|---|
| Bevestiging 1,2 s vertraagd, dubbelklik en daarna Ctrl+Enter | Eén verzoek en één regel, klok op 0:00, *Stop* dicht, vraag één keer in beeld |
| Weigering (422), vertraagd en direct, en opnieuw versturen | Regel weg, editor open met tekst, cursor en oorzaak; bij opnieuw versturen staat de tekst niet ook als concept in de editorregel |
| Bevestiging valt weg na aanvaarding | Eén hervatte beurt, geen melding |
| Ook lezen mislukt | *Het is nog onbekend of je vraag is aangekomen*, met *Opnieuw controleren*; daarna dezelfde beurt |
| Vijf zoekopdrachten zonder geopende pagina | Alleen op verzoek zichtbaar: *Nog geen* geopende pagina, vijf zoekopdrachten |
| Stoppen met een ander concept, daarna opnieuw proberen | Eigen paar *Nieuwe poging bij vraag 2*; het andere concept blijft staan |
| Schrijven terwijl het antwoord binnenkomt | Na afloop staat de editor boven, met tekst, selectie en focus |
| Bijwerken mislukt tijdens vraag twee | −11.637 en `ifrs-full:IncomeTaxExpenseContinuingOperations` blijven open bij vraag één, het concept blijft staan |
| Twee paren tegelijk open | Elk met eigen vraag en antwoord |
| Kasbetaling | Cijferlink −11.638 miljoen USD, *Income taxes paid, classified as operating activities*, kaart *Brug van winst naar kas* |
| 375 px met lang antwoord | De drie standen in volgorde, zonder horizontaal schuiven |

Herhalen: volg [De dialoog naspelen](../../../README.md#de-dialoog-naspelen). Een vraag met “onderzoek” geeft twee mededelingen en vijf zoekopdrachten.

## Grenzen

- De proef gebruikt vaste antwoorden. Hoe goed het echte model de twee Shell-vragen beantwoordt en hoe vaak Codex een mededeling geeft, blijkt pas in een echte beurt.
- Tussen de klik en de bevestiging, hier 1 à 2 seconden, is de editor gesloten, zoals in de klikproef.
- `check.sh` en `architectuur.sh` zijn in deze stap niet gedraaid. De webbouw met typecontrole slaagde. Er is geen regressietest toegevoegd.
- Niet beproefd: een schermlezer, Firefox en Safari, en een echte beurt met Claude.
