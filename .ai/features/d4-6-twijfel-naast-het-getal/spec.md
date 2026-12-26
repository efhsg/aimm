# D4.6 — Twijfel naast het getal

**Status:** accepted · vervolg op D4.5 op de [roadmap](../../../docs/roadmap.md#duiding-in-gesprek-met-een-specialist)

## Resultaat

**Welk getal kon AIMM niet controleren, en waarom?**

Kan AIMM een getal van de specialist niet bevestigen, dan staat de reden nu tussen
haakjes midden in de zin. Straks blijft de zin heel. Bij het getal staat een kort teken
dat ik ook zonder kleur herken. Een klik toont de reden en het gegeven waar de
specialist naar wees, zodat ik zelf kan vergelijken. Per antwoord zie ik hoeveel
vermeldingen het teken krijgen. Ik weet ook dat AIMM getallen zonder verwijzing
niet heeft gecontroleerd.

**Aanleiding.** De [beoordeling van de dialoog](https://claude.ai/artifact/2YuVZJdxyxGw9p9twgvZGJ)
van 26 december 2026. Bij Ahold Delhaize staat in een antwoord van de Fundamentele belegger:

> Daalt het gemiddelde aantal aandelen in 2026 verder onder ≈ 905,6 miljoen aandelen (niet te controleren: de verwijzing gaat over 2025, hier staat een ander jaar of een andere periode), dan blijft dit mechanisme de winst per aandeel ondersteunen.

De toevoeging breekt de zin. Zij zegt ook niet dat de verwijzing wees naar
Aantal aandelen 2025, ≈ 905,6 miljoen aandelen, hetzelfde aantal als in de zin.
Met dat gegeven erbij zie ik zelf dat de specialist het aantal van 2025 als drempel voor 2026 gebruikt.

## Wat ik zie

- **Een teken bij het getal.** Het getal blijft gewone tekst en krijgt direct erachter
  een kort teken met de woorden *niet te controleren* voor wie het aanwijst of
  voorleest. Het verschilt in vorm van een onderstreept, gecontroleerd getal.
- **De reden op verzoek.** Een klik op het teken opent de reden op de plek waar nu de
  onderbouwing van een gecontroleerd getal staat. Wees de specialist naar een gegeven
  uit het pakket, dan staan daar ook naam, periode, waarde en status van dat gegeven.
  Erbij staat dat AIMM de uitspraak niet bevestigt. Escape of Sluiten brengt me terug.
- **Hetzelfde voor elke mislukte verwijzing.** Ook een verwijzing naar een kaart, cijfer
  of passage die niet is meegegeven, krijgt het teken met haar reden. De vindplaats bij
  een geldige passage blijft staan zoals nu.
- **Het aantal per antwoord.** Naast *Gebruikte cijfers* telt *Niet te controleren*
  elke vermelding met het teken één keer, ook bij een kaart of passage. Het aantal
  opent een lijst met per vermelding de tekst uit het antwoord en de reden. Zonder
  teken vervalt het aantal. De rij van [D4.5](../.archive/d4-5-gesprek-overzien/spec.md)
  toont hetzelfde aantal en dezelfde tekens in de eerste zin. De reden open ik in de beurt zelf.
- **De uitleg onder het antwoord** maakt duidelijk dat een onderstreept getal klopt met
  de cijfers en dat AIMM een vermelding met het teken niet kon controleren. Getallen
  zonder streep of teken heeft AIMM niet gecontroleerd. Dat lees ik ook als er geen
  aantal staat.

## Afspraken

- De regels van de controle veranderen niet. Wat AIMM bevestigt of afwijst, blijft
  gelijk. Alleen de weergave van een afwijzing verandert.
- Een vermelding met het teken is niet te openen als gecontroleerd cijfer en telt niet
  mee bij *Gebruikte cijfers*. Hetzelfde gegeven kan elders in het antwoord wel zijn
  bevestigd.
- De kopie van [D4.4](../.archive/d4-4-antwoord-meenemen/spec.md) houdt de reden als tekst
  direct achter het getal. Buiten AIMM is er geen teken om te openen.
- Een citaat neemt het teken en de reden niet mee, zoals nu.
- Zolang een antwoord binnenkomt of de controle loopt, staat er geen teken.
- Het teken werkt naast de cijfers, vergroot, op de telefoon en met het toetsenbord,
  in de [huisstijl](../../../docs/ontwerp/design.md). Status is zonder kleur te zien.
- Geen automatische test, tenzij de bouwer een ernstig risico ziet dat de proef mist.

## Volgorde

De controle is eerst hersteld met het
[bugfixrapport](../../bugfix/.archive/juist-bedrag-afgewezen/report.md) en AIMM #209.
Sindsdien toont het Shell-gesprek geen toevoeging meer. D4.6 dient de twijfel die
overblijft, zoals de zin bij Ahold Delhaize.

## Bronproef

**Echt geval.** Koninklijke Ahold Delhaize NV (AD · Euronext Amsterdam), gesprek
*Koninklijke Ahold Delhaize NV in het algemeen* met laatste activiteit 25 december 2026
om 12:48. Eén beurt, 5 jaar, boekjaren 2021–2025, Fundamentele belegger via Codex
(gpt-6.3-astra). De vraag: “Waarom groeide de winst per aandeel harder dan de
groepswinst? Geef beide groeipercentages en het geschatte aantal aandelen in 2025 met
verwijzingen.” Er is een tweede gesprek met dezelfde vraag, van 13:28; daar is de zin
anders en bevestigd.

Het antwoord is opgeslagen met onder het vette label *Let op*:

```
Daalt het gemiddelde aantal aandelen in 2026 verder onder [≈ 905,6 miljoen aandelen](aimm:eaf6-28), dan blijft dit mechanisme de winst per aandeel ondersteunen.
```

| Wat | Waarde op 26 december 2026 |
|---|---|
| Reden op het scherm | de verwijzing gaat over 2025, hier staat een ander jaar of een andere periode |
| Gegeven waar de verwijzing naar wijst | Aantal aandelen 2025 · ≈ 905,6 miljoen aandelen · afgeleid · geschat |
| Kaart van dat gegeven | Aandelen en winst per aandeel |
| Knop onder het antwoord | Gebruikte cijfers · 10 |
| Niet te controleren | 1 vermelding |

Het gegeven Aantal aandelen 2025 is elders in hetzelfde antwoord wel bevestigd. Daarom
telt het mee in de tien gebruikte cijfers, terwijl deze ene vermelding het teken krijgt.

**Testdienst.** Een vraag met “foute links” geeft twee goede verwijzingen naast vijf
onjuiste: een verkeerd percentage, een verkeerd jaar, een verkeerde periode, een
onbekend doel en een gegeven dat niet is meegegeven. Gebruik AD.AS uit de gedeelde cache.

## Proef in de Loop

1. Stel met de testdienst een vraag met “foute links”. Het antwoord toont twee
   onderstreepte getallen en vijf getallen met het teken. Geen zin bevat een reden
   tussen haakjes. Onder het antwoord staat het aantal vijf.
2. Klik op een teken. De reden verschijnt op de plek van de onderbouwing, met het
   gegeven waar de verwijzing naar wees, als dat in het pakket staat. Sluit met Escape.
3. Open de lijst achter het aantal. Zij telt vijf regels, elk met getal en reden.
4. Kopieer het antwoord. De vijf redenen staan als tekst direct achter hun getal.
5. Citeer een zin met een teken. Het citaat bevat het getal zonder teken en reden.
6. Herhaal stap 1 en 2 op 390 × 844 en met het toetsenbord.
7. Stel een gewone vraag met verslagpassages in het pakket. *jaarverslag, p. 999*
   krijgt een teken en telt één keer mee in het antwoord, de lijst en de rij.
   De losse aantallen in “Het geschatte aantal aandelen daalde van … naar …”
   tellen niet mee. De uitleg zegt dat AIMM die getallen niet heeft gecontroleerd.

## Acceptatietest eigenaar

1. Open Koninklijke Ahold Delhaize NV, kies *Dialoog* en open het gesprek
   *Koninklijke Ahold Delhaize NV in het algemeen* van 25 december 2026 om 12:48.
2. Lees onder *Let op* de zin uit de bronproef. Er staat geen reden tussen haakjes.
   Bij ≈ 905,6 miljoen aandelen staat het teken.
3. Klik op het teken. Je ziet de reden uit de bronproef en het gegeven
   Aantal aandelen 2025 · ≈ 905,6 miljoen aandelen · afgeleid · geschat. Erbij staat
   dat AIMM deze vermelding niet bevestigt. Sluit met Escape.
4. Onder het antwoord staan *Gebruikte cijfers · 10* en *Niet te controleren · 1*.
   De uitleg vermeldt dat AIMM getallen zonder streep of teken niet heeft gecontroleerd.
   Open de lijst: zij telt één regel met het getal en de reden. De rij toont hetzelfde aantal.
5. Klik op een onderstreept getal in hetzelfde antwoord. De kaart wijst het aan, zoals nu.
6. Kies *Kopieer antwoord* en plak. De reden staat als tekst direct achter het getal.

## Buiten deze stap

Een teken bij eigen rekenwerk van de specialist: elk getal zonder verwijzing zou het
krijgen, ook jaartallen. De regels van de controle zelf veranderen hier niet.
