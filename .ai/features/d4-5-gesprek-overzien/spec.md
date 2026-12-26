# D4.5 — Het gesprek overzien

**Status:** accepted · vervolg op D4.4 op de [roadmap](../../../docs/roadmap.md#duiding-in-gesprek-met-een-specialist)

## Resultaat

**Wat leverde elke beurt van dit gesprek op?**

Bij Shell staan drie beurten onder elkaar. Om ze te lezen schuif ik door bijna zes
schermen. Straks zie ik bij het openen drie rijen: per beurt mijn vraag, de eerste zin
van het antwoord en hoeveel gebruikte cijfers AIMM kon bevestigen. De laatste beurt staat
open. Een eerdere beurt open ik met één klik en sluit ik weer.

**Aanleiding.** De [beoordeling van de dialoog](https://claude.ai/artifact/2YuVZJdxyxGw9p9twgvZGJ)
van 26 december 2026 mat 5.429 px gesprek in een leesvak van 938 px. De AI-chat van
PromptManager toont elke ronde als rij en laat mij per ronde inklappen. Het
[ontwerp van de dialoog](../../../docs/ontwerp/dialoog/design.md) gaf lezen al voorrang;
[D4.1](../.archive/d4-1-dialoog/spec.md) regelde de hoogte van het leesvak.

## Wat ik zie

- **Een rij per beurt**, in leesvolgorde van oud naar nieuw. De rij toont:
  - het nummer en het begin van mijn vraag. Begin ik met een ingevoegd citaat,
    dan zie ik mijn eerste eigen woorden. Zonder eigen woorden zie ik het citaat;
  - de eerste zin van het antwoord. Een kop of vet label vóór die zin telt niet mee;
  - de AI-rol en hetzelfde aantal als op de knop *Gebruikte cijfers*. Loopt de
    controle nog of zijn de cijfers niet te lezen, dan zie ik dat in plaats van
    een aantal. Zo herken ik het verschil met een antwoord zonder bevestigde cijfers;
  - de stand als de beurt niet klaar is: Bezig, Gestopt, Mislukt of Onderbroken.
- **Open en dicht.** Bij het openen van een gesprek staat alleen de laatste beurt open.
  De eerdere rijen en het begin van de laatste vraag zijn samen in beeld als ze
  passen. Anders gaat het begin van de laatste vraag voor.
  Een klik op een rij opent of sluit die beurt. Andere
  beurten blijven zoals ze staan. Een open beurt toont alles wat zij nu toont.
- **Wat aandacht vraagt, blijft zichtbaar.** Een lopende beurt en een beurt met een
  open tegenvraag staan open. De regel *Vanaf hier geldt een andere basis* blijft
  zichtbaar, ook boven een ingeklapte beurt.
- **Een verwijzing opent haar beurt.** Volg ik in mijn vraag een citaat naar zijn
  antwoord, dan opent die beurt en staat zij in beeld. Citeren uit een ingeklapte
  beurt blijft mogelijk. Sluit ik een beurt waarin ik een getal controleer, dan
  verdwijnt ook de aanwijzing op de kaart.
- **De kop noemt het onderwerp.** Bovenaan het paneel staat het onderwerp van het
  gesprek, met de naam van het bedrijf erbij.

## Afspraken

- Alleen de weergave verandert. Geen beurt, opdracht, controle of opgeslagen gegeven
  wijzigt. Inklappen en openen vragen niets aan Codex.
- De eerste zin is de tekst van de specialist, niet een samenvatting van AIMM.
  Staat bij een getal in die zin *niet te controleren*, dan blijft dat ook in de
  rij bij dat getal herkenbaar. De reden mag in de open beurt blijven.
  Ontbreekt een eerste zin, bijvoorbeeld bij een antwoord dat met een tabel begint,
  dan laat de rij alleen die zin weg.
- Alles wat [D4](../.archive/d4-geintegreerde-dialoog/spec.md) tot en met
  [D4.3](../.archive/d4-3-cijferverwijzingen/spec.md) en [D4.4](../.archive/d4-4-antwoord-meenemen/spec.md)
  bieden, blijft werken: controleren naast de kaart, citeren, hervatten, stoppen,
  opnieuw proberen en kopiëren.
- De rijen werken naast de cijfers, vergroot, op de telefoon en met het toetsenbord.
  Open of dicht is ook zonder kleur te zien. Gebruik de [huisstijl](../../../docs/ontwerp/design.md).
- Geen automatische test, tenzij de bouwer een ernstig risico ziet dat de proef mist.

## Buiten deze stap

De opdracht aan de specialist blijft gelijk: de vaste vorm en de twee slotregels uit
[D2](../.archive/d2-rollen-en-opdracht/spec.md) veranderen niet. AIMM herkent geen koppen
op naam. Het schrijfvlak en de gesprekkenlijst blijven zoals ze zijn. Twijfel naast
het getal volgt in [D4.6](../d4-6-twijfel-naast-het-getal/spec.md).

## Bronproef

Bestaand gesprek *Groei van omzet tot winst* bij Shell PLC (SHELL · Euronext
Amsterdam), 5 jaar, boekjaren 2021–2025. Gemeten op 26 december 2026 in een venster van
1600 × 1300: de drie beurten zijn 1.365, 1.432 en 2.528 px hoog, samen met tussenruimte
5.429 px, in een leesvak van 938 px.

De drie rijen tonen:

| Beurt | Begin van mijn vraag | Eerste zin van het antwoord | Gebruikte cijfers |
|---|---|---|---|
| 1 | Wat betekent de groepwinst hier? | De groepswinst is de nettowinst van Shell als geheel. | 8 |
| 2 | Waarom ligt de groepwinst zoveel lager dan het bedrijfsresultaat. | Ja, juist het verschil tussen bedrijfsresultaat en groepswinst vind ik interessant. | 6 |
| 3 | Shell verdient operationeel meer, terwijl er onderaan de streep minder overblijft. | Ik zou de volgende prompt gebruiken voor een diepgaand onderzoek met toegang tot de originele jaarverslagen. | 4 |

De antwoorden zijn opgeslagen als Markdown. Zo beginnen ze letterlijk:

```
Beurt 1:  **Ziet**
          (lege regel)
          De **groepswinst is de nettowinst van Shell als geheel**. Het is wat er overblijft nadat …
Beurt 2:  Ja, juist het verschil tussen bedrijfsresultaat en groepswinst vind ik interessant. Het laat zien …
Beurt 3:  Ik zou de volgende prompt gebruiken voor een diepgaand onderzoek met toegang tot de originele jaarverslagen.
          (lege regel)
          ## Onderzoeksprompt — Waar blijft de winst van Shell?
```

In beurt 1 staat vóór de eerste zin het vette label *Ziet* op een eigen regel; dat telt
niet mee. De eerste zin zelf bevat vette woorden; de rij toont de woorden, met of zonder
nadruk. Mijn vraag in beurt 3 begint met een vette zin die ik uit het vorige antwoord
overnam. Alle drie de beurten zijn van de Sectorkenner. De hoogtes zijn gemeten vóór
D4.4; de knop *Kopieer antwoord* staat er sindsdien bij. Het gesprek staat in de vervangbare
appdata van de ontwikkelomgeving. Ontbreekt het, dan volstaat een nieuw gesprek met
drie beurten: de vorm van de rijen is het bewijs.

## Proef in de Loop

Gebruik de testdienst uit de [README](../../../README.md) met AD.AS uit de gedeelde cache.

1. Voer een gesprek van drie beurten. Direct na herladen zie je zonder schuiven
   de rijen van beurt 1 en 2 en het begin van vraag 3. Alleen beurt 3 staat open.
   Met alle beurten dicht past het gesprek zonder schuiven in het
   leesvak, op 1366 × 768 en op 390 × 844.
2. Open beurt 1. Kies een onderstreept getal. De kaart wijst het aan. Kies op de kaart
   een ander cijfer van dezelfde vraag. Het gesprek toont dat getal. Sluit beurt 1.
   De aanwijzing op de kaart verdwijnt.
3. Citeer via *+ Invoegen* een zin uit een ingeklapte beurt. Het citaat komt in mijn
   vraag. Klik op het citaat. De beurt opent en staat in beeld.
4. Kies op de kaart een andere periode en kies *Overstappen*. Schrijf na het citaat
   een vraag met “ondanks” en verstuur die. De nieuwe beurt staat open tijdens het
   wachten en toont Bezig. Stop haar en klap haar in. De rij toont mijn eigen
   vraag en Gestopt. Erboven blijft *Vanaf hier geldt een andere basis* staan.
5. Stel een vraag met “tegenvraag”. De beurt met de open tegenvraag staat open.
6. Controleer met `sh scripts/proef_dialoog.sh invoer` dat openen en sluiten geen
   modelinvoer gaven.

## Acceptatietest eigenaar

1. Open Shell PLC, tabblad Verdienkracht, en het gesprek *Groei van omzet tot winst*.
   De kop noemt *Groei van omzet tot winst*. Je ziet drie rijen met de teksten en
   aantallen uit de bronproef. Alleen beurt 3 staat open.
2. Sluit beurt 3. De drie rijen passen zonder schuiven in het paneel.
3. Open beurt 1 en klik op een onderstreept getal. De kaart ernaast wijst het bedrag aan,
   zoals nu.
4. Sluit beurt 1 terwijl het getal is aangewezen. De aanwijzing op de kaart verdwijnt.
5. Herlaad de pagina. Het gesprek telt nog drie beurten en alleen beurt 3 staat open.
