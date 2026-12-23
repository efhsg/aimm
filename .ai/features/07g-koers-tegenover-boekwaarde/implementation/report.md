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

**Precies één keer afgetrokken in ESEF.** HSBC zit niet in de broncache. Gebruikt zijn:

- **ABN AMRO 2025** (`abn-2025-12-31-1-en`): `EquityAttributableToOwnersOfParent` 27.040 − 3.233 = 23.807 miljoen EUR. De rekenrelatie (+1) bewijst
  de opname. Dat het geen gewoon aandeel is, volgt uit het verloop van het eigen vermogen: de kolom met eindbedrag 3.233 bevat de hele
  `ifrs-full:IssueOfEquity` van 2024, terwijl aandelenkapitaal en agio eigen kolommen zonder uitgifte hebben. De naam van het eigen begrip telt niet.
- **Sampo 2025**: 8.092 − 298 = 7.794 miljoen EUR. Die kolom meldt `ifrs-full:ProceedsFromIssuingOtherEquityInstruments`.

Beide boekwaarden blijven "hoogstens", omdat andere eigen begrippen in de opbouw geen soort vermogen bewijzen.

**Ontbrekend XBRL-bewijs**

| Onderneming | Wat ontbreekt |
|---|---|
| Progressive | Een aantal van nul preferente aandelen op of na het verslageinde. De boekwaarde staat wel vast: elk onderdeel is een standaardbegrip voor gewone aandeelhouders |
| ING | Eén soort aandelen; de soort achter het eigen begrip voor kapitaal en agio samen (17.147); de vergoeding op andere instrumenten |
| NN Group | Eén soort aandelen; een uitsplitsing van 19.078 in rekenrelaties; de soort van de mutatie van −86. De leningen van 1.984 staan buiten 19.078 en zijn niet afgetrokken |
| Santander | Het eigen vermogen van de aandeelhouders zelf als bedrag. Beide verhoudingen met de boekwaarde blijven open |

- **Echte app.** Bank of America toonde eerst de melding en de link. Na **Opnieuw ophalen** voor Bank of America en Progressive kwamen de bijlagen mee.
  Met de live koers van 22 december 2026 (46,53 USD) staat er 1,2 · 10,5% · 12,2. Bank of America en ING zijn op 390 px bekeken, zonder overloop.
- **Verder gelijk.** Alle reguliere ondernemingen onder de 32 noteringen in de broncache geven dezelfde uitkomst van Prijs als de startversie. Verdienkracht is bij alle 32
  gelijk. Buiten de vergelijking vallen versienummers en de vermelde tabelregel.
- **Wisselkoers.** Nagebootst met een notering in GBP: zonder wisselkoers van de laatste dag geldt de laatste dag met beide koersen.
- **Controles.** `check.sh` met 230 tests en typecheck, `architectuur.sh` zonder schendingen en `opslagcontrole.sh` met 33 van 33 leveringen zijn groen.

Twee nieuwe tests bewaken de aftrek en de richting van de grenzen: een fout daarin geeft een aannemelijk maar verkeerd getal.

## Keuzes

- **`IssuedCapital` bewijst geen gewoon aandelenkapitaal.** IFRS kent daarvoor `IssuedCapitalOrdinaryShares`. Het algemene begrip telt alleen als
  07 één soort aandelen bewijst. Daardoor blijven de Europese banken en verzekeraars uit de broncache "hoogstens". Wil Erwin hier meer uitkomsten,
  dan is het toestaan van tekst uit het jaarverslag als bewijs voor deze stap de eenvoudigste weg.
- **De −86 van NN Group is niet afgetrokken.** De verankering zegt "andere uitkering aan eigenaren", niet waarop. De spec noemt hiervoor hoogstens 1.188.
- **Een eigen begrip van een Amerikaanse bank telt als preferent als het bedrag precies gelijk is** aan dat van een standaardbegrip voor preferente aandelen
  op dezelfde datum in hetzelfde verslag. Zo telt de 25.992 van Bank of America.

## Resterende risico's

- De herkenning via een uitgifte in één kolom kan misgaan als een onderneming gewone aandelen uitgeeft in een eigen fonds naast een ongewijzigd
  aandelenkapitaal en agio. In de broncache komt dat niet voor.
- Amerikaanse banken die `AdditionalPaidInCapital` zonder soort melden, blijven bij preferente aandelen "hoogstens".
- Er is geen architectuurconflict gevonden.
