# CSV-import per aandeel

**Status:** accepted

## Resultaat

Bij DEGIRO en ING zie ik na het kiezen van de bestanden meteen welke aandelen ik
importeer, op welke notering ik ze volg en hoeveel stukken ik volgens het voorstel
op deze rekening heb op de peildatum. Zo kan ik de stand naast het portefeuilleoverzicht
van de broker leggen voordat ik een aandeel beoordeel. De transacties zie ik alleen op verzoek.

In **Controleren** en **Bevestigen** is de standaardweergave compact. Per aandeel
zie ik één keer de naam, voorgestelde of gekozen notering (ticker, beurs en valuta)
en eindstand in stukken. De rekening en peildatum staan erbij. Ook als alle
geselecteerde regels voor een aandeel al verwerkt zijn, zie ik de eindstand.
Een verkochte positie die op nul uitkomt blijft herkenbaar. Kosten en dividend voor hetzelfde
aandeel maken geen extra aandelenrij. Een rekeningmutatie zonder aandeel evenmin.
Het gezamenlijke bezit van nu is geen eindstand van deze rekening.

Ik kan hier een notering kiezen of wijzigen voor een nieuw aandeel en een benodigde
beginpositie opgeven zonder transacties te openen. De bestaande notering van een
gevolgd aandeel blijft gelden. Toon beschikbare voorstellen en alternatieven via de
bestaande noteringkeuze. Mijn keuze geldt voor het hele ISIN. Toon de bijgewerkte
stand zodra die te bepalen is. Vraagt Analyse om bevestiging dat ik vóór de eerste
regel in de export geen stukken op deze rekening had, dan zie ik die aanname in beide stappen bij
het voorgestelde aantal en kan ik een beginpositie opgeven. Kan Analyse nog
geen stand bepalen, dan zie ik welke keuze, welk bewijs of welke beginstand
ontbreekt. Zijn er voor dit aandeel op deze rekening tot en met de peildatum
alleen dividend of kosten, zonder beginpositie of stukkenboeking, dan meldt
Analyse dat de beginstand ontbreekt. Ook bij bezit elders zie ik die melding
in plaats van nul en kan ik de beginpositie opgeven.
Een voorstel is geen bevestiging. Bij ING blijft een onbekende aandelenklasse herkenbaar onder de
bronnaam met de mogelijkheid een kandidaat te kiezen. Een gelijke naam bewijst
geen gelijke klasse. Voor de toewijzing van afzonderlijke regels blijft de bestaande
expliciete keuze gelden.

Bij een open vraag zie ik kort wat ik nog moet controleren en kan ik gericht de
details openen. Ook zonder toewijsbaar aandeel of bij een lege selectie blijven
open punten en ontbrekende dekking bereikbaar en zichtbaar. Via **Transacties tonen**
kan ik alle bronregels met hun status, herkomst, vergelijking en keuzes raadplegen,
ook de regels buiten de selectie. Terug in het overzicht blijven keuzes behouden.
Geen automatisch geopende regeldetails, transactietabellen of tellers per regelstatus
op de standaardroute. Ook het bevestigingsscherm en de terugmelding tonen geen
individuele boekingen zonder verzoek. Noodzakelijke waarschuwingen en bevestigingen blijven.

Dit vervangt de standaardpresentatie van bronregels in [het ontwerp](../../../../docs/ontwerp/design.md)
en de eerdere CSV-schermen. Werk het ontwerp bij. Behoud de drie stappen, huisstijl,
bediening op telefoon, controle hervatten en de gerichte correctie vanuit Transacties.
Bestanden, verwerking, bevestigingsvoorwaarden en opslag blijven gelijk.
De bestaande analyse beslist over samenhang, onzekerheid en standen, de applicatie
levert de noteringskeuzes. Rapportage toont die uitkomsten en rekent geen posities uit.

## Bronproef

Op `317ea5c0` opent Controleren in [csvimport.tsx](../../../../frontend/app/csvimport.tsx)
alle regels en een detail. Op het aangeleverde DEGIRO-scherm staan 91 regels
(57 + 32 + 2), waarvan 65 buiten de selectie en 15 te controleren. De drie bestanden
bevatten slechts twee verschillende aandelen. De eerste vraag is een notering bij
een kostenregel. De tweede identieke transactie-export voegt niets toe.
[Analyse](../../../../backend/aimm/analyse/bronimport.py) levert de rekeningstand op
de peildatum alleen voor aandelen die het voorstel als geraakt aanmerkt.
Een aandeel met uitsluitend al verwerkte regels kan daardoor ontbreken, net als
een aandeel waarvoor de notering of klasse nog openstaat. Analyse geeft de
aanname van nul stukken vooraf al mee in `historie`. Die zie ik nu pas in Bevestigen.
Bij alleen dividend op deze rekening en een aankoop op een andere geeft
[`stand_op_dag`](../../../../backend/aimm/analyse/bezit.py) voor de eerste rekening
nu nul terug. Zonder stukkenboeking op die rekening blijft `historie` leeg.
De [DEGIRO-proef](../../../../docs/onderzoek/degiro-csv-bronproef.md) en
[ING-proef](../../../../docs/onderzoek/ing-csv-bronproef.md) onderbouwen de bestaande berekening.
Geen privébestanden in de werkmap of het verslag.

## Acceptatietest eigenaar

Gebruik de bestaande proefroutes met fictieve boekingen en controleerbare noteringen
uit de gedeelde cache. Beproef de schermen in de browser.

1. DEGIRO met twee aandelen, een rekeningmutatie en kosten bij een aandeel. Kies de
   notering vanuit het overzicht. Met twee stukken als beginpositie en verkoop van
   beide is de eindstand nul. Voor het andere aandeel bevat de export een aankoop
   van drie stukken zonder eerdere boekingen of opgegeven beginpositie. In beide stappen zie ik beide
   aandelen en bij de drie stukken de aanname dat ik er vooraf geen had.
   Pas op verzoek zie ik de onderliggende transacties en de rekeningmutatie.
   Terug blijven de keuzes en standen gelijk.
   Importeer na opslag dezelfde bestanden met dezelfde selectie opnieuw. Ik zie
   dezelfde twee aandelen met nul en drie stukken en er komen geen boekingen bij.
   Kies daarna een ander aandeel met alleen een aankoop bij ING en importeer
   bij DEGIRO alleen dividend voor datzelfde ISIN. In beide stappen zie ik bij
   DEGIRO dat de beginstand ontbreekt, geen nul. Ik kan de beginpositie opgeven.
2. ING op 390 px met een koop van één stuk zonder ISIN en twee mogelijke klassen.
   Ik herken de open keuze, kan de kandidaten onderscheiden en de juiste klasse
   bevestigen. Zonder ander bezit wordt de eindstand één voor die klasse. Controleer
   dat de stand na opslag klopt en dat geen transactielijst vanzelf verschijnt.
