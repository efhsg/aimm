# Roadmap AIMM

AIMM helpt de belegger de kwaliteit van de onderneming en de prijs van het aandeel
te beoordelen en vervolgens een eigen investeringsbeslissing te nemen.

**Beschikbaar tot en met 06.** In Mijn aandelen kiest de belegger een notering.
Verdienkracht laat over vijf of tien boekjaren zien hoe de marge of kostenratio en het
kapitaalrendement zich ontwikkelen, voor zover de bronnen dat toelaten.
Reguliere ondernemingen, banken en verzekeraars hebben elk hun eigen maatstaven.
Bij reguliere ondernemingen volgt de belegger ook de weg van groepswinst naar vrije kasstroom.

**Klaar voor de bouw: 09.** De spec is geaccepteerd. 09a staat op `main`. 07 en 08 zijn nog niet
gebouwd. De volgorde daarna is een voorstel. Na elke stap
kiest de belegger wat volgt aan de hand van vier vragen over het resultaat op het scherm.

- Wat weet ik nu dat ik eerder niet wist?
- Kan ik de uitkomst begrijpen en herleiden tot de bron?
- Welke conclusie kan ik al trekken en welke nog niet?
- Welke onzekerheid beïnvloedt mijn oordeel het meest?

## Eerst de winst toetsen en de prijs zichtbaar maken

| Stap | Vraag van de belegger | Wat ik op het scherm kan beoordelen |
|---|---|---|
| 06 · Winstkwaliteit | Hoeveel van de groepswinst zie ik terug in kas en waardoor verandert dat? | Ik volg de weg van groepswinst via operationele kasstroom naar [vrije kasstroom](theorie/ondernemingen/doel-en-gegevens.md#historische-vrije-kasstroom), per jaar en opgeteld over vergelijkbare jaren. Aandelenbeloning staat apart. Ik zie wat investeringen, leases en betaalde leningrente verklaren. |
| 07 · Huidige prijs | Hoeveel keer de jaarwinst per gewoon aandeel betaal ik vandaag? | Ik zie de koers met datum en valuta, de beurswaarde op basis van de actuele aandelenstand en de koers-winstverhouding op basis van de historische winst per aandeel met winstperiode. Bij verlies zie ik het verlies per aandeel. Of de prijs aantrekkelijk is, beoordeel ik bij stap 14. |

## Hoe houdbaar is de verdienkracht?

| Stap | Vraag van de belegger | Wat ik op het scherm kan beoordelen |
|---|---|---|
| 08 · Klant en concurrentie | Waarom kiezen klanten dit bedrijf en blijven ze dat doen? | Ik zie wat klanten waarderen, welk alternatief ze hebben en wat hun gedrag daarover laat zien. Bij bewijs en tegenbewijs kan ik de passage in het jaarverslag terugvinden. |
| 09 · Groei en herinvestering | Wat kost groei en wat levert ze op? | Ik vergelijk de investeringen en het extra werkkapitaal die aan groei zijn toe te schrijven met de latere ontwikkeling van de operationele winst. Ik zie wat ik over het rendement kan zeggen als opbrengsten vertraagd komen of onderhoud en groei moeilijk te scheiden zijn. |
| 10 · Weerbaarheid | Hoe goed ving het bedrijf eerdere tegenvallers op? | Ik zie kas, volledige bruto schuld inclusief leases en rentedekking door de jaren heen. Bij een onvolledige schuldopgave zie ik wat ontbreekt en welke andere conclusies standhouden. |
| 11 · Kapitaalallocatie | Hoeveel van de groei komt bij mij als aandeelhouder terecht? | Ik vergelijk de groei van de totale vrije kasstroom met die per aandeel. Ik zie het dividend per aandeel. De aantallen ingekochte en uitgegeven aandelen laten zien in hoeverre inkoop verwatering compenseerde. Een oordeel over de inkoopprijs vereist een waardering. |
| 12 · Kwaliteitsoordeel | Hoe sterk is deze onderneming en wat kan dat oordeel veranderen? | Een onderbouwde conclusie die klantvoordeel verbindt met rendement, kas en weerbaarheid, met het sterkste tegenbewijs. Ik zie apart hoe stevig het bewijs voor dat oordeel is. |

## Fundament onder de volgende stappen

Stap 09 vraagt nieuwe begrippen voor afschrijvingen, stap 10 en 11 nieuwe begrippen zoals
schuld, leases en aandelen. Die moeten voor EU- en VS-aandelen werken zonder uitzondering per onderneming.
Daarom komen 09a tot en met 09d vóór 10. Werk dat een stap niet zelf afrondt, krijgt hier een eigen stap.

| Stap | Waarom voor de belegger | Wat ik kan controleren |
|---|---|---|
| 09a · [Architectuurbewaking](../.ai/features/.archive/09a-architectuurbewaking/spec.md) | Ik zie of elk bedrag via standaardbegrippen en de opbouw van de publicatie loopt, niet via regels op naam. | `sh scripts/architectuur.sh` meldt per schending regel, bestand, gevonden tekst en uitleg. De uitvoer op de commit waarmee 09a op `main` komt, is de nulmeting. Gebouwd: op `ae885ea` telt die 485 schendingen (A3 305, A4 180). |
| 09b · [Lezers](../.ai/features/.archive/09b-lezers/spec.md) | Alle bronbestanden worden op één plek gelezen. Mijn cijfers blijven exact gelijk. | Buiten de modelcode meldt A4 niets meer, en in `lezers/` meldt A3 niets. Een vergelijking toont per onderneming gelijke jaarcijfers en analyses. Gebouwd: op `a78af1a` telt de nulmeting van 09c 370 schendingen (A3 293, A4 77). |
| 09c · [Koppeltabellen](../.ai/features/.archive/09c-koppeltabellen/spec.md) | Welk standaardbegrip bij welk AIMM-begrip hoort, staat in tabellen per grondslag. Mijn cijfers blijven exact gelijk. | A5 meldt 0 en A3 meldt alleen nog naamregels. Een vergelijking toont per onderneming gelijke jaarcijfers en analyses. Gebouwd: op `306dfdd` telt de nulmeting van 09d 93 schendingen (A3 17, A4 76). |
| 09d · [Naamregels](../.ai/features/.archive/09d-naamregels/spec.md) | Een extensiebegrip telt alleen via verankering of rekenrelaties, nooit op naam. | `sh scripts/architectuur.sh` geeft status 0 op de dan actuele `main`. Elk verschoven of open bedrag is per onderneming en jaar verantwoord met bronbewijs. Daarna blokkeert `scripts/check.sh` een nieuwe schending. Spec in concept. |
| 09e · Herkomst per bedrag | Bij elk bedrag zie ik waar het vandaan komt: AIMM-begrip, tabelregel, XBRL-feit en de vindplaats in het jaarverslag. | Elk bedrag in Verdienkracht klapt uit tot dat pad, met de leesbare naam uit de taxonomie en een link die het feit in het jaarverslag toont. Nog geen spec. |

**Voor de spec van 09d.** Besluiten uit [notitie 973](http://localhost:8503/note/view?id=973&p=36) van 19 december 2026:

- Een begrip zonder analyse in het rekenkader van zijn model vervalt. Dat gebeurt in 09d, niet in 09c,
  omdat 09c exact gelijke uitkomsten belooft.
- De acceptatie meet aan de bronproeven, inclusief open bedragen: Shell, Ahold Delhaize, GPC en Apple,
  ING en de verzekeraars uit de EU en de VS. Bij elk bedrag staat de tabelregel of strategie, of de reden
  dat het open blijft.
- Na de merge van 09d, door Erwin buiten de Loop: `scripts/check.sh` blokkeert een schending, en de Loop krijgt een aparte refactorstap. Die draait
  alleen bij een falende architectuurcontrole, verandert geen uitkomst van de bronproeven, wijzigt geen
  controle, tabellen of tests, en stuurt een inhoudelijke schending met reden terug naar Build.
- Ga vooraf na of Shell (vermengde baten) zonder naamregel als open bedrag uitkomt, en verifieer de bron
  van Hoffman, *Fundamental Accounting Concepts*.
- De tabellen van 09c groeperen naar codebestand, niet naar AIMM-begrip. Daardoor staat bijvoorbeeld
  `us-gaap:NetIncomeLoss` zes keer in de tabel. Orden ze in 09d per begrip.
- Bij SEC-assen en -leden is niet per publicatie gecontroleerd of `us-gaap:` of `srt:` klopt.
- Een extensie telt alleen via verankering of rekenrelaties. De presentatie bepaalt alleen de structuur
  (besluit 19 december 2026, CLAUDE.md). Een post die de code nu op positie indeelt, blijft open
  zonder rekenrelatie; de acceptatie meet hoeveel bedragen dat raakt.

**Voor de spec van 09e.** Onderzoek eerst:

- Of de iXBRL-viewer van Arelle (gebruikt door filings.xbrl.org voor ESEF) en de Inline XBRL Viewer van
  de SEC met een link rechtstreeks één feit tonen, en hoe die link eruitziet.
- Of de IFRS- en US GAAP-taxonomie labels leveren die AIMM kan tonen, ook in het Nederlands.
- Hoe ver de link reikt bij SEC-bedragen: Companyfacts geeft geen identificatie per feit. Misschien is
  dan de volledige indiening nodig.
- Welk patroon Fiscal.ai en edgartools gebruiken om een gestandaardiseerd bedrag aan de oorspronkelijke
  post te koppelen ([onderzoek](onderzoek/normalisatie-aandelenanalyse.md)).

Normalisatie legt per bedrag de tabelregel en de vindplaats van het feit vast; rapportage toont ze.
Een overzicht van de koppeltabellen zelf volgt pas als 09d ze per AIMM-begrip heeft geordend.

**Open.**

- Sampo en Tryg hebben ESEF-jaarcijfers ([bronproef](theorie/verzekeraars/rekenkader.md#europese-bronproef)),
  maar AIMM toont er geen. De reden is nog onbekend. Tot een herstel bewijst alleen NN Group de
  Europese verzekeraars in de proefset.

## Wat veronderstelt de koers?

| Stap | Vraag van de belegger | Wat ik op het scherm kan beoordelen |
|---|---|---|
| 13 · Reverse DCF | Welke groei of marge vraagt de koers? | Ik zie de onderbouwing van de kapitaalkosten en welke prestatie bij de overige aannames de koers verklaart. Ik vergelijk die met de historie en zie of de benodigde groei financierbaar is. |
| 14 · Economische waarde en prijsoordeel | Is de koers verdedigbaar gezien wat het bedrijf kan waarmaken? | In hetzelfde model vergelijk ik de koersvereiste met mijn onderbouwde scenario’s en hun economische waarde. Ik zie of de financiering sluit en hoe minder concurrentievoordeel de duurzame winst, het rendement op nieuwe investeringen en het prijsoordeel beïnvloedt. |

## Wat past bij mij?

| Stap | Vraag van de belegger | Wat ik op het scherm kan beoordelen |
|---|---|---|
| 15 · Persoonlijke prijsgrenzen | Welk rendement mag ik bij deze koers en mijn horizon verwachten? | Het jaarrendement bij de huidige koers uit de gewogen ontvangsten van vier scenario’s, mijn koop- en houdgrens en de modelzone. De verkoopprijs op mijn horizon staat apart van de economische waarde vandaag. |
| 16 · Positiegrootte | Hoe groot mag mijn belang zijn als het tegenzit? | Het verlies in het gekozen stressscenario en de maximale positie bij mijn verliesbudget en concentratiegrens. Vul ik mijn huidige belang in, dan zie ik hoeveel ruimte resteert of hoeveel ik boven de grens zit. |
| 17 · Beslissing | Wat besluit ik en wanneer heroverweeg ik dat? | Bij mijn keuze leg ik de dragende verwachting vast en welke waarneembare verandering aanleiding geeft om die opnieuw te toetsen, bijvoorbeeld een daling van de marge onder een gekozen grens. |

## Afbakening

Begin bij reguliere ondernemingen. Gebruik de [bestaande definities](theorie/ondernemingen/doel-en-gegevens.md)
en het [rekenkader](theorie/ondernemingen/rekenkader.md). De eerste prijsstap vraagt om
een definitie van prijs, winstbasis en actualiteit. Werk de waarderingsaannames uit bij stap 13.
Voor [banken](theorie/banken/rekenkader.md) en [verzekeraars](theorie/verzekeraars/rekenkader.md)
blijft Verdienkracht beschikbaar. Breid per vraag uit zodra de maatstaf voor dat bedrijfsmodel past.

Volgens het [kwaliteitskader](theorie/kwaliteitskader.md) blijven kwaliteit, prijs en
persoonlijke keuze afzonderlijk herkenbaar. Bij elke uitkomst kan de belegger de
bron en periode terugvinden en zien wat ontbreekt en welke conclusie standhoudt.
