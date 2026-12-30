# Het bankmodel achter de strategie-interface

**Status:** accepted · [roadmap](../../../../docs/roadmap.md#architectuur-bekende-afwijkingen)

## Resultaat

**Blijft elke bank precies gelijk, en past een bank met een andere presentatie er straks bij als een nieuw
onderdeel?**

Voor de bedrijfskosten van Europese banken toetst het bankmodel nu een rechtstreeks gerapporteerd totaal
en kent het twee afleidingen in één functie. Straks heeft elk van die drie presentatiewijzen een eigen
strategie achter één interface. Het model doorloopt de strategieën in vaste volgorde en gebruikt de eerste
die de publicatie eenduidig onderbouwt. Alleen als een passend kostentotaal ontbreekt, komt een afleiding
in aanmerking.

Het model blijft het inkomstentotaal afzonderlijk bepalen. Blijven de bedrijfskosten open, dan blijven
onderbouwde inkomsten staan en omgekeerd.

Voor mij blijft alles gelijk: de jaarcijfers, de kostenratio, de herkomst en de redenen van elke bank.

De architectuurcontrole vereist ook voor banken een strategiemap. De bouwer werkt het schone
architectuurvoorbeeld bij zodat het aan diezelfde regel voldoet.

Dit berust op de [bronproef](bronproef.md): vijf banken in de gedeelde broncache met drie presentatiewijzen.

## Wat ik zie

- **Verdienkracht en Prijs van Bank of America blijven bij dezelfde invoer gelijk aan de startversie.**
- **Voeg ik later ING, ABN AMRO, Nordea of Santander toe, dan zie ik dezelfde jaarcijfers en herkomst** als de
  startversie zou tonen.

## Afspraken

- **Normalisatie blijft eigenaar.** Alle voorwaarden blijven inhoudelijk gelijk. Alleen de keuze van het
  kostentotaal en de twee afleidingen verhuizen naar de strategieën.
- **Eén interface.** Elke strategie heeft één ingang met de naam van haar module, en alle ingangen zijn met dezelfde
  argumenten aan te roepen, zoals de architectuurcontrole het bij ondernemingen eist. De aanroeper bepaalt de volgorde.
- **De reeks blijft gelijk**, ook de naam van de strategie in de herkomst en elke reden. Past dat niet bij de nieuwe
  opbouw, dan gaat de gelijke reeks voor en meldt de bouwer het.
- **Een extensiebegrip telt alleen via de verankering of de rekenrelaties**, zoals nu. Er komt geen regel per bank.
- **De architectuurcontrole bewaakt de nieuwe opbouw.** De bouwer zet de nieuwe map bij de verplichte
  strategiemappen in `scripts/architectuur/regels.toml` en wijzigt in dat bestand verder niets. Erwin heeft
  deze wijziging en de bijbehorende aanpassing van `scripts/architectuur/voorbeelden/schoon` goedgekeurd.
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
2. Gebruik voor beide versies dezelfde opgeslagen prijsgegevens. Elke versie normaliseert de levering van Bank of
   America zelf opnieuw en gebruikt geen opgeslagen jaarcijfers van de andere versie. Het cijferpakket van
   **Verdienkracht** en **Prijs** van Bank of America (`BAC.US`) over 5 en 10 jaar is per cijfer gelijk aan de
   startversie.
3. Laat in een proefkopie telkens één kostenstrategie weg: haal haar alleen uit de volgorde van de aanroeper, zonder
   andere code te wijzigen. Bij de ene afleiding treft dat alleen ING, bij de
   andere alleen Santander en bij het rechtstreekse totaal alleen ABN AMRO en Nordea. In de jaarcijfers die
   op de weggelaten strategie steunen, ontbreken dan alleen de bedrijfskosten. Bij ING, ABN AMRO en Nordea
   blijft de bestaande onzekerheidsreden bij de jaarcijfers staan. Bij Santander ontbreekt een gemeld
   kostentotaal en daarmee ook een reden bij de jaarcijfers. De analyse meldt dan dat de bedrijfskosten ontbreken.
   De inkomsten, de overige jaren en de andere banken blijven gelijk.
4. De volgorde doet er niet toe voor deze vijf: keer in een proefkopie diezelfde volgorde van de aanroeper om; de
   vergelijking uit stap 1 blijft "alles gelijk". Klopt dat niet, dan noemt het bouwverslag welke bank op de volgorde
   leunt en waarom die volgorde de juiste is.
5. Met de nieuwe strategiemap bij `verplicht` in `regels.toml` slagen zowel `sh scripts/architectuur.sh`
   als `sh scripts/architectuur.sh scripts/architectuur/voorbeelden/schoon`. Laat in een proefkopie van
   het project één strategie in die map over. Dan meldt de controle een schending.
6. Het bouwverslag noemt per Europese bank het gebruikte inkomstentotaal en de kostenstrategie.
   Bij Bank of America levert de SEC-koppeltabel beide bedragen.

## Buiten deze stap

- **De foutafhandeling van het bankmodel**, die vier soorten fouten als "geen bruikbare jaarcijfers" meldt. Zie de
  bronproef, "Wat bewust niet wordt gedaan".
- **Verzekeraars en de SEC-route van een bank.**
- **Een naam per strategie in de herkomst.**
- **Beslisregels in de applicatie.** Nagelezen op 30 december: een algemene verhuizing is niet gerechtvaardigd. Het
  ene geval met gevolg voor de belegger staat in het
  [bugfixrapport](../../../bugfix/.archive/onleesbare-levering-met-bewijs/report.md).
