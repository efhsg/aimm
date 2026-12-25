# D4.2 — De vraag verrijken in Tiptap

**Status:** accepted

## Resultaat

**Kan ik precies aanwijzen welke uitspraak en welke cijfers de tegenstem moet toetsen?**

Ik selecteer in het antwoord over Ahold Delhaize de verklaring voor de groei per
aandeel. Ik citeer die passage, voeg mijn aanname en het geschatte aantal aandelen
toe en laat de tegenstem het sterkste tegenbewijs zoeken. Ik zie vóór verzending
welke woorden van mij zijn, wat de specialist eerder zei en wat AIMM kan staven.

Een ingevoegde opdracht is gewone vraagtekst. Ik kan die bewerken en versturen,
ook als de opdrachtenlijst intussen wijzigt. Pas het
[dialoogontwerp](../../../../docs/ontwerp/dialoog/design.md#verrijking-in-de-editor)
hierop aan. Schrap voor ingevoegde opdrachten het bewaren van de opdrachtversie
en de controle bij verzending.

## Eén editor voor de volgende beurt

Bouw voort op de compacte D4.1-editor en de
[contextkeuze uit het ontwerp](../../../../docs/ontwerp/dialoog/design.md#verrijking-in-de-editor).
Volg de bediening van PromptManager met AIMM-eigen rollen en gegevens.
Elke keuze is via een zichtbare bediening en toetsenbord bereikbaar, ook op mobiel.

| Keuze | Effect in het concept |
|---|---|
| Rol of `@rol` | Zoek in de vijf D2-rollen. Kiezen wijzigt de specialist voor deze beurt en laat de tekst staan. |
| Opdracht of `/opdracht` | Kies uit een kleine gedeelde lijst. `/toets` voegt “Wat is het sterkste tegenbewijs voor deze verklaring?” in. `/verklaar` vraagt “Welke cijfers verklaren dit verschil en wat blijft onzeker?” |
| Context toevoegen | Schrijf een bewerkbaar blok met het zichtbare label **Mijn aanname**. |
| Cijfer invoegen | Zoek binnen het pakket van het gesprek op kaart, begrip en jaar. Kies een waarde met periode, eenheid, status en toegang tot de bijbehorende herkomst. |
| Citeer antwoord | Neem alleen de geselecteerde passage uit dit gesprek over met rol en verwijzing naar de oorspronkelijke beurt. |
| Vraag de tegenstem | Kies Tegenstem en voeg de toetsvraag eenmaal in. Met een antwoordselectie komt het citaat erbij. |

- Voeg in op de cursorpositie met behoud van omringende tekst en opmaak.
  Een citaat en een cijfer blijven herkenbare,
  verwijderbare verwijzingen. Eigen aanvullingen staan erbuiten. Verwijderen
  haalt ook hun bijdrage uit de extra context. Het D1-pakket blijft intact.
- Typen aan het begin van een woord opent de passende lijst. Pijlen navigeren,
  Enter kiest, Escape sluit zonder verlies. Gewone tekst zoals een e-mailadres
  blijft staan. Een keuze verstuurt nooit. Buiten het menu blijft Enter een
  alinea en Ctrl/⌘+Enter verzenden. De standaardrol blijft staan tot ik wissel.
- **Wat stuur ik mee?** toont in leesvolgorde de uiteindelijke bewerkte vraag,
  gelabelde aannames, citaten met afzender en cijfers met hun status.
  Bij een ingevoegd geschat of afgeleid cijfer tonen voorvertoning en modelinvoer
  kort hoe het cijfer volgens de vastgelegde herkomst tot stand kwam en welk
  voorbehoud geldt. Een citaat uit een beurt met een andere gegevensbasis of
  periode dan de nieuwe beurt is in beide herkenbaar als historie, ook in
  latere beurten. De volledige modelinvoer blijft in te zien.
  De bewerkte opdracht gaat één keer mee als deel van mijn vraag.
  Eerdere D4-berichten blijven leesbaar.
- Controleer bij verzending de rol. Controleer voor elk citaat en cijfer de
  bronversie en betekenis. Alleen een echte passage uit de gekoppelde beurt mag als citaat mee.
  Markeer bij overstappen een cijfer van de oude basis en vraag het opnieuw
  te kiezen of te verwijderen. Blokkeer
  ongeldige verwijzingen met uitleg en behoud het concept. Geen stille vervanging.

## Grenzen en bronproef

Gebruik de [Ahold-proef](../../../../docs/onderzoek/duiding-d4-proef.md) uit de
gedeelde cache, AD.AS, selectie `loop-65` nr. 2. Het gewogen gemiddelde aantal
aandelen in 2025 is **geschat** op ≈ 905,6 miljoen. Mijn aanname dat de
inkoop waarde creëerde volgt daar niet uit. De inkoopprijs ontbreekt.
Gebruik de bestaande sessiegrenzen van D4. Geen nieuwe bronopvraag, koppeling
met PM-sessies, notitiebibliotheek of andere AI-dienst. D4.3 behandelt de
cijferverwijzingen die de specialist zelf in het antwoord geeft.

## Acceptatietest eigenaar

1. Start in de geïsoleerde D4-proef een vijfjaarsgesprek bij Ahold. Gebruik
   een eerste antwoord van de testdienst of Codex met een zin over de daling
   van het geschatte aantal aandelen van ≈ 1.035,0 naar ≈ 905,6 miljoen.
   Selecteer alleen die zin en kies Vraag de tegenstem. Controleer rol, citaat,
   oorspronkelijke beurt en één toetsvraag. Bewerk de vraag.
2. Voeg midden in de tekst het aantal van 2025 in en schrijf “De inkoop
   creëerde waarde” als eigen aanname. Bekijk de voorvertoning. Controleer
   de afzender en het onderscheid tussen citaat, schatting en eigen aanname.
   Bij ≈ 905,6 miljoen staat de afleiding uit 2.264 miljoen EUR / 2,50 EUR
   per aandeel met afrondingsbereik 903,6–907,6 miljoen. De winst voor gewone
   aandeelhouders is niet apart gemeld. De schatting veronderstelt dat er
   geen vergoeding op andere eigenvermogensinstrumenten was.
3. Verstuur en heropen het gesprek. Vergelijk de opgeslagen modelinvoer met
   de voorvertoning, inclusief afleiding, bereik en voorbehoud bij het aantal.
   De bewerkte toetsvraag staat er één keer in, zonder de oorspronkelijke
   formulering. Het eerste antwoord is ongewijzigd.
4. Maak dezelfde keuzes via `@tegenstem`, `/toets` en Citeer antwoord.
   Controleer in het dialoogontwerp dat `/toets` alleen bewerkbare vraagtekst
   invoegt en geen opdrachtversie of opdrachtcontrole vereist.
   Annuleer een menu en controleer dat er geen beurt bijkomt. Probeer op
   telefoon zonder sneltoetsen. Controleer dat de D4.1-leesruimte behouden blijft.
5. Wissel met een ingevoegd cijfer naar een andere basis. Verzenden vraagt
   herstel. Kies opnieuw of verwijder het cijfer en verstuur de vraag.
   Citeer in de volgende beurt opnieuw de zin uit stap 1. De voorvertoning
   vermeldt bij het citaat dat het op de eerdere basis berust. Verstuur en
   heropen het gesprek. Controleer die vermelding in de modelinvoer. Controleer ook
   dat een gewijzigd citaat of verwijzing naar een ander gesprek wordt geweigerd.
