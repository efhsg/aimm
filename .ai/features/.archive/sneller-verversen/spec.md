# Sneller verversen

**Status:** accepted · op de [roadmap](../../../../docs/roadmap.md#fundament-onder-de-volgende-stappen)

## Resultaat

**Is er een nieuw jaarverslag, en hoe snel weet ik dat?**

Kies ik op **Verdienkracht** voor **Opnieuw ophalen**, dan zegt AIMM of de bron een nieuw
of gewijzigd jaarverslag heeft. Staat vast dat dezelfde verslagen, cijferberichten
en rekenregels dezelfde uitkomst geven, dan verwerkt AIMM de bekende verslagen
niet nog eens. Bij Shell scheelt dat ongeveer een halve minuut. Na de laatste
bronopvraag duurt de verwerking dan hoogstens 5 seconden, ook als de SEC een extra
indiening zonder invloed op de cijfers vermeldt. Een Europees aandeel dat ik voor
het eerst open, is sneller klaar omdat AIMM een paar verslagen tegelijk ophaalt.

Elk cijfer blijft exact gelijk aan wat volledige verwerking zou geven. Ook het aantal
aandelen blijft actueel. De wachttijd op het Europese verslagregister zelf blijft.

## Wat ik zie

- **Na het verversen** staat bij het resultaat een van deze zinnen:
  - "Geen nieuw of gewijzigd jaarverslag."
  - "Nieuw of gewijzigd jaarverslag verwerkt."

  De zin gaat over ingediende jaarverslagen en aanvullingen daarop. Bij de SEC
  onderscheidt het indieningsnummer die stukken. Verandert Companyfacts alleen
  door een nieuw kwartaalbericht, dan verschijnt de eerste zin.
  De bestaande regel over gewijzigde uitkomsten blijft ernaast staan.
- **De ophaaldatum** is die van deze verversing: de bron is dan opnieuw geraadpleegd.
- **Tijdens het ophalen** blijft alles zoals nu, met de oude cijfers in beeld.
- **Staat niet vast** of een verslag wijzigde, bijvoorbeeld omdat een bestand onbereikbaar
  is, dan zie ik in plaats van die zinnen waarom AIMM dit niet kan vaststellen.

## Afspraken

### Bekende verslagen niet opnieuw verwerken

- **De bron beslist.** AIMM raadpleegt bij elke verversing opnieuw de identificatie en de
  lijst met verslagen. De bestaande regel voor hergebruik van bestanden blijft gelden.
- **Er komt altijd een nieuwe levering,** ook als geen verslag wijzigde. Herkomst,
  ophaaltijden, de keuze van de levering en het opruimen werken daardoor als nu.
- **Overnemen mag alleen met bewijs.** AIMM neemt de uitkomst van een verslag over als dat
  verslag volgens zijn SHA-256 gelijk is, de rekenregels gelijk zijn en al het andere dat
  die uitkomst bepaalt ook gelijk is. Staat dat niet vast, dan volgt volledige verwerking.
- **Wat van de identificatie afhangt, is altijd nieuw.** Dat geldt in elk geval voor het
  aantal aandelen uit EODHD met zijn ophaaldatum.
- **Een later verslag kan oude jaren herzien.** Bij een nieuw of gewijzigd verslag kiest
  Normalisatie de jaarcijfers opnieuw over alle verslagen samen. AIMM plakt nooit alleen
  het nieuwste jaar aan de oude reeks.
- **Tussentijdse berichten tellen mee.** Een nieuw bericht bij de SEC kan de winst van
  de laatste twaalf maanden wijzigen, ook zonder nieuw jaarverslag.
- **Eigenaar.** Normalisatie beslist wat zij kan overnemen, op grond van gegevens die de
  applicatie via Opslag aanreikt. Ophalen en Analyse kennen deze regel niet.

De bouwer kiest de eenvoudigste vorm die dit bewijst. Een vorm die alleen werkt als geen
enkel verslag of cijferbericht wijzigde, volstaat.

### Verslagen tegelijk ophalen

- **Hoogstens drie tegelijk** bij het ESEF-register, over alle lopende ophaalbeurten samen.
  Het register weigert nu soms al verbindingen.
- **Dezelfde levering als na elkaar.** De keuze tussen dubbele indieningen, het overslaan
  van een onbereikbaar bestand en de bewaarde bestanden blijven gelijk.
- **Elk bestand wordt bewaard zodra het binnen is,** zoals nu. Een leesfout van Opslag
  stopt de ophaalbeurt nog steeds.
- **De SEC blijft na elkaar.** Daar duurde een volledige ophaalbeurt 2 tot 33 seconden en geldt een
  grens aan het aantal verzoeken.

## Buiten deze stap

- Automatisch verversen op de achtergrond. Verversen blijft een uitdrukkelijke keuze.
- Versnellen van het normaliseren zelf.
- Een andere bron voor Europese verslagen.

## Bronproef

Gedeelde broncache en ESEF-register, 27 december 2026. [bronproef.md](bronproef.md)
verwerkt opeenvolgende leveringen van dezelfde onderneming met de oude en met de nieuwe
identificatie. Het script leest alleen.

**Wat een nieuwe identificatie verandert.** Bij alle vijf ondernemingen bleef de
vastgestelde identiteit gelijk.

| Onderneming | Verschil in de jaarcijfers |
|---|---|
| Ahold Delhaize, TotalEnergies, Bank of America, Alphabet | Alleen de ophaaldatum van het aantal aandelen |
| Shell | Die datum en het aantal aandelen: 5.602.185.325 → 5.600.424.448 |

Helemaal stoppen zodra er geen nieuw verslag is, zou bij Shell dus een oud aantal
aandelen laten staan.

**Wat het verwerken kost.** Normaliseren duurde bij Shell 24 tot 34 seconden, bij
TotalEnergies 35 tot 40 en bij Ahold Delhaize 14 tot 18. De andere Europese ondernemingen vroegen 5 tot
15 seconden, de Amerikaanse 1 tot 14. Lezen uit de cache kostte bij Shell ongeveer
1 seconde voor 555 MB.

**Waar het ophalen op wacht.** Het register antwoordde op de verslaglijst van LVMH na 13,
van Shell na 28 en van Ahold Delhaize na 58 seconden, met minder dan 2 kB per antwoord.
Daarna mislukten zeven verzoeken achter elkaar: er kwam geen verbinding. Drie bestanden van
LVMH tegelijk duurden samen 41 seconden. Na elkaar kostten twee ervan 67 seconden; het
derde mislukte. Dit is één meetmoment en geen vaste snelheid.

**Waarom alleen aanvullen niet volstaat.** Bij twaalf Amerikaanse ondernemingen vergeleek
ik acht kernbegrippen vanaf 2015. In 61 van de 888 gevallen noemt een ander jaarverslag
een ander bedrag voor hetzelfde jaar.

## Acceptatietest eigenaar

1. Open Shell op **Verdienkracht** en kies **Opnieuw ophalen**. Bij ongewijzigde
   jaarverslagen staat er "Geen nieuw of gewijzigd jaarverslag." De ophaaldatum is
   van nu. Bij gelijke broncijfers en rekenregels blijven de cijfers gelijk.
2. Open **Prijs**. Het aantal aandelen en de beurswaarde staan er met de nieuwe datum.

**Bewijs van de bouwer**, met de leveringen in de gedeelde broncache:

- Vergelijk bij de vijf ondernemingen uit de bronproef de jaarcijfers en de analyse
  met volledige verwerking van dezelfde levering. Ze zijn exact gelijk, inclusief
  de zoek- en ophaaldatums. Vermeld per onderneming wat werkelijk is overgenomen.
- Controleer bij Shell de grens van 5 seconden na de laatste bronopvraag zowel
  met alleen een nieuwe identificatie als bij een gewone vervolgverversing.
  Bij die verversing zijn ook het ESEF-register en de SEC-lijsten opnieuw opgehaald
  en bevat de SEC-lijst één extra indiening zonder invloed op de cijfers. Verslagen,
  cijferberichten en rekenregels zijn ongewijzigd. Toon de tijdwinst ten opzichte
  van volledige verwerking van dezelfde levering.
- Laat bij een Amerikaanse onderneming in de eerdere levering alleen de nieuwste
  10-Q met winst per aandeel weg. Na verversen telt die 10-Q mee in de winst over
  de laatste twaalf maanden, net als bij volledige verwerking. Er staat
  "Geen nieuw of gewijzigd jaarverslag."
- Ontbreekt in de eerdere levering het nieuwste jaarverslag, dan volgt volledige
  verwerking en verschijnt het nieuwe jaar.
- Een nagebootst register met dubbele indieningen en een onbereikbaar bestand levert bij
  tegelijk ophalen dezelfde bestanden als na elkaar, met hoogstens drie open verzoeken.
