# Een onleesbare levering met bewijs heet ten onrechte zonder gevolg

**Status:** concept · [roadmap](../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
gevonden op 30 december 2026 bij het nalezen van de beslisregels in de applicatie

## Symptoom

Kan AIMM een bronbestand van een oudere levering niet lezen en is er verder geen melding over de jaarcijfers,
dan staat op elk tabblad de opmerking "Niet elk bronbestand is beschikbaar. De getoonde cijfers veranderen hierdoor niet."
([verslagmelding.tsx](../../../frontend/app/verslagmelding.tsx)). Dat klopt voor de jaarcijfers, maar niet altijd
voor Prijs. Na een mislukte opvraag noemt de foutmelding het onleesbare bestand zonder het gevolg voor Prijs.
Bij een onleesbare gekozen of nieuwere levering ontbreekt dat gevolg ook bij de melding "De opgeslagen cijfers blijven staan."

Het geval is nagebootst en komt nu bij geen van de twaalf aandelen voor: op de live app van 30 december levert bij
geen aandeel een andere levering dan de gekozen bewijs voor Prijs. Bank of America, Alphabet en TotalEnergies hebben
wel meer dan één levering. Het doet zich voor zodra een oudere levering als enige aantoont dat een jaarverslag op
een dag bekend was, of als enige een SEC-jaarverslag van vóór ESEF las, en haar bronbestand na een nieuwe versie van
de normalisatie niet te lezen is. Dan kan een historisch winstjaar ontbreken. Ook kan Prijs de vorige jaarwinst
blijven gebruiken terwijl de koers / winst per dag vanaf de eerste bekende dag van het nieuwe verslag open hoort te staan.
In de [eerdere proef met Netflix](../.archive/oude-winst-bij-haperende-sec-bron/report.md) bleef zonder dat bewijs
de winst van 2024 meetellen tot 24 december 2026 (koers / winst 33,1). Met bewijs stond de koers / winst vanaf
23 januari 2026 open in het dagelijkse verloop. De tegel koers / winst hield de laatst gelezen jaarwinst
en vermeldde het nieuwere verslag.

## Oorzaak

De applicatie beslist zelf of een onleesbare levering de getoonde cijfers raakt
([app.py](../../../backend/aimm/app.py), `_raakt_cijfers`): alleen de gekozen levering, een nieuwere, of elke levering
als er geen jaarcijfers zijn. "Een oudere levering doet dat niet."

Normalisatie weet meer. [`prijsreeks`](../../../backend/aimm/normalisatie/__init__.py) vult de gekozen reeks aan met
wat andere leveringen bewijzen: jaarverslagen uit `verslagbewijs`, indieningen uit `sec_bewijs` en de nieuwste
zoekopdracht naar tussentijdse berichten. Ook een nieuwere, niet gekozen levering kan als enige een volgend
jaarverslag aantonen. Alle drie de aanvullingen slaan verouderde reeksen over. Is de gekozen
reeks zelf verouderd, dan gebruikt Prijs die reeks zonder enige aanvulling uit andere leveringen, ook als die leesbaar zijn.

De regel staat bij de verkeerde eigenaar: welke leveringen de cijfers dragen, beslist Normalisatie. De applicatie
heeft daar een eigen, smallere lezing van. Opruimen vraagt dezelfde vraag wel aan Normalisatie.

## Gewenst gedrag

- **Zegt AIMM dat de getoonde cijfers niet veranderen, dan is dat waar voor Verdienkracht en voor Prijs.**
- **Normalisatie bepaalt of de leesfout de getoonde cijfers raakt** op grond van dezelfde regels waarmee zij de
  reeks voor Prijs samenstelt. De applicatie vraagt het en beslist het niet zelf.
- **Verliest Prijs door de leesfout een aanvulling op de gekozen reeks, dan ziet de belegger welk bronbestand
  onleesbaar is en dat cijfers van Prijs kunnen ontbreken of op een ouder jaarverslag kunnen berusten.** De jaarcijfers gelden
  daardoor niet als mislukt. Zonder andere melding volstaat de bestaande opmerking met een aangepaste eerste zin.
  Staat er al een melding over de jaarcijfers, dan blijft het voorbehoud bij Prijs zichtbaar en blijven
  de bestaande melding en de opvraagstatus behouden.
- Blijkt uit de opgeslagen reeksen dat de oudere levering niets bijdraagt, dan blijft de opmerking zoals nu.
  Is de invloed op Prijs onzeker, dan volstaat hetzelfde voorbehoud als bij ontbrekend bewijs.
- **Alleen de uitleg over de gevolgen voor Prijs mag wijzigen.** Voor de twaalf aandelen in hun huidige toestand blijft alles
  gelijk.
- Buiten dit herstel: de andere bevindingen uit dezelfde lezing van de applicatie. Zij staan op de roadmap.

## Acceptatie

Gebruik echte leveringen uit de gedeelde broncache. Boots het ontbrekende bewijs en de leesfout alleen in de
proefdatabase na. Laat bijvoorbeeld een bestandsverwijzing daar naar een ontbrekend bestand wijzen.
Laat in stap 2 en 3 telkens alleen het genoemde bewijs in de gekozen reeks ontbreken en controleer eerst
dat Prijs het uit de oudere levering gebruikt.

1. De twaalf aandelen in hun huidige toestand: melding, opmerking, Verdienkracht en Prijs zijn gelijk aan de
   startversie (`main` bij de start van de bouw).
2. Neem twee bevestigde leveringen. Alleen de oudere bewijst dat het volgende jaarverslag al bekend was
   (`verslagbewijs`). Maak de oudere reeks verouderd en haar bronbestand onleesbaar. Noteer in de kaart
   "Volgde de koers de winst?" voor dezelfde koersdag vanaf de bekendmaking van dat verslag de koers / winst
   met bewijs (open) en zonder bewijs (cijfer op de vorige jaarwinst).
   De startversie zegt ten onrechte "De getoonde cijfers veranderen hierdoor niet". De nieuwe versie noemt
   het bestand en beide mogelijke gevolgen voor Prijs. Bij dezelfde invoer blijven de cijfers gelijk aan de
   startversie en blijft de opvraagstatus `gereed`.
   Leg daarna een mislukte opvraag vast. Het bestand en beide mogelijke gevolgen voor Prijs blijven zichtbaar
   naast de reden van de mislukte opvraag. De status blijft `mislukt`.
3. Herhaal de leesfout en de controle van tekst, cijfers en status zonder opvraagfout met twee bevestigde leveringen per geval.
   In het eerste geval draagt de oudere alleen `sec_bewijs` bij voor een SEC-jaarverslag van vóór ESEF dat
   alleen zij las. In het tweede geval levert de oudere alleen de zoekuitkomst
   voor tussentijdse berichten bij dezelfde jaarcijfers. De gekozen levering heeft dan de stand `niet_gezocht`.
4. Toont de opgeslagen reeks dat de oudere onleesbare levering niets bijdraagt, dan blijft de opmerking
   "De getoonde cijfers veranderen hierdoor niet". Ontbreekt die reeks en is de invloed daardoor onbekend,
   dan ziet de belegger een voorbehoud bij Prijs.
5. Herhaal de vergelijking uit stap 2 zonder opvraagfout in twee varianten. Laat eerst alleen een nieuwere,
   niet gekozen levering het volgende jaarverslag aantonen en maak die reeks verouderd en haar bronbestand
   onleesbaar. Laat daarna, met de oudere levering uit stap 2 weer leesbaar, alleen de gekozen reeks verouderd
   en haar bronbestand onleesbaar zijn. In beide gevallen blijft de melding over de jaarcijfers met haar status
   behouden en ziet de belegger ook het voorbehoud bij Prijs. Staat vast dat Prijs geen bewijs verliest,
   dan blijft de melding gelijk aan de startversie.

Het bouwverslag noemt per stap de onderneming, de leveringen en de getoonde tekst vóór en na.
