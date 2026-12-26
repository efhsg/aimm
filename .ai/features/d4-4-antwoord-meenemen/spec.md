# D4.4 — Antwoord meenemen

**Status:** concept · vervolg op D4.3 op de [roadmap](../../../docs/roadmap.md#duiding-in-gesprek-met-een-specialist)

## Resultaat

**Kan ik een antwoord van de specialist buiten AIMM gebruiken, zonder te verliezen waar het op rust?**

Bij Shell vroeg ik de Sectorkenner een onderzoeksprompt te schrijven. Het antwoord
staat in het gesprek, maar ik kan het alleen met de hand selecteren. Straks kies ik
onder dat antwoord **Kopieer antwoord** en plak ik de tekst in mijn notities of in
een andere AI-sessie. De kopie zegt over welke notering, periode en peildata het
antwoord gaat, wie het gaf en welke getallen AIMM heeft gecontroleerd.

**Aanleiding.** De [beoordeling van de dialoog](https://claude.ai/artifact/2YuVZJdxyxGw9p9twgvZGJ)
van 26 december 2026 vond geen enkele route om een antwoord mee te nemen. Het
[ontwerp van de dialoog](../../../docs/ontwerp/dialoog/design.md) noemt bewaren als latere stap.
Kopiëren is de kleinste stap die het knelpunt oplost.

## Wat ik zie

- **Eén knop per antwoord.** Onder elk antwoord staat *Kopieer antwoord*, naast
  *Gebruikte cijfers*. Zolang het antwoord binnenkomt, ontbreekt de knop.
- **Na de klik** zie ik bij de knop *Gekopieerd.* Mislukt het kopiëren, dan zie ik
  dat en kan ik de tekst zelf selecteren en kopiëren.
- **De kopie zegt wat het scherm zegt.** Zij bevat in deze volgorde:
  1. **Herkomst.** Bedrijf, ticker en beurs, periode met boekjaren, peildata,
     AI-rol, dienst met model en de datum van het antwoord. De herkomst is die
     van de beurt zelf, ook als het gesprek daarna op andere cijfers overstapte.
  2. **Mijn vraag**, zoals ik haar verstuurde.
  3. **Het antwoord**, met koppen, lijsten, tabellen en citaten zoals op het scherm.
     Een getal staat er als gewone tekst. Een toevoeging van AIMM, zoals
     *niet te controleren* met haar reden, staat uitgeschreven direct achter haar getal.
     Een kaart staat er met haar naam, een passage met haar vindplaats.
  4. **Gebruikte cijfers.** Dezelfde lijst als onder de knop *Gebruikte cijfers*,
     met naam, periode en waarde.
  5. **De waarschuwing** die ook op het scherm staat: een AI-antwoord kan fouten
     bevatten, AIMM controleerde alleen de genoemde cijfers en keurt de uitleg niet.
- **Onvolledig blijft onvolledig.** Bij een gestopt, onderbroken of mislukt antwoord
  met tekst vermeldt de kopie dat het antwoord niet volledig is. Zijn de getallen
  nog niet gecontroleerd, dan zegt de kopie dat in plaats van de lijst.

## Afspraken

- De kopie bevat geen interne adressen. `aimm:` komt er niet in voor.
- De tekst is te lezen zonder AIMM en bruikbaar als Markdown.
- Kopiëren start geen beurt, vraagt niets aan Codex en wijzigt geen gesprek,
  cijfer of beslissing. Het is weergave van wat Opslag bij de beurt bewaarde.
- Kopiëren gedraagt zich als in het [cijferpakket](../../../frontend/app/cijferpakket.tsx):
  dezelfde melding bij succes en bij mislukken.
- De knop werkt naast de cijfers, vergroot, op de telefoon en met het toetsenbord,
  in de [huisstijl](../../../docs/ontwerp/design.md).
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

Gebruik de testdienst uit de [README](../../../README.md) met AD.AS uit de gedeelde cache:
`sh scripts/klaarzetten.sh AD.AS` en `sh scripts/proef_dialoog.sh aan`.

1. Stel een gewone vraag op de groeikaart. Het antwoord verwijst naar drie cijfers.
   Kopieer en plak. De drie waarden zijn gelijk aan het scherm, de lijst telt drie
   regels en `aimm:` ontbreekt.
2. Stel een vraag met “foute links”. De kopie bevat de vijf toevoegingen van het
   scherm, elk direct achter haar getal, en alleen de twee goede verwijzingen in de lijst.
3. Stel een vraag met “ondanks”. Tijdens het wachten ontbreekt de knop. Stop de beurt.
   De kopie vermeldt dat het antwoord niet volledig is.
4. Controleer met `sh scripts/proef_dialoog.sh invoer` dat kopiëren geen nieuwe
   modelinvoer gaf.

## Acceptatietest eigenaar

1. Open Shell PLC, tabblad Verdienkracht, en het gesprek *Groei van omzet tot winst*.
   Kies bij beurt 3 *Kopieer antwoord*. Je ziet *Gekopieerd.*
2. Plak in een teksteditor. Bovenaan staan Shell PLC, SHELL · Euronext Amsterdam,
   5 jaar · boekjaren 2021–2025, de ophaaldatum 24 december 2026, Sectorkenner en Codex.
   Daaronder staan je vraag, de prompt met zes stappen, de tabel uit de bronproef,
   vier gebruikte cijfers en de waarschuwing. Zoek op `aimm:`: geen treffer.
3. Kopieer beurt 1 en zoek de zin uit de bronproef. De toevoeging staat direct achter
   het bedrag. Heeft een reparatie van de controle haar laten verdwijnen, dan staat de
   zin er zonder toevoeging en bewijst het bouwverslag de vijf foute verwijzingen.
4. Plak de prompt uit beurt 3 in een andere AI-sessie. Zij is zonder nabewerking leesbaar.
5. Controleer dat het gesprek nog drie beurten telt.

## Buiten deze stap

Het hele gesprek kopiëren, een antwoord bewaren als vondst en exporteren naar een bestand.
De beurten als rijen volgen in [D4.5](../d4-5-gesprek-overzien/spec.md), de twijfel naast
het getal in [D4.6](../d4-6-twijfel-naast-het-getal/spec.md).
