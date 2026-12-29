# Het scherm stelt zelf vast hoe een bedrag is vastgesteld

## Symptoom

Afwijking van de [Architectuur](../../../../CLAUDE.md#architectuur). De afspraak: "Rapportage toont de
opgeslagen analyse-uitkomst in gedeelde grafieken en tabellen met de betekenis en eenheden uit de
analyse. […] Rapportage rekent, kiest en concludeert niet zelf."

Dit rapport is **stap 2a** van het herstel van de klasse "Rapportage legt betekenis vast".
[Deel 1](../rapportage-leest-wat-analyse-levert/report.md) liet het scherm lezen wat de uitkomst
al levert. Het bouwverslag daarvan sluit met een lijst van 52 regels die de schermcode nog zelf schrijft.
Die lijst valt uiteen in drie soorten beslissingen. Elke soort krijgt een eigen stap:

| Stap | Beslissing die het scherm nu neemt | Regels uit de lijst van deel 1 |
|---|---|---|
| **2a, dit rapport** | hoe een bedrag is vastgesteld: de status en het merk "geschat" | 10, 26, 27, 28 |
| 2b, later | de naam en formule van een maat | 1–8, 11, 12, 14–25, 36, 45, 46, 48–51 |
| 2c, later | een zin die afhangt van rekenmodel, grondslag of het teken van een bedrag | 9, 13, 21, 29–35, 37–39, 44, 47 |

Er is geen foute status gezien. Proef op `a25f006` met de twaalf aandelen over 5 jaar: geen enkel begrip
heeft in hetzelfde jaar met hetzelfde bedrag op twee kaarten een andere status.

Waar het scherm de status nu zelf bepaalt, nagelezen in de code op `fbdb332`:

| Schermcode | Waaruit zij de status afleidt |
|---|---|
| [herkomst.tsx](../../../../frontend/app/verdienkracht/herkomst.tsx), `bronstatus` en `uitPosten` | het aantal meetellende bronposten, een tabelkenmerk en of er een formule is |
| [weerbaarheid.tsx](../../../../frontend/app/verdienkracht/weerbaarheid.tsx), `poststatus` | het aantal balansposten en hun bewerking |
| [kapitaalallocatie.tsx](../../../../frontend/app/verdienkracht/kapitaalallocatie.tsx) | `feiten.length > 1` |
| [boekwaarde.tsx](../../../../frontend/app/boekwaarde.tsx) | of er een minderheidsbelang is, en `uitPosten` |
| [prijstabel.tsx](../../../../frontend/app/prijstabel.tsx) | de methodecode van het aantal aandelen |
| [winstbrug.tsx](../../../../frontend/app/verdienkracht/winstbrug.tsx), [groei.tsx](../../../../frontend/app/verdienkracht/groei.tsx) | de code `afgeleid` wordt "afgeleid volgens AIMM" bij het bedrijfsresultaat en "afgeleid uit meerdere posten" bij elk ander veld |
| [herinvestering.tsx](../../../../frontend/app/verdienkracht/herinvestering.tsx), [verschilgrafiek.tsx](../../../../frontend/app/verdienkracht/verschilgrafiek.tsx) | het scherm zet zelf "geschat", "gerapporteerd" en "geschat uit afschrijvingen"; de uitkomst kent hier alleen "afgeleid uit tabel" |
| [prijs.tsx](../../../../frontend/app/prijs.tsx), [koerswinst.tsx](../../../../frontend/app/koerswinst.tsx), [uitkering.tsx](../../../../frontend/app/uitkering.tsx) en verwante | de vaste status "berekend" bij elke maat van Prijs |

Dezelfde regel staat ook in Analyse, op meer dan één plek en met eigen woorden:
`len(_termen(herkomst)) > 1` in [groei.py](../../../../backend/aimm/analyse/groei.py),
`len(post["posten"]) > 1` in [winstbrug.py](../../../../backend/aimm/analyse/winstbrug.py) en een eigen
woordenlijst in [ondernemingen.py](../../../../backend/aimm/analyse/ondernemingen.py).

## Oorzaak

De beslissing "hoe is dit bedrag vastgesteld" heeft geen eigenaar. De uitkomst geeft per bedrag soms een
code, soms een tekst en soms alleen de bronposten. Elke kaart vult dat aan met een eigen regel. De code
`afgeleid` heeft twee betekenissen; alleen de schermcode weet welke bij welk veld hoort.

## Gevolg

De status is het vertrouwenssignaal bij een bedrag: feit, afleiding of schatting. Wijzigt Analyse hoe
een bedrag tot stand komt, dan kan een kaart de oude status blijven tonen. Twee kaarten kunnen hetzelfde
bedrag verschillend noemen. Het cijferpakket van de dialoog leest het scherm terug, dus dezelfde status
gaat ook naar het model.

## Gewenst gedrag

Geen bedrag en geen status op het scherm wijzigt. De bouwer kiest de bewerking.

1. **De uitkomst zegt hoe een bedrag is vastgesteld.** De opgeslagen uitkomst levert bij elk getoond
   bedrag de status in de woorden die het scherm toont. Het scherm toont die en leidt niets af uit
   bronposten, codes of veldnamen.
2. **Eén plek beslist.** Binnen de backend staat de regel voor een status op één plek. Een status heeft
   één betekenis, ook zonder de veldnaam.
3. **Het merk "geschat" volgt dezelfde weg.** Een bedrag is alleen geschat als de uitkomst dat zegt.
4. **De afbakening is telbaar.** Deze stap is klaar als de opdracht hieronder nul regels geeft. Nu geeft zij
   95 regels in 21 bestanden. Wat de opdracht niet raakt, hoort bij stap 2b of 2c: meld het in het
   bouwverslag en laat het staan.

   ```sh
   grep -rnE --include='*.ts' --include='*.tsx' '"gerapporteerd"|afgeleid uit meerdere posten|afgeleid uit tabel|afgeleid volgens AIMM|opgeteld uit|berekende rest|"berekend"|uitPosten\(|bronstatus\(|poststatus\(' frontend/app
   ```
5. **Vaste uitleg mag blijven**, zoals de zin die zegt wat `≈` betekent. Zie `CLAUDE.md`.
6. **Opgeslagen gegevens zijn vervangbaar.** Een hoger versienummer laat de uitkomsten opnieuw berekenen.
   Een overgang voor eerder vastgelegde gespreksbases is niet nodig. Kan de app zo'n basis niet meer
   lezen, dan geeft zij de bestaande melding en toont zij geen andere status.

Telling per bestand, als startpunt:
`prijs.tsx` 16, `boekwaarde.tsx` 12, `verdienkracht/weerbaarheid.tsx` 11, `koerswinst.tsx` 9,
`verdienkracht/winstbrug.tsx` 8, `uitkering.tsx` 8, `verdienkracht/herkomst.tsx` 5,
`verdienkracht/kapitaalallocatie.tsx` 4, `prijstabel.tsx` 4, `vereistegroei.tsx` 3,
`verdienkracht/bronverantwoording.tsx` 3, `verdienkracht/kerncijfers.tsx` 2, `koersgrafiek.tsx` 2 en elk 1 in
`vergelijking.tsx`, `verdienkracht/verschilgrafiek.tsx`, `verdienkracht/rapport.tsx`, `verdienkracht/notatie.ts`,
`verdienkracht/kasbrug.tsx`, `verdienkracht/groei.tsx`, `dialoog/kaartcijfers.ts` en `dialoog/cijfers.tsx`.

## Acceptatie

Te bewijzen met de twaalf aandelen in de app en de leveringen in de gedeelde broncache. Elke proef toont
dat de belegger hetzelfde ziet als op de startversie.

1. Kopieer het cijferpakket van **Verdienkracht** van Ahold Delhaize (`AD.AS`, 5 jaar). Het is woord voor
   woord gelijk aan dat van de startversie. Daar heeft de geschatte vervangingsbehoefte over 2025 de tekst
   "2.186 miljoen EUR · afgeleid uit tabel · geschat" en hebben de rentelasten over 2021 de tekst
   "−518 miljoen EUR · opgeteld uit gerapporteerde posten".
2. Shell (`SHELL.AS`): de post Overig over 2021 heeft de tekst
   "+7.056 miljoen USD · berekende rest, rust op een afgeleid bedrag" en de leasebetalingen over 2021
   "4.790 miljoen USD · afgeleid uit toelichting · geschat", zoals op de startversie.
3. **Prijs**: het aantal aandelen van TotalEnergies (`TTE.PA`) heet "afgeleid uit meerdere posten", dat van
   ASML (`ASML.AS`) "gerapporteerd", zoals op de startversie.
4. Een bank: bij Bank of America (`BAC.US`) hebben de totale inkomsten over 2025 de tekst
   "113.097 miljoen USD · afgeleid uit meerdere posten", zoals op de startversie.
5. Het geval dat het eerst misgaat, een bedrag zonder meetellende posten: bij Sligro (`SLIGR.AS`) blijft
   "Kas na leases en rente / groepswinst" open met dezelfde reden.
6. Alle twaalf aandelen over 5 en 10 jaar: elk cijfer in het cijferpakket heeft dezelfde tekst als op de
   startversie. Meting op `a25f006` over 5 jaar, als houvast: 2.632 keer "gerapporteerd", 1.990 keer
   "berekend", 264 keer "geschat", 167 keer "afgeleid volgens AIMM", 65 keer "afgeleid uit meerdere
   posten", 50 keer "berekende rest", 34 keer "afgeleid uit toelichting", 18 keer "afgeleid uit tabel",
   7 keer "open" en 5 keer "opgeteld uit gerapporteerde posten".
7. De opdracht uit punt 4 van het gewenste gedrag geeft nul regels.
8. Open een gesprek van vóór deze wijziging, bijvoorbeeld bij Ahold Delhaize. Het toont de vastgelegde
   cijfers met dezelfde status, of de bestaande melding dat deze versie ze niet meer leest. Het crasht
   niet.

## Reparatie

**Oorzaak.** Analyse gaf bij een deel van de bedragen een code of alleen de bronposten door. Elk scherm
maakte daar zelf woorden van. Daardoor stond dezelfde regel op 21 plaatsen en betekende "afgeleid" per
veld iets anders.

**Herstel.** `backend/aimm/analyse/vaststelling.py` is de enige plek die de status kiest, in de woorden
die het scherm afdrukt. Elke uitkomst van Verdienkracht en Prijs draagt nu:

- `status` bij het bedrag, met overal dezelfde betekenis;
- `opbouw` als AIMM het bedrag zelf uit posten samenstelde, `merk` als kort woord daarvoor en
  `rechtstreeks` als het bedrag zo in het verslag staat;
- `geschat` alleen waar de uitkomst zegt dat het bedrag een schatting is;
- `zekerheid` bij de winst voor gewone aandeelhouders. Die heette ook `status`, maar betekende iets anders.

De schermen drukken deze velden af. De analyseversie ging van 43 naar 44 en de prijsversie van 38 naar 39,
zodat de app opgeslagen uitkomsten bij openen opnieuw berekent.

**Eerdere gesprekken.** Een basis van vóór versie 44 mist deze velden. `dialoog.py` geeft daarvoor de
bestaande melding "Deze versie van AIMM kan de vastgelegde cijfers niet meer lezen. Stap over op de cijfers
van nu of begin een nieuw gesprek." Dat geldt voor het bekijken van een beurt, de vastgelegde basis en het
cijferpakket. Vraag, antwoord en verstuurde modelinvoer blijven leesbaar.

**Fout tijdens de bouw.** De geschatte vervangingsbehoefte verloor eerst haar merk "geschat". Bij Disney en
Nike stond er toen "gerapporteerd". Dat bedrag staat bij de kas en niet bij het verschil, en de regel zocht
alleen bij het verschil. Dezelfde vergelijking vond de fout en is na het herstel gelijk. Omdat zo'n fout
onterechte zekerheid geeft en stil is, bewaakt één kleine test haar (`test_verdienkracht.py`).

### Nagelopen routes

De startversie `9c15140` en de werkmap zijn elk doorgerekend en gerenderd met dezelfde invoer.

| Route | Uitkomst |
|---|---|
| Cijferpakket, kaarten, openingsvragen en vergelijking van de 12 aandelen in de app, 5 en 10 jaar | 7.455 en 9.716 cijfers, geen verschil in tekst, merk, toelichting of kaart |
| Verdienkracht van de leveringen in de gedeelde broncache, 5 en 10 jaar | 4.157 en 6.160 cijfers, geen verschil |
| Opgeslagen uitkomst zelf | alleen de velden voor status en versie verschillen, geen bedrag |
| 15 vastgelegde gespreksbases uit de app, versies 30 tot en met 42 | alle 15 geven de bestaande melding (422) |
| De drie leesroutes van een gesprek, met een oude basis | beurt: melding in `fout`; basis en pakket: 422 met dezelfde melding |

De kaarten verschillen in de HTML alleen door het nieuwe kenmerk `data-rechtstreeks`, dat niet zichtbaar is.

### Acceptatie

1. `AD.AS`: "2.186 miljoen EUR · afgeleid uit tabel · geschat" en "−518 miljoen EUR · opgeteld uit
   gerapporteerde posten". Het pakket is woord voor woord gelijk.
2. `SHELL.AS`: "+7.056 miljoen USD · berekende rest, rust op een afgeleid bedrag" en "4.790 miljoen USD ·
   afgeleid uit toelichting · geschat".
3. Aantal aandelen: `TTE.PA` "afgeleid uit meerdere posten", `ASML.AS` "gerapporteerd".
4. `BAC.US`: "113.097 miljoen USD · afgeleid uit meerdere posten".
5. `SLIGR.AS`: "Kas na leases en rente / groepswinst" blijft open, met "Geen vergelijkbare jaren."
6. Alle twaalf aandelen: elke tekst gelijk. Eigen telling over 5 jaar, in beide versies: 2.632
   "gerapporteerd", 264 "geschat", 167 "afgeleid volgens AIMM", 65 "afgeleid uit meerdere posten",
   50 "berekende rest", 35 "afgeleid uit toelichting", 18 "afgeleid uit tabel" en 5 "opgeteld uit
   gerapporteerde posten". "Berekend" en "open" telt deze telling anders dan het houvast hierboven.
7. De zoekopdracht geeft nul regels.
8. Een oud gesprek geeft de bestaande melding. Dit is bewezen op de serverroutes, niet in een browser.

`scripts/check.sh`, `scripts/architectuur.sh` (geen schendingen) en `scripts/opslagcontrole.sh`
(37 van 37 leveringen) zijn groen.

### Blijft voor stap 2b of 2c

- Het teken `≈` en de woorden "minstens" en "hoogstens" die het scherm bij een grens of schatting zet.
- Teksten die het scherm kiest op `methode === "afgeleid"`: de herkomst van het aantal aandelen op
  Verdienkracht en bij de gemiddelde winst, en het woord "afgeleid" bij groei in een openingsvraag.
- De keuze van de symbolen ◇ en △ per soort post in de kasbrug.
- "belastingbate" bij een positieve belasting, "beperkt vergelijkbaar" en de zinnen over wat een grens betekent.
- Het samenvoegen van status en tekst in het cijferpakket: `dialoog/cijfers.tsx` zoekt nog in de tekst of er al
  een status staat.
- `kas.na_aankopen.status` zegt hoe volledig een tussenstand is, niet hoe een bedrag is vastgesteld.

### Herstel van R1-F1

**Wat er misging voor de belegger.** Bij het aantal aandelen op Prijs en Boekwaarde stond in de uitgeklapte
herkomst "Gerapporteerd in het jaarverslag". Het scherm koos dat woord zelf, uit de methodecode en het
ontbreken van een merk. Vandaag klopt het woord. Verandert Analyse de vaststelling, dan toont het bedrag de
nieuwe status en blijft de uitleg eronder "Gerapporteerd" zeggen. Dat is onterechte zekerheid.

**Oorzaak.** De vorige ronde verving een deel van de vergelijkingen door een andere afleiding op het scherm.
De zoekopdracht uit de acceptatie zoekt vaste woorden in kleine letters. Zij ziet "Gerapporteerd" met een
hoofdletter niet, en ook geen keuze op `methode`. De nieuwe zoekrondes waren daarom ongevoelig voor
hoofdletters en zochten op `methode ===`, op vaste statuswoorden en op de status van het eerste jaar.

**Herstel per plek.** Analyse beslist in `vaststelling.py`, het scherm drukt af.

| Plek | Nu |
|---|---|
| `prijstabel.tsx`, herkomst van het aantal (R1-F1) | drukt `merk` of `status` van het aantal af, met de zin `uitleg` uit de uitkomst |
| `verdienkracht/kapitaalallocatie.tsx`, bronregel, bedragenlijst, rekenuitleg en herkomst | leest het nieuwe `aantal` van de periode: `status` voluit, `kort` in één woord en `merk` als AIMM het afleidde |
| `gemiddeldewinst.tsx`, onderbouwing van het gemiddelde | drukt `merk` van het aantal af |
| `prijs.tsx`, gemiddeld aantal aandelen | verwijzingen, rekenstap en "Afgeleid" volgen `merk` |
| `dialoog/kaartcijfers.ts`, openingsvraag over mijn deel per aandeel | drukt `merk` van de periode af |
| `prijs.tsx`, winst over twaalf maanden | "Geschat" volgt `geschat`, niet langer de aanwezigheid van een bedrag |
| `verdienkracht/winstbrug.tsx`, rente | de woorden "een optelsom van gerapporteerde posten" komen uit `opbouw` |
| Kasposten, uitkering, kerncijfers en weerbaarheid | noemden voor alle jaren de status van het eerste jaar of de eerste post; nu staat elke status bij haar eigen jaren |

Hiermee vervalt onder "Blijft voor stap 2b of 2c" het punt over teksten op `methode === "afgeleid"`, op het
woord "afgeleid" bij groei in een openingsvraag na.

**Bewijs.** De startversie `9c15140` en de werkmap kregen dezelfde invoer.

| Route | Uitkomst |
|---|---|
| Cijferpakket, kaarten en vergelijking, 12 aandelen, 5 en 10 jaar | 7.455 en 9.716 cijfers, geen verschil |
| Dezelfde route voor Verdienkracht, 20 leveringen uit de gedeelde broncache | 4.157 en 6.160 cijfers, geen verschil |
| Openingsvraag bij elke kaart, met ingevulde cijfers, 12 aandelen en 20 leveringen | 1.088 vragen, geen verschil |
| Herkomst bij `ASML.AS`, status in de uitkomst vervangen door een proefwoord | de uitleg toont het proefwoord en niet meer "Gerapporteerd" |
| Herkomst bij `TTE.PA`, merk vervangen | de uitleg en de gemiddelde winst tonen het proefwoord |
| Kaart Aandeelhouder bij `ASML.AS`, `TTE.PA` en `DIS.US`, en de openingsvraag bij `GOOGL.US`, vervangen | tonen het proefwoord |
| Zoekopdracht uit de acceptatie | nul regels |
| `methode ===` en `methode !==` in `frontend/app` | alleen `bronverantwoording.tsx:59` en `:64`: de rekenwijze, voor stap 2b |

**Correctie op de vorige ronde.** De vergelijking van de openingsvragen onder "Nagelopen routes" vulde de
cijfers niet in en bewees dus niets over die tekst. De proef hierboven doet dat wel.

`scripts/check.sh` (498 tests en de typecontrole), `scripts/architectuur.sh` (geen schendingen) en
`scripts/opslagcontrole.sh` (37 van 37 leveringen) zijn groen. Versies 44 en 39 blijven: `main` kent ze niet en de
database van deze werkmap bevat geen opgeslagen uitkomsten. De proeven draaiden op de weergavecode, niet in een browser.
Er is geen test toegevoegd.

**Blijft staan voor stap 2b of 2c.** In `verdienkracht/groei.tsx` en `dialoog/kaartcijfers.ts` maakt het scherm
van de velden `geschat` en `afgeleid` bij groei nog zelf een woord. De formules die `prijs.tsx` en
`kapitaalallocatie.tsx` bij een afgeleid aantal tonen, staan nog als tekst op het scherm. Analyse beslist
wel of zij verschijnen.

### Herstel van R2-F1

**Wat er misging voor de belegger.** Bij Netflix staat op Prijs "≈ 18,3: geschat" bij koers / winst over twaalf
maanden. Het scherm zette dat teken en dat woord altijd neer, ook als de uitkomst het merk niet gaf. De
grafiek met de historie en de bedragenlijst deden dat elk apart. Verandert Analyse de vaststelling, dan
zegt het ene deel van het scherm iets anders dan het andere.

**Oorzaak.** De vorige rondes zochten naar statuswoorden en methodecodes. Het merk "geschat" heeft ook een teken
(`≈`), een puntvorm en een gestreepte pijl. Die golden als opmaak en waren voor een latere stap bewaard.
Dat klopte niet: ook zij zeggen hoe een bedrag is vastgesteld.

**De regel nu.** Elke plek die het merk toont, leest een veld van de uitkomst dat zegt dat dit bedrag geschat
is. `vaststelling.py` beslist ook voor een uitkomst die op een geschat bedrag rust. Het scherm heeft er één
functie voor, `ongeveer` in `notatie.ts`.

| Plek | Wat het scherm deed | Nu |
|---|---|---|
| `twaalfmaanden.tsx`, `prijs.tsx` (tegel, legenda, bedragenlijst), `prijshistorie.tsx`, `winstschaal.tsx` | merk, stippelpunt en gestreepte pijl stonden vast | `geschat` van de som en van de verhouding, elk apart |
| `herinvestering.tsx`, `kaartcijfers.ts`: gemiddelde vervanging en verschil | `≈` stond vast | nieuw veld `geschat` van de periode |
| `vereistegroei.tsx`: deel van de koers zonder groei | `≈` stond vast | `geschat` van dat deel |
| `vereistegroei.tsx`: vereiste groei per eis | afgeleid uit de kas | nieuw veld `geschat` van de regel |
| `prijs.tsx`, `uitkering.tsx`, `kaartcijfers.ts`: kasrendement | afgeleid uit beurswaarde en kas | nieuw veld `geschat`; de reden heet nu `beurs_geschat` |
| `uitkering.tsx`: verschil met de kas, deel van de kas, uitkeringsrendement | afgeleid uit de kas of de reden | nieuw veld `geschat` per bedrag |
| `prijs.tsx`: winst per jaar op het aantal van het basisjaar | combineerde twee merken | nieuw veld `op_schatting` |
| `weerbaarheid.tsx`: rente en dekking | `≈` volgde uit de soort rente en de grens | `geschat` van rente en dekking; de legenda volgt de getoonde tekens |
| `kapitaalallocatie.tsx`, `index.tsx`: aantal aandelen en mijn deel | afgeleid uit `onzeker` en `ruim` | `geschat` van het bedrag, en `geschat` en `afgerond` van de periode |
| `winstkwaliteit.tsx`: verdeling van de kasstroom | het scherm koos welke delen het merk kregen | nieuw veld `verdeling_geschat` |
| `kerncijfers.tsx`, overige kasbedragen | lazen het merk "geschat" al uit de `markeringen` van dat bedrag | ongewijzigd |
| `groei.tsx`, `gemiddeldewinst.tsx`, `winststaven.tsx` | lazen `geschat` van het bedrag al | ongewijzigd |
| `cijferpakket.tsx`, `waardering/uitkomst.tsx`, `winstkwaliteit.tsx` onder de beelden | vaste uitleg van het teken | ongewijzigd |
| `dialoog/uitspraak.ts`, `dialoog/antwoord.tsx` | lezen het antwoord van het model | ongewijzigd |

Hiermee vervalt onder "Blijft voor stap 2b of 2c" het teken `≈`. "Minstens" en "hoogstens" blijven daar staan.

**Bewijs.** Dezelfde invoer ging door de startversie `9c15140` en de werkmap.

| Proef | Uitkomst |
|---|---|
| Cijferpakket, kaarten en vergelijking, 12 aandelen, 5 en 10 jaar | 7.455 en 9.716 cijfers; tekst, merk en kaart gelijk |
| Verdienkracht, 20 leveringen uit de gedeelde broncache, 5 en 10 jaar | 4.157 en 6.160 cijfers, geen verschil |
| Openingsvraag bij elke kaart, met ingevulde cijfers | 1.088 vragen, geen verschil |
| Tegenproef: elk merk voor een schatting uit de uitkomst gehaald, daarna alle schermen opnieuw | nergens nog `≈`, een stippelpunt of een cijfer met het kenmerk `geschat`, bij de 12 aandelen, de 20 leveringen en de 1.088 vragen; alleen de vaste regel "≈ is geschat" bovenaan het cijferpakket blijft |
| Netflix in die tegenproef | "18,7: som van drie gemelde perioden", zonder "geschat", ook in de historie (18,7 op de koers in de app tijdens deze proef; de bevinding noemt 18,3) |

In de tegenproef blijft het woord "geschat" alleen staan in de naam "Geschatte vervangingsbehoefte" en in "geschat
uit afschrijvingen". Beide komen uit Analyse. "Ongeveer" staat er nog als gewone taal, zoals "ongeveer
twaalf maanden oud".

`scripts/check.sh` (498 tests en de typecontrole), `scripts/architectuur.sh` (geen schendingen) en
`scripts/opslagcontrole.sh` (37 van 37 leveringen) zijn groen. De zoekopdracht uit de acceptatie geeft nul regels. Versies 44 en
39 blijven: `main` heeft 43 en 38, en de database van deze werkmap bevat geen opgeslagen uitkomsten. Een bewaarde
waardering leest de merken uit haar eigen grondslag; de app bevat er nu geen. De proeven draaiden op de
weergavecode, niet in een browser. Er is geen test toegevoegd.

**Open punt, niet gewijzigd.** In het verloop op de kaart Aandeelhouder krijgt mijn deel per aandeel alleen `≈` als
de afronding het getal onzeker maakt. Rust het op een aanname over de winst, zoals bij Alphabet, Ahold Delhaize en Shell, dan staat `≈`
wel in de keten en de bedragenlijst, maar niet in dat verloop. Dat was op de startversie ook zo. Herstel
wijzigt wat het scherm toont, en dat sluit deze stap uit.

### Herstel van R3-F1

**Wat er misging voor de belegger.** Bij Ahold Delhaize toonde het verloop op de kaart Aandeelhouder "+14,3%" zonder
merk, terwijl de bedragenlijst op dezelfde kaart "≈ +14,29%" toont. Het bedrag rust op een aanname en leek daar zeker. Achter
de inkoop van 44,5% van de winst zette het scherm zelf "(berekend)".

**Gedeelde aanname.** Elke vorige ronde zocht naar een vorm van de fout: een vast woord, een code, een teken. Zo'n lijst
mist altijd de volgende vorm. Deze ronde toetst daarom de uitkomst van het scherm, in twee richtingen:

- **Weg.** Haal elke status en elk merk uit de uitkomst en teken alles opnieuw. Wat dan nog een status toont, verzint het scherm.
- **Erbij.** Geef elk bedrag waarvoor Analyse een schatting kan melden het merk, en verander daarna het bedrag. Elk getal dat
  meeverandert is een weergave van dat bedrag en hoort het merk te tonen.

**Gevonden met "weg": zes plekken.** Het woord komt nu telkens uit `vaststelling.py`.

| Plek | Wat het scherm zelf zei |
|---|---|
| `kapitaalallocatie.tsx`, inkoop als deel van de winst (R3-F1) | "(berekend)" |
| `groei.tsx`, regel per groei | "berekend door AIMM uit" |
| `groei.tsx`, regel boven het beeld | "door AIMM berekend uit" |
| `kaartcijfers.ts`, groei in een openingsvraag | "afgeleid" |
| `weerbaarheid.tsx`, uitgerekende balanspost | "berekend:", gekozen op een code |
| `herkomst.tsx`, zin over de posten | "is berekend uit de posten", gekozen op het aantal posten |

**Gevonden met "erbij": negentien plekken.** Het merk staat nu bij elke weergave.

| Plek | Aantal |
|---|---|
| `kapitaalallocatie.tsx`: verloop (R3-F1), winst in de rekenregel, winst in de lijst, aantal na een splitsing | 4 |
| `verschilgrafiek.tsx`, `herinvestering.tsx`: verschil in het beeld, de tekst bij het beeld, de bedragenlijst | 3 |
| `prijs.tsx`: winst en gemiddelde als invoer van een rekenstap, laagste en hoogste jaar, winst over twaalf maanden | 6 |
| `uitkering.tsx`: kas min uitkering in de bedragentabel | 1 |
| Beurswaarde: tegel, tabel, rekendag, vereiste groei en `boekwaarde.tsx` | 5 |

**Twee beslissingen in Analyse.**

- De beurswaarde heet een schatting als het aantal aandelen geen peildatum heeft. Analyse gaf die reden al bij het kasrendement
  en het uitkeringsrendement, maar niet bij de beurswaarde zelf.
- Het veld `op_schatting` uit de vorige ronde is weg. Het noemde de winst per aandeel van het basisjaar een schatting als het
  aantal aandelen dat is. Voor dat jaar is de uitkomst precies de gemelde winst per aandeel. De berekening zelf gaf dat al goed aan.

**Zichtbare wijzigingen.** Het rapport vraagt onder "Gewenst gedrag" dat geen status op het scherm wijzigt. Dat botst met de
eis dat het scherm niets zelf kiest. Het stuurbericht van de Loopmonitor bij deze stap geeft de tweede eis voorrang waar
één bedrag op twee manieren werd getoond. Die zin in het rapport is niet aangepast, omdat deze stap alleen deze sectie mag
wijzigen. Geen bedrag wijzigt. Dit verandert bij de twaalf aandelen in de app:

| Aandeel en periode | Bedrag dat `≈` krijgt |
|---|---|
| Ahold Delhaize, verloop 2021–2025 | +3,3%, +7,1%, +10,9%, +14,3% |
| Ahold Delhaize, verloop 2020–2025 | +3,8%, +7,2%, +11,2%, +15,1%, +18,7% |
| Alphabet, verloop 2021–2025 | +3,1%, +6,5%, +8,8%, +10,8% |
| Alphabet, verloop 2016–2025 | −0,6%, −0,6%, +0,1%, +1,8%, +3,2%, +6,4%, +9,9%, +12,3%, +14,4% |
| Shell, verloop 2021–2025 | +5,6%, +15,1%, +23,0%, +31,5% |
| Shell, verloop 2019–2025 (2020 is open) | +3,9%, +9,6%, +19,6%, +27,7%, +36,6% |
| Herinvestering, verschil in miljoenen: Ahold Delhaize 2021–2025 | 498, 357, 301, 155, 378 |
| Zelfde: Disney 2023–2026 | 1.343, 1.978, 4.165, 4.279 |
| Zelfde: Nike 2017–2022 | 399, 281, 414, 365, −49, 41 |
| Zelfde: Shell 2022–2025 | 4.455, 4.626, 1.899, 2.029 |
| Shell, kas min uitkering 2021–2025, miljoen USD | 8.581, 12.645, 131, 5.193, −5.844 |
| Beurswaarde, miljoen EUR | Ahold Delhaize 31.856, Shell 258.085, Sligro 415 |

- **Rekenregel van het aantal aandelen op Verdienkracht:** de winst in de teller krijgt `≈` bij Ahold Delhaize, Alphabet, Shell en
  Sligro, in de jaren waarin zij een aanname is.
- **Bedragentabel van Prijs, rekenstappen van de gemiddelde winst:** `≈` staat nu ook bij de invoer en bij het laagste en hoogste
  jaar. Dat raakt elf aandelen, over de vijf jaren van het gemiddelde. Bij Alphabet geldt het voor de winst over 2021, 2022 en 2023.
  Bij TotalEnergies geldt het alleen voor het gemiddelde.
- **Zelfde tabel, winst over twaalf maanden in de rekenstap:** Genuine Parts 0,26, Micron 110,92, Netflix 3,46, Nike 2,09, Shell 4,52 en
  TotalEnergies 7,99 USD.
- **Bedragenlijst van herinvestering:** achter de geschatte vervangingsbehoefte en het verschil staat nu ook "geschat". In het
  cijferpakket stond dat al.
- **Merk vervalt:** de winst per aandeel van het basisjaar heet in het cijferpakket niet meer "geschat" bij Ahold Delhaize (2025, 2,50 EUR),
  Shell (2025, 3,00 USD) en Sligro (2024, 0,54 EUR).

**Bewijs.** Dezelfde invoer ging door de startversie `9c15140` en de werkmap.

| Route | Uitkomst |
|---|---|
| Cijferpakket, kaarten en vergelijking, 12 aandelen, 5 en 10 jaar | 17.171 cijfers, waarvan 16.865 volledig gelijk; de andere 306 verschillen alleen in `≈` of "geschat", in de tekst of de toelichting |
| Verdienkracht, 20 leveringen uit de gedeelde broncache, 5 en 10 jaar | 10.317 cijfers, waarvan 10.233 volledig gelijk; de andere 84 verschillen alleen in `≈` |
| Openingsvraag bij elke kaart, met ingevulde cijfers | 1.088 vragen, geen verschil |
| "Weg", 12 aandelen, 20 leveringen en 1.088 vragen | geen bedrag toont nog een status of `≈`; wat blijft staat hieronder |
| "Erbij", 12 aandelen over 5 jaar, brede en smalle weergave en openingsvragen | elke weergave van een gemerkt bedrag toont het merk, op de punten hieronder na |
| R3-F1, status van de inkoop vervangen door een proefwoord | de lijst toont "van de winst (proefwoord)" |
| R2-F1 en R1-F1 opnieuw, in "weg" | Netflix toont geen "geschat" bij twaalf maanden, ASML geen "Gerapporteerd" bij het aantal aandelen |
| Zoekopdracht uit de acceptatie | nul regels |

`scripts/check.sh` (498 tests en de typecontrole), `scripts/architectuur.sh` (geen schendingen) en
`scripts/opslagcontrole.sh` (37 van 37 leveringen) zijn groen. Versies 44 en 39 blijven: `main` heeft 43 en 38, en de database van deze werkmap
bevat geen leveringen. De proeven draaiden op de weergavecode, niet in een browser. Er is geen test toegevoegd.

**Wat na "weg" blijft staan.** Dit zijn geen statussen van een bedrag:

- vaste uitleg, zoals "≈ is geschat" bovenaan het cijferpakket;
- de weergave van een feit uit het verslag, zoals "zoals gerapporteerd" en "Gemeld, niet gebruikt";
- namen en zinnen uit Analyse, zoals "Geschatte vervangingsbehoefte";
- formules en methoden, voor stap 2b: "Berekend als aantal in … / aantal in …" en "som van drie gemelde perioden".

**Wat na "erbij" blijft staan.**

- In het beeld van herinvestering staat bij de lijn van de vervangingsbehoefte "geschat uit afschrijvingen", niet `≈` bij elk punt.
- De zin "Wat vaststaat: … investeerde het bedrijf gemiddeld … meer dan het afschreef" heeft geen `≈`. Zij vergelijkt met de
  afschrijvingen, niet met de geschatte vervanging. Een zin hoort bij stap 2c.
- Kas na leases en rente en de leasebetalingen tonen in de bedragentabellen het woord "geschat" in plaats van `≈`.
- De streep in het verloop toont de afrondingsmarge. Zij volgt het veld `ruim` van de uitkomst en is geen merk voor een schatting.

Hiermee vervallen het open punt onder "Herstel van R2-F1" en het punt over `geschat` en `afgeleid` bij groei onder "Herstel van R1-F1".

**Open punt in Analyse, niet gewijzigd.** De vereiste groei heet alleen een schatting als de kas dat is. Bij Ahold Delhaize is de
beurswaarde een schatting en de kas niet. De vereiste groei toont daar dan geen `≈`, wel de reden bij het kasrendement
waarop zij rust. Het scherm volgt hier de uitkomst.

### Herstel van R4-F1, R4-F2 en R4-F3

**Wat er misging voor de belegger.**

- **R4-F1.** De vorige ronde veranderde 306 cijfers in hun merk voor een schatting, op grond van een stuurbericht van de Loopmonitor. Dat was
  geen besluit van de eigenaar. De belegger kreeg zo een ander signaal dan was afgesproken.
- **R4-F2.** Was alleen het gemiddelde kasrendement een schatting, dan heette ook het kasrendement van het jaar zelf "geschat". Bij de
  kastotalen koos het scherm op veldnaam welke bedragen een merk kregen.
- **R4-F3.** Legt Normalisatie een andere status vast voor de vervangingsbehoefte, dan toonde de herkomst toch "afgeleid uit
  tabel", terwijl het bedrag zelf de nieuwe status droeg. De regel voor een geschatte beurswaarde stond tweemaal in Analyse.

**Gedeelde aanname.** De status stond op één plek, maar niet als de enige beslissing per bedrag. Dezelfde vaststelling werd
opnieuw afgeleid: door het scherm uit een buurbedrag of een veldnaam, en door Analyse uit feiten waarover Normalisatie al
had beslist. Een bedrag krijgt zijn status nu eenmaal, en wie hem toont of doorgeeft, leidt hem niet nog eens af.

**Besluit van de eigenaar bij R4-F1.** De Loopmonitor gaf het tijdens deze stap door in stuurbericht #213. De vraag luidde: "Sta je toe
dat het merk van Analyse overal geldt, ook waar het scherm daardoor iets anders toont dan de startversie?" Het antwoord van
Erwin: "Sta toe".

Daarmee gelden acceptatiepunt 6 en de zin "Geen bedrag en geen status op het scherm wijzigt" met één uitzondering. Geeft Analyse
bij een bedrag een merk voor een schatting, of juist niet, dan toont elke weergave van dat bedrag hetzelfde. Dat geldt ook waar
de startversie iets anders toonde. Geen getal wijzigt. Die twee teksten staan buiten deze sectie en zijn daar niet aangepast.

De zichtbare wijzigingen zijn precies die onder "Zichtbare wijzigingen" bij "Herstel van R3-F1", ook het vervallen van
"geschat" bij de winst per aandeel van het basisjaar: Ahold Delhaize 2,50 EUR, Shell 3,00 USD en Sligro 0,54 EUR. De verwijzing daar naar het
eerdere stuurbericht als grond vervalt: het besluit hierboven is de grond.

**Reparatie.**

| Bevinding | Plek | Wijziging |
|---|---|---|
| R4-F2 | `prijs.tsx`, rij Kasrendement | Volgt alleen het merk van het jaarcijfer. Het gemiddelde houdt zijn eigen `≈` in dezelfde rij. |
| R4-F2 | `vaststelling.py`, `_kasjaar` en `_kas_per_winst` | Analyse geeft in `bedragmarkeringen` per bedrag hoe het is vastgesteld, bij elk jaar en bij de totalen. Dit vervangt `verdeling_geschat`. |
| R4-F2 | `winstkwaliteit.tsx`, `verdienkracht/index.tsx` | Totalen, verdeling, kastabel, kasgrafiek en de vergelijking na een ophaalbeurt lezen dat ene veld. De keuze op `vrij` en `leases` is weg. |
| R4-F3 | `vaststelling.py`, `uit_herkomst` | Een status van Normalisatie blijft staan. Analyse vult alleen aan waar die ontbreekt. |
| R4-F3 | `groei.py`, omzet en groepswinst | Zelfde soort fout: de status werd hier nog eens uit de bronposten afgeleid, ook voor de winstbrug. Beide lezen nu `uit_herkomst`. |
| R4-F3 | `vaststelling.py`, `beurs_geschat` | Eén regel voor de beurswaarde, gebruikt voor de nieuwste koers en voor de rekendag in `prijs.py`. |

**Wie beslist per bedrag.** Nagelopen na stuurbericht #214, voor de plekken buiten `vaststelling.py` die een status of merk geven.

| Bedrag | Eigenaar |
|---|---|
| Vervangingsbehoefte en het verschil met de investeringen | Normalisatie; `herinvestering.py` en `uit_herkomst` geven haar status door |
| Beurswaarde zonder peildatum van het aantal | `beurs_geschat` in `vaststelling.py`; `prijs.py` roept haar aan |
| Omzet en groepswinst, in de herkomst, bij groei en in de winstbrug | `uit_herkomst` in `vaststelling.py` |
| Winstbelasting en de uitgesplitste posten in de winstbrug | alleen `winstbrug.py`; `vaststelling.py` heeft geen regel voor de winstbrug |
| Winst per aandeel bij groei, "omgerekend voor een splitsing" | alleen `groei.py` |
| `geschat` bij groei door afronding | alleen `groei.py`; `vaststelling.py` geeft bij groei alleen de status en het merk "afgeleid" |
| `geschat` bij de gemiddelde winst per aandeel | alleen `gemiddeldewinst.py`; `vaststelling.py` beslist daar alleen over het aantal en de winst zelf |

**Bewijs.** Dezelfde invoer ging door de startversie `9c15140` en de werkmap.

| Proef | Uitkomst |
|---|---|
| Alleen R4-F2 en R4-F3 hersteld, met de merken nog als op de startversie | 17.171 cijfers van 12 aandelen en 10.317 van 20 leveringen uit de broncache, over 5 en 10 jaar: alle gelijk aan de startversie, net als alles wat de kaarten tonen |
| Definitieve code, 12 aandelen | 17.171 cijfers, waarvan 16.865 volledig gelijk; de andere 306 verschillen alleen in `≈` of "geschat" |
| Definitieve code, 20 leveringen | 10.317 cijfers, waarvan 10.233 volledig gelijk; de andere 84 verschillen alleen in `≈` |
| Openingsvraag bij elke kaart | 1.088 vragen, geen verschil met de startversie |
| R4-F2, Netflix met alleen het gemiddelde als schatting | Kasrendement 3,57% heeft het kenmerk "geschat" niet; in dezelfde rij staat "≈ 2,35% met de gemiddelde kas" |
| R4-F2, TotalEnergies met een proefwoord bij alleen de operationele kasstroom | alleen dat totaal toont het proefwoord; de jaartabel toont het proefwoord dat Analyse daar per jaar geeft |
| R4-F3, Ahold Delhaize met een proefwoord uit Normalisatie bij de vervangingsbehoefte | 2.186 en 378 miljoen EUR over 2025 en de herkomst tonen alle het proefwoord |
| R4-F3, Ahold Delhaize en ASML met een proefwoord uit Normalisatie bij omzet en groepswinst | herkomst en groei geven beide het proefwoord, en bij de groepswinst ook de winstbrug |
| Eerdere bevindingen: alle statussen en merken weggehaald | geen bedrag in 12 aandelen en 1.088 openingsvragen toont nog een status of `≈`; wat blijft is de vaste uitleg en de tekst die onder "Herstel van R3-F1" staat |
| Eerdere bevindingen: elk bedrag dat een schatting kan zijn gemerkt en gewijzigd | bij de 12 aandelen over 5 jaar, breed en smal, toont elke weergave van zo'n bedrag het merk, op de punten na die onder "Herstel van R3-F1" staan |
| Zoekopdracht uit de acceptatie | nul regels |

`scripts/check.sh` (498 tests en de typecontrole), `scripts/architectuur.sh` (geen schendingen) en `scripts/opslagcontrole.sh` (37 van 37
leveringen) zijn groen. De schermproeven en de opslagcontrole draaiden vóór de laatste wijziging, die in `groei.py`. De uitkomst van
Analyse is daarna voor alle 12 aandelen en 20 leveringen byte voor byte gelijk gebleven; de tests en de architectuurcontrole draaiden opnieuw. Versies 44 en 39 blijven: `main` heeft 43 en 38. De proeven draaiden op de
weergavecode, niet in een browser. Er is geen test toegevoegd.

**Grens van de proef.** Bij geen van de 12 aandelen is het gemiddelde kasrendement een schatting en het jaarcijfer niet; de 20
leveringen hebben geen koers en dus geen kasrendement. Dat deel van R4-F2 is daarom alleen met nagebootste invoer aangetoond.

### Herstel van R5-F1

**Tekst buiten deze sectie.** Die is terug naar de startversie. Het besluit van Erwin over het merk voor een schatting staat alleen
nog hier, onder "Herstel van R4-F1, R4-F2 en R4-F3", met de vraag en zijn antwoord. Het blijft de grond voor de zichtbare wijzigingen hieronder.

**Wat er misging voor de belegger.** De bedragenlijst op de kaart Aandeelhouder toonde de daling van het aantal aandelen zonder merk:
−12,50% bij Ahold Delhaize en −23,98% bij Shell over 2021–2025. De toelichting bij "Kas na leases en rente / groepswinst" noemde bij
Shell 123.617 miljoen USD, ook zonder merk. Elders droegen dezelfde bedragen het merk wel. De belegger en het model lazen daar meer
zekerheid dan Analyse geeft.

**Waarom de vorige proef dit miste.** De proef liep over een lijst bedragen die met de hand was gemaakt, en las niet elke plek.
In die lijst ontbraken het aantal bij `deel` en de kastotalen. Ook las de proef het voorbehoud niet dat als toelichting in het cijferpakket komt.
De conclusie "elke weergave toont het merk" onder "Herstel van R3-F1" en "Herstel van R4-F1, R4-F2 en R4-F3" was dus te ruim.

**De proef nu.** De lijst volgt uit de opgeslagen uitkomst: elk veld naast een merk, bij 12 aandelen en 20 leveringen. Alle bedragen
daaruit krijgen het merk en worden daarna gewijzigd. Elk getal op het scherm dat meeverandert, is een weergave en hoort het merk te tonen.
De proef leest elke kaart breed en smal, de tekst van elk cijfer, elke regel van zijn toelichting, het pakket, de openingsvragen en de
vergelijking, bij 12 aandelen over 5 en 10 jaar.

**Reparatie.** Elke plek leest nu het merk dat Analyse bij dat bedrag geeft. In Analyse wijzigt niets.

| Plek | Bedrag |
|---|---|
| `kapitaalallocatie.tsx`, bedragenlijst (R5-F1) | verandering van het aantal aandelen naast mijn deel per aandeel |
| `kerncijfers.tsx`, voorbehoud bij kas / groepswinst (R5-F1) | totaal van kas na leases en rente |
| `winstkwaliteit.tsx`, regel onder het kerngetal | hetzelfde totaal; las het merk van de verhouding en leest nu dat van het totaal zelf |
| `herkomst.tsx`, rekenregel bij een kaspost, ook in de waardering | uitkomst van de som, zoals de geschatte leasebetaling |
| `herinvestering.tsx`, zin "Wat vaststaat" | gemiddeld verschil met de afschrijvingen |
| `verdienkracht/index.tsx`, wat een ophaalbeurt veranderde | geschatte vervangingsbehoefte |
| `verschilgrafiek.tsx`, `herinvestering.tsx`, beeld van herinvestering | elk punt en de eindwaarde van de vervangingsbehoefte |

De laatste regel vervangt de uitzondering onder "Herstel van R3-F1" dat het beeld geen `≈` bij elk punt toont. Ook de zin "Wat vaststaat"
draagt het merk nu wel. De as van dat beeld houdt haar oude breedte, want aslabels krijgen geen `≈`.

**Zichtbare wijzigingen ten opzichte van de vorige ronde.** Geen getal wijzigt. Dit krijgt `≈` bij de twaalf aandelen in de app:

| Plek | Aandeel, periode en bedrag |
|---|---|
| Aandeelhouder, aantal aandelen | Ahold Delhaize 2021–2025: −3,16%, −6,67%, −9,82%, −12,50% |
| Zelfde | Ahold Delhaize 2020–2025: −3,68%, −6,72%, −10,11%, −13,15%, −15,73% |
| Zelfde | Shell 2021–2025: −5,26%, −13,15%, −18,67%, −23,98% |
| Zelfde | Shell 2019–2025: −3,73%, −8,79%, −16,39%, −21,70%, −26,81% |
| Zelfde | Alphabet 2021–2025: −2,96%, −6,12%, −8,12%, −9,79% |
| Zelfde | Alphabet 2016–2025: +0,56%, +0,58%, −0,11%, −1,76%, −3,11%, −5,98%, −9,04%, −10,98%, −12,59% |
| Zelfde | Sligro 5 jaar: +0,86%, 0,00%, −3,57%; 10 jaar: +1,01%, +1,88%, −2,60% |
| Kerncijfers, toelichting bij kas / groepswinst | Shell 123.617 (5 jaar) en 153.033 (10 jaar) miljoen USD |
| Kas, rekenregel van de leasebetalingen | Shell 4.556, 4.790, 5.169, 5.261 en 5.740 miljoen USD |
| Herinvestering, vervangingsbehoefte in het beeld, in miljoenen | Ahold Delhaize 1.873, 2.133, 2.144, 2.186 |
| Zelfde | Disney 3.434, 3.626, 3.859, 4.419 |
| Zelfde | Nike 705, 706, 717, 721, 744, 747 |
| Zelfde | Shell 16.918, 17.702, 18.145, 18.367 |
| Herinvestering, "Wat vaststaat" | Ahold Delhaize 338 miljoen EUR, Shell 3.252 miljoen USD |

Bij Ahold Delhaize en Shell gaat het beeld van herinvestering door het extra teken op een iets breder scherm al over op de liggende vorm.
Gemeten van 320 tot 1.100 punten breed, in stappen van 10, geldt dat in drie gevallen: Ahold Delhaize bij 600 (5 jaar) en 680 (10 jaar),
Shell bij 610 (5 jaar). De overige aandelen en periodes houden op elke gemeten breedte hun vorm.

**Bewijs.** Alle uitkomsten hieronder komen van de definitieve code.

| Soort plek, 12 aandelen, 5 en 10 jaar | Getoetste plekken |
|---|---|
| Kaart met beeld en bedragenlijst, breed | 6.419 |
| Kaart met beeld en bedragenlijst, smal | 6.289 |
| Tekst van een cijfer | 2.139 |
| Regel in de toelichting | 3.408 |
| Tekst van het cijferpakket | 2.434 |
| Openingsvraag | 298 |
| Vergelijking | 192 |
| **Totaal, voor 3.906 bedragen uit 52 velden** | **21.179** |

- Op de code van de vorige ronde vond deze proef 388 weergaven zonder merk, waaronder beide uit R5-F1. Op de definitieve code
  vindt zij geen enkele weergave van een gemerkt bedrag zonder merk.
- De proef meldt nog 247 getallen die meebewegen en zelf geen gemerkt bedrag zijn. Bij 246 is dat de zin dat getallen niet precies
  aansluiten, of het begin van de schaal. Beide komen doordat de proef bedragen verandert. De laatste is 8.698 bij Disney: een
  ongewijzigd bedrag in het beeld dat door de proef van plaats wisselt.
- Het aantal van 905.600.000 aandelen bij Ahold Delhaize, dat de Loopmonitor als kandidaat noemde, staat nergens zonder merk.

| Vergelijking met de startversie `9c15140` | Uitkomst |
|---|---|
| 12 aandelen, 5 en 10 jaar | 17.171 cijfers, waarvan 16.853 volledig gelijk; de andere 318 verschillen alleen in `≈` of "geschat" |
| 20 leveringen uit de broncache | 10.317 cijfers, waarvan 10.221 volledig gelijk; de andere 96 verschillen alleen in `≈` |
| Alle kaarten van beide sets | verschillen alleen in `≈` of "geschat" |
| 1.088 openingsvragen | geen verschil |
| Zoekopdracht uit de acceptatie | nul regels |

`scripts/check.sh` (498 tests en de typecontrole) en `scripts/architectuur.sh` (geen schendingen) zijn groen. `scripts/opslagcontrole.sh`
is niet herhaald, omdat de backend in deze ronde niet wijzigt. Er is geen test toegevoegd.

**Grens van de proef.** De proeven draaien op de weergavecode, niet in een browser. Het scherm Waardering en het overzicht van wat een
ophaalbeurt veranderde vallen erbuiten; die twee regels zijn alleen nagelezen.

**Open punt, niet gewijzigd.** De toelichting bij kas / groepswinst laat het woord "hoogstens" weg dat de tegel bij hetzelfde totaal toont:
Alphabet 338.863 (5 jaar) en 485.241 (10 jaar), Micron 15.184 (10 jaar) miljoen USD. Zo was het op de startversie. Het is een grens en
geen schatting, dus het besluit van Erwin dekt het niet. Het open punt over de vereiste groei bij Ahold Delhaize blijft staan.

### Samenvoeging met `main` (`fe17907`)

**Conflict.** In `backend/tests/test_verdienkracht.py` voegden beide kanten op dezelfde plaats een test toe. Beide tests staan er nu.

**Aansluiting.** `main` bracht de korte regel onder een rendement in Mijn aandelen mee. Twee plekken gingen nog uit van de oude statuscode:

| Plek | Wijziging |
|---|---|
| `analyse/__init__.py`, `_regel` | "Afgeleid volgens AIMM" en "Deels afgeleid volgens AIMM" nemen het woord uit `vaststelling.py` in plaats van het opnieuw te schrijven |
| de test van `main` over het rendement met deelnemingen | de nagebootste uitkomst draagt nu `afgeleid volgens AIMM`, zoals Analyse die sinds versie 44 opslaat, in plaats van de code `afgeleid` |

**Bewijs op het samengevoegde resultaat.**

| Proef | Uitkomst |
|---|---|
| Rendement in Mijn aandelen met regel, voorbehoud, deelnemingen en maat: `main` tegenover de samenvoeging, 20 leveringen uit de broncache | alle 20 volledig gelijk; bij 18 is er een gemiddelde, bij 2 staat "Afgeleid volgens AIMM", bij 3 "Met deelnemingen" |
| Zoekopdracht uit de acceptatie | nul regels |
| `scripts/check.sh` | 499 tests en de typecontrole groen |
| `scripts/architectuur.sh` | geen schendingen |
| `scripts/opslagcontrole.sh` | 37 van 37 leveringen |

**Grens.** "Deels afgeleid volgens AIMM" komt bij deze 20 leveringen niet voor. De vergelijking van alle cijfers met de startversie is na deze
samenvoeging niet herhaald. Er is niet in een browser gekeken.

### Oplevering

De lus stopte op 29 december 2026 na zes reviews, toen het budget van vijf herstelrondes op was. Erwin besloot te
stoppen en deze versie op te leveren. De monitor voegde de branch samen en zette haar live op `c0eb0fc`.
De acceptatieproef van de lus heeft niet gedraaid.

- **Bewijs van de monitor.** Dezelfde invoer door de startversie en door deze versie, twaalf aandelen over 5 en
  10 jaar: 17.171 cijfers, geen getal gewijzigd. In 218 teksten kwam alleen het merk voor een schatting erbij of
  verviel het, volgens het besluit van Erwin van 29 december ("Sta toe"). Na de release lezen alle twaalf
  aandelen op de live versie zonder fout.
- **Open uit review 6 (R6-F1).** Het nagerekende aantal aandelen staat zonder merk naast hetzelfde aantal met merk.
  Dat bestond al op de startversie. Vervolg:
  [nagerekend-aantal-zonder-schattingsmerk](../nagerekend-aantal-zonder-schattingsmerk/report.md).
- **De soort als geheel.** Elke review vond een andere plek waar een gemerkt bedrag nog eens wordt getoond. De spec
  [Eén vorm voor een getoond cijfer](../../../features/.archive/een-vorm-voor-een-cijfer/spec.md) lost dat per kaart bij de
  bron op.
