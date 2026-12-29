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

Geen bedrag wijzigt. Een status of merk wijzigt alleen volgens het besluit hieronder. De bouwer kiest de bewerking.

**Besluit Erwin, 29 december 2026.** Op de vraag "Sta je toe dat het merk van Analyse overal geldt, ook waar het
scherm daardoor iets anders toont dan de startversie?" antwoordde hij: "Sta toe". Geeft Analyse bij een bedrag een merk
voor een schatting, of juist niet, dan toont elke weergave van dat bedrag hetzelfde. Het bouwverslag noemt elke
zichtbare wijziging.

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
dat de belegger hetzelfde ziet als op de startversie, op het merk voor een schatting uit het besluit na.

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
6. Alle twaalf aandelen over 5 en 10 jaar: elk cijfer in het cijferpakket heeft hetzelfde getal en dezelfde status
   als op de startversie. Alleen het merk voor een schatting mag afwijken, volgens het besluit onder "Gewenst gedrag". Meting op `a25f006` over 5 jaar, als houvast: 2.632 keer "gerapporteerd", 1.990 keer
   "berekend", 264 keer "geschat", 167 keer "afgeleid volgens AIMM", 65 keer "afgeleid uit meerdere
   posten", 50 keer "berekende rest", 34 keer "afgeleid uit toelichting", 18 keer "afgeleid uit tabel",
   7 keer "open" en 5 keer "opgeteld uit gerapporteerde posten".
7. De opdracht uit punt 4 van het gewenste gedrag geeft nul regels.
8. Open een gesprek van vóór deze wijziging, bijvoorbeeld bij Ahold Delhaize. Het toont de vastgelegde
   cijfers met dezelfde status, of de bestaande melding dat deze versie ze niet meer leest. Het crasht
   niet.
