# D4.4 — Antwoord meenemen

**Status:** accepted · vervolg op D4.3 op de [roadmap](../../../../docs/roadmap.md#duiding-in-gesprek-met-een-specialist)

## Resultaat

**Kan ik een antwoord van de specialist buiten AIMM gebruiken, zonder te verliezen waar het op rust?**

Bij Shell vroeg ik de Sectorkenner een onderzoeksprompt te schrijven. Het antwoord
staat in het gesprek, maar ik kan het alleen met de hand selecteren. Straks kies ik
onder dat antwoord **Kopieer antwoord** en plak ik de tekst in mijn notities of in
een andere AI-sessie. De kopie zegt over welke notering, periode en peildata het
antwoord gaat, wie het gaf en welke cijfers AIMM bij hun verwijzing heeft bevestigd.
Ontbreekt een deel van de herkomst, dan zie ik welk deel en waarom.

**Aanleiding.** De [beoordeling van de dialoog](https://claude.ai/artifact/2YuVZJdxyxGw9p9twgvZGJ)
van 26 december 2026 vond geen enkele route om een antwoord mee te nemen. Het
[ontwerp van de dialoog](../../../../docs/ontwerp/dialoog/design.md) noemt bewaren als latere stap.
Kopiëren is de kleinste stap die het knelpunt oplost.

## Wat ik zie

- **Eén knop per antwoord.** Onder elk antwoord staat *Kopieer antwoord*, naast
  *Gebruikte cijfers*. Zolang het antwoord binnenkomt, ontbreekt de knop.
- **Na de klik** zie ik bij de knop *Gekopieerd.* Mislukt het kopiëren, dan zie ik
  dat en kan ik de tekst zelf selecteren en kopiëren.
- **De kopie zegt wat het scherm zegt.** Zij bevat in deze volgorde:
  1. **Herkomst.** Bedrijf, ticker en beurs, periode met boekjaren, ophaaldatum
     van de jaarcijfers, koersdatum met valuta of *geen prijsgegevens*, AI-rol,
     dienst met model en de datum van het antwoord. Ook zonder cijferverwijzingen
     geldt alleen de herkomst van deze beurt. Is die bij het kopiëren nog niet
     of niet meer te lezen, dan vermeldt de kopie wat vaststaat, wat ontbreekt
     en waarom. Een leesfout verhindert het kopiëren niet. Het huidige scherm
     of een andere beurt mag ontbrekende gegevens nooit aanvullen.
  2. **Mijn vraag**, zoals ik haar verstuurde, met de eventuele tegenvraag
     waarop ik antwoordde.
  3. **Het antwoord**, met koppen, lijsten, tabellen en citaten zoals op het scherm.
     Een getal staat er als gewone tekst. Een toevoeging van AIMM, zoals
     *niet te controleren* met haar reden, staat uitgeschreven direct achter haar getal.
     Een kaart staat er met haar naam, een passage met haar vindplaats.
     Stelt de specialist een tegenvraag, dan staat die bij het antwoord.
  4. **Gebruikte cijfers.** Dezelfde lijst als onder de knop *Gebruikte cijfers*,
     met naam, periode en waarde. Zonder cijferverwijzingen of als geen enkele
     verwijzing de controle doorstaat, staat hier dat AIMM geen getal in dit
     antwoord kon bevestigen.
  5. **De waarschuwing.** Een AI-antwoord kan fouten bevatten. AIMM keurt de
     uitleg niet. Bij een lijst staat ook dat AIMM alleen de cijfers onder
     *Gebruikte cijfers* bij hun verwijzing heeft bevestigd. Getallen zonder
     verwijzing zijn niet gecontroleerd, ook als dezelfde waarde in de lijst staat.
- **Onvolledig blijft onvolledig.** Bij een gestopt, onderbroken of mislukt antwoord
  met tekst vermeldt de kopie dat het antwoord niet volledig is. Zijn de getallen
  nog niet gecontroleerd, dan zegt de kopie dat in plaats van de lijst.

## Afspraken

- De kopie bevat geen interne adressen. `aimm:` komt er niet in voor.
- De tekst is te lezen zonder AIMM en bruikbaar als Markdown.
- Kopiëren start geen beurt, vraagt niets aan Codex en wijzigt geen gesprek,
  cijfer of beslissing. Het is weergave van wat Opslag bij de beurt bewaarde.
- Kopiëren gedraagt zich als in het [cijferpakket](../../../../frontend/app/cijferpakket.tsx):
  dezelfde melding bij succes en bij mislukken.
- De knop werkt naast de cijfers, vergroot, op de telefoon en met het toetsenbord,
  in de [huisstijl](../../../../docs/ontwerp/design.md).
- Geen automatische test, tenzij de bouwer een ernstig risico ziet dat de proef mist.

## Bronproef

Bestaand gesprek *Groei van omzet tot winst* bij Shell PLC (SHELL · Euronext
Amsterdam), 5 jaar, boekjaren 2021–2025, jaarcijfers opgehaald op 24 december 2026
om 16:49. Drie beurten met de Sectorkenner via Codex (gpt-6.3-astra).
De antwoorden zijn opgeslagen als Markdown met verwijzingen zoals
`[20.630 miljoen USD](aimm:423f-24)` en `[Groei van omzet tot winst](aimm:groei)`.

**Beurt 1** (*Wat betekent de groepwinst hier?*). Het scherm toont acht gebruikte
cijfers en twee toevoegingen. De kopie bevat letterlijk:

> Komt de groepswinst in 2026 boven de 20.630 miljoen USD (niet te controleren: de verwijzing gaat over 2021, hier staat een ander jaar of een andere periode) van 2021, dan is de daling sinds dat jaar volledig goedgemaakt.

**Beurt 3** (*Schrijf de prompt voor dit onderzoek*). Het scherm toont vier gebruikte
cijfers en geen toevoeging. De kopie bevat de kop
`Onderzoeksprompt — Waar blijft de winst van Shell?`, de zes genummerde stappen en deze tabel:

```
| Ontwikkeling 2021–2025 | Berekend door AIMM |
|---|---:|
| Groei van de netto-omzet | +2,1% |
| Groei van het bedrijfsresultaat | +23,8% |
| Groei van de groepswinst | −12,2% |
| Groei van de winst per aandeel | +16,7% |
```

Onder *Gebruikte cijfers* staan, zoals op het scherm bij vraag 3:

```
Groei van de netto-omzet 2021–2025: +2,1%
Groei van het bedrijfsresultaat 2021–2025: +23,8%
Groei van de groepswinst 2021–2025: −12,2%
Groei van de winst per aandeel 2021–2025: +16,7%
```

Het gesprek staat in de vervangbare appdata van de ontwikkelomgeving. Ontbreekt het,
dan volstaat een nieuw gesprek op dezelfde kaart: de vorm van de kopie is het bewijs,
niet de woorden van de specialist.

## Proef in de Loop

Gebruik de testdienst uit de [README](../../../../README.md) met AD.AS uit de gedeelde cache:
`sh scripts/klaarzetten.sh AD.AS` en `sh scripts/proef_dialoog.sh aan`.

1. Stel een gewone vraag op de groeikaart. Het antwoord verwijst naar drie cijfers.
   Kopieer en plak. De drie waarden zijn gelijk aan het scherm, de lijst telt drie
   regels en `aimm:` ontbreekt. Uit de waarschuwing blijkt dat de losse getallen
   in “Het geschatte aantal aandelen daalde van … naar …” niet zijn gecontroleerd.
2. Stel een vraag met “foute links”. De kopie bevat de vijf toevoegingen van het
   scherm, elk direct achter haar getal, en alleen de twee goede verwijzingen in de lijst.
3. Stel een vraag met “ondanks”. Tijdens het wachten ontbreekt de knop. Stop de beurt.
   De kopie vermeldt dat het antwoord niet volledig is.
4. Vraag “zonder links”. De kopie bevat de herkomst van deze beurt en meldt dat
   AIMM geen getal kon bevestigen. Is de basis bij heropening onleesbaar, dan
   vermeldt de kopie wat ontbreekt en waarom, zonder peildata van het scherm.
5. Vraag “tegenvraag” en verstuur “Vijf jaar”. Kopieer beide antwoorden apart.
   “Over welke termijn wil je dit beoordelen?” staat bij het eerste antwoord
   en bij “Vijf jaar” in de tweede kopie.
6. Controleer met `sh scripts/proef_dialoog.sh invoer` dat kopiëren geen nieuwe
   modelinvoer gaf.

## Acceptatietest eigenaar

1. Open Shell PLC, tabblad Verdienkracht, en het gesprek *Groei van omzet tot winst*.
   Kies bij beurt 3 *Kopieer antwoord*. Je ziet *Gekopieerd.*
2. Plak in een teksteditor. Bovenaan staan Shell PLC, SHELL · Euronext Amsterdam,
   5 jaar · boekjaren 2021–2025, de ophaaldatum 24 december 2026, Sectorkenner en Codex.
   Vergelijk de koersdatum en valuta of *geen prijsgegevens* met de basis van beurt 3.
   Daaronder staan je vraag, de prompt met zes stappen, de tabel uit de bronproef,
   vier gebruikte cijfers en de waarschuwing. Zoek op `aimm:`: geen treffer.
3. Kopieer beurt 1 en zoek de zin uit de bronproef. De toevoeging staat direct achter
   het bedrag. Heeft een reparatie van de controle haar laten verdwijnen, dan staat de
   zin er zonder toevoeging en bewijst het bouwverslag de vijf foute verwijzingen.
4. Plak de prompt uit beurt 3 in een andere AI-sessie. Zij is zonder nabewerking leesbaar.
5. Controleer dat het gesprek nog drie beurten telt.

## Buiten deze stap

Het hele gesprek kopiëren, een antwoord bewaren als vondst en exporteren naar een bestand.
De beurten als rijen volgen in [D4.5](../../d4-5-gesprek-overzien/spec.md), de twijfel naast
het getal in [D4.6](../../d4-6-twijfel-naast-het-getal/spec.md).
