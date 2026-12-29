# Bronproef D8

Uitgevoerd op 29 december 2026 op de draaiende AIMM, buiten de bewaarde gesprekken om. AIMM is niet gewijzigd.

## Geven Codex en Claude bruikbare vervolgvragen?

Vier beurten met de letterlijke modelinvoer van twee eerdere eerste vragen, denktijd `high` en het standaardmodel.
De enige toevoeging was de opdracht onderaan dit deel.

| Vraag | Dienst en model | Duur | Uitkomst |
|---|---|---:|---|
| Shell: "Hoe verklaren we het winstherstel. Is dat alleen de hogere olieprijs?" | Codex, gpt-6.3-astra | 139 s | drie vragen |
| Shell, dezelfde vraag | Claude, claude-sonnet-5-6 | 189 s | drie vragen |
| Ahold Delhaize: "Hoe doet de concurrentie het?" | Codex, gpt-6.3-astra | 158 s | drie vragen |
| Ahold Delhaize, dezelfde vraag | Claude, claude-sonnet-5-6 | 209 s | drie vragen |

Alle vier zetten het blok na het antwoord en vóór `herkomst`, in de gevraagde vorm en met een bestaande AI-rol.
Dit waren de vragen, letterlijk:

```
Shell, Codex
Hoeveel winst houdt Shell over bij normale raffinagemarges? | Toetst de houdbaarheid van het herstel | Fundamentele belegger
Hoeveel van de winststijging is daadwerkelijk kas geworden? | Toetst de kwaliteit van de winst | Forensisch accountant
Is de huidige koers ook verdedigbaar bij lagere olieprijzen? | Maakt het prijsrisico zichtbaar | Fundamentele belegger

Shell, Claude
Wat verdient Shell als olieprijs en raffinagemarges terugvallen, en is de koers dan nog passend bij die winst? | De lage koers / winst kan op tijdelijke winst rusten | Fundamentele belegger
Hoe lang kan de verstoring rond Hormuz olie en marges hoog houden? | Bepaalt of 2026 een uitzondering is | Geopolitiek duider
Wat voegt de overname van ARC Resources toe aan de winst per aandeel, en wat spreekt ertegen? | Meer volume, maar deels met nieuwe aandelen betaald | Tegenstem

Ahold Delhaize, Codex
Kan Ahold een prijzenoorlog met Walmart volhouden? | De Amerikaanse marge bepaalt veel van de winst | Fundamentele belegger
Waarom groeit Walmart sneller dan Ahold? | Meer klanten en hogere prijzen hebben verschillende gevolgen | Sectorkenner
Hoeveel van het winstherstel is eenmalig? | De structurele winst bepaalt wat je voor het aandeel betaalt | Forensisch accountant

Ahold Delhaize, Claude
Komen de klanten van Albert Heijn na de hack echt terug? | Blijvend verlies raakt de sterkste positie en dus de winst. | Sectorkenner
Wat betekent een verder dalende Amerikaanse marge voor winst en koers/winst? | Prijsverlagingen kunnen de winst onder de huidige prijs uithollen. | Fundamentele belegger
Wat is het sterkste argument dat Walmart Ahold structureel verdringt? | Dat zou de tijdelijke-tegenwindverklaring onderuithalen. | Tegenstem
```

**Oordeel.** Tien van de twaalf vragen volgen uit het antwoord en kunnen het oordeel veranderen. Twee niet:

- "Hoeveel van het winstherstel is eenmalig?" Het antwoord over Ahold noemt geen winstherstel.
- De vraag over ARC Resources. Het antwoord noemt die overname niet.

Twee van Claudes Shell-vragen stellen twee dingen tegelijk en zijn te lang om als knop te overzien. De opdracht
zei niet dat een vraag uit het antwoord zelf te begrijpen moet zijn en maar één ding vraagt.

**Opdracht van de proef.** Zij stond in de modelinvoer direct vóór de tekst over het blok `herkomst`:

> Help de belegger daarna naar zijn volgende vraag. Bedenk welke vraag zijn oordeel over de kwaliteit van dit bedrijf of de prijs van het aandeel nu het meest kan veranderen: wat je openliet, waar je conclusie op rust, of het sterkste argument ertegen. Zet hooguit drie zulke vragen onder je bericht in dit blok. AIMM haalt het uit je tekst en toont elke vraag als knop die de belegger kan aanpassen en versturen.
>
> ` ```vervolg ` met per regel: `De vraag zoals de belegger haar zou stellen | waarom het antwoord zijn oordeel kan veranderen | AI-rol`
>
> Houd vraag en reden elk kort genoeg om in één oogopslag te lezen. Kies de rol die de vraag het best beantwoordt: Fundamentele belegger, Forensisch accountant, Geopolitiek duider, Sectorkenner of Tegenstem. Laat het blok weg als geen vraag het oordeel verder helpt.

**Niet beproefd:** een vervolgbeurt later in een gesprek, een ander model en een antwoord waarbij geen vraag zinvol is.

## Kan AIMM het verbruik tonen?

| | Codex (0.180.0) | Claude (2.1.358) |
|---|---|---|
| Weeklimiet zonder beurt | Ja, `account/rateLimits/read` in 1,8 s | Nee. `get_usage` geeft met het token van AIMM `rate_limits_available: false` |
| Weeklimiet tijdens een beurt | Ja, `account/rateLimits/updated` | Ja, `rate_limit_event` |
| Gemeten | 6%, opnieuw vanaf 5 januari 2027, 00:34 | 53%, opnieuw vanaf 2 januari 2027, 11:00 |
| Context | Tijdens de beurt, `thread/tokenUsage/updated` | Op verzoek, `get_context_usage` in 0,7 s; niet gemeten na een echte beurt |

Zo kwamen de meldingen binnen, ingekort tot wat telt:

```
Codex  {"primary": {"usedPercent": 6, "windowDurationMins": 10080, "resetsAt": 1799105643}, "secondary": null}
Codex  {"tokenUsage": {"total": {"totalTokens": 1050454}, "last": {"totalTokens": 70137}, "modelContextWindow": 258400}}
Claude {"status": "allowed", "unifiedWindows": {"seven_day": {"utilization": 0.53, "resetsAt": 1798884000, "status": "allowed"}},
        "usageScopes": {"others": {"264d05e766ec": {"utilization": 0.74, "resets_at": 1798884000}}}}
```

- **Codex telt per stap.** `total` is de som van alle stappen in de beurt, bij Shell 1.050.454 tokens. Gedeeld door het venster
  van 258.400 geeft dat ruim 400%. De context is `last`: 70.137, dus 27%. Bij Ahold 73.805, dus 29%.
- **Claude meldt ook `usageScopes`.** Wat die 74% begrenst, staat er niet bij. De weeklimiet is `unifiedWindows.seven_day`.
- **Beide diensten kunnen meer limieten melden.** Codex heeft een veld `secondary`, Claude meer vensters. In de proef
  meldden beide alleen de week.

## Welke cijfers hebben een jaarreeks?

Beurt 1 van het Shell-gesprek *Shell PLC in het algemeen* bewaart 630 cijfers. De jaarcijfers hebben dezelfde naam
op dezelfde kaart voor elk boekjaar, met de waarde zoals de kaart haar toont:

| Cijfer | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|
| Netto-omzet, miljoen USD | 261.504 | 381.314 | 316.620 | 284.312 | 266.886 |
| Operationele marge | 8,52% | 16,55% | 9,71% | 10,55% | 10,33% |
| Groepswinst, miljoen USD | 20.630 | 42.874 | 19.636 | 16.521 | 18.119 |

Andere cijfers horen bij een periode, zoals "29 december 2025 t/m 28 december 2026". Soms staat het boekjaar in de naam
en niet in het jaar: "Koers / winst eind boekjaar 2025". Dat is geen jaarreeks onder één naam. Het ontwerp tekent bij
*Koers / winst* wel zo'n reeks; die is met de hand samengesteld.

In 14 van de 32 bewaarde antwoorden staat minstens één verwijzing naar een AIMM-cijfer in een tabel, samen in 70 rijen. In de tabellen
van de vier proefantwoorden stond er geen: die bedragen kwamen van het web of uit een eigen berekening van de specialist.
Daar hoort geen jaarreeks van AIMM bij.
