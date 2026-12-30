# Het bankmodel achter de strategie-interface

**Status:** concept · [roadmap](../../../docs/roadmap.md#architectuur-bekende-afwijkingen)

## Resultaat

**Blijft elke bank precies gelijk, en past een bank met een andere presentatie er straks bij als een nieuw
onderdeel?**

Het bankmodel leidt de bedrijfskosten van een Europese bank af in één functie met twee takken, elk voor een eigen
presentatiewijze. De architectuur vraagt daarvoor strategieën achter één interface, zoals bij ondernemingen.

Straks is elke presentatiewijze van een bank een eigen strategie met één ingang. Het model vraagt ze in een vaste
volgorde en gebruikt de eerste die de publicatie eenduidig onderbouwt.

Voor mij blijft alles gelijk: de jaarcijfers, de kostenratio, de herkomst en de redenen van elke bank.

Dit berust op de [bronproef](bronproef.md): vijf banken in de gedeelde broncache met drie presentatiewijzen.

## Wat ik zie

- **Verdienkracht en Prijs van Bank of America zijn gelijk aan de startversie.**
- **Voeg ik later ING, ABN AMRO, Nordea of Santander toe, dan zie ik dezelfde jaarcijfers en herkomst** als de
  startversie zou tonen.

## Afspraken

- **Normalisatie blijft eigenaar; alleen de opbouw wijzigt.** De voorwaarden waaronder een totaal past of kosten
  worden afgeleid, blijven inhoudelijk gelijk. Ze verhuizen naar een strategie per presentatiewijze.
- **Eén interface.** Elke strategie heeft één ingang met de naam van haar module, en alle ingangen zijn met dezelfde
  argumenten aan te roepen, zoals de architectuurcontrole het bij ondernemingen eist. De aanroeper bepaalt de volgorde.
- **De reeks blijft gelijk**, ook de naam van de strategie in de herkomst en elke reden. Past dat niet bij de nieuwe
  opbouw, dan gaat de gelijke reeks voor en meldt de bouwer het.
- **Een extensiebegrip telt alleen via de verankering of de rekenrelaties**, zoals nu. Er komt geen regel per bank.
- **De architectuurcontrole bewaakt de nieuwe opbouw.** De bouwer zet de nieuwe map bij de verplichte
  strategiemappen in `scripts/architectuur/regels.toml` en wijzigt daar verder niets. Dat bestand is beschermd: de
  lus vraagt daarvoor een besluit van de eigenaar.
- Er komt geen nieuwe test tenzij een ernstig risico anders onopgemerkt blijft. De vergelijking op de vaste lijst is
  het bewijs.

## Bronproef

De volledige [bronproef](bronproef.md) van 30 december 2026 leest de lijst `loop-65` op `6ea63ef`.

| Vraag | Uitkomst |
|---|---|
| Hoeveel banken heeft de broncache? | Vijf: ING, ABN AMRO, Nordea en Santander uit ESEF, Bank of America uit SEC. |
| Welke presentatiewijzen komen voor? | Het kostentotaal staat er rechtstreeks (ABN AMRO, Nordea), het bevat de kredietlast (ING), of beheerskosten en afschrijvingen staan los (Santander). |
| Waar staat dat nu? | In `_passend` en in de twee takken van `_afleiding` in `banken.py`. |
| Wat bewaakt de opbouw? | Niets: de architectuurcontrole eist alleen bij ondernemingen een strategiemap. |

## Acceptatietest eigenaar

1. `sh scripts/vergelijk.sh <startcommit> loop-65 6ff48256e093c5b4eb25339391db2c4c37bacb023ad436536857ff88615cbdcd`
   meldt "alles gelijk" voor alle twintig leveringen. De uitvoer noemt ING, ABN AMRO, Nordea, Santander en Bank of
   America. De startcommit is `main` bij de start van de bouw.
2. Het cijferpakket van **Verdienkracht** en **Prijs** van Bank of America (`BAC.US`) over 5 en 10 jaar is per cijfer
   gelijk aan de startversie.
3. Elke strategie doet ertoe: haal in een proefkopie van de code de strategie weg die de kosten van ING afleidt. Dan
   mist ING precies de bedrijfskosten, met de bestaande reden, en blijven de andere vier banken gelijk. Herhaal dit
   voor de strategie van Santander.
4. De volgorde doet er niet toe voor deze vijf: keer in een proefkopie de volgorde van de strategieën om; de
   vergelijking uit stap 1 blijft "alles gelijk". Klopt dat niet, dan noemt het bouwverslag welke bank op de volgorde
   leunt en waarom die volgorde de juiste is.
5. `sh scripts/architectuur.sh` slaagt met de nieuwe strategiemap bij `verplicht` in `regels.toml`. Haal in een
   proefkopie één strategie uit die map weg tot er één over is; dan meldt de controle een schending.
6. Het bouwverslag noemt per bank welke strategie haar inkomsten en kosten levert.

## Buiten deze stap

- **De foutafhandeling van het bankmodel**, die vier soorten fouten als "geen bruikbare jaarcijfers" meldt. Zie de
  bronproef, "Wat bewust niet wordt gedaan".
- **Verzekeraars en de SEC-route van een bank.**
- **Een naam per strategie in de herkomst.**
- **Beslisregels in de applicatie.** Nagelezen op 30 december: een algemene verhuizing is niet gerechtvaardigd. Het
  ene geval met gevolg voor de belegger staat in het
  [bugfixrapport](../../bugfix/.archive/onleesbare-levering-met-bewijs/report.md).
