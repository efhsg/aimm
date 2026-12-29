# Een onleesbare levering met bewijs heet ten onrechte zonder gevolg

**Status:** concept · [roadmap](../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
gevonden op 30 december 2026 bij het nalezen van de beslisregels in de applicatie

## Symptoom

Kan AIMM een bronbestand van een oudere levering niet lezen, dan staat op elk tabblad van het aandeel de
opmerking "Niet elk bronbestand is beschikbaar. De getoonde cijfers veranderen hierdoor niet."
([verslagmelding.tsx](../../../frontend/app/verslagmelding.tsx)). Dat klopt voor de jaarcijfers, maar niet altijd
voor Prijs.

Het geval is nagebootst en komt nu bij geen van de twaalf aandelen voor: op de live app van 30 december levert bij
geen aandeel een andere levering dan de gekozen bewijs voor Prijs. Bank of America, Alphabet en TotalEnergies hebben
wel meer dan één levering. Het doet zich voor zodra een oudere levering als enige aantoont dat een jaarverslag op
een dag bekend was, of als enige een SEC-jaarverslag van vóór ESEF las, en haar bronbestand na een nieuwe versie van
de normalisatie niet te lezen is. Prijs verliest dan dat bewijs: een koers / winst op een begindag wordt open of een
ouder winstjaar vervalt. De opmerking zegt intussen dat er niets verandert.

## Oorzaak

De applicatie beslist zelf of een onleesbare levering de getoonde cijfers raakt
([app.py](../../../backend/aimm/app.py), `_raakt_cijfers`): alleen de gekozen levering, een nieuwere, of elke levering
als er geen jaarcijfers zijn. "Een oudere levering doet dat niet."

Normalisatie weet meer. [`prijsreeks`](../../../backend/aimm/normalisatie/__init__.py) vult de gekozen reeks aan met
wat andere leveringen bewijzen: jaarverslagen uit `verslagbewijs`, indieningen uit `sec_bewijs` en de nieuwste
zoekopdracht naar tussentijdse berichten. Alle drie slaan een verouderde reeks over. Een levering die niet opnieuw
te lezen is, blijft verouderd en valt dus stil weg als bewijs.

De regel staat bij de verkeerde eigenaar: welke leveringen de cijfers dragen, beslist Normalisatie. De applicatie
heeft daar een eigen, smallere lezing van. Opruimen vraagt dezelfde vraag wel aan Normalisatie.

## Gewenst gedrag

- **Zegt AIMM dat de getoonde cijfers niet veranderen, dan is dat waar voor Verdienkracht en voor Prijs.**
- **Normalisatie beantwoordt of een levering de getoonde cijfers draagt**, met dezelfde kennis als waarmee zij de
  reeks voor Prijs samenstelt. De applicatie vraagt het en beslist het niet zelf. Komt er later een soort bewijs uit
  andere leveringen bij, dan volgt het antwoord vanzelf.
- **Draagt een onleesbare levering bewijs dat nu ontbreekt, dan is dat een melding en geen opmerking.** Zij noemt
  welk bronbestand niet te lezen is en dat cijfers van Prijs daardoor kunnen ontbreken. De bouwer kiest de woorden,
  in de toon van de bestaande meldingen.
- **Draagt de onleesbare levering niets, dan blijft de opmerking zoals nu.**
- **Geen bedrag, status of andere tekst wijzigt.** Voor de twaalf aandelen in hun huidige toestand blijft alles
  gelijk.
- Buiten dit herstel: de andere bevindingen uit dezelfde lezing van de applicatie. Zij staan op de roadmap.

## Acceptatie

Beproef op een proefdatabase met leveringen uit de gedeelde broncache; de live app heeft het geval niet.

1. De twaalf aandelen in hun huidige toestand: melding, opmerking, Verdienkracht en Prijs zijn gelijk aan de
   startversie (`main` bij de start van de bouw).
2. Een onderneming met twee bevestigde leveringen waarvan de oudere als enige een jaarverslag aantoont
   (`verslagbewijs` is niet leeg). Maak de oudere verouderd en haar bronbestand onleesbaar. Op de startversie staat
   er "De getoonde cijfers veranderen hierdoor niet" terwijl Prijs het bewijs mist. Op de nieuwe versie staat er een
   melding die het bronbestand noemt en zegt dat cijfers van Prijs kunnen ontbreken.
3. Hetzelfde voor een levering die als enige een SEC-jaarverslag van vóór ESEF las (`sec_bewijs`), en voor een
   levering waarvan alleen de zoekopdracht naar tussentijdse berichten wordt hergebruikt.
4. De tegenproef: een oudere onleesbare levering die geen bewijs draagt. De opmerking blijft "De getoonde cijfers
   veranderen hierdoor niet", zoals op de startversie.
5. De gekozen levering zelf of een nieuwere is onleesbaar: de melding is gelijk aan de startversie.
6. De proef mislukt bij een bouw die in de applicatie alleen een extra voorwaarde voor `verslagbewijs` toevoegt:
   stap 3 dekt dan de andere soorten bewijs niet. Het bouwverslag noemt per stap de onderneming, de leveringen en
   de getoonde tekst vóór en na.
