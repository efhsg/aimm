# Portefeuille bijwerken

**Status:** accepted

## Resultaat

In **Mijn aandelen** kies ik **Portefeuille bijwerken**. Voor ik iets selecteer,
zie ik per broker welke Nederlandstalige CSV’s ik nodig heb en wat ze doen.

| Broker | Voor de transacties | Optioneel voor de eindcontrole |
|---|---|---|
| DEGIRO | Transactieoverzicht (Transactions.csv) en rekeningoverzicht (Account.csv) | Portefeuilleoverzicht (Portfolio.csv) |
| ING | Beleggingstransacties en Geldtransacties | Historisch portefeuilleoverzicht |

Ik krijg het advies beide transactie-exports over dezelfde periode te maken,
bijvoorbeeld vanaf 1 januari van het lopende jaar tot en met vandaag, en de stand
op de einddatum te kiezen. Overlap mag. Ik heb geen nieuwe beginstand nodig.
Voor de eerste import, meerdere perioden of andere combinaties blijft **CSV importeren**
beschikbaar zoals nu.

Ik kies alle zes bestanden in één keer, in elke volgorde, of voeg ze in delen toe.
AIMM herkent broker en soort aan de inhoud, ook na hernoemen. Bij elk verwacht
bestand zie ik de status en bij ontvangst de bestandsnaam. Ik kan een verkeerd
bestand weghalen en het ontbrekende aanvullen zonder opnieuw te beginnen.
Een onbekend of dubbel aangeboden bestand wordt zichtbaar gemeld en nooit stil
meegenomen. Ik kan ook één broker bijwerken. Per deelnemende broker verwacht
AIMM één bestaande rekening, beide transactie-exports en hooguit één controle.
Een transactie-export met alleen een herkende kopregel telt als ontvangen.
Ik zie bij dat bestand dat het geen boekingen bevat.
Zonder controle zie ik dat de eindstand niet is getoetst.

## Rekening en periode

Per broker stelt AIMM de enige bestaande rekening voor. Bij meerdere kies ik zelf.
Ik zie alle betrokken bestandsnamen bij elkaar. In deze route bevestig ik in één
keer voor de getoonde groep dat elk bestand bij die rekening hoort. Ik bevestig
daarbij ook de exportperiode en de eventuele standdatum. Wijzig ik de groep,
rekening, periode of standdatum, dan vervalt die bevestiging. De bestaande controles
op overlap met andere rekeningen en tegenstrijdige brongegevens blijven gelden.

AIMM toont per bestand de gevonden boekingsdatums en gebruikt de exportperiode
uit de bron als die beschikbaar is. Ontbreekt die, dan stelt AIMM een periode
voor die alle boekingsdatums van de broker omvat. Vallen die in één kalenderjaar,
dan loopt het voorstel vanaf 1 januari van dat jaar tot en met 31 december
voor een afgesloten jaar of tot en met vandaag voor het lopende jaar.
Ontbreken bij die broker zowel de bronperiode als alle boekingsdatums,
dan loopt het voorstel van 1 januari van het lopende jaar tot en met vandaag.
Bij bevestiging zie ik dat dit voorstel een aanname is en vergelijk ik het
met de periode die ik bij de broker koos. Een bestandsnaam of de eerste en
laatste boeking bewijzen geen dekking. Ik kan de datums per broker corrigeren.
Een portefeuilleoverzicht dient hier altijd als eindcontrole op zijn eigen datum.
Bij een ontbrekende standdatum bevestig of corrigeer ik de voorgestelde einddatum.

## Controleren en bevestigen

Ik krijg één compact voorstel, per broker en rekening. Standaard zie ik alleen
nieuwe transacties samengevat per aandeel, gewijzigde posities met de verandering
en eindstand, en wat mijn aandacht vraagt. Een open aandeelkeuze valt hier op,
ook als AIMM op basis van een eerdere keuze een aandeel voorstelt. Een nieuw
dividend blijft zichtbaar zonder verandering van het aantal stukken. Ik zie
de uitkomst van elke eindcontrole.
Oude boekingen en aansluitende ongewijzigde posities nemen de lijst niet over.
Details zijn op verzoek beschikbaar. De bestaande keuzes voor aandelen en
noteringen en waarschuwingen blijven bereikbaar zonder de andere broker te verliezen.

Eén laatste bevestiging bewaart de getoonde wijzigingen samen. Annuleren bewaart
geen portefeuillewijzigingen. Bij een onvolledige selectie of verouderd voorstel
mag geen van beide rekeningen ongemerkt al bijgewerkt zijn. Ik zie wat ik moet
herstellen. Zijn er geen wijzigingen, dan zie ik dat zonder opnieuw te boeken.
Een herhaling telt niets dubbel.

Gebruik de [bestaande import](../.archive/csv-import-per-aandeel/spec.md)
en [eindcontrole](../.archive/portefeuille-eindstanden-controleren/spec.md).
Normalisatie herkent de bron, Analyse beslist over de wijzigingen, de applicatie
coördineert en Opslag bewaart. Rapportage toont de uitkomsten. Werk het
[ontwerp](../../../docs/ontwerp/design.md) bij. Houd de bestanden en persoonlijke
gegevens buiten Git, logboeken, gedeelde broncache en Duiding.

## Bronproef

Op `9d909f60` vraagt [CSV importeren](../../../frontend/app/csvimport.tsx)
vooraf om één broker. De [controle](../../../backend/aimm/app.py) behandelt
één rekening per voorstel. De monitor bood de zes oorspronkelijke jaarbestanden
van 2026 per broker aan zonder op te slaan. Beide lezers herkenden hun drie
bestanden en weigerden de drie van de andere broker. Beide eindstanden sloten
aan met nul nieuwe boekingen. De [DEGIRO-koppen](../../../docs/onderzoek/degiro-csv-bronproef.md)
missen rekening, periode en standdatum. De [ING-export](../../../docs/onderzoek/ing-csv-bronproef.md)
noemt de historische peildatum in de tabelkop, de transactie-exports bewijzen geen
eigen rekening. De monitor toetst de zes bestanden buiten de bouwomgeving.

## Acceptatietest eigenaar

1. Begin met eerdere boekingen voor hetzelfde aandeel (zelfde ISIN) bij beide brokers.
   Bij ING koos ik voor deze omschrijving eerder alleen dit aandeel. Zie de zes verwachte
   bestanden vóór selectie. Kies zes hernoemde CSV’s tegelijk in gemengde volgorde.
   Gebruik de bewezen kolommen en fictieve waarden. Laat een eerdere koop overlappen,
   voeg bij DEGIRO twee stukken toe aan drie en bij ING alleen een nieuw dividend
   met inhouding. Bij de nieuwe ING-regel zie ik de open keuze en bevestig ik het
   voorgestelde aandeel. Ik zie bij DEGIRO vijf stukken en bij ING het dividend.
   Beide controles sluiten aan. Na één laatste bevestiging staan bij dit aandeel
   alle eerdere boekingen, de nieuwe DEGIRO-koop en het ING-dividend elk precies
   één keer op de juiste rekening. Bij herhaling geen nieuwe boekingen.
2. Laat ING Geld weg en vervang het door een tweede DEGIRO-rekeningoverzicht.
   Beide problemen zijn herkenbaar. Herstel de selectie. Bij twee bestaande ING-rekeningen
   kies ik zelf. Een afwijkend aantal in de ING-stand blijft zichtbaar. Annuleer en
   controleer dat beide rekeningen gelijk blijven.
3. Werk alleen DEGIRO bij zonder portefeuilleoverzicht. Gebruik eerst twee fictieve
   exports met alleen de bekende kopregels. Ik zie beide als ontvangen zonder
   boekingen en herken 1 januari van dit jaar tot en met vandaag als aanname.
   Vervang alleen het rekeningoverzicht door een export over januari tot en met
   juni 2026 met een nieuw dividend in juni. Nu zie ik 1 januari tot en met
   31 december 2026 als aanname. Corrigeer na bevestiging de einddatum naar
   30 juni 2026. Ik moet de groep opnieuw bevestigen. Ik zie dat de eindcontrole
   ontbreekt en kan het dividend boeken.
