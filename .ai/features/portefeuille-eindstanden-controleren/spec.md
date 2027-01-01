# Eindstanden automatisch controleren

**Status:** accepted

## Resultaat

Bij **Mijn aandelen → CSV importeren** kan ik per rekening van DEGIRO of ING
de eindstanden op meerdere dagen tegelijk vergelijken met de portefeuilleoverzichten
van mijn broker. Zo hoef ik alleen de verschillen en onzekerheden te beoordelen.
Bijvoorbeeld een beginstand van eind 2024 en transacties, met eind 2025 én eind 2026
als controles. Ook zonder nieuwe import kan ik mijn bestaande rekening controleren.

Bij **Bestanden** zie ik per portefeuilleoverzicht de rekening, dag en het doel.
Ik kan kiezen tussen **Beginstand** en **Eindstand controleren**. Hoogstens één
beginbestand, de controles mogen zonder beginbestand. Maak de keuze duidelijk
vóór ik verderga. Leid haar niet af uit de volgorde of bestandsnaam. ING levert
de dag in het bestand, bij DEGIRO vul ik hem per overzicht in. Vraag om herstel
bij een ontbrekende dag, toekomst, twee controles voor dezelfde dag of controle
op of vóór de gekozen begindag. De gewone peildatum van het importvoorstel
vervangt geen van de controledagen. De bestaande rekeningbevestiging blijft gelden.

Bij **Controleren** en **Bevestigen** zie ik voor elke controledag van deze rekening
een korte uitkomst. Standaard staan alleen de verschillen en wat nog niet te
controleren is open. Per afwijking zie ik het aandeel met ISIN waar bekend,
het aantal stukken volgens de broker, het aantal volgens AIMM en bij twee bekende
aantallen het verschil (AIMM min broker). Onderscheid een positie die alleen
in het overzicht staat van een die alleen in AIMM staat. Meld wat ontbreekt.
Toon een onbekende stand nooit als nul of als akkoord. Een echte volledige
verkoop hoeft geen verschil op te leveren als de positie op het overzicht ontbreekt.
Als alles aansluit volstaat een korte bevestiging per dag. Ik kan de aansluitende
posities bekijken. Zij vragen geen afzonderlijk akkoord.

Het [compacte aandelenoverzicht](../.archive/csv-import-per-aandeel/spec.md)
houdt noodzakelijke keuzes, open punten en waarschuwingen bereikbaar en zichtbaar.
Bij eindcontrole mogen aandelen zonder verschil of actie standaard ingeklapt.
Transacties verschijnen alleen op verzoek. Een gewijzigde keuze ververst de
controle vóór bevestiging. Zonder controlebestanden blijft de gewone import werken.
Werk [het ontwerp](../../../docs/ontwerp/design.md) bij.

Vergelijk per rekening en ISIN de exacte aantallen aan het einde van elke
controledag, inclusief wat ik op het punt sta te importeren. Neem ook bestaande
posities mee waarin ik niet handelde en aandelen die alleen de broker noemt.
De peildag zelf telt mee, latere boekingen niet. Een verschil in 2025 blijft
zichtbaar als 2026 aansluit. Bewaar de bestaande onzekerheid bij een onbesliste
klasse, ontbrekende historie of open stukmutatie. Bij een onleesbare of dubbele
positie mag het overzicht niet als kloppend gelden. Een gelijke naam volstaat
niet voor koppeling. Kasgeld en uitkeringsrechten tellen niet mee als aandelen.

Een eindcontrole is alleen een vergelijking. Ze voegt geen aandeel, beginstand,
transactie, dekking of correctie toe en vervangt geen bestaande bevestiging.
Ze kan dus ook een tekort niet oplossen door de brokerstand over te nemen.
Ik kan terug naar de invoer. Controle zonder wijzigingen vergt geen opslag.
Geen vergelijking van koers, waarde of geld, en geen permanent controleregister.

## Bronproef

Op `f53b4d46` lezen de bestaande lezers beide indelingen voor
[beginposities](../.archive/beginposities-uit-portefeuille/spec.md).
[Analyse](../../../backend/aimm/analyse/bronimport.py) weigert een tweede overzicht
en bepaalt de stand van een selectie op één peildag. Die selectie alleen mist
ongewijzigde posities. Gebruik voor alle dagen dezelfde standberekening met de
bijbehorende open bronregels. Normalisatie leest de bestanden. Analyse bepaalt
welke standen vergelijkbaar zijn en geeft de uitkomst. Rapportage toont die.

De [DEGIRO](../../../docs/onderzoek/degiro-csv-bronproef.md)- en
[ING-proef](../../../docs/onderzoek/ing-csv-bronproef.md) bevestigen de standen
op 31 december 2025 en 2026 vanaf eind 2024 voor de bewezen posities.
ING heeft eind 2026 naast een aandelenregel een gelijknamig recht met streepjes.
Een onbewezen overboeking blijft open, ook wanneer een onafhankelijke optelling
met die overboeking op het verwachte aantal uitkomt.
De monitor herhaalt de proef buiten de bouwomgeving. Houd privégegevens buiten
Git, logboeken, gedeelde broncache en Duiding.

## Acceptatietest eigenaar

Gebruik fictieve aantallen in de bekende indelingen en noteringen uit de cache.

1. DEGIRO, één rekening. Begin eind 2024 met vijf stukken. Koop er twee op
   31 december 2025 en verkoop er drie in 2026. De overzichten noemen zes en vier.
   Kies de bestanden door elkaar. Ik zie voor 2025 zeven tegenover zes, verschil
   +1. Voor 2026 zie ik dat de stand aansluit. Een tweede ongewijzigd aandeel
   dat klopt zie ik op verzoek. Bevestig de import. De stand is vier, er is
   geen correctie geboekt. Herhaal met alleen de twee controles. Dezelfde
   vergelijking verschijnt en opslaan is niet nodig.
2. ING op 390 px, alleen een controle op een bestaande rekening. Eén aandeel
   staat alleen in AIMM, één alleen bij ING. Beide vallen op. Een overeenkomend
   aandeel met een gelijknamig uitkeringsrecht telt eenmaal, de transacties
   blijven dicht. Controleer daarnaast bij een nog niet gekoppelde aankoop
   zonder ISIN dat de onzekerheid zichtbaar is en de controle na de keuze bijwerkt.
