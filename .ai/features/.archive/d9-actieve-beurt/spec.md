# D9 — De actieve beurt bovenaan

**Status:** accepted · [roadmap](../../../../docs/roadmap.md#duiding-in-gesprek-met-een-specialist) ·
[klikproef](../../../../docs/ontwerp/dialoog-actieve-beurt/voorbeeld.html) ·
[huisstijl](../../../../docs/ontwerp/design.md) · vervolg op [D8](../d8-vernieuwde-dialoog/spec.md)

## Resultaat

**Wie aan zet is, staat bovenaan.** Na *Verstuur* zie ik onmiddellijk dat de dialoog reageert,
ook als de dienst nog niets heeft teruggestuurd. Het antwoord verschijnt waar ik de voortgang volgde.
Open ik de editor, dan schrijf ik boven dat antwoord. Ik kan elke vraag met haar eigen antwoord en bewijs teruglezen.

Bij Shell verdwijnt nu de periode zodra ik verstuur. Mijn vraag staat tweemaal boven de voortgang.
Straks zie ik bij de eerste vraag hoe de belastinglast de groepswinst in 2025 met 11.637 miljoen USD
verlaagt. Bij de tweede zie ik hoeveel Shell werkelijk betaalde en welk deel daarvan op de kasbrug staat.
Ik kan de twee paren tegelijk openen en houd de belastinglast, de operationele betaling en het totaal uit elkaar.
Zonder vergelijkbare cijfers van sectorgenoten blijft dat deel van mijn eerste vraag open.

## De drie standen van AI Chat in PromptManager

De [klikproef](../../../../docs/ontwerp/dialoog-actieve-beurt/voorbeeld.html) toont de plaats en werking van de onderdelen.
De volgorde hieronder geldt direct onder de compacte kop van het gesprek, ook in *Vergroot* en op de telefoon.

| Wanneer | Bovenaan | Daaronder | Onderaan |
|---|---|---|---|
| Ik verstuur | Activiteit van de specialist | Ingeklapte editor | Vraag en antwoord, mijn nieuwe vraag eerst |
| Ik lees | Antwoord op de plaats van de activiteit | Ingeklapte editor | Dezelfde regel met het begin van het antwoord |
| Ik open de editor na het antwoord | Editor met de cursor in mijn tekst | Het leesbare antwoord | Dezelfde vraag-antwoordparen |

Een nieuw gesprek begint met de open editor. Zonder vragen vervalt de lijst. In de kop blijven onderwerp,
onderneming, notering en boekjaren herkenbaar. Ik kan de cijfers met één handeling openen. Dienst en instellingen
blijven bereikbaar. Model, denktijd, verbruik en gespreksgeheugen mogen achter de dienstkeuze.
De kaart staat al klaar. Voor verzending kan ik de selectie en het pakket controleren en wijzigen.

### Versturen en wachten

- Bij de klik of Ctrl/⌘+Enter klapt de editor direct in. Mijn vraag schuift onder de activiteit naar de eerste
  regel van de lijst. In het actieve kader verschijnen de rol, bewegende stippen, een lopende klok vanaf 0:00
  en *Stop*. Dit is al zichtbaar vóór de server reageert, zonder verklarende statuszin of leeg zoekoverzicht.
  Een schermlezer krijgt de overgang mee zonder iedere seconde te horen.
- Dit eerste beeld bevestigt mijn handeling. De regel is voorlopig tot AIMM de beurt aanneemt. Dezelfde regel
  krijgt haar vaste nummer. De klok loopt door. *Stop* wordt bedienbaar zodra de beurt te stoppen is.
  De tijd omvat wachten, blijft na heropenen op dezelfde begintijd berusten en stopt bij de eindstatus.
  Een onbekende begintijd laat de duur open.
- Alleen de nieuwste inhoudelijke mededeling van de specialist staat in het kader, bijvoorbeeld
  “Ik ga na of Shell en zijn sectorgenoten hun belastingdruk over dezelfde winst berekenen.”
  Zij vervangt de vorige. Zonder mededeling volstaan de visuele signalen. Zoektermen, tellingen, geopende
  pagina’s en leesbeperkingen zie ik op verzoek. Vijf zoekopdrachten bewijzen geen geopende pagina.
  Geen verzonnen fases, geschatte eindtijd, interne redeneertekst of extra modeloproep.
- De antwoordtekst verschijnt gaandeweg in hetzelfde vlak. Na afloop verdwijnen de lopende indicatoren.
  Een aankondiging blijft gescheiden van antwoord, bewijs, citaat en kopie.

### Lezen en doorvragen

- Eén klik op de ingeklapte editor of Alt+R zet de editor boven het antwoord en brengt de cursor in beeld.
  Het antwoord schuift mee naar beneden. Bij inklappen komt het weer bovenaan en blijft mijn concept bewaard.
  De vlakken wisselen kort en vloeiend zonder tekst over elkaar. Bij beperkte beweging wisselt alleen de volgorde.
  Toetsenbord en leesvolgorde volgen de zichtbare indeling.
- Tijdens de uitvoering kan ik onder de activiteit schrijven. Versturen kan pas na afloop. Schrijf ik dan al,
  dan komt mijn editor boven het antwoord met behoud van tekst, selectie en focus. Nieuwe uitvoer onderbreekt
  het lezen van een eerdere bron niet. Een voorgestelde vraag of keuze bij een tegenvraag vult alleen mijn concept aan.
- **Vraag en antwoord** toont één regel per beurt, nieuwste eerst, ook voor de actuele beurt. De regel toont
  een herkenbare vraag, na afloop het begin van het antwoord en eventuele twijfel of onderbreking.
  Bij een nieuwe verzending sluiten eerdere paren. Daarna kan ik elk paar onafhankelijk open- en dichtklappen.
  De volledige vraag met opmaak en citaten staat direct bij het antwoord of de lopende status.
  Ook een lange vraag blijft volledig bereikbaar. Toon *Alles inklappen* alleen als er iets te sluiten valt.
- De actuele uitvoer en de bovenste regel horen bij dezelfde beurt. Vanuit het antwoord kan ik dat paar openen.
  Bij het openen van het nieuwste voltooide paar klapt het antwoord bovenaan samen. Bij sluiten kan ik bovenaan
  verder lezen. Tijdens de uitvoering blijven de voortgang en *Stop* bovenaan bereikbaar.
- Elk paar houdt zijn eigen rol, periode, gebruikte cijfers, jaarreeksen, herkomst en bronnen.
  Ook met de regels dicht blijft de overgang naar andere cijfers zichtbaar. Twijfel staat bij het getal.
  De specialist beantwoordt de deelvragen kort en onderscheidt feiten, verklaringen en aannames.
  Bij een vergelijking benoemt de specialist maatstaf, ondernemingen, vergelijkbare jaren en bronnen,
  of maakt duidelijk welk bewijs ontbreekt. Een uitleg over de houdbaarheid van de winst vraagt geen prijsoordeel.

### Als het misgaat

Dubbelklikken en herhaald gebruik van de sneltoets starten samen hooguit één beurt. Tot aanvaarding blijven
tekst, rol en bijlagen behouden. Bij weigering verdwijnt de voorlopige regel. De ingevulde editor opent weer
met de oorzaak. Bij onzekere ontvangst controleert AIMM eerst of diezelfde vraag is aangenomen.
Blijft dat onbekend, dan zie ik die onzekerheid en kan ik opnieuw controleren. AIMM verstuurt nooit vanzelf opnieuw.

Valt de verbinding weg, dan blijft de ontvangen tekst leesbaar met de verbindingsstatus. Een mislukte verversing
laat de laatste lezing, mijn concept en eerder geladen bewijs bruikbaar. Hervatten en opnieuw laden maken geen
extra paar. Een gestopt of mislukt antwoord blijft herkenbaar onvolledig. Ik kan de vraag overnemen of expliciet
opnieuw proberen. Een nieuwe poging krijgt een eigen paar met verwijzing naar de eerdere poging.

## Bronproef

Shell PLC, Euronext Amsterdam, SHELL.AS, GB00BP6MXD84. Gedeelde broncache, ESEF NL,
LEI `21380068P1DRHMJ8KU70`, boekjaren 2021–2025. De [winstbrug](../van-bedrijfsresultaat-naar-groepswinst/report.md)
toont een last als negatieve bijdrage. Bedragen in miljoenen USD.

| Shell 2025 | Bron in `shel-2025-12-31-en.json` | Controle |
|---|---|---|
| Winst vóór belasting | f-37 | 29.756 |
| Belastinglast | f-40, `ifrs-full:IncomeTaxExpenseContinuingOperations` | 11.637, dus −11.637 op de winstbrug |
| Groepswinst | f-43 | 29.756 − 11.637 = 18.119 |
| Winstbelasting betaald uit operationele activiteiten | f-402, `ifrs-full:IncomeTaxesPaidClassifiedAsOperatingActivities` | 11.638, dus −11.638 op de kasbrug (uitgaande kasstroom) |

**Correctie na de live proef van 30 december 2026.** Het [Shell Tax Contribution Report 2025, p. 11][belastingrapport]
vermeldt daarnaast 246 miljoen USD aan winstbelasting op investeringsactiviteiten. Samen betaalde Shell
11.884 miljoen USD aan winstbelasting. De 299 miljoen USD aan bronbelasting staat daar los van.
Het rapport onderbouwt het totaal. De cijferlink naar f-402 onderbouwt alleen het operationele deel.

[belastingrapport]: https://www.shell.com/what-we-do/our-strategy/sustainability/our-approach/tax-transparency/tax-contribution-report/_jcr_content/root/main/section_1738608692/text.multi.stream/1797862959125/2b1d5008b961fcdd0723784aceba66154ebbd676/shell-tax-contribution-report-2025.pdf#page=13

11.637 / 29.756 geeft 39,1%. Shell rapporteert afgerond 39% in *Annual Report and Accounts 2025*,
noot 23, p. 283. Dezelfde tabel geeft 45% over 2024. Het gewogen wettelijke tarief van 43% in 2025
gebruikt een andere winstgrondslag. In 2024 lagen last en operationele betaling verder uiteen, 13.401 en 12.002
(f-41 en f-403). De bijdragen op de winstbrug over 2021–2025 zijn −9.199, −21.941, −12.991, −13.401
en −11.637. Ook als ik de winstbrug kies, bevat het [meegestuurde cijferpakket](../brug-van-winst-naar-kas/report.md)
de operationele belastingbetaling uit *Brug van winst naar kas*. De kaart kan een Engelse naam tonen.
Het XBRL-begrip bij f-402 identificeert de post. De toelichting op het belastingtarief en de
sectorvergelijking vragen aanvullend bewijs.

## Toets aan PM en taakverdeling

De drie schermbeelden van Erwin en PM `4b3fe46a`, `yii/views/ai-chat/index.php`, zijn de referentie.
`send` maakt de regel en het actieve vlak vóór `startStream`. `swapResponseAboveEditor` en
`swapEditorAboveResponse` wisselen de volgorde. PM brengt het vorige antwoord bij de volgende verzending
onder in het eigen paar. De klikproef volgt die indeling. AIMM gebruikt eigen kleuren, een smaller paneel,
de beleggersgegevens en de bestaande cijfercontrole. De hele editorregel doet wat *Reply* in PM doet.

In AIMM `d86276d` sluit [de editor](../../../../frontend/app/dialoog/index.tsx) pas in `rondAf`, na het antwoord
van de gespreksroute. [De beurt](../../../../frontend/app/dialoog/beurt.tsx) toont bij een kaart de vraag
zowel in de kop als bij het bericht. De actuele beurt blijft verplicht open in de lijst.

- **Rapportage** beheert volgorde, focus, voorlopige weergave en de koppeling tussen het actieve vlak en de lijst.
- **Duiding** onderscheidt publieke mededelingen, bronactiviteit en antwoord. [Codex](../../../../backend/aimm/duiding/codex.py)
  houdt `commentary` nu al buiten het antwoord. Een dienst zonder herkenbaar afzonderlijke mededeling
  gebruikt de stille weergave. Duiding vraagt de specialist om de inhoudelijke opbouw.
- **Opslag** bewaart de beurt met haar eigen bewijs. De **applicatie** geeft de juiste beurt en voortgang door.
  De [gespreksroute](../../../../backend/aimm/dialoog.py) levert al beurt-ID en aanmaaktijd. De laatste wijziging
  is geen begintijd.

Deze spec gaat voor op de klikproef en vervangt in D8 de plaats van de editor, de verplichte open ronde
en het altijd zichtbare verbruik. Overige [D8-bediening](../d8-vernieuwde-dialoog/spec.md) blijft werken,
ook dienstwissel, vergroten, tegenvragen, overnemen, kopiëren en waarschuwingen. Betrouwbare herkomst en
zichtbare blokkades gaan voor ruimtewinst. De klikproef gebruikt vaste antwoorden en lokale tijden.
Nieuwe berekeningen, automatische selectie van sectorgenoten en wijzigingen aan de jaarcijfers vallen buiten D9.

## Proef voor bouw en review

Gebruik de gedeelde levering en nagebootste dienstgebeurtenissen buiten de app van de eigenaar, zonder aanmelding.
Vertraag de bevestiging. Controleer vóór haar aankomst het actieve kader en één voorlopige vraag na dubbelklikken
en Ctrl/⌘+Enter. Laat een bevestiging wegvallen na aanvaarding en weiger een andere verzending vóór aanvaarding.
Controleer respectievelijk één hervatte beurt en het intacte concept zonder extra paar.

Doorloop de drie standen ook op 375 px met een lang antwoord. Controleer zonder horizontaal schuiven de
volgorde, focus en onafhankelijke paren. Toon vijf zoekacties zonder geopende pagina en zonder mededeling.
Laat tijdens vraag twee het bijwerken mislukken terwijl het bewijs van vraag één openstaat.
De oorspronkelijke belastingpost blijft bereikbaar en het concept blijft intact.

## Acceptatietest eigenaar

1. Open bij Shell in Amsterdam, 2021–2025, *Van bedrijfsresultaat naar groepswinst*. Vraag de Sectorkenner
   “Waarom betaalt Shell zoveel belasting? Betalen ze meer dan sectorgenoten?” Klik op *Verstuur*.
   Nog vóór de eerste tekst zie ik bovenaan het actieve kader met stippen, klok en *Stop*. Onder de
   ingeklapte editor staat mijn vraag één keer.
2. Lees het antwoord op de plaats van de voortgang. Controleer via de meegestuurde cijfers de bijdrage
   van −11.637 miljoen USD in 2025. Open de editor onder het antwoord. De cursor staat nu boven het leesbare antwoord.
3. Vraag “Hoeveel winstbelasting heeft Shell in 2025 daadwerkelijk betaald?” De specialist staat direct
   weer bovenaan. Open tijdens het wachten het eerste paar. Na afloop kan ik beide paren tegelijk lezen.
   Controleer in het [belastingrapport, p. 11][belastingrapport] dat Shell in totaal 11.884 miljoen USD
   winstbelasting betaalde, waarvan 11.638 op operationele activiteiten en 246 op investeringsactiviteiten.
   Open op de kasbrug de cijferlink voor −11.638 miljoen USD. Die behoudt het minteken en toont
   `ifrs-full:IncomeTaxesPaidClassifiedAsOperatingActivities`. De belastinglast van −11.637 miljoen USD
   blijft bij de winstbrug. Alleen voor een ontbrekende bron blijft de bijbehorende uitkomst open.
   Zonder bewijs voor het totaal mag het antwoord de operationele betaling niet als totaal presenteren.
   Sluit het tweede paar. Het eerste houdt zijn eigen vraag, antwoord en bron.
