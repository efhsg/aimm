# Loop #71 · Waarom de omzetkeuze negen herstelrondes kostte

21 december 2026 · [AIMM #71](http://localhost:8503/template-chain-run/detail?id=666&p=36) · [Specificatie 09g](../../.ai/features/.archive/09g-bedrijfsresultaat/spec.md) · [Bouwverslag en runspoor](../../.ai/features/.archive/09g-bedrijfsresultaat/implementation/report.md)

**De eerste herhaling in review 2 was het moment om de aanpak te veranderen.** De supervisor benoemde de gedeelde aanname en liet de drie laatst gevonden gevallen herhalen. Bouwer en monitor toetsten pas veel later de verschillende routes naar dezelfde omzet in samenhang. Daardoor kon een reparatie een eerder opgelost probleem terugbrengen.

## Waar de tijd heen ging

De implementatie duurde 9 uur en 12 minuten. Daarvan verstreken circa 7 uur en 9 minuten tussen het aanbieden en beantwoorden van drie budgetvragen en de acceptatie. De eerste budgetvraag alleen stond 6 uur en 43 minuten open. De overige 2 uur en 3 minuten omvatten onder meer 16 minuten eerste bouw, **67 minuten herstelwerk**, 12 minuten review en 13 minuten acceptatieproef. Dit zijn afgeronde staptijden uit PromptManager. Sommige stappen liepen parallel. De specificatie valt erbuiten.

Alle tien technische controles waren groen. De tien onafhankelijke reviews leverden samen 15 bevindingen op, waarvan 9 expliciet naar een eerdere bevinding verwezen. De eerste negen reviews hadden elk minstens één hoge bevinding. De tiende gaf PASS met score 9. De ernst bepaalt of een bevinding blokkeert. De score is informatief.

| Review | Wat bleek | Gevolg voor de belegger |
|---|---|---|
| 1–3 | Afleiding, marge en omloop kozen de omzet deels afzonderlijk. Bij ontbrekende gegevens kon de keuze terugvallen op alle baten of de levering uitvallen. | In een Chevron-variant werd de marge 8,82% in plaats van 9,04%. Bij ExxonMobil kwamen alle baten terug als omzet. |
| 4–5 | Een gedeeltelijke optelling kon doorgaan voor een volledige uitsplitsing. Bij mislukte aansluiting verdween ook bewijs van een tweede omzetpost. | In een aangepaste Chevron-staat steeg het bedrijfsresultaat ten onrechte van 16.674 naar 21.273 miljoen USD. |
| 6–9 | Eerst telden onderdelen als extra omzet. Daarna kon de terugval een uitgesloten onderdeel opnieuw kiezen. Een ander standaardbegrip of een eigen dienstenpost bracht de fout terug. | Een bewezen totaal verdween, of 90 van 100 werd de hele omzet. In het tweede geval viel de omloop ongemerkt 10% te laag uit. |

De laatste zes bevindingen kwamen uit geconstrueerde varianten. Volgens het bouwverslag veranderden herstelrondes 4–9 de getoonde cijfers op de gedeelde proefset niet. Die rondes kostten samen bijna 36 minuten bouwtijd. Dat begrenst de aangetoonde opbrengst. De proeven laten wel zien hoe een onvolledige publicatie een verkeerde uitkomst kan geven. Hoe vaak dat voorkomt is onbekend.

## Waarom het proces bleef herhalen

Hetzelfde patroon stond al in de [retro van #69](loop-69-retro.md). [CLAUDE.md](../../CLAUDE.md#vroeg-toetsen-in-een-loop) vraagt al om heroverweging bij herhaling. In #71 benoemde de supervisor het probleem, maar hij beoordeelde vooral of de volgende reparatie haalbaar was. De monitor stuurde verwante gevallen in opeenvolgende berichten. De bouwer kon zo de laatste proef laten slagen terwijl een andere route de omzet alsnog opnieuw koos. Triage beoordeelde pas de laatste drie afwijzingen en handhaafde ze alle drie.

De automatische retro adviseert vooral de ernst bij bedachte varianten beter te wegen. Dat helpt bij een terecht open bedrag. Het verklaart de reeks maar gedeeltelijk. In de laatste drie reviews kon de software een onjuist bedrag zonder waarschuwing tonen. Alleen de ernst verlagen zou die fout laten staan.

## Kleinste proceswijziging

**Laat bij de eerste herhaling de bestaande herstelopdracht één beslisregel en een gezamenlijke tegenproef bevatten.** De supervisor vraagt welke eerdere aanname vervalt en hoe de bouwer dat voor alle routes aantoont. De monitor levert de verwante gevallen samen aan. De bouwer gebruikt dezelfde proef vóór herbeoordeling. De reviewer weegt het effect op de belegger.

Voor #71 had de opdracht zo kunnen luiden.

> Kies de groepsomzet eenmaal voor afleiding, marge en omloop. Een bewezen onderdeel kan bij terugval nooit het totaal worden. Behoud zelfstandig bewezen omzet. Bij twijfel over volledigheid blijft het cijfer open met reden. Toets dezelfde uitsplitsing met en zonder bovenliggende relaties, met een eigen post en met een extra zelfstandige omzetpost. Vergelijk op dezelfde versie de echte jaarrekeningen.

Een aannemelijke, materiële fout zonder waarschuwing blijft blokkerend. Een terecht open bedrag in een bedacht geval rechtvaardigt op zichzelf geen nieuwe ronde. Gebruik de bestaande proeven en bewaar alleen de kleinste wezenlijke regressietest. Geen nieuwe processtap of permanente reeks van 36 tests. Meet bij de volgende Loop met het bestaande runspoor of dezelfde beslissing na de gezamenlijke proef opnieuw tot afkeuring leidt.

## Wat is vrijgegeven

De laatste versie doorstond de 36 tijdelijke varianten. Bij de onafhankelijke vergelijking van omzet, bedrijfsresultaat en ROCE over 78 boekjaren van tien ondernemingen veranderde alleen Shell. De bredere bouwvergelijking gebruikte 20 cacheleveringen. Chevron en ExxonMobil zijn apart onderzocht.

De [acceptatieproef](http://localhost:8503/ai-chat/index?p=36&run=28722) bevestigde via de API Shell, Chevron en Ahold en controleerde het bouwverslag. ExxonMobil bleef via de app onbevestigd doordat de zoekfunctie de historische onderneming niet bereikte. Daarom luidde de uitkomst ONVOLLEDIG. Een afgekapt verslag beperkte wat de supervisor hiervan kon zien. Het bouwverslag noemt ook onzekerheid over eigen SEC-batenposten en het wegvallen van de omzet van ExxonMobil in 2016. De eigenaar accepteerde de versie. Merge `39abed6` is uitgerold.
