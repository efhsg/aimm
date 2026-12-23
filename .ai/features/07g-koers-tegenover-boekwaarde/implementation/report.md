# Stap 07g — Koers tegenover boekwaarde bij banken en verzekeraars: verslag

## Resultaat

Bij een bank of verzekeraar toont **Prijs** drie tegels: koers / boekwaarde, rendement op boekwaarde en koers / winst. **Bekijk bedragen**
volgt de berekening met **Herkomst** per bedrag. Bank of America is volledig te berekenen. Bij ING en NN Group staat alleen koers / winst vast:
hun XBRL bewijst niet dat er één soort aandelen is en niet dat het hele eigen vermogen van gewone aandeelhouders is.

| Beslissing | Plaats |
|---|---|
| Welk eigen vermogen en welke winst aan gewone aandeelhouders toekomen, met grens en reden | `backend/aimm/normalisatie/boekwaarde.py`, aangeroepen door het model van banken en dat van verzekeraars |
| Welke standaardbegrippen gewoon, preferent of immaterieel zijn | groep `gedeeld.boekwaarde` in beide koppeltabellen |
| Winst per aandeel, aantal en soort | `backend/aimm/normalisatie/per_aandeel.py`, verplaatst uit het model van ondernemingen |
| Welk 10-K met bijlagen bij de levering hoort | `bijlagen` in `backend/aimm/normalisatie/__init__.py` |
| Verhoudingen, "minstens", "hoogstens" en open | `backend/aimm/analyse/boekwaarde.py` |
| Beurswaarde, rekendag en wanneer preferente aandelen het bewijs van één soort niet breken | `_boekwaarde` in `backend/aimm/analyse/prijs.py` |
| Tegels en bedragen | `frontend/app/boekwaarde.tsx`; gedeelde rijen en bronnen in `prijstabel.tsx` |

Elk bedrag staat op eigen bewijs. Een ontbrekend of tegenstrijdig bedrag opent alleen de uitkomsten die ervan afhangen.

README, [ontwerp](../../../../docs/ontwerp/design.md) en roadmap zijn bijgewerkt.

## Bewijs

**Vastgelegde koersen van 21 december 2026**, met leveringen uit de broncache en de los opgehaalde 10-K-bijlagen, zonder netwerk.
Bedragen in miljoenen:

| Onderneming | Boekwaarde | Winst | Koers / boekwaarde | Zonder goodwill e.d. | Rendement | Op de koers | Koers / winst |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bank of America | 303.243 − 25.992 = 277.251 | 29.055 | 1,2 | 1,6 | 10,5% | 9,0% | 12,3 |
| Progressive | 30.323 | 11.308 | open | niet gemeld | 37,3% | open | 11,7 |
| ING | hoogstens 49.698 | hoogstens 6.327 | open | open | open | open | 12,6 |
| NN Group | hoogstens 19.078 | hoogstens 1.188 | open | open | open | open | 19,5 |

Met een in de proef aangenomen bewijs van één soort aandelen wordt koers / boekwaarde bij Progressive 4,3, bij ING minstens 1,5 en bij NN Group minstens 1,1.

**Precies één keer afgetrokken.** De soort blijkt uit een standaardbegrip in de rekenrelaties, of uit een kolom van het verloop van het eigen vermogen.
Beide bronnen kunnen hetzelfde instrument melden; daarom telt alleen de volledigste. Een gelijk bedrag, een sluitende optelling
of een ontbrekende mutatie bewijst geen soort.

- **Bank of America 2025**: de standaardkolom `us-gaap:PreferredStockMember` van `StockholdersEquity` meldt 25.992. De onderdelen buiten de gewone
  standaardbegrippen zijn samen ook 25.992. Er blijft dus niets onbekends over en 277.251 staat vast.
- **ABN AMRO 2025** (`abn-2025-12-31-1-en`): 27.040 − 3.233 = 23.807 miljoen EUR. De kolommen tellen samen op tot 27.040, wat de opname bewijst. De soort volgt
  uit 2024. De hele gemelde `ifrs-full:IssueOfEquity` van 1.488 staat in deze kolom, met uitdrukkelijk nul bij aandelenkapitaal en agio. De inkoop van
  gewone aandelen verlaagt in dat jaar het aandelenkapitaal wel, met 33. Dat kapitaal volgt dus het aantal gewone aandelen, en een gewone uitgifte
  had het verhoogd. De kolom kent verder alleen aflossing en overboekingen, geen resultaat of dividend.
- **Een deels uitgesplitste gewone uitgifte** (vermogen 100, reserve 20, uitgifte 10 waarvan 2 in de reserve, beurswaarde 120): geen aftrek,
  koers / boekwaarde minstens 1,2.
- **Sampo 2025**: hoogstens 8.092, zonder aftrek. `ProceedsFromIssuingOtherEquityInstruments` zegt niet wat "andere" instrumenten zijn, en
  de uitgifte in de kolom (298) is niet het gemelde totaal (293).
- **Een aparte reserve van hetzelfde bedrag** (100 = 60 gewoon + 20 preferent + 20 onbekend): één aftrek, boekwaarde hoogstens 80
  en bij beurswaarde 120 minstens 1,5.

De boekwaarde van ABN AMRO blijft "hoogstens", omdat andere eigen begrippen in de opbouw geen soort vermogen bewijzen.
HSBC zit niet in de broncache.

**Grensgevallen op echte leveringen**

| Geval | Uitkomst |
|---|---|
| NN Group met een toegevoegd tegenstrijdig eigen vermogen van 15.000, vooraan en achteraan gelezen | Beide keren blijft de boekwaarde open met de tegenspraak als reden. De winst blijft hoogstens 1.188 |
| NN Group met een toegevoegde tegenstrijdige winst, beide volgordes | Alleen de winst gaat open. De boekwaarde blijft hoogstens 19.078 |
| Santander, dat geen eigen vermogen van de aandeelhouders als bedrag meldt | De winst van hoogstens 14.101 blijft staan. Het rendement op de koers blijft open door de controle op het aantal aandelen |
| Bank of America zonder `_cal.xml` en `.xsd` | Boekwaarde hoogstens 277.251, met de melding dat bijlagen ontbreken en de link naar **Opnieuw ophalen** |

**Ontbrekend XBRL-bewijs**

| Onderneming | Wat ontbreekt |
|---|---|
| Progressive | Een aantal van nul preferente aandelen op of na het verslageinde. De boekwaarde staat wel vast: elk onderdeel is een standaardbegrip voor gewone aandeelhouders |
| ING | Eén soort aandelen; de soort achter het eigen begrip voor kapitaal en agio samen (17.147); de vergoeding op andere instrumenten |
| NN Group | Eén soort aandelen; een uitsplitsing van 19.078 in rekenrelaties; de soort van de mutatie van −86. De leningen van 1.984 staan buiten 19.078 en zijn niet afgetrokken |
| Santander | Het eigen vermogen van de aandeelhouders zelf als bedrag. Koers / boekwaarde en rendement op boekwaarde blijven open |

- **Echte app.** Bank of America toonde eerst de melding en de link. Na **Opnieuw ophalen** voor Bank of America en Progressive kwamen de bijlagen mee.
  Met de live koers van 22 december 2026 (46,53 USD) staat er 1,2 · 10,5% · 12,2. Bank of America, ING, NN Group en Progressive passen op 390 px.
  Met in de browser weggelaten boekwaarde toont Bank of America nog steeds 9,0% op de koers, de winst en koers / winst.
- **Verder gelijk.** Alle reguliere ondernemingen onder de 32 noteringen in de broncache geven dezelfde uitkomst van Prijs als de startversie. Verdienkracht is bij alle 32
  gelijk. Buiten de vergelijking vallen versienummers en de vermelde tabelregel.
- **Wisselkoers.** Nagebootst met een notering in GBP: zonder wisselkoers van de laatste dag geldt de laatste dag met beide koersen.
- **Controles.** `check.sh` met 240 tests en typecheck, `architectuur.sh` zonder schendingen en `opslagcontrole.sh` met 33 van 33 leveringen zijn groen.

Vijf nieuwe tests bewaken de aftrek, het bewijs uit een uitgifte, tegenstrijdige feiten in elke leesvolgorde, de richting van de grenzen en het rendement op de koers zonder
boekwaarde. Een fout in de eerste vier geeft een aannemelijk maar verkeerd getal.

## Keuzes

- **`IssuedCapital` bewijst geen gewoon aandelenkapitaal.** IFRS kent daarvoor `IssuedCapitalOrdinaryShares`. Het algemene begrip telt alleen als
  07 één soort aandelen bewijst. Daardoor blijven de Europese banken en verzekeraars uit de broncache "hoogstens". Wil Erwin hier meer uitkomsten,
  dan is het toestaan van tekst uit het jaarverslag als bewijs voor deze stap de eenvoudigste weg.
- **De −86 van NN Group is niet afgetrokken.** De verankering zegt "andere uitkering aan eigenaren", niet waarop. De spec noemt hiervoor hoogstens 1.188.
- **De winst van de moedermaatschappij is zonder gemelde vergoeding altijd "hoogstens".** Een begin- en eindbalans zonder andere instrumenten sluit
  niet uit dat er in het jaar een is afgelost. De spec staat bewijs via het verloop over het hele jaar toe. Geen levering in de broncache
  biedt dat, dus die route is niet gebouwd. Een rechtstreeks bedrag voor gewone aandeelhouders staat wel vast.

## Resterende risico's

- Een uitgifte van gewone aandelen die al is betaald maar op de balansdatum nog niet is geplaatst, kan aandelenkapitaal en agio op nul laten. Staat zij
  in een eigen kolom, dan kan die ten onrechte als ander instrument tellen. In de broncache komt dat niet voor.
- De strenge bewijsregel mist instrumenten zoals dat van Sampo. De boekwaarde blijft dan een juiste, maar ruimere bovengrens.
- Amerikaanse banken die `AdditionalPaidInCapital` zonder soort melden, blijven bij preferente aandelen "hoogstens".
- Er is geen architectuurconflict gevonden.
