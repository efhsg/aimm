# Sneller live met één controle per taak

**Gearchiveerd · besluit Erwin, 30 december 2026.** De proef zonder vaste opslagcontrole
is niet uitgevoerd. De controle blijft actief. De [doorlooptijd van bouw tot livegang](../../../../docs/roadmap.md#doorlooptijd-van-bouw-tot-livegang)
blijft een open vraag.

De [meetbasis](bronproef.md) schatte voor twee ronden van #308 bij gelijke start
6 minuten en 7 seconden minder wachttijd. Die schatting dateert van vóór de aanpassing
van de parallelle verwerking in `3ba0ba7`. In twee van de eerste zes ronden van #331 en
#332 vertraagden alle servercontroles samen het herstel met in totaal ongeveer vier minuten.
Uit die meting volgt geen afzonderlijke tijdwinst voor het weglaten van de opslagcontrole.
De netto tijdwinst tot livegang is onbekend.

[Lus #323](../../../bugfix/.archive/bewaarde-cijfers-bij-opslagfout/report.md) heeft de
opslagfout uit de veiligheidsproef hersteld. Hieronder staat de oorspronkelijke proefopzet
ter referentie. De beschreven wijzigingen aan de Loop en de opdrachten zijn vervallen.

## Resultaat

Erwin kan na één echte lus beoordelen of de wachttijd afnam, welke controles de uiteindelijke versie
dekten en welke fouten pas bij review of acceptatie aan het licht kwamen.
De belegger houdt dezelfde bedragen en bronverwijzingen. Bij Ahold 2025 blijft het verschil van
378 miljoen EUR tussen investeringen en vervangingsbehoefte herkenbaar als schatting.

**Voorwaarde voor de proef** is een geslaagde [veiligheidsproef](../betrouwbare-cijfers-bij-verwerkingsfouten/spec.md#acceptatietest-eigenaar).
Op de startversie valt de kaart weg bij een opslagfout. Totdat de bescherming bij openen is aangetoond,
blijft de huidige lus werken zoals nu. De reparatie zelf is dus geen proef met minder controles.

## Wie bewijst wat?

| Wie | Afspraak voor implementatie en bugfix |
|---|---|
| Bouwer | Hergebruik bewijs dat nog geldt. Onderzoek alleen wat over de wijziging onzeker is. Reproduceer bij herstel de fout op de geraakte routes. Laat ook tijdens ander werk de standaardcontroles over aan PromptManager. |
| PromptManager | Draai de volledige backendsuite met PostgreSQL, de typecontrole en de architectuurcontrole op de te beoordelen inhoud. Een eigen groene controle van de bouwer geeft geen vrijstelling. |
| Review en acceptatie | Beoordeel de uitkomst op relevante brongegevens. Een bedrag, schattingsmerk of eerdere beslissing die ongemerkt kan veranderen verdient de kleinste afdoende bescherming volgens het [testbeleid](../../../../CLAUDE.md#automatische-tests). |
| Release | Behoud het [bestaande bewijs](../../../../scripts/release.sh#L58). Ontbreekt passend geldig bewijs voor de vrij te geven inhoud, dan controleert de release opnieuw. |

De vaste verwerking van alle geselecteerde leveringen vervalt in de proef, ook bij gewijzigd werk in
Normalisatie of Analyse. Een nieuwe levering wordt bij verwerking beoordeeld en houdt een losstaande
schermverbetering niet tegen. De [veiligheidsafspraak](../betrouwbare-cijfers-bij-verwerkingsfouten/spec.md)
geldt ook dan. Een uitzonderlijke levering of tegenstrijdige koppeling kan daardoor pas na livegang
opvallen. Bij onzekerheid over de onderneming blijft de bestaande weigering van kracht.

## Omvang en volgorde

- Neem voor **één nieuwe lus** de opslagcontrole weg uit de standaardopdrachten van
  [`.ai/loop.json`](../../../loop.json). Behoud [het script](../../../../scripts/opslagcontrole.sh) en
  [de Python-code](../../../../scripts/opslagcontrole.py) voor gericht onderzoek. Werk de
  [README](../../../../README.md#testen-in-de-worktree) bij. Deze proef wijzigt alleen de vaste
  bouwcontrole uit [09i](../09i-proef-op-opgeslagen-leveringen/spec.md) en
  [09l](../09l-een-broncache/spec.md). De gedeelde broncache en het klaarzetten blijven.
- Laat de taakverdeling in PromptManager-opdracht **#288** staan. Verduidelijk bij **#313** dat
  de bouwer de reparatie op de relevante routes bewijst en de server de standaardcontroles doet.
  Voer de proef bij voorkeur met een schermbugfix uit. Laat lopende lussen ongemoeid. Kan de
  gewijzigde opdracht of configuratie ook andere lussen raken, plan de proef tussen die lussen.
- De beschermde paden `scripts/check.sh`, `scripts/release.sh`, `scripts/architectuur.sh` en
  `scripts/architectuur/` blijven intact. Ook `scripts/bewijs.sh` blijft gelijk. Geen testkiezer,
  verkleinde suite, nieuwe bewijsopslag, nachtelijke controles of aparte meetdienst.

## Onderbouwing van het voorstel

[De meting](bronproef.md) wijst de opslagcontrole aan als langste van drie parallelle controles.
De bestaande release kan passend bewijs al hergebruiken. Zoals bij
[Gradle](https://docs.gradle.org/current/userguide/build_cache_concepts.html) beperkt hergebruik
zich tot wat de invoer dekt. Het AIMM-bewijs toont geen gelijke database, images of broncache aan.
De server blijft de eindversie zelf toetsen. De netto tijdwinst is nog onbekend.

## Acceptatietest eigenaar

1. Kies na de veiligheidsproef één vergelijkbare nieuwe lus. Noteer vooraf welke versie, wijziging en
   [referentie](bronproef.md#referentie-voor-de-proef) gelden. Controleer in de werkelijk gestarte
   opdrachten dat alleen de twee afgesproken servercommando's overblijven.
2. Volg in het bestaande logboek de bouw, eventuele samenvoeging, servercontrole, review, acceptatie
   en release. Koppel elk bewijs aan de gecontroleerde inhoud. Noteer herhalingen met hun reden,
   de aanvullende bronproef en elke gevonden fout. Een eigen standaardronde van de bouwer,
   ontbrekende verplichte controle of onverklaarde afwijking in de cijfers maakt de proef onvoldoende.
3. Vergelijk per ronde de wachttijd en voor de hele lus de tijd van start tot geslaagde release.
   Toon ook de duur van pytest zelf en hoeveel tijd gelijk opliep met review. Leg onbekende tijden
   als onbekend vast. Een kortere opdracht bewijst op zichzelf geen eerdere release.
4. Hervat na de proef de oorspronkelijke instellingen voor volgende lussen totdat Erwin beslist.
   Adviseer blijvend schrappen alleen bij kortere aantoonbare wachttijd, een verklaarbare totale
   doorlooptijd en intacte bescherming. Zonder vergelijkbare meting blijft de tijdwinst open.
