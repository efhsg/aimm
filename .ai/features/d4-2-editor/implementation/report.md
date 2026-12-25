# D4.2 — De vraag verrijken in Tiptap: bouwrapport

## Resultaat

Ik verrijk mijn vraag in één editor met een rol, een vaste vraag, mijn aanname, een cijfer en een citaat. **Wat stuur ik mee?**
toont de vraag precies zoals de specialist haar krijgt. Een cijfer houdt zijn eenheid, status, herleiding en voorbehoud. Een
citaat houdt zijn afzender. Wat niet meer klopt, houdt het versturen tegen; mijn concept blijft staan.

## Waar elke beslissing staat

| Beslissing | Plaats |
|---|---|
| Tekst van een verwijzing in de modelinvoer, of zij mag en of een citaat historie is | `backend/aimm/duiding/vraag.py` |
| Hoe de specialist een aanname, citaat en cijfer moet lezen | `duiding/dialoog.md`, onder **Verwijzingen** |
| De vragen achter `/toets` en `/verklaar` | `duiding/opdrachten.md`, gekeurd bij de build |
| Welke cijfers te kiezen zijn | De kaart zelf, met `cijfer(…)` uit `frontend/app/cijferkenmerk.ts` |
| Waarde, eenheid, status en herkomst van een cijfer | `frontend/app/dialoog/cijfers.tsx`, gelezen uit dezelfde weergave als het scherm |
| De keuzelijsten en **Vraag de tegenstem** | `frontend/app/dialoog/verrijking.tsx` |

- Er is geen tweede lijst met cijfers. Een kaart die een cijfer aanwijst, brengt het vanzelf in de keuzelijst.
- De voorvertoning rekent de vraag niet zelf uit. Zij toont de tekst van de server.
- De server kan de cijfers van Rapportage niet narekenen. Hij krijgt hun betekenis bij het bericht, zoals al gold voor het
  cijferpakket. Hij eist dat het ingevoegde cijfer daarmee, met de gegevensversie en met de periode overeenkomt. Een citaat
  controleert hij wel volledig zelf.
- `docs/ontwerp/dialoog/design.md` klopt al met deze bouw en is niet gewijzigd.

## Gezien in de browser

AD.AS uit `loop-65` nr. 2, vijf jaar, met de testdienst in Chromium.

| Stap | Uitkomst |
|---|---|
| 1 | Een selectie in het antwoord en **Vraag de tegenstem** geven de rol Tegenstem, het citaat met afzender en één toetsvraag. Een tweede klik voegt niets toe. |
| 2 | Het aantal van 2025 kwam midden in de tekst, de aanname in een eigen blok. In de voorvertoning staat 2.264 miljoen EUR / 2,50 EUR = ≈ 905,6 miljoen, het bereik 903,6–907,6 miljoen, dat geen vergoeding op andere eigenvermogensinstrumenten is aangenomen, en “gewogen gemiddelde, verwaterd”. Voor 2021 staat er 2.246 / 2,17 met 1.032,4–1.037,6. |
| 3 | Na versturen en herladen was de bewaarde modelinvoer teken voor teken gelijk aan de voorvertoning. |
| 4 | `@tegenstem`, `/toets` en **Citeer antwoord** werken met alleen toetsen. Escape sluit de lijst, de tekst blijft en er komt geen beurt bij. `a@b.nl` en `en/of` openen geen lijst. Op 390 × 844 en 360 × 740 lukte alles via de knoppen. |
| 5 | Na een andere periode en na een nieuwe gegevensversie staat het cijfer op **Vervallen** en kan ik niet versturen. **Kies opnieuw** gaf na de nieuwe versie ≈ 842,8 miljoen. Verwijderen werkt ook. Een citaat uit beurt 1 heet daarna historie, in de voorvertoning en in de modelinvoer, ook nog in beurt 3. |

De server weigerde met uitleg, zonder een beurt te bewaren: een gewijzigd citaat, een citaat met een andere rol, een beurt die
niet in dit gesprek staat, een cijfer met een andere waarde, status, versie, periode of ander jaar, en een onbekende rol. Een
bericht in de vorm van D4.1 werkt nog. De keuzelijst is ook gezien bij Bank of America, Shell en Nike.

| Hoogte van het gesprek, 1366 × 768 | D4.1 | Nu |
|---|---:|---:|
| Lege editor | 58% | 63% |
| Lege editor, ander tijdvak op het scherm | 52% | 57% |
| Met een selectie | – | 57% |

De stand bij D4.1 had een gekozen kaart, de nieuwe niet; dat scheelt een regel.

## Aanwijzingen tijdens de bouw

**De afleiding ontbrak bij het aantal aandelen.** De selectie van uitlegregels sloot regels binnen een lijst of een dieper
uitklapdeel uit, maar keek daarbij ook buiten het cijfer. Het aantal staat zelf in zo'n lijst, dus verviel al zijn uitleg. De
regel kijkt nu alleen binnen het cijfer. Dat herstelt ook de andere cijfers uit uitklapbare jaarbedragen, voor elk jaar.
Zoeken op `905,6` geeft één treffer.

**Overstappen vóór beurt 1 liet oude getallen in gewone tekst ongemerkt staan.** Staat er al tekst, dan vraagt AIMM na elke
overstap om de getallen na te kijken. Het herkent geen cijfers in de tekst en houdt het versturen niet tegen.

## Herhalen

    sh scripts/klaarzetten.sh AD.AS
    sh scripts/proef_dialoog.sh aan

Volg daarna de acceptatietest van de eigenaar. De testdienst noemt nu ook het geschatte aantal aandelen, zodat er iets te
citeren is. De proefscripts staan niet in Git. Er is geen automatische test toegevoegd.

## Grenzen

- Hoe Codex zelf op aannames, citaten en cijfers reageert, is niet gezien. Ook een echte telefoon is niet geprobeerd.
- Alleen cijfers met een eigen plek op een kaart zijn te kiezen. Conclusies en grafiekpunten zonder bedrag niet.
- Een getal dat ik zelf typ of met een openingsvraag invoeg, is gewone tekst en wordt niet gecontroleerd.
- Is een cijfer op meer kaarten te zien, dan staat het per kaart in de keuzelijst.
