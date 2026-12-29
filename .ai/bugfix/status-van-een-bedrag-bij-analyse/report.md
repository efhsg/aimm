# Het scherm stelt zelf vast hoe een bedrag is vastgesteld

## Symptoom

Afwijking van de [Architectuur](../../../CLAUDE.md#architectuur). De afspraak: "Rapportage toont de
opgeslagen analyse-uitkomst in gedeelde grafieken en tabellen met de betekenis en eenheden uit de
analyse. […] Rapportage rekent, kiest en concludeert niet zelf."

Dit rapport is **stap 2a** van het herstel van de klasse "Rapportage legt betekenis vast".
[Deel 1](../.archive/rapportage-leest-wat-analyse-levert/report.md) liet het scherm lezen wat de uitkomst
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
| [herkomst.tsx](../../../frontend/app/verdienkracht/herkomst.tsx), `bronstatus` en `uitPosten` | het aantal meetellende bronposten, een tabelkenmerk en of er een formule is |
| [weerbaarheid.tsx](../../../frontend/app/verdienkracht/weerbaarheid.tsx), `poststatus` | het aantal balansposten en hun bewerking |
| [kapitaalallocatie.tsx](../../../frontend/app/verdienkracht/kapitaalallocatie.tsx) | `feiten.length > 1` |
| [boekwaarde.tsx](../../../frontend/app/boekwaarde.tsx) | of er een minderheidsbelang is, en `uitPosten` |
| [prijstabel.tsx](../../../frontend/app/prijstabel.tsx) | de methodecode van het aantal aandelen |
| [winstbrug.tsx](../../../frontend/app/verdienkracht/winstbrug.tsx), [groei.tsx](../../../frontend/app/verdienkracht/groei.tsx) | de code `afgeleid` wordt "afgeleid volgens AIMM" bij het bedrijfsresultaat en "afgeleid uit meerdere posten" bij elk ander veld |
| [herinvestering.tsx](../../../frontend/app/verdienkracht/herinvestering.tsx), [verschilgrafiek.tsx](../../../frontend/app/verdienkracht/verschilgrafiek.tsx) | het scherm zet zelf "geschat", "gerapporteerd" en "geschat uit afschrijvingen"; de uitkomst kent hier alleen "afgeleid uit tabel" |
| [prijs.tsx](../../../frontend/app/prijs.tsx), [koerswinst.tsx](../../../frontend/app/koerswinst.tsx), [uitkering.tsx](../../../frontend/app/uitkering.tsx) en verwante | de vaste status "berekend" bij elke maat van Prijs |

Dezelfde regel staat ook in Analyse, op meer dan één plek en met eigen woorden:
`len(_termen(herkomst)) > 1` in [groei.py](../../../backend/aimm/analyse/groei.py),
`len(post["posten"]) > 1` in [winstbrug.py](../../../backend/aimm/analyse/winstbrug.py) en een eigen
woordenlijst in [ondernemingen.py](../../../backend/aimm/analyse/ondernemingen.py).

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
