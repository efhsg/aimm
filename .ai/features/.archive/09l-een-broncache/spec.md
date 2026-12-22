# Stap 09l — Eén broncache voor heel AIMM

**Status:** accepted

## Resultaat

**Rekent en toetst AIMM met dezelfde jaarverslagen als die ik op het scherm zie?**

1. Elk aandeel dat ik toevoeg, komt in dezelfde broncache als de testbedrijven. De controle na elke
   bouw toetst vanaf dan ook die jaarverslagen.
2. Staat een onderneming al in de cache, dan toont AIMM haar zonder de jaarverslagen opnieuw op te halen.
3. Mijn cijfers en mijn aandelenlijst blijven gelijk.

Zo merken we een fout als bij Disney eerder dan ik. Disney stond wel in de app, maar niet in de testset.

## Waarom er nu twee zijn

[Stap 09f3](../../09f3-vergelijking-bronproef/spec.md) hield de cache bewust buiten de app, zodat proeven
herhaalbaar bleven. Daarvoor is geen tweede opslag nodig. Een vaste lijst binnen één cache volstaat.
De [architectuur](../../../../CLAUDE.md#architectuur) vraagt al om één gedeelde broncache voor alle aandelen.

Stand op 22 december 2026, alleen gelezen:

| | App | Testcache |
|---|---:|---:|
| Bronbestanden | 340 | 450 |
| Omvang | 1,57 GB | 4,36 GB |
| Daarvan in beide | 197 bestanden, 1,29 GB | 197 bestanden, 1,29 GB |

Disney, Netflix en Sligro staan alleen in de app. Nike staat alleen in de testcache.

## Wat er verandert

**Eén plek voor bronbestanden.** De app leest en bewaart bronbestanden in de gedeelde broncache.
Het eigen volume `bronnen` van de app en de symbolische links daarnaartoe vervallen.

**Eén register van leveringen.** De cache legt elke volledige levering vast met haar oorspronkelijke
verzoek, ophaaltijden en bestanden, ook als de app haar ophaalt. Elke omgeving vindt haar daardoor
zonder de database van de app. Het register bewaart ook de levering die de onderneming bevestigde, en
de vorige sleutels van die onderneming. Zonder dat bewijs kunnen jaarcijfers wegvallen. De database houdt wat bij de app hoort: mijn aandelenlijst, welke levering
actueel is, de jaarcijfers en de analyses. Die komen niet in de cache.

**Eerst de cache.** [`lever`](../../../../backend/aimm/bronlevering.py) blijft de enige ingang voor ophalen. Zij
vindt voortaan ook leveringen die een andere omgeving heeft bewaard. De regels voor
identificatie, koppeling, verversen en leesfouten blijven gelijk.

**De sleutel is de rapporterende onderneming.** Dat is haar LEI, anders haar CIK bij de SEC, anders alleen
het ISIN. Elke levering bewaart ook het oorspronkelijke verzoek met ISIN en noteringscode. Zo delen SHELL.AS
in de app en SHEL.LSE in de testcache dezelfde jaarverslagen. De koers en noteringsvaluta blijven bij de
gekozen notering. Bij een tegenstrijdige koppeling stopt AIMM met de reden.

**Identificatie bij het samenvoegen.** Bij overname bepaalt Normalisatie de sleutel opnieuw uit de bewaarde
identificatie. Wijkt die af van de bewaarde sleutel, dan komt de levering niet in het register en noemt
het verslag haar. In de app staan Ahold Delhaize en JPMorgan nog onder twee sleutels: een oude met alleen
het ISIN en een bevestigde. De bevestigde sleutel gaat voor. Leveringen met alleen een identificatie
zijn geen jaarcijfers. Zij gaan alleen mee als bewijs bij een levering die ernaar verwijst.

**Vaste lijsten blijven vast.** Een nieuwe levering wijzigt geen bestaande lijst. `loop-65` blijft de
standaard voor het [vergelijken van twee versies](../../../../README.md#twee-codeversies-vergelijken).
De [bouwcontrole](../../../../README.md#de-broncache-koppelen) neemt daarnaast van elke onderneming de gekozen
levering uit het register mee, als die niet al in de vaste lijst staat. Dat geldt ook voor de 20 vaste
bedrijven, zodra ik er een ververs. De controle noemt welke leveringen dat zijn.

**Welke levering telt.** In de app gaat de keuze in de database voor. Zonder die keuze, en in de bouwcontrole,
kiest AIMM met de bestaande regel `gegevensbasis` van Normalisatie. De nieuwste levering wint niet vanzelf.
Die regel verandert niet in deze stap.

| Omgeving | Lezen | Bewaren |
|---|---|---|
| App op `main` | Gedeelde cache | Gedeelde cache |
| Beheeropdracht op de host | Gedeelde cache | Gedeelde cache |
| Worktree en Loop | Gedeelde cache, alleen-lezen | Tijdelijk, in de eigen omgeving. Verdwijnt met de worktree |

**Plaats.** Alleen [Opslag](../../../../backend/aimm/opslag.py) kent de indeling van de cache.
Normalisatie, Analyse en Rapportage veranderen niet. De bouwer kiest de vorm van het register.

## Betrouwbaar bewaren

- Een bronbestand wordt nooit gewijzigd of overschreven. Opslag controleert de SHA-256 bij elke lezing.
- Eerst staan alle bestanden vast, dan de levering in het register, dan de keuze in de database. Na een
  onderbreking is een levering volledig vindbaar of afwezig, en de vorige keuze blijft bruikbaar.
- Twee omgevingen kunnen tegelijk bewaren zonder dat een levering verloren gaat.
- Is de cache onbereikbaar, dan meldt de app op `main` dat en haalt zij niets op. Zij valt niet terug op een eigen opslag.
- **Toegang.** De app en de hostgebruiker kunnen elkaars bestanden en mappen lezen en aanvullen, zonder
  tijdelijk de rechten te wijzigen. Testomgevingen kunnen alles lezen. Dat gaat nu mis: Opslag bewaart
  in de cache met rechten `0400`, en in een proef kon een container zo'n bestand niet lezen. Bewijs de
  toegang in beide richtingen, ook voor nieuwe mappen.
- **Schrijfrecht.** De app krijgt schrijfrecht op de cache. Dit vervangt de afspraak uit 09f3 dat alleen de
  beheeropdracht schrijft. Containers op dezelfde Docker-engine delen die gebruiker, dus alleen de
  alleen-lezen koppeling houdt een worktree tegen.
- **Back-up.** De back-up controleert de SHA-256 van elk bestand en overschrijft nooit een goede kopie. De huidige
  back-up kan dat wel doen bij een gewijzigd bestand dat in geen lijst staat.

## Overgang

De bouwer levert één opdracht voor de overgang en beproeft haar op kopieën in de eigen testomgeving. De bouwlus
raakt de app op `main`, haar database en de gedeelde cache niet aan. De overgang zelf gebeurt op de host.
Stap 1 en 2 gaan vóór de release en laten de draaiende app ongemoeid. Direct na de release haalt stap 2 op wat er
intussen is bijgekomen en volgen stap 3 tot en met 5. Mist de app bij de start bestanden van een gekozen
levering, dan meldt zij dat, toont zij de opgeslagen cijfers en ruimt zij niets op.

1. Maak eerst een geslaagde back-up van database, bronbestanden en cache. Zet daarna de toegangsrechten goed.
2. Neem de bestanden van de leveringen die blijven over in de cache en controleer elke SHA-256. Er komen
   111 bestanden bij, samen 0,24 GB. Gelijke bestanden blijven één keer staan. De overname kan zonder schade opnieuw draaien.
3. Zet elke actuele volledige levering met bekend verzoek in het register. Van de 83 leveringen in de app
   missen 66 dat verzoek, waaronder de actuele van Ahold Delhaize. De actuele levering
   van Ahold blijft in de app bruikbaar en komt niet in het register. Na **Opnieuw ophalen** doet de nieuwe levering wel mee.
4. Vergelijk per aandeel de jaarcijfers en analyse vóór en na. Bij een verschil blijft de oude opslag in gebruik.
5. Ruim daarna op volgens de volgende sectie.

De dagelijkse back-up bewaart daarna de database en de ene cache. Herstel uit bestaande back-ups
blijft mogelijk. Controleer één herstel van database en cache samen in een lege omgeving.
Werk de README en de [uitleg bij de cache](/opt/dev/aim/aimm-cache/LEESMIJ.md) bij.

## Opruimen

| Wat | Wanneer |
|---|---|
| Koppeling met het volume `bronnen`, symbolische links en code die alleen daarvoor bestaat | In deze stap |
| Tijdelijke opslag van een worktree | Samen met de worktree, zoals nu |
| Half geschreven tijdelijke bestanden in de cache | Bij het bewaren, alleen als er zeker geen schrijver meer mee bezig is |
| Oude leveringen | Bij de overgang, en daarna steeds na een geslaagde verversing |
| Het oude volume van de app, 1,57 GB | Pas na een gelijke vergelijking, een geslaagd herstel en uitdrukkelijk akkoord van Erwin |

**Wat blijft.** Een levering blijft zolang één van deze redenen geldt. Alle andere zijn oud en verdwijnen,
met hun jaarcijfers en analyses in de database.

- Zij is de gekozen levering van een aandeel in mijn lijst of van een onderneming in het register.
- Een vaste lijst noemt haar.
- De registratie van een aandeel in mijn lijst verwijst naar haar, of zij bewijst de identificatie van een
  levering die blijft.
- Zij is het enige overgebleven bewijs dat een LEI en een CIK bij dezelfde onderneming horen. Dan volstaan
  haar identificatiebestanden.
- De gekozen levering heeft geen jaarcijfers en zij is de laatste die ze wel heeft.
- Zij is nieuwer dan de gekozen levering en nog onbruikbaar. Zij blijft tot de volgende verversing.

Van de 83 leveringen in de app blijven er naar verwachting 8. De bouwer telt dit na. De rest verdwijnt, waaronder die van ondernemingen die niet
meer in mijn lijst staan en geen bekend verzoek hebben, zoals JPMorgan. Na een nieuwe versie hoeft AIMM
Shell dan voor één levering opnieuw door te rekenen, en niet voor tien.

**Veilig opruimen.** Alleen de app op `main` ruimt op. Zij raadpleegt eerst de database, het register en alle vaste
lijsten. Een bestand verdwijnt alleen als geen van die drie het nog gebruikt. Ook een levering die alleen in de
database staat, houdt haar bestanden vast. De beheeropdracht op de host verwijdert niets, omdat zij de database
niet kent. Een oude levering verdwijnt pas als de nieuwe met haar uitkomst is gekozen en vastgelegd.
Eerst vervalt de vermelding, daarna het bestand. Wordt op dat moment een levering bewaard, dan gaat bewaren voor.
De eerste keer toont de opdracht vooraf welke leveringen en bestanden verdwijnen. De back-up blijft ongemoeid en
houdt oude leveringen herstelbaar.

## Afbakening

- Geen andere bedragen, rekenregels of schermindeling.
- Vaste lijsten en back-ups worden niet opgeschoond.
- Koersen horen bij de beursnotering en vallen buiten deze cache.
- De dekkingstabel per bedrijf hoort bij [09k](../../09k-gemelde-posten-gebruiken/spec.md). Beide stappen kunnen los van elkaar.

## Acceptatietest eigenaar

1. Voeg Nike (NKE) toe. **Verdienkracht** toont boekjaar 2026 met omzet **46.398** miljoen USD en de
   oorspronkelijke ophaaldatum van december 2026. Het verslag van de proef noemt nul opgehaalde jaarverslagen.
2. Open Disney. Boekjaar 2026 toont nog steeds omzet **102.344**, marge **14,7%** en ROCE **9,0%**.
3. Na de overgang draait de bouwcontrole op `main`. Bekijk die uitvoer. Naast de 20 vaste bedrijven staan
   daar **Disney, Netflix en Sligro**.
4. Bekijk vóór het opruimen de lijst van leveringen die verdwijnen. Daarna tonen al mijn aandelen dezelfde
   cijfers als ervoor.
