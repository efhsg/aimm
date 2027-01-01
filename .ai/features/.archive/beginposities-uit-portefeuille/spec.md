# Beginposities uit een portefeuilleoverzicht

**Status:** accepted

## Resultaat

Ik kan in **Mijn aandelen → CSV importeren** één Nederlands portefeuilleoverzicht
van DEGIRO of ING kiezen, los of tegelijk met de gebruikelijke exports van die
rekening. AIMM vult de beginposities voor alle herkenbare aandelen in één keer in.
Ook een aandeel waarin ik daarna niet handelde, komt zo in mijn portefeuille.
Ik hoef geen aantallen of ISIN’s over te typen.

Bij **Bestanden** zie ik welk bestand de beginstand levert en voor welke dag.
ING levert de datum. Bij DEGIRO geef ik die eenmaal per bestand op. De bestandsnaam
bewijst geen datum. Ik bevestig de rekening volgens de bestaande werkwijze.
Een beginstand is geen exportperiode. De einddatum voor de controle blijft apart
instelbaar. Zonder bruikbare begindatum of bij meerdere beginbestanden vraagt AIMM
me dit eerst op te lossen. De begindag mag niet na de controledag liggen.

In het [compacte aandelenoverzicht](../csv-import-per-aandeel/spec.md)
zie ik per aandeel de voorgestelde beginpositie met datum naast de gebruikelijke
notering en eindstand. De bekende notering blijft staan. Nieuwe noteringen kies ik
zoals nu. De aandelenklasse van een ING-transactie zonder ISIN moet ik nog steeds
bevestigen. Alleen een gelijke naam volstaat niet. Transacties en bronregels zie ik
op verzoek. Ik kan het overzicht vóór bevestiging weghalen en de bestaande
handmatige route blijven gebruiken. Pas **Import bevestigen** bewaart de uitkomst.

Een beginpositie is het aantal aan het einde van die dag op die rekening, geen
aankoop. De koers en waarde zijn geen aankoopprijs. De bestaande regels voor
beginposities gelden. Eerdere mutaties en die van de peildag tellen niet nog eens
mee. Latere mutaties tellen mee zoals nu. Een ontbrekend aandeel wist niets.
Dezelfde positie opnieuw aanbieden, ook na handmatige invoer, geeft geen dubbele
boeking. Blijkt uit mijn boekingen dat ik op die rekening aan het einde van de
peildag evenveel stuks van dat aandeel had, dan zie ik dat de stand aansluit.
Mijn bezitshistorie blijft gelden en er komt geen beginpositie bij. Dat geldt
ook als de stand berust op een eerdere beginpositie. In andere gevallen blijft
een andere beginstand of strijdigheid met de bestaande historie zichtbaar en
vervangt niets automatisch. Bij een onduidelijke of tegenstrijdige
bronregel zie ik wat niet kan worden overgenomen. Een onleesbaar aantal wordt geen
nul. Een kasregel of uitkeringsrecht levert geen stukken op.

Gebruik de bestaande taakverdeling. Normalisatie leest de ondersteunde CSV’s.
Analyse bepaalt de beginposities, overlap en gevolgen voor het bezit. De applicatie
coördineert. Opslag bewaart de bevestigde boeking met herleidbare bron, zoals bij
andere imports. Rapportage toont het voorstel volgens [het ontwerp](../../../../docs/ontwerp/design.md).
Werk dat ontwerp bij. Houd de persoonlijke kopgegevens van ING buiten de boekingen.
Gebruik geen privébestanden of privégegevens in Git, logboeken, gedeelde cache of Duiding.
Geen waardering, automatische eindcontrole met een tweede overzicht of nieuwe brokerkoppeling.

## Bronproef

Op `469f9418` maakt [Analyse](../../../../backend/aimm/analyse/bronimport.py)
beginposities uit handmatige keuzes. De bestaande [CSV-route](../../../../backend/aimm/app.py)
leest de overzichten nog niet als beginstand. De zes historische CSV’s zijn lokaal
gecontroleerd voor 31 december 2024, 2025 en 2026. De standen van 2024 met latere
mutaties sluiten aan op de [DEGIRO](../../../../docs/onderzoek/degiro-csv-bronproef.md)-
en [ING-proef](../../../../docs/onderzoek/ing-csv-bronproef.md). Daar dienden de
portefeuillebestanden nog alleen als controle. Hier zijn ze zelf de invoer.

- DEGIRO gebruikt UTF-8 en komma’s. De kop is
  `Product,Symbool/ISIN,Aantal,Slotkoers,Lokale waarde,,Waarde in EUR`.
  De aandelenregels hebben een ISIN en een geheel aantal. De regel die begint met
  `CASH & CASH FUND` heeft geen ISIN of aantal. Er staat geen rekening of peildatum
  in het bestand. De kop bewijst op zichzelf geen instrumenttype. Behoud de
  noteringcontrole van Mijn aandelen.
- ING gebruikt UTF-8 met BOM en puntkomma’s. Boven de tabel staan onder meer
  `Rekeningnummer` en privégegevens. De tabel begint in alle drie na zestien
  inleidende regels en eindigt bij een lege regel, gevolgd door tekst.
  Voorbeeldkop uit 2024:
  `Naam;ISIN;Type;Aantal(31-12-2024);Koers(31-12-2024);Waarde EUR(31-12-2024);`.
  De regels met Type `Aandelen` bevatten een ISIN. De punt groepeert duizendtallen.
  Eind 2026 staat naast een aandeel een gelijknamige regel met een streep bij type
  en ISIN. Meetellen zou het aantal verdubbelen.

## Acceptatietest eigenaar

Gebruik in de eigen omgeving fictieve regels in deze indelingen met controleerbare
noteringen. Toets het zichtbare resultaat in de browser.

1. Kies bij DEGIRO een overzicht met drie aandelen van vijf, drie en tien stuks en
   een kasregel. Voor het derde aandeel is op die rekening al een koop van tien
   stuks op 1 maart 2024 geboekt. Vul 31 december 2024 eenmaal in. Kies tegelijk
   een transactieoverzicht met verkoop van twee van de vijf in 2025. Controleer
   eind 2025. Zonder handmatige
   aantallen zie ik voor de eerste twee begin vijf en drie en eind drie en drie.
   Bij het derde zie ik dat de stand van tien stuks aansluit. Na bevestiging klopt
   het bezit van alle drie. Bij het derde begint mijn
   bezitsperiode nog op de aankoopdatum 1 maart 2024 en heb ik eind 2025 nog
   tien stuks, zonder nieuwe beginpositie. Bij herimport komt er niets bij.
2. Kies bij ING op 390 px alleen een overzicht met `1.250` aandelen, een gelijknamige
   regel met streepjes en de bovenstaande datumkop. Ik zie één beginpositie van
   1.250 stuks eind 2024. Annuleren bewaart niets. Bevestigen bewaart de positie
   met herkomst. Een gewijzigd aantal voor dezelfde positie laat de geboekte stand
   intact en toont het verschil. In beide proeven blijven transacties standaard dicht.
